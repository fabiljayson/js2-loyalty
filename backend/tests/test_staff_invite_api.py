import pytest
from rest_framework.test import APIClient

from apps.merchants.models import MerchantMembership

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
LOGIN_URL = "/api/v1/auth/login"
INVITE_URL = "/api/v1/merchants/me/staff/invitations"
ACCEPT_URL = "/api/v1/invitations/accept"


def owner_client():
    client = APIClient()
    client.post(
        SIGNUP_URL,
        {
            "business_name": "Bonapriso Cafe",
            "slug": "bonapriso-cafe",
            "owner_email": "owner@bonapriso.cm",
            "owner_password": "correct-horse-battery",
        },
        format="json",
    )
    client.post(
        LOGIN_URL,
        {"email": "owner@bonapriso.cm", "password": "correct-horse-battery"},
        format="json",
    )
    return client


def test_staff_invite_and_accept_flow():
    owner = owner_client()
    invite = owner.post(
        INVITE_URL, {"email": "cashier@bonapriso.cm", "role": "staff"}, format="json"
    )
    assert invite.status_code == 201
    token = invite.data["invite_token"]

    accept = APIClient().post(
        ACCEPT_URL,
        {"token": token, "password": "staff-pass-123", "first_name": "Cash", "last_name": "ier"},
        format="json",
    )
    assert accept.status_code == 200
    assert accept.data["merchant"]["slug"] == "bonapriso-cafe"

    membership = MerchantMembership.objects.get(user__email="cashier@bonapriso.cm")
    assert membership.status == MerchantMembership.Status.ACTIVE
    assert membership.role == MerchantMembership.Role.STAFF

    staff = APIClient()
    login = staff.post(
        LOGIN_URL, {"email": "cashier@bonapriso.cm", "password": "staff-pass-123"}, format="json"
    )
    assert login.status_code == 200


def test_invite_rejects_existing_member_and_bad_token():
    owner = owner_client()
    owner.post(INVITE_URL, {"email": "dup@bonapriso.cm", "role": "staff"}, format="json")
    again = owner.post(INVITE_URL, {"email": "dup@bonapriso.cm", "role": "staff"}, format="json")
    assert again.status_code == 400

    bad = APIClient().post(
        ACCEPT_URL, {"token": "bad-token", "password": "staff-pass-123"}, format="json"
    )
    assert bad.status_code == 400
