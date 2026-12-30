import uuid

from django.conf import settings
from django.db import models


class LegalDocument(models.Model):
    class DocType(models.TextChoices):
        PRIVACY_POLICY = "privacy_policy", "Privacy policy"
        CONFIDENTIALITY_POLICY = "confidentiality_policy", "Confidentiality policy"
        TERMS_OF_SERVICE = "terms_of_service", "Terms of service"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=80, unique=True)
    doc_type = models.CharField(max_length=32, choices=DocType.choices)
    name = models.CharField(max_length=160)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "legal_documents"
        ordering = ["slug"]

    def __str__(self):
        return self.name


class LegalDocumentVersion(models.Model):
    class Locale(models.TextChoices):
        EN = "en", "English"
        FR = "fr", "French"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        RETIRED = "retired", "Retired"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(LegalDocument, on_delete=models.CASCADE, related_name="versions")
    locale = models.CharField(max_length=2, choices=Locale.choices)
    version = models.CharField(max_length=40)
    title = models.CharField(max_length=200)
    body = models.TextField()
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True
    )
    effective_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "legal_document_versions"
        constraints = [
            models.UniqueConstraint(
                fields=["document", "locale", "version"], name="unique_legal_doc_version"
            ),
        ]
        indexes = [models.Index(fields=["document", "status"])]

    def __str__(self):
        return f"{self.document.slug} {self.locale} v{self.version}"


class LegalAcceptance(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="legal_acceptances"
    )
    document_version = models.ForeignKey(
        LegalDocumentVersion, on_delete=models.PROTECT, related_name="acceptances"
    )
    accepted_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    context = models.CharField(max_length=80, default="web")

    class Meta:
        db_table = "legal_acceptances"
        indexes = [
            models.Index(fields=["user", "accepted_at"]),
            models.Index(fields=["document_version"]),
        ]
