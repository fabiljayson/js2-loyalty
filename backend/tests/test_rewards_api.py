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
CUSTOMER_REWARDS_URL = "/api/v1/customers/me/rewards"
STAMP_URL = "/api/v1/staff/stamps"
REDEMPTIONS_URL = "/api/v1/staff/redemptions"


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


def test_reward_unlock_and_redemption_flow():
    owner = merchant_client("reward-shop", "reward-owner@example.com")
    customer = customer_client("reward-customer@example.com")

    program = owner.post(
        PROGRAMS_URL, {"name": "Reward Card", "stamp_target": 1}, format="json"
    ).data
    owner.post(f"{PROGRAMS_URL}/{program['id']}/publish")
    definition = owner.post(
        REWARDS_URL,
        {
            "program_id": program["id"],
            "name": "Free coffee",
            "reward_type": "free_item",
            "value": "0",
        },
        format="json",
    )
    assert definition.status_code == 201

    program_id = customer.get(CUSTOMER_PROGRAMS_URL).data["results"][0]["id"]
    card = customer.post(CARDS_URL, {"program_id": program_id}, format="json").data

    stamp_token = issue_token(customer, card["id"])
    stamp = owner.post(STAMP_URL, {"qr_token": stamp_token}, format="json")
    assert stamp.status_code == 201
    assert stamp.data["completed"] is True

    rewards = customer.get(CUSTOMER_REWARDS_URL)
    assert rewards.status_code == 200
    assert rewards.data["results"][0]["status"] == "unlocked"
    assert rewards.data["results"][0]["definition_name"] == "Free coffee"

    redeem_token = issue_token(customer, card["id"])
    redemption = owner.post(REDEMPTIONS_URL, {"qr_token": redeem_token}, format="json")
    assert redemption.status_code == 201
    assert redemption.data["reward_name"] == "Free coffee"

    after = customer.get(CUSTOMER_REWARDS_URL)
    assert after.data["results"][0]["status"] == "redeemed"

    replay = owner.post(REDEMPTIONS_URL, {"qr_token": redeem_token}, format="json")
    assert replay.status_code == 400
