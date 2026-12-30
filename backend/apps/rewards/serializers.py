from rest_framework import serializers

from .models import Reward, RewardDefinition


class RewardDefinitionSerializer(serializers.ModelSerializer):
    program_id = serializers.UUIDField(source="program_version.program_id", read_only=True)
    program_name = serializers.CharField(source="program_version.program.name", read_only=True)

    class Meta:
        model = RewardDefinition
        fields = [
            "id",
            "program_id",
            "program_name",
            "name",
            "description",
            "reward_type",
            "value",
            "max_redemptions",
            "validity_days",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "program_id", "program_name", "created_at"]


class RewardDefinitionCreateSerializer(serializers.Serializer):
    program_id = serializers.UUIDField()
    name = serializers.CharField(max_length=160)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    reward_type = serializers.ChoiceField(
        choices=RewardDefinition.RewardType.choices, default=RewardDefinition.RewardType.DISCOUNT
    )
    value = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, allow_null=True
    )
    max_redemptions = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    validity_days = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    is_active = serializers.BooleanField(default=True)


class RewardSerializer(serializers.ModelSerializer):
    definition_name = serializers.CharField(source="definition.name", read_only=True)
    reward_type = serializers.CharField(source="definition.reward_type", read_only=True)
    value = serializers.DecimalField(
        source="definition.value", max_digits=12, decimal_places=2, read_only=True
    )
    program_name = serializers.CharField(source="card.program.name", read_only=True)
    merchant_name = serializers.CharField(source="card.merchant.display_name", read_only=True)

    class Meta:
        model = Reward
        fields = [
            "id",
            "status",
            "definition_name",
            "reward_type",
            "value",
            "program_name",
            "merchant_name",
            "unlocked_at",
            "expires_at",
            "redeemed_at",
        ]


class RedemptionRequestSerializer(serializers.Serializer):
    qr_token = serializers.CharField()
    reward_id = serializers.UUIDField(required=False, allow_null=True)
