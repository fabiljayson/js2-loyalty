from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source="actor_user.email", read_only=True, default=None)
    merchant_slug = serializers.CharField(source="merchant.slug", read_only=True, default=None)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor_email",
            "actor_type",
            "action",
            "entity_type",
            "entity_id",
            "merchant_slug",
            "metadata",
            "ip_address",
            "created_at",
        ]
