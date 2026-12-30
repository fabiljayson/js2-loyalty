import pytest
from django.db import IntegrityError

from apps.accounts.models import User
from apps.customers.models import CustomerConsent, CustomerProfile
from apps.legal.models import LegalAcceptance, LegalDocument, LegalDocumentVersion
from apps.merchants.models import Merchant, MerchantMembership

pytestmark = pytest.mark.django_db


def test_user_creation_uses_email():
    user = User.objects.create_user(email="owner@example.com", password="correct-horse-battery")

    assert user.email == "owner@example.com"
    assert user.check_password("correct-horse-battery")
    assert user.username is None


def test_merchant_membership_unique_per_user():
    user = User.objects.create_user(email="staff@example.com", password="correct-horse-battery")
    merchant = Merchant.objects.create(slug="acme", legal_name="Acme SARL")

    MerchantMembership.objects.create(
        merchant=merchant, user=user, role=MerchantMembership.Role.STAFF
    )

    with pytest.raises(IntegrityError):
        MerchantMembership.objects.create(
            merchant=merchant, user=user, role=MerchantMembership.Role.ADMIN
        )


def test_customer_profile_and_consent():
    user = User.objects.create_user(email="customer@example.com", password="correct-horse-battery")
    profile = CustomerProfile.objects.create(user=user, display_name="Customer")
    consent = CustomerConsent.objects.create(
        profile=profile,
        channel=CustomerConsent.Channel.EMAIL,
        purpose=CustomerConsent.Purpose.TRANSACTIONAL,
    )

    assert consent.profile == profile


def test_legal_acceptance_records_version():
    user = User.objects.create_user(email="legal@example.com", password="correct-horse-battery")
    document = LegalDocument.objects.create(
        slug="terms", doc_type=LegalDocument.DocType.TERMS_OF_SERVICE, name="Terms"
    )
    version = LegalDocumentVersion.objects.create(
        document=document,
        locale=LegalDocumentVersion.Locale.EN,
        version="1.0",
        title="Terms of Service",
        body="Draft body",
        status=LegalDocumentVersion.Status.PUBLISHED,
    )
    acceptance = LegalAcceptance.objects.create(
        user=user, document_version=version, ip_address="127.0.0.1"
    )

    assert acceptance.document_version == version
