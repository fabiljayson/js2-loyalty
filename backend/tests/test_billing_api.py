import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.billing.models import SubscriptionPlan

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
SUBSCRIPTION_URL = "/api/v1/merchants/me/subscription"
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
