import uuid

from django.db import models


class LoyaltyProgram(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused"
        ARCHIVED = "archived", "Archived"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    merchant = models.ForeignKey(
        "merchants.Merchant", on_delete=models.CASCADE, related_name="loyalty_programs"
    )
    name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True
    )
    current_version = models.ForeignKey(
        "loyalty.ProgramVersion", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "loyalty_programs"
        indexes = [models.Index(fields=["merchant", "status"])]

    def __str__(self):
        return f"{self.name} ({self.merchant_id})"


class ProgramVersion(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        SUPERSEDED = "superseded", "Superseded"
        ARCHIVED = "archived", "Archived"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program = models.ForeignKey(LoyaltyProgram, on_delete=models.CASCADE, related_name="versions")
    version = models.PositiveIntegerField()
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True
    )
    stamp_target = models.PositiveIntegerField(default=10)
    reward_validity_days = models.PositiveIntegerField(null=True, blank=True)
    change_summary = models.TextField(blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "program_versions"
        constraints = [
            models.UniqueConstraint(
                fields=["program", "version"], name="unique_program_version_number"
            ),
        ]
        indexes = [models.Index(fields=["program", "status"])]


class LoyaltyRule(models.Model):
    class Trigger(models.TextChoices):
        VISIT = "visit", "Visit"
        PURCHASE = "purchase", "Purchase"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    version = models.ForeignKey(ProgramVersion, on_delete=models.CASCADE, related_name="rules")
    trigger = models.CharField(max_length=16, choices=Trigger.choices)
    stamps_per_event = models.PositiveIntegerField(default=1)
    min_purchase_amount = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    period_start = models.DateTimeField(null=True, blank=True)
    period_end = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "loyalty_rules"
        constraints = [
            models.UniqueConstraint(
                fields=["version", "trigger"], name="unique_rule_per_version_trigger"
            ),
        ]


class LoyaltyCard(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(
        "customers.CustomerProfile", on_delete=models.CASCADE, related_name="loyalty_cards"
    )
    program = models.ForeignKey(LoyaltyProgram, on_delete=models.CASCADE, related_name="cards")
    merchant = models.ForeignKey(
        "merchants.Merchant", on_delete=models.CASCADE, related_name="loyalty_cards"
    )
    enrolled_version = models.ForeignKey(
        ProgramVersion, on_delete=models.PROTECT, related_name="cards"
    )
    cycle_number = models.PositiveIntegerField(default=1)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.ACTIVE, db_index=True
    )
    stamps_count = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "loyalty_cards"
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "program", "cycle_number"], name="unique_card_cycle"
            ),
        ]
        indexes = [
            models.Index(fields=["customer", "status"]),
            models.Index(fields=["merchant", "status"]),
        ]


class StampTransaction(models.Model):
    class Type(models.TextChoices):
        EARN = "earn", "Earn"
        REVERSAL = "reversal", "Reversal"
        ADJUSTMENT = "adjustment", "Adjustment"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    merchant = models.ForeignKey(
        "merchants.Merchant", on_delete=models.CASCADE, related_name="stamp_transactions"
    )
    card = models.ForeignKey(
        LoyaltyCard, on_delete=models.CASCADE, related_name="stamp_transactions"
    )
    program_version = models.ForeignKey(
        ProgramVersion, on_delete=models.PROTECT, related_name="stamp_transactions"
    )
    rule = models.ForeignKey(
        LoyaltyRule,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="stamp_transactions",
    )
    type = models.CharField(max_length=16, choices=Type.choices, default=Type.EARN, db_index=True)
    stamps_delta = models.IntegerField()
    purchase_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    location = models.ForeignKey(
        "merchants.MerchantLocation",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="stamp_transactions",
    )
    actor_user = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="stamp_transactions",
    )
    idempotency_key = models.CharField(max_length=120)
    external_reference = models.CharField(max_length=120, blank=True)
    occurred_at = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "stamp_transactions"
        constraints = [
            models.UniqueConstraint(
                fields=["merchant", "idempotency_key"], name="unique_stamp_idempotency"
            ),
        ]
        indexes = [
            models.Index(fields=["card", "occurred_at"]),
            models.Index(fields=["merchant", "occurred_at"]),
        ]
