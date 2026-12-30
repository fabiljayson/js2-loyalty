from rest_framework import serializers

from .models import LoyaltyCard, LoyaltyProgram


class MerchantProgramCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=160)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    stamp_target = serializers.IntegerField(min_value=1, max_value=100, default=10)
    reward_validity_days = serializers.IntegerField(min_value=1, required=False, allow_null=True)


class ProgramVersionBriefSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    version = serializers.IntegerField()
    stamp_target = serializers.IntegerField()


class MerchantProgramSerializer(serializers.ModelSerializer):
    current_version = serializers.SerializerMethodField()

    class Meta:
        model = LoyaltyProgram
        fields = ["id", "name", "description", "status", "current_version", "created_at"]

    def get_current_version(self, obj):
        if obj.current_version is None:
            return None
        return ProgramVersionBriefSerializer(obj.current_version).data


class CustomerProgramSerializer(serializers.ModelSerializer):
    merchant_name = serializers.CharField(source="merchant.display_name", read_only=True)
    stamp_target = serializers.SerializerMethodField()

    class Meta:
        model = LoyaltyProgram
        fields = ["id", "name", "description", "merchant_name", "stamp_target"]

    def get_stamp_target(self, obj):
        return obj.current_version.stamp_target if obj.current_version else None


class LoyaltyCardSerializer(serializers.ModelSerializer):
    program_name = serializers.CharField(source="program.name", read_only=True)
    merchant_name = serializers.CharField(source="merchant.display_name", read_only=True)
    stamp_target = serializers.SerializerMethodField()

    class Meta:
        model = LoyaltyCard
        fields = [
            "id",
            "program",
            "program_name",
            "merchant_name",
            "cycle_number",
            "status",
            "stamps_count",
            "stamp_target",
            "enrolled_version",
            "created_at",
        ]

    def get_stamp_target(self, obj):
        return obj.enrolled_version.stamp_target if obj.enrolled_version else None


class CardEnrollSerializer(serializers.Serializer):
    program_id = serializers.UUIDField()
