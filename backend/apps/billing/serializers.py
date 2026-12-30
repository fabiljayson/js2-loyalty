from rest_framework import serializers

from .models import Invoice, PaymentTransaction, Subscription, SubscriptionPlan


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = [
            "id",
            "code",
            "name",
            "description",
            "price",
            "currency",
            "billing_interval",
            "limits",
            "sort_order",
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = SubscriptionPlanSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = [
            "id",
            "plan",
            "status",
            "current_period_start",
            "current_period_end",
            "grace_period_end",
            "cancelled_at",
            "created_at",
        ]


class SubscriptionCreateSerializer(serializers.Serializer):
    plan_id = serializers.UUIDField()


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = [
            "id",
            "amount",
            "currency",
            "provider",
            "status",
            "payer_phone",
            "created_at",
            "confirmed_at",
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "period_start",
            "period_end",
            "amount",
            "currency",
            "tax",
            "total",
            "status",
            "issued_at",
        ]
