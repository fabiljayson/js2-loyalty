import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
CUSTOMER_URL = "/api/v1/auth/register/customer"
PROGRAMS_URL = "/api/v1/merchants/me/programs"
CUSTOMER_PROGRAMS_URL = "/api/v1/customers/me/programs"
CARDS_URL = "/api/v1/customers/me/cards"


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
    user = User.objects.get(email=email)
    client.force_authenticate(user=user)
    return client


def customer_client(email):
    client = APIClient()
    client.post(CUSTOMER_URL, {"email": email, "password": "correct-horse-battery"}, format="json")
    user = User.objects.get(email=email)
    client.force_authenticate(user=user)
    return client


def test_program_lifecycle_and_customer_enrollment():
    owner = merchant_client("loyalty-shop", "loyalty-owner@example.com")
    customer = customer_client("loyalty-customer@example.com")

    created = owner.post(PROGRAMS_URL, {"name": "Coffee Card", "stamp_target": 8}, format="json")
    assert created.status_code == 201
    program_id = created.data["id"]
    assert created.data["status"] == "draft"

    publish = owner.post(f"{PROGRAMS_URL}/{program_id}/publish")
    assert publish.status_code == 200
    assert publish.data["status"] == "active"

    programs = customer.get(CUSTOMER_PROGRAMS_URL)
    assert programs.status_code == 200
    assert programs.data["results"][0]["name"] == "Coffee Card"
    assert programs.data["results"][0]["stamp_target"] == 8

    enrolled = customer.post(CARDS_URL, {"program_id": program_id}, format="json")
    assert enrolled.status_code == 201
    assert enrolled.data["status"] == "active"
    assert enrolled.data["stamps_count"] == 0
    assert enrolled.data["stamp_target"] == 8

    again = customer.post(CARDS_URL, {"program_id": program_id}, format="json")
    assert again.status_code == 200
    assert again.data["id"] == enrolled.data["id"]

    cards = customer.get(CARDS_URL)
    assert len(cards.data["results"]) == 1


def test_merchant_programs_are_tenant_scoped():
    owner_a = merchant_client("scope-a", "scope-a@example.com")
    owner_b = merchant_client("scope-b", "scope-b@example.com")

    owner_a.post(PROGRAMS_URL, {"name": "A Program"}, format="json")

    list_b = owner_b.get(PROGRAMS_URL)
    assert list_b.status_code == 200
    assert list_b.data["results"] == []
