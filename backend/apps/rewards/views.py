from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_action
from apps.loyalty.models import LoyaltyCard, LoyaltyProgram
from apps.merchants.invites import _admin_membership, _error
from apps.qr_codes import services as qr_services
from apps.qr_codes.models import QRToken
from apps.staff.services import can_perform

from .models import Reward, RewardDefinition, RewardRedemption
from .serializers import (
    RedemptionRequestSerializer,
    RewardDefinitionCreateSerializer,
    RewardDefinitionSerializer,
    RewardSerializer,
)


class MerchantRewardDefinitionListCreateView(APIView):
    def get(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        definitions = (
            RewardDefinition.objects.filter(program_version__program__merchant=membership.merchant)
            .select_related("program_version__program")
            .order_by("-created_at")
        )
        return Response({"results": RewardDefinitionSerializer(definitions, many=True).data})

    def post(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        serializer = RewardDefinitionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        program = LoyaltyProgram.objects.filter(
            merchant=membership.merchant, id=serializer.validated_data["program_id"]
        ).first()
        if program is None or program.current_version is None:
            return _error(
                "NOT_FOUND", "Program not found or has no version.", status.HTTP_404_NOT_FOUND
            )
        data = serializer.validated_data
        definition = RewardDefinition.objects.create(
            program_version=program.current_version,
            name=data["name"],
            description=data.get("description", ""),
            reward_type=data["reward_type"],
            value=data.get("value"),
            max_redemptions=data.get("max_redemptions"),
            validity_days=data.get("validity_days"),
            is_active=data.get("is_active", True),
        )
        log_action(
            request=request,
            action="reward.definition_created",
            entity_type="reward_definition",
            entity_id=definition.id,
            actor_user=request.user,
            actor_type="user",
            merchant=membership.merchant,
        )
        return Response(RewardDefinitionSerializer(definition).data, status=status.HTTP_201_CREATED)


class CustomerRewardListView(APIView):
    def get(self, request):
        profile = getattr(request.user, "customer_profile", None)
        if profile is None:
            return _error(
                "CUSTOMER_NOT_FOUND", "No customer profile found.", status.HTTP_404_NOT_FOUND
            )
        rewards = (
            Reward.objects.filter(card__customer=profile)
            .select_related("definition", "card__program", "card__merchant")
            .order_by("-created_at")
        )
        return Response({"results": RewardSerializer(rewards, many=True).data})


class StaffRedemptionView(APIView):
    def post(self, request):
        serializer = RedemptionRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = qr_services.resolve_token(serializer.validated_data["qr_token"])
        if token is None:
            return _error(
                "INVALID_QR",
                "QR token is invalid, expired, or already used.",
                status.HTTP_400_BAD_REQUEST,
            )
        card = token.card
        from apps.merchants.models import MerchantMembership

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

        idempotency_key = request.headers.get("Idempotency-Key") or f"redeem-{token.id}"
        reward_id = serializer.validated_data.get("reward_id")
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
                if not can_perform(membership, "redeem", None):
                    return _error(
                        "FORBIDDEN",
                        "You are not authorized to redeem for this merchant.",
                        status.HTTP_403_FORBIDDEN,
                    )
                rewards_qs = Reward.objects.filter(
                    card=card, status=Reward.Status.UNLOCKED
                ).select_related("definition")
                if reward_id:
                    reward = rewards_qs.filter(id=reward_id).first()
                else:
                    reward = rewards_qs.order_by("unlocked_at").first()
                if reward is None:
                    return _error(
                        "NO_REWARD",
                        "No unlocked reward available for this card.",
                        status.HTTP_400_BAD_REQUEST,
                    )
                if reward.expires_at and reward.expires_at <= timezone.now():
                    return _error(
                        "REWARD_EXPIRED", "This reward has expired.", status.HTTP_400_BAD_REQUEST
                    )
                max_redemptions = reward.definition.max_redemptions
                if max_redemptions:
                    used = RewardRedemption.objects.filter(
                        reward__definition=reward.definition,
                        status=RewardRedemption.Status.COMPLETED,
                    ).count()
                    if used >= max_redemptions:
                        return _error(
                            "REWARD_EXHAUSTED",
                            "This reward is no longer available.",
                            status.HTTP_400_BAD_REQUEST,
                        )
                reward.status = Reward.Status.REDEEMED
                reward.redeemed_at = timezone.now()
                reward.save(update_fields=["status", "redeemed_at", "updated_at"])
                redemption = RewardRedemption.objects.create(
                    merchant=card.merchant,
                    reward=reward,
                    card=card,
                    redeemed_by=request.user,
                    qr_token=token,
                    idempotency_key=idempotency_key,
                )
                token.status = QRToken.Status.CONSUMED
                token.consumed_by = request.user
                token.consumed_action = "redemption"
                token.consumed_object_id = redemption.id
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
                    action="reward.redeemed",
                    entity_type="reward_redemption",
                    entity_id=redemption.id,
                    actor_user=request.user,
                    actor_type="user",
                    merchant=card.merchant,
                )
        except IntegrityError:
            return _error(
                "IDEMPOTENCY_CONFLICT",
                "This redemption was already recorded.",
                status.HTTP_409_CONFLICT,
            )

        return Response(
            {
                "redemption_id": str(redemption.id),
                "reward_id": str(reward.id),
                "reward_name": reward.definition.name,
            },
            status=status.HTTP_201_CREATED,
        )
