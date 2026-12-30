import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.billing.models import SubscriptionPlan

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
MERCHANTS_URL = "/api/v1/admin/merchants"
PAYMENTS_URL = "/api/v1/admin/payments"
AUDIT_URL = "/api/v1/admin/audit-logs"
SUBSCRIPTION_URL = "/api/v1/merchants/me/subscription"
PLANS_URL = "/api/v1/public/plans"


def admin_client():
    admin = User.objects.create_superuser(
        email="root-admin@example.com", password="correct-horse-battery"
    )
    client = APIClient()
    client.force_authenticate(user=admin)
    return client


def test_admin_endpoints_require_superuser():
    owner = APIClient()
    owner.post(
        SIGNUP_URL,
        {
            "business_name": "Guard Shop",
            "slug": "guard-shop",
            "owner_email": "guard-owner@example.com",
            "owner_password": "correct-horse-battery",
        },
        format="json",
    )
    owner.force_authenticate(user=User.objects.get(email="guard-owner@example.com"))

    assert owner.get(MERCHANTS_URL).status_code == 403
    assert owner.get(PAYMENTS_URL).status_code == 403
    assert owner.get(AUDIT_URL).status_code == 403


def test_admin_merchants_payments_and_audit_logs():
    admin = admin_client()

    owner = APIClient()
    owner.post(
        SIGNUP_URL,
        {
            "business_name": "Admin Shop",
            "slug": "admin-shop",
            "owner_email": "admin-shop-owner@example.com",
            "owner_password": "correct-horse-battery",
        },
        format="json",
    )
    owner.force_authenticate(user=User.objects.get(email="admin-shop-owner@example.com"))

    merchants = admin.get(MERCHANTS_URL)
    assert merchants.status_code == 200
    assert merchants.data["results"][0]["slug"] == "admin-shop"
    assert merchants.data["results"][0]["owner_email"] == "admin-shop-owner@example.com"

    plan = SubscriptionPlan.objects.create(
        code="pro", name="Pro", price="9000", currency="XOF", is_active=True
    )
    owner.post(SUBSCRIPTION_URL, {"plan_id": str(plan.id)}, format="json")

    payments = admin.get(PAYMENTS_URL)
    assert payments.status_code == 200
    assert len(payments.data["results"]) == 1
    assert payments.data["results"][0]["status"] == "pending"
    payment_id = payments.data["results"][0]["id"]

    confirmed = admin.post(f"{PAYMENTS_URL}/{payment_id}/confirm")
    assert confirmed.status_code == 200

    audit = admin.get(AUDIT_URL)
    assert audit.status_code == 200
    actions = {entry["action"] for entry in audit.data["results"]}
    assert "payment.confirmed" in actions
    assert "merchant.signup" in actions

    filtered = admin.get(f"{AUDIT_URL}?action=payment.confirmed")
    assert all(e["action"] == "payment.confirmed" for e in filtered.data["results"])
