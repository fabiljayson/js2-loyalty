from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.merchants.invites import _admin_membership, _error
from common.permissions import IsSuperAdmin

from .models import Invoice, PaymentTransaction, Subscription, SubscriptionPlan
from .serializers import (
    InvoiceSerializer,
    PaymentTransactionAdminSerializer,
    PaymentTransactionSerializer,
    SubscriptionCreateSerializer,
    SubscriptionPlanSerializer,
    SubscriptionSerializer,
)
from .services import (
    confirm_manual_payment,
    create_manual_payment,
    get_or_create_pending_subscription,
    sync_subscription_state,
)


class PublicPlanListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        plans = SubscriptionPlan.objects.filter(is_active=True)
        return Response({"results": SubscriptionPlanSerializer(plans, many=True).data})


class MerchantSubscriptionView(APIView):
    def get(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        subscription = (
            Subscription.objects.filter(merchant=membership.merchant)
            .select_related("plan")
            .order_by("-created_at")
            .first()
        )
        if subscription is None:
            return Response({"subscription": None})
        sync_subscription_state(subscription)
        return Response({"subscription": SubscriptionSerializer(subscription).data})

    def post(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        serializer = SubscriptionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = SubscriptionPlan.objects.filter(
            id=serializer.validated_data["plan_id"], is_active=True
        ).first()
        if plan is None:
            return _error("NOT_FOUND", "Plan not found.", status.HTTP_404_NOT_FOUND)
        subscription = get_or_create_pending_subscription(merchant=membership.merchant, plan=plan)
        idempotency_key = (
            request.headers.get("Idempotency-Key") or f"sub-{subscription.id}-{plan.id}"
        )
        payment = create_manual_payment(
            subscription=subscription,
            idempotency_key=idempotency_key,
            payer_phone=request.data.get("payer_phone", ""),
            actor_user=request.user,
            request=request,
        )
        return Response(
            {
                "subscription": SubscriptionSerializer(subscription).data,
                "payment": PaymentTransactionSerializer(payment).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MerchantInvoiceListView(APIView):
    def get(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        invoices = Invoice.objects.filter(merchant=membership.merchant).order_by("-issued_at")
        return Response({"results": InvoiceSerializer(invoices, many=True).data})


class AdminPaymentListView(APIView):
    permission_classes = [IsSuperAdmin]

    def get(self, request):
        payments = PaymentTransaction.objects.select_related("merchant", "plan").order_by(
            "-created_at"
        )[:200]
        return Response({"results": PaymentTransactionAdminSerializer(payments, many=True).data})


class AdminPaymentConfirmView(APIView):
    permission_classes = [IsSuperAdmin]

    def post(self, request, payment_id):
        payment = (
            PaymentTransaction.objects.filter(id=payment_id)
            .select_related("subscription", "plan")
            .first()
        )
        if payment is None:
            return _error("NOT_FOUND", "Payment not found.", status.HTTP_404_NOT_FOUND)
        try:
            confirm_manual_payment(payment=payment, admin_user=request.user, request=request)
        except ValueError as exc:
            return _error("INVALID_STATE", str(exc), status.HTTP_400_BAD_REQUEST)
        return Response(PaymentTransactionSerializer(payment).data)
