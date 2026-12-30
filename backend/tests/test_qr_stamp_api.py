import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User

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


def setup_card():
    owner = merchant_client("qr-shop", "qr-owner@example.com")
    customer = customer_client("qr-customer@example.com")
    created = owner.post(PROGRAMS_URL, {"name": "QR Card", "stamp_target": 2}, format="json")
    owner.post(f"{PROGRAMS_URL}/{created.data['id']}/publish")
    program_id = customer.get(CUSTOMER_PROGRAMS_URL).data["results"][0]["id"]
    card = customer.post(CARDS_URL, {"program_id": program_id}, format="json").data
    return owner, customer, card


def issue_token(customer, card_id):
    response = customer.post(f"{CARDS_URL}/{card_id}/qr-token")
    assert response.status_code == 201
    return response.data["token"]


def test_qr_stamp_flow_and_completion():
    owner, customer, card = setup_card()

    token = issue_token(customer, card["id"])
    first = owner.post(STAMP_URL, {"qr_token": token}, format="json")
    assert first.status_code == 201
    assert first.data["stamps_count"] == 1
    assert first.data["completed"] is False

    replay = owner.post(STAMP_URL, {"qr_token": token}, format="json")
    assert replay.status_code == 400

    token2 = issue_token(customer, card["id"])
    second = owner.post(STAMP_URL, {"qr_token": token2}, format="json")
    assert second.status_code == 201
    assert second.data["stamps_count"] == 2
    assert second.data["completed"] is True


def test_cross_tenant_stamp_denied():
    _, customer, card = setup_card()
    outsider = merchant_client("other-shop", "other-owner@example.com")

    token = issue_token(customer, card["id"])
    denied = outsider.post(STAMP_URL, {"qr_token": token}, format="json")

    assert denied.status_code == 403
