import pytest
from rest_framework.test import APIClient

from apps.merchants.models import MerchantLocation

pytestmark = pytest.mark.django_db

SIGNUP_URL = "/api/v1/auth/register/merchant"
LOGIN_URL = "/api/v1/auth/login"
LOCATIONS_URL = "/api/v1/merchants/me/locations"


def signup_and_login(client, slug, email):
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
    client.post(LOGIN_URL, {"email": email, "password": "correct-horse-battery"}, format="json")
    return client


def test_cross_tenant_location_isolation():
    owner_a = signup_and_login(APIClient(), "tenant-a", "owner-a@example.com")
    owner_b = signup_and_login(APIClient(), "tenant-b", "owner-b@example.com")

    created = owner_a.post(
        LOCATIONS_URL,
        {"name": "A Head Office", "slug": "hq", "city": "Yaounde"},
        format="json",
    )
    assert created.status_code == 201
    location_id = created.data["id"]

    list_b = owner_b.get(LOCATIONS_URL)
    assert list_b.status_code == 200
    assert list_b.data["results"] == []

    detail_b = owner_b.get(f"{LOCATIONS_URL}/{location_id}")
    assert detail_b.status_code == 404

    patch_b = owner_b.patch(f"{LOCATIONS_URL}/{location_id}", {"name": "Hijacked"}, format="json")
    assert patch_b.status_code == 404

    delete_b = owner_b.delete(f"{LOCATIONS_URL}/{location_id}")
    assert delete_b.status_code == 404

    assert MerchantLocation.objects.filter(id=location_id).exists()


def test_staff_role_cannot_manage_locations():
    owner = signup_and_login(APIClient(), "staff-scope", "owner-staff@example.com")
    invite = owner.post(
        "/api/v1/merchants/me/staff/invitations",
        {"email": "staff-scope@example.com", "role": "staff"},
        format="json",
    )
    assert invite.status_code == 201
    APIClient().post(
        "/api/v1/invitations/accept",
        {"token": invite.data["invite_token"], "password": "staff-pass-123"},
        format="json",
    )

    staff = APIClient()
    staff.post(
        LOGIN_URL, {"email": "staff-scope@example.com", "password": "staff-pass-123"}, format="json"
    )

    assert staff.get(LOCATIONS_URL).status_code == 404
    assert (
        staff.post(LOCATIONS_URL, {"name": "Nope", "slug": "nope"}, format="json").status_code
        == 404
    )
