from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_action
from apps.loyalty.models import LoyaltyCard, LoyaltyRule, StampTransaction
from apps.merchants.models import MerchantMembership
from apps.qr_codes import services
from apps.qr_codes.models import QRToken
from apps.rewards.services import unlock_rewards_for_card
from apps.staff.services import can_perform


class StampRequestSerializer(serializers.Serializer):
    qr_token = serializers.CharField()
    purchase_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, allow_null=True
    )
    location_id = serializers.UUIDField(required=False, allow_null=True)


def _error(code, message, status_code):
    return Response(
        {"error": {"code": code, "message": message, "details": {}}}, status=status_code
    )


class CustomerQRTokenView(APIView):
    def post(self, request, card_id):
        profile = getattr(request.user, "customer_profile", None)
        if profile is None:
            return _error(
                "CUSTOMER_NOT_FOUND", "No customer profile found.", status.HTTP_404_NOT_FOUND
            )
        card = profile.loyalty_cards.filter(
            id=card_id, status__in=[LoyaltyCard.Status.ACTIVE, LoyaltyCard.Status.COMPLETED]
        ).first()
        if card is None:
            return _error("NOT_FOUND", "Card not found.", status.HTTP_404_NOT_FOUND)
        raw_token, expires_at = services.issue_token(card=card, user=request.user, request=request)
        log_action(
            request=request,
            action="qr_token.issued",
            entity_type="loyalty_card",
            entity_id=card.id,
            actor_user=request.user,
            actor_type="user",
            merchant=card.merchant,
        )
        return Response(
            {"token": raw_token, "expires_at": expires_at.isoformat()},
            status=status.HTTP_201_CREATED,
        )


class StaffStampView(APIView):
    def post(self, request):
        serializer = StampRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = services.resolve_token(serializer.validated_data["qr_token"])
        if token is None:
            return _error(
                "INVALID_QR",
                "QR token is invalid, expired, or already used.",
                status.HTTP_400_BAD_REQUEST,
            )

        card = token.card
        membership = (
            MerchantMembership.objects.filter(
                merchant=card.merchant, user=request.user, status=MerchantMembership.Status.ACTIVE
            )
            .select_related("staff_profile")
            .first()
        )
        if membership is None:
            return _error(
                "FORBIDDEN", "You are not authorized for this merchant.", status.HTTP_403_FORBIDDEN
            )

        idempotency_key = request.headers.get("Idempotency-Key") or f"qr-{token.id}"
        try:
            with transaction.atomic():
                token = QRToken.objects.select_for_update().get(id=token.id)
                if token.status != QRToken.Status.ACTIVE or token.expires_at <= timezone.now():
                    return _error(
                        "INVALID_QR",
                        "QR token is invalid, expired, or already used.",
                        status.HTTP_400_BAD_REQUEST,
                    )
                card = LoyaltyCard.objects.select_for_update().get(id=card.id)
                data = serializer.validated_data
                purchase_amount = data.get("purchase_amount")
                location = None
                if data.get("location_id"):
                    location = card.merchant.locations.filter(
                        id=data["location_id"], status="active"
                    ).first()
                    if location is None:
                        return _error(
                            "INVALID_LOCATION",
                            "Location not found for this merchant.",
                            status.HTTP_400_BAD_REQUEST,
                        )
                if not can_perform(membership, "scan", location):
                    return _error(
                        "FORBIDDEN",
                        "You are not authorized to scan for this location.",
                        status.HTTP_403_FORBIDDEN,
                    )
                if purchase_amount is not None:
                    rule = card.enrolled_version.rules.filter(
                        trigger=LoyaltyRule.Trigger.PURCHASE
                    ).first()
                    if rule is None:
                        return _error(
                            "NO_PURCHASE_RULE",
                            "This program has no purchase rule.",
                            status.HTTP_400_BAD_REQUEST,
                        )
                    if (
                        rule.min_purchase_amount is not None
                        and purchase_amount < rule.min_purchase_amount
                    ):
                        return _error(
                            "BELOW_MINIMUM",
                            "Purchase amount is below the rule minimum.",
                            status.HTTP_400_BAD_REQUEST,
                        )
                else:
                    rule = card.enrolled_version.rules.filter(
                        trigger=LoyaltyRule.Trigger.VISIT
                    ).first()
                delta = rule.stamps_per_event if rule else 1
                txn = StampTransaction.objects.create(
                    merchant=card.merchant,
                    card=card,
                    program_version=card.enrolled_version,
                    rule=rule,
                    type=StampTransaction.Type.EARN,
                    stamps_delta=delta,
                    purchase_amount=purchase_amount,
                    location=location,
                    actor_user=request.user,
                    idempotency_key=idempotency_key,
                )
                card.stamps_count += delta
                completed = False
                if (
                    card.stamps_count >= card.enrolled_version.stamp_target
                    and card.status == LoyaltyCard.Status.ACTIVE
                ):
                    card.status = LoyaltyCard.Status.COMPLETED
                    card.completed_at = timezone.now()
                    completed = True
                card.save(update_fields=["stamps_count", "status", "completed_at", "updated_at"])
                if completed:
                    unlock_rewards_for_card(card)
                token.status = QRToken.Status.CONSUMED
                token.consumed_by = request.user
                token.consumed_action = "stamp"
                token.consumed_object_id = txn.id
                token.save(
                    update_fields=[
                        "status",
                        "consumed_by",
                        "consumed_action",
                        "consumed_object_id",
                        "updated_at",
                    ]
                )
                log_action(
                    request=request,
                    action="stamp.earned",
                    entity_type="stamp_transaction",
                    entity_id=txn.id,
                    actor_user=request.user,
                    actor_type="user",
                    merchant=card.merchant,
                )
        except IntegrityError:
            return _error(
                "IDEMPOTENCY_CONFLICT", "This stamp was already recorded.", status.HTTP_409_CONFLICT
            )

        return Response(
            {
                "transaction_id": str(txn.id),
                "stamps_count": card.stamps_count,
                "stamp_target": card.enrolled_version.stamp_target,
                "completed": completed,
            },
            status=status.HTTP_201_CREATED,
        )
