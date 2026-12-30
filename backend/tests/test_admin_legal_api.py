import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.legal.models import LegalAcceptance, LegalDocument, LegalDocumentVersion
from apps.merchants.models import Merchant

pytestmark = pytest.mark.django_db


def make_published_doc(slug="terms", locale="en"):
    document = LegalDocument.objects.create(
        slug=slug, doc_type=LegalDocument.DocType.TERMS_OF_SERVICE, name=slug.title()
    )
    version = LegalDocumentVersion.objects.create(
        document=document,
        locale=locale,
        version="1.0",
        title=f"{slug.title()} {locale}",
        body="Body",
        status=LegalDocumentVersion.Status.PUBLISHED,
    )
    return document, version


def test_legal_document_endpoints_and_acceptance():
    document, version = make_published_doc()
    client = APIClient()

    listing = client.get("/api/v1/legal/documents")
    assert listing.status_code == 200
    assert listing.data["results"][0]["slug"] == "terms"

    detail = client.get(f"/api/v1/legal/documents/{document.slug}?locale=en")
    assert detail.status_code == 200
    assert detail.data["version"]["id"] == str(version.id)

    client.post(
        "/api/v1/auth/register/customer",
        {"email": "legal-user@example.com", "password": "correct-horse-battery"},
        format="json",
    )
    client.post(
        "/api/v1/auth/login",
        {"email": "legal-user@example.com", "password": "correct-horse-battery"},
        format="json",
    )

    accepted = client.post(
        "/api/v1/legal/acceptances", {"document_version_ids": [str(version.id)]}, format="json"
    )
    assert accepted.status_code == 201
    assert accepted.data["accepted"] == 1
    assert LegalAcceptance.objects.filter(
        user__email="legal-user@example.com", document_version=version
    ).exists()


def test_admin_merchant_status_requires_superuser():
    owner = APIClient()
    owner.post(
        "/api/v1/auth/register/merchant",
        {
            "business_name": "Pending Shop",
            "slug": "pending-shop",
            "owner_email": "pending@example.com",
            "owner_password": "correct-horse-battery",
        },
        format="json",
    )
    owner.post(
        "/api/v1/auth/login",
        {"email": "pending@example.com", "password": "correct-horse-battery"},
        format="json",
    )
    merchant = Merchant.objects.get(slug="pending-shop")

    denied = owner.post(
        f"/api/v1/admin/merchants/{merchant.id}/status", {"status": "active"}, format="json"
    )
    assert denied.status_code == 403

    admin = User.objects.create_superuser(
        email="root@example.com", password="correct-horse-battery"
    )
    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)

    approved = admin_client.post(
        f"/api/v1/admin/merchants/{merchant.id}/status", {"status": "active"}, format="json"
    )
    assert approved.status_code == 200
    merchant.refresh_from_db()
    assert merchant.status == Merchant.Status.ACTIVE
