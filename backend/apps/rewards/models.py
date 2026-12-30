import uuid

from django.conf import settings
from django.db import models


class RewardDefinition(models.Model):
    class RewardType(models.TextChoices):
        DISCOUNT = "discount", "Discount"
        FREE_ITEM = "free_item", "Free item"
        OTHER = "other", "Other"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program_version = models.ForeignKey(
        "loyalty.ProgramVersion", on_delete=models.CASCADE, related_name="reward_definitions"
    )
    name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    reward_type = models.CharField(
        max_length=24, choices=RewardType.choices, default=RewardType.DISCOUNT
    )
    value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    max_redemptions = models.PositiveIntegerField(null=True, blank=True)
    validity_days = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reward_definitions"
        indexes = [models.Index(fields=["program_version", "is_active"])]


class Reward(models.Model):
    class Status(models.TextChoices):
        LOCKED = "locked", "Locked"
        UNLOCKED = "unlocked", "Unlocked"
        REDEEMED = "redeemed", "Redeemed"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    card = models.ForeignKey(
        "loyalty.LoyaltyCard", on_delete=models.CASCADE, related_name="rewards"
    )
    definition = models.ForeignKey(
        RewardDefinition, on_delete=models.PROTECT, related_name="rewards"
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.LOCKED, db_index=True
    )
    unlocked_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    redeemed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "rewards"
        constraints = [
            models.UniqueConstraint(
                fields=["card", "definition"], name="unique_card_reward_definition"
            ),
        ]
        indexes = [models.Index(fields=["card", "status"])]


class RewardRedemption(models.Model):
    class Status(models.TextChoices):
        COMPLETED = "completed", "Completed"
        VOIDED = "voided", "Voided"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    merchant = models.ForeignKey(
        "merchants.Merchant", on_delete=models.CASCADE, related_name="reward_redemptions"
    )
    reward = models.ForeignKey(Reward, on_delete=models.PROTECT, related_name="redemptions")
    card = models.ForeignKey(
        "loyalty.LoyaltyCard", on_delete=models.CASCADE, related_name="reward_redemptions"
    )
    location = models.ForeignKey(
        "merchants.MerchantLocation",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reward_redemptions",
    )
    redeemed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="reward_redemptions",
    )
    qr_token = models.ForeignKey(
        "qr_codes.QRToken",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reward_redemptions",
    )
    idempotency_key = models.CharField(max_length=120)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.COMPLETED, db_index=True
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reward_redemptions"
        constraints = [
            models.UniqueConstraint(
                fields=["merchant", "idempotency_key"], name="unique_redemption_idempotency"
            ),
        ]
        indexes = [models.Index(fields=["merchant", "created_at"])]
