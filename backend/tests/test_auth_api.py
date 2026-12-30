import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.customers.models import CustomerProfile

pytestmark = pytest.mark.django_db

REGISTER_URL = "/api/v1/auth/register/customer"
LOGIN_URL = "/api/v1/auth/login"
LOGOUT_URL = "/api/v1/auth/logout"
ME_URL = "/api/v1/auth/me"


def payload(email="customer@example.com", password="correct-horse-battery"):
    return {
        "email": email,
        "password": password,
        "first_name": "Cam",
        "last_name": "Customer",
        "phone": "+237600000000",
    }


def test_customer_register_creates_user_and_profile():
    response = APIClient().post(REGISTER_URL, payload(), format="json")

    assert response.status_code == 201
    assert response.data["email"] == "customer@example.com"
    user = User.objects.get(email="customer@example.com")
    assert CustomerProfile.objects.get(user=user).display_name == "Cam Customer"
    assert AuditLog.objects.filter(action="auth.register", actor_user=user).exists()


def test_login_logout_and_me_session_flow():
    client = APIClient()
    client.post(REGISTER_URL, payload(), format="json")

    response = client.post(
        LOGIN_URL,
        {"email": "customer@example.com", "password": "correct-horse-battery"},
        format="json",
    )
    assert response.status_code == 200

    me = client.get(ME_URL)
    assert me.status_code == 200
    assert me.data["email"] == "customer@example.com"

    logout = client.post(LOGOUT_URL)
    assert logout.status_code == 204
    assert client.get(ME_URL).status_code == 403


def test_login_rejects_bad_password():
    client = APIClient()
    client.post(REGISTER_URL, payload(), format="json")

    response = client.post(
        LOGIN_URL, {"email": "customer@example.com", "password": "wrong-password-1"}, format="json"
    )

    assert response.status_code == 400
    assert AuditLog.objects.filter(action="auth.login_failed").exists()


def test_me_requires_authentication():
    assert APIClient().get(ME_URL).status_code == 403
