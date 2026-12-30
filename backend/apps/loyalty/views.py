from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.billing.services import plan_limit_for
from apps.merchants.invites import _admin_membership, _error

from .models import LoyaltyProgram, StampTransaction
from .serializers import (
    CardEnrollSerializer,
    CustomerProgramSerializer,
    LoyaltyCardSerializer,
    MerchantProgramCreateSerializer,
    MerchantProgramSerializer,
)
from .services import (
    create_program_with_version,
    enroll_customer,
    publish_program,
    reverse_stamp_transaction,
)


class MerchantProgramListCreateView(APIView):
    def get(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        programs = (
            LoyaltyProgram.objects.filter(merchant=membership.merchant)
            .select_related("current_version")
            .order_by("-created_at")
        )
        return Response({"results": MerchantProgramSerializer(programs, many=True).data})

    def post(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        limit = plan_limit_for(membership.merchant, "max_active_programs")
        if (
            limit is not None
            and LoyaltyProgram.objects.filter(
                merchant=membership.merchant, status=LoyaltyProgram.Status.ACTIVE
            ).count()
            >= limit
        ):
            return _error(
                "PLAN_LIMIT",
                "Active program limit reached for your plan.",
                status.HTTP_400_BAD_REQUEST,
            )
        serializer = MerchantProgramCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        program = create_program_with_version(
            merchant=membership.merchant,
            data=serializer.validated_data,
            actor_user=request.user,
            request=request,
        )
        return Response(MerchantProgramSerializer(program).data, status=status.HTTP_201_CREATED)


class MerchantProgramPublishView(APIView):
    def post(self, request, program_id):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        program = LoyaltyProgram.objects.filter(merchant=membership.merchant, id=program_id).first()
        if program is None:
            return _error("NOT_FOUND", "Program not found.", status.HTTP_404_NOT_FOUND)
        try:
            publish_program(program=program, actor_user=request.user, request=request)
        except ValueError as exc:
            return _error("INVALID_STATE", str(exc), status.HTTP_400_BAD_REQUEST)
        return Response(MerchantProgramSerializer(program).data)


def _customer_profile(request):
    return getattr(request.user, "customer_profile", None)


class CustomerProgramListView(APIView):
    def get(self, request):
        profile = _customer_profile(request)
        if profile is None:
            return _error(
                "CUSTOMER_NOT_FOUND", "No customer profile found.", status.HTTP_404_NOT_FOUND
            )
        programs = (
            LoyaltyProgram.objects.filter(
                status=LoyaltyProgram.Status.ACTIVE, current_version__isnull=False
            )
            .select_related("merchant", "current_version")
            .order_by("name")
        )
        return Response({"results": CustomerProgramSerializer(programs, many=True).data})


class CustomerCardListCreateView(APIView):
    def get(self, request):
        profile = _customer_profile(request)
        if profile is None:
            return _error(
                "CUSTOMER_NOT_FOUND", "No customer profile found.", status.HTTP_404_NOT_FOUND
            )
        cards = profile.loyalty_cards.select_related(
            "program", "merchant", "enrolled_version"
        ).order_by("-created_at")
        return Response({"results": LoyaltyCardSerializer(cards, many=True).data})

    def post(self, request):
        profile = _customer_profile(request)
        if profile is None:
            return _error(
                "CUSTOMER_NOT_FOUND", "No customer profile found.", status.HTTP_404_NOT_FOUND
            )
        serializer = CardEnrollSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        program = LoyaltyProgram.objects.filter(id=serializer.validated_data["program_id"]).first()
        if program is None:
            return _error("NOT_FOUND", "Program not found.", status.HTTP_404_NOT_FOUND)
        try:
            card, created = enroll_customer(profile=profile, program=program)
        except ValueError as exc:
            return _error("INVALID_STATE", str(exc), status.HTTP_400_BAD_REQUEST)
        return Response(
            LoyaltyCardSerializer(card).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class MerchantStampReverseView(APIView):
    def post(self, request, transaction_id):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        txn = StampTransaction.objects.filter(
            merchant=membership.merchant, id=transaction_id, type=StampTransaction.Type.EARN
        ).first()
        if txn is None:
            return _error("NOT_FOUND", "Stamp transaction not found.", status.HTTP_404_NOT_FOUND)
        try:
            reversal = reverse_stamp_transaction(txn=txn, actor_user=request.user, request=request)
        except ValueError as exc:
            return _error("INVALID_STATE", str(exc), status.HTTP_400_BAD_REQUEST)
        return Response(
            {
                "id": str(reversal.id),
                "stamps_delta": reversal.stamps_delta,
                "card_stamps_count": reversal.card.stamps_count,
                "card_status": reversal.card.status,
            },
            status=status.HTTP_201_CREATED,
        )
