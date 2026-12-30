import pyotp
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import TwoFactorDevice, User

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"


def auth_client(email="twofa@example.com"):
    user = User.objects.create_user(email=email, password=PASSWORD)
    client = APIClient()
    client.force_authenticate(user=user)
    return client, user


def test_two_factor_setup_enable_disable():
    client, user = auth_client()

    setup = client.post("/api/v1/auth/2fa/setup")
    assert setup.status_code == 200
    secret = setup.data["secret"]
    assert "otpauth://" in setup.data["provisioning_uri"]

    code = pyotp.TOTP(secret).now()
    enabled = client.post("/api/v1/auth/2fa/enable", {"code": code}, format="json")
    assert enabled.status_code == 200
    assert len(enabled.data["recovery_codes"]) == 8
    assert user.two_factor_device.confirmed is True

    disabled = client.post(
        "/api/v1/auth/2fa/disable",
        {"password": PASSWORD, "code": pyotp.TOTP(secret).now()},
        format="json",
    )
    assert disabled.status_code == 204
    assert not TwoFactorDevice.objects.filter(user=user).exists()


def test_password_change_flow():
    client, user = auth_client(email="pw@example.com")

    bad = client.post(
        "/api/v1/auth/password/change",
        {"current_password": "wrong-pass-1", "new_password": "new-correct-horse"},
        format="json",
    )
    assert bad.status_code == 400

    weak = client.post(
        "/api/v1/auth/password/change",
        {"current_password": PASSWORD, "new_password": "short"},
        format="json",
    )
    assert weak.status_code == 400

    ok = client.post(
        "/api/v1/auth/password/change",
        {"current_password": PASSWORD, "new_password": "new-correct-horse-9"},
        format="json",
    )
    assert ok.status_code == 200
    user.refresh_from_db()
    assert user.check_password("new-correct-horse-9")
