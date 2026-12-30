import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
CUSTOMER_URL = "/api/v1/auth/register/customer"
PROGRAMS_URL = "/api/v1/merchants/me/programs"
REWARDS_URL = "/api/v1/merchants/me/rewards"
CUSTOMER_PROGRAMS_URL = "/api/v1/customers/me/programs"
CARDS_URL = "/api/v1/customers/me/cards"
STAMP_URL = "/api/v1/staff/stamps"
REDEMPTIONS_URL = "/api/v1/staff/redemptions"
INVITE_URL = "/api/v1/merchants/me/staff/invitations"
ACCEPT_URL = "/api/v1/invitations/accept"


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


def customer_client(email):
    client = APIClient()
    client.post(CUSTOMER_URL, {"email": email, "password": "correct-horse-battery"}, format="json")
    client.force_authenticate(user=User.objects.get(email=email))
    return client


def invite_staff(owner, email):
    invite = owner.post(INVITE_URL, {"email": email, "role": "staff"}, format="json")
    assert invite.status_code == 201
    APIClient().post(
        ACCEPT_URL,
        {"token": invite.data["invite_token"], "password": "staff-pass-123"},
        format="json",
    )
    return invite.data["id"]


def staff_client(email):
    client = APIClient()
    client.force_authenticate(user=User.objects.get(email=email))
    return client


def issue_token(customer, card_id):
    response = customer.post(f"{CARDS_URL}/{card_id}/qr-token")
    assert response.status_code == 201
    return response.data["token"]


def test_staff_capabilities_enforced():
    owner = merchant_client("cap-shop", "cap-owner@example.com")
    customer = customer_client("cap-customer@example.com")

    program = owner.post(PROGRAMS_URL, {"name": "Cap Card", "stamp_target": 1}, format="json").data
    owner.post(f"{PROGRAMS_URL}/{program['id']}/publish")
    owner.post(
        REWARDS_URL,
        {"program_id": program["id"], "name": "Prize", "reward_type": "discount", "value": "500"},
        format="json",
    )
    program_id = customer.get(CUSTOMER_PROGRAMS_URL).data["results"][0]["id"]
    card = customer.post(CARDS_URL, {"program_id": program_id}, format="json").data

    membership_id = invite_staff(owner, "cap-staff@example.com")
    profile = owner.post(
        f"/api/v1/merchants/me/staff/{membership_id}/profile",
        {"can_scan": True, "can_redeem": False, "has_all_locations": True},
        format="json",
    )
    assert profile.status_code == 200

    staff = staff_client("cap-staff@example.com")
    stamp_token = issue_token(customer, card["id"])
    stamped = staff.post(STAMP_URL, {"qr_token": stamp_token}, format="json")
    assert stamped.status_code == 201
    assert stamped.data["completed"] is True

    redeem_token = issue_token(customer, card["id"])
    denied = staff.post(REDEMPTIONS_URL, {"qr_token": redeem_token}, format="json")
    assert denied.status_code == 403

    owner.post(
        f"/api/v1/merchants/me/staff/{membership_id}/profile",
        {"can_redeem": True},
        format="json",
    )
    redeem_token2 = issue_token(customer, card["id"])
    redeemed = staff.post(REDEMPTIONS_URL, {"qr_token": redeem_token2}, format="json")
    assert redeemed.status_code == 201

    membership_id2 = invite_staff(owner, "cap-staff2@example.com")
    assert membership_id2
    staff2 = staff_client("cap-staff2@example.com")
    token3 = issue_token(customer, card["id"])
    denied2 = staff2.post(STAMP_URL, {"qr_token": token3}, format="json")
    assert denied2.status_code == 403


def test_staff_list_endpoint():
    owner = merchant_client("team-shop", "team-owner@example.com")
    invite_staff(owner, "team-staff@example.com")

    listing = owner.get("/api/v1/merchants/me/staff")
    assert listing.status_code == 200
    results = listing.data["results"]
    assert len(results) == 2
    roles = {member["role"] for member in results}
    assert roles == {"owner", "staff"}
    staff_member = next(m for m in results if m["role"] == "staff")
    assert staff_member["email"] == "team-staff@example.com"
    assert staff_member["profile"] is None

    staff_only = staff_client("team-staff@example.com")
    assert staff_only.get("/api/v1/merchants/me/staff").status_code == 404
