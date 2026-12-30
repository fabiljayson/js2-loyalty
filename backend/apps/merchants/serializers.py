from rest_framework import serializers

from apps.merchants.models import Merchant


class MerchantSignupSerializer(serializers.Serializer):
    business_name = serializers.CharField(max_length=200)
    slug = serializers.SlugField(max_length=80)
    owner_email = serializers.EmailField()
    owner_password = serializers.CharField(write_only=True, min_length=12)
    owner_first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    owner_last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True)
    country = serializers.CharField(max_length=2, required=False, default="CM")

    def validate_slug(self, value):
        if Merchant.objects.filter(slug=value).exists():
            raise serializers.ValidationError("This merchant slug is already taken.")
        return value


class MerchantSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = Merchant
        fields = [
            "id",
            "slug",
            "legal_name",
            "display_name",
            "status",
            "country",
            "timezone",
            "phone",
            "email",
            "website",
            "role",
            "created_at",
        ]
        read_only_fields = ["id", "slug", "status", "created_at"]

    def get_role(self, obj):
        membership = self.context.get("membership")
        return membership.role if membership else None
