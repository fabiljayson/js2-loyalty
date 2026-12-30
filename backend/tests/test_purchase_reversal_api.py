import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.loyalty.models import LoyaltyProgram, LoyaltyRule

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
CUSTOMER_URL = "/api/v1/auth/register/customer"
PROGRAMS_URL = "/api/v1/merchants/me/programs"
CUSTOMER_PROGRAMS_URL = "/api/v1/customers/me/programs"
CARDS_URL = "/api/v1/customers/me/cards"
STAMP_URL = "/api/v1/staff/stamps"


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


def issue_token(customer, card_id):
    response = customer.post(f"{CARDS_URL}/{card_id}/qr-token")
    assert response.status_code == 201
    return response.data["token"]


def test_purchase_stamp_and_reversal():
    owner = merchant_client("purchase-shop", "purchase-owner@example.com")
    customer = customer_client("purchase-customer@example.com")

    program = owner.post(
        PROGRAMS_URL, {"name": "Purchase Card", "stamp_target": 2}, format="json"
    ).data
    owner.post(f"{PROGRAMS_URL}/{program['id']}/publish")
    loyalty_program = LoyaltyProgram.objects.get(id=program["id"])
    LoyaltyRule.objects.create(
        version=loyalty_program.current_version,
        trigger=LoyaltyRule.Trigger.PURCHASE,
        stamps_per_event=2,
        min_purchase_amount=1000,
    )

    program_id = customer.get(CUSTOMER_PROGRAMS_URL).data["results"][0]["id"]
    card = customer.post(CARDS_URL, {"program_id": program_id}, format="json").data

    token = issue_token(customer, card["id"])
    below = owner.post(STAMP_URL, {"qr_token": token, "purchase_amount": "500"}, format="json")
    assert below.status_code == 400

    token2 = issue_token(customer, card["id"])
    earned = owner.post(STAMP_URL, {"qr_token": token2, "purchase_amount": "1500"}, format="json")
    assert earned.status_code == 201
    assert earned.data["stamps_count"] == 2
    assert earned.data["completed"] is True
    txn_id = earned.data["transaction_id"]

    reversed_txn = owner.post(f"/api/v1/merchants/me/stamp-transactions/{txn_id}/reverse")
    assert reversed_txn.status_code == 201
    assert reversed_txn.data["stamps_delta"] == -2
    assert reversed_txn.data["card_stamps_count"] == 0
    assert reversed_txn.data["card_status"] == "active"

    again = owner.post(f"/api/v1/merchants/me/stamp-transactions/{txn_id}/reverse")
    assert again.status_code == 400
