from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.billing.models import Invoice, Subscription, SubscriptionPlan
from apps.merchants.models import Merchant

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
SUBSCRIPTION_URL = "/api/v1/merchants/me/subscription"
INVOICES_URL = "/api/v1/merchants/me/invoices"
LOCATIONS_URL = "/api/v1/merchants/me/locations"
PLANS_URL = "/api/v1/public/plans"


def merchant_client(slug, email):
    client = APIClient()
    client.post(
        SIGNUP_URL,
        {
            "business_name": slug.title(),
            "slug": slug,
            "owner_email": email,
            "owner_password": "correct-horse-battery",
        },
        format="json",
    )
    client.force_authenticate(user=User.objects.get(email=email))
    return client


def make_plan():
    return SubscriptionPlan.objects.create(
        code="starter",
        name="Starter",
        price="5000",
        currency="XOF",
        billing_interval="month",
        is_active=True,
    )


def test_public_plans_and_manual_payment_activation():
    plan = make_plan()

    public = APIClient().get(PLANS_URL)
    assert public.status_code == 200
    assert public.data["results"][0]["code"] == "starter"

    owner = merchant_client("bill-shop", "bill-owner@example.com")
    empty = owner.get(SUBSCRIPTION_URL)
    assert empty.status_code == 200
    assert empty.data["subscription"] is None

    subscribed = owner.post(SUBSCRIPTION_URL, {"plan_id": str(plan.id)}, format="json")
    assert subscribed.status_code == 201
    assert subscribed.data["subscription"]["status"] == "pending"
    payment_id = subscribed.data["payment"]["id"]
    assert subscribed.data["payment"]["status"] == "pending"

    owner_confirm = owner.post(f"/api/v1/admin/payments/{payment_id}/confirm")
    assert owner_confirm.status_code == 403

    admin = User.objects.create_superuser(
        email="billing-admin@example.com", password="correct-horse-battery"
    )
    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)
    confirmed = admin_client.post(f"/api/v1/admin/payments/{payment_id}/confirm")
    assert confirmed.status_code == 200
    assert confirmed.data["status"] == "succeeded"

    current = owner.get(SUBSCRIPTION_URL)
    assert current.data["subscription"]["status"] == "active"
    assert current.data["subscription"]["current_period_end"] is not None


def activate_subscription(owner_email, plan):
    owner = merchant_client(f"shop-{owner_email.split('@')[0]}", owner_email)
    subscribed = owner.post(SUBSCRIPTION_URL, {"plan_id": str(plan.id)}, format="json")
    payment_id = subscribed.data["payment"]["id"]
    admin = User.objects.create_superuser(
        email=f"admin-{owner_email}", password="correct-horse-battery"
    )
    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)
    admin_client.post(f"/api/v1/admin/payments/{payment_id}/confirm")
    return owner


def test_invoice_created_on_payment_and_listed():
    plan = make_plan()
    owner = activate_subscription("invoice-owner@example.com", plan)

    invoices = owner.get(INVOICES_URL)
    assert invoices.status_code == 200
    assert len(invoices.data["results"]) == 1
    invoice = invoices.data["results"][0]
    assert invoice["invoice_number"].startswith("INV-")
    assert invoice["status"] == "paid"
    assert invoice["total"] == "5000.00"

    db_invoice = Invoice.objects.get()
    assert db_invoice.payment.status == "succeeded"


def test_subscription_enters_grace_then_expires():
    plan = make_plan()
    owner = activate_subscription("grace-owner@example.com", plan)
    subscription = Subscription.objects.get()
    now = timezone.now()

    subscription.current_period_end = now - timedelta(days=1)
    subscription.save(update_fields=["current_period_end", "updated_at"])
    in_grace = owner.get(SUBSCRIPTION_URL)
    assert in_grace.data["subscription"]["status"] == "grace_period"

    subscription.refresh_from_db()
    subscription.current_period_end = now - timedelta(days=10)
    subscription.grace_period_end = None
    subscription.status = Subscription.Status.ACTIVE
    subscription.save(
        update_fields=["current_period_end", "grace_period_end", "status", "updated_at"]
    )
    expired = owner.get(SUBSCRIPTION_URL)
    assert expired.data["subscription"]["status"] == "expired"


def test_plan_location_limit_enforced():
    plan = SubscriptionPlan.objects.create(
        code="one-location",
        name="One Location",
        price="1000",
        currency="XOF",
        billing_interval="month",
        limits={"max_locations": 1},
        is_active=True,
    )
    owner = merchant_client("limit-shop", "limit-owner@example.com")
    merchant = Merchant.objects.get(slug="limit-shop")
    Subscription.objects.create(merchant=merchant, plan=plan, status=Subscription.Status.ACTIVE)

    first = owner.post(LOCATIONS_URL, {"name": "Main", "slug": "main"}, format="json")
    assert first.status_code == 201

    second = owner.post(LOCATIONS_URL, {"name": "Branch", "slug": "branch"}, format="json")
    assert second.status_code == 400
    assert second.data["error"]["code"] == "PLAN_LIMIT"
