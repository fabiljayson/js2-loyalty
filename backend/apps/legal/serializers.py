from rest_framework import serializers

from apps.legal.models import LegalDocument, LegalDocumentVersion


class LegalDocumentVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LegalDocumentVersion
        fields = ["id", "locale", "version", "title", "body", "effective_at", "published_at"]


class LegalDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = LegalDocument
        fields = ["id", "slug", "doc_type", "name"]


class LegalDocumentDetailSerializer(LegalDocumentSerializer):
    version = serializers.SerializerMethodField()

    class Meta(LegalDocumentSerializer.Meta):
        fields = LegalDocumentSerializer.Meta.fields + ["version"]

    def get_version(self, obj):
        locale = self.context.get("locale", "en")
        version = (
            obj.versions.filter(status=LegalDocumentVersion.Status.PUBLISHED, locale=locale)
            .order_by("-published_at", "-version")
            .first()
        )
        if version is None:
            version = (
                obj.versions.filter(status=LegalDocumentVersion.Status.PUBLISHED)
                .order_by("-published_at", "-version")
                .first()
            )
        return LegalDocumentVersionSerializer(version).data if version else None


class LegalAcceptanceCreateSerializer(serializers.Serializer):
    document_version_ids = serializers.ListField(child=serializers.UUIDField(), min_length=1)

    def validate_document_version_ids(self, value):
        existing = LegalDocumentVersion.objects.filter(
            id__in=value, status=LegalDocumentVersion.Status.PUBLISHED
        )
        if existing.count() != len(set(value)):
            raise serializers.ValidationError("One or more document versions are not published.")
        return value
