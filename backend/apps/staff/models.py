import uuid

from django.db import models


class StaffProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    membership = models.OneToOneField(
        "merchants.MerchantMembership", on_delete=models.CASCADE, related_name="staff_profile"
    )
    can_scan = models.BooleanField(default=False)
    can_redeem = models.BooleanField(default=False)
    can_view_transactions = models.BooleanField(default=False)
    has_all_locations = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    locations = models.ManyToManyField(
        "merchants.MerchantLocation", blank=True, related_name="staff_profiles"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "staff_profiles"
