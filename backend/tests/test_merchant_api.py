import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.merchants.models import Merchant, MerchantMembership

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
ME_URL = "/api/v1/merchants/me"


def signup_payload(**overrides):
    data = {
        "business_name": "Akwa Foods",
        "slug": "akwa-foods",
        "owner_email": "owner@akwa.cm",
        "owner_password": "correct-horse-battery",
        "owner_first_name": "Nadia",
        "owner_last_name": "Owner",
        "phone": "+237600111222",
        "country": "CM",
    }
    data.update(overrides)
    return data


def test_merchant_signup_creates_pending_merchant_and_owner():
    response = APIClient().post(SIGNUP_URL, signup_payload(), format="json")

    assert response.status_code == 201
    merchant = Merchant.objects.get(slug="akwa-foods")
    user = User.objects.get(email="owner@akwa.cm")
    membership = MerchantMembership.objects.get(merchant=merchant, user=user)
    assert merchant.status == Merchant.Status.PENDING
    assert membership.role == MerchantMembership.Role.OWNER
    assert membership.status == MerchantMembership.Status.ACTIVE


def test_merchant_me_requires_membership_and_allows_owner_update():
    client = APIClient()
    client.post(SIGNUP_URL, signup_payload(), format="json")
    client.post(
        "/api/v1/auth/login",
        {"email": "owner@akwa.cm", "password": "correct-horse-battery"},
        format="json",
    )

    me = client.get(ME_URL)
    assert me.status_code == 200
    assert me.data["slug"] == "akwa-foods"
    assert me.data["role"] == "owner"

    patch = client.patch(ME_URL, {"display_name": "Akwa Foods SARL"}, format="json")
    assert patch.status_code == 200
    assert patch.data["display_name"] == "Akwa Foods SARL"


def test_merchant_me_denies_user_without_membership():
    client = APIClient()
    client.post(
        "/api/v1/auth/register/customer",
        {
            "email": "plain@example.com",
            "password": "correct-horse-battery",
            "first_name": "Plain",
            "last_name": "User",
        },
        format="json",
    )
    client.post(
        "/api/v1/auth/login",
        {"email": "plain@example.com", "password": "correct-horse-battery"},
        format="json",
    )

    assert client.get(ME_URL).status_code == 404
