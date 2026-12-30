import base64
import hashlib
import secrets

import pyotp
from cryptography.fernet import Fernet
from django.conf import settings


def _fernet():
    key = base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest())
    return Fernet(key)


def encrypt_secret(value):
    return _fernet().encrypt(value.encode()).decode()


def decrypt_secret(value):
    return _fernet().decrypt(value.encode()).decode()


def new_secret():
    return pyotp.random_base32()


def provisioning_uri(secret, email):
    return pyotp.totp.TOTP(secret).provisioning_uri(name=email, issuer_name="JS2 Loyalty")


def verify_totp(secret, code):
    return pyotp.TOTP(secret).verify(str(code).strip(), valid_window=1)


def generate_recovery_codes(count=8):
    return [secrets.token_hex(4).upper() for _ in range(count)]


def hash_recovery_code(code):
    return hashlib.sha256(str(code).strip().upper().encode()).hexdigest()
