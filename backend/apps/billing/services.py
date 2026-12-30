from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.audit.services import log_action

from .models import PaymentTransaction, Subscription, SubscriptionEvent


def get_or_create_pending_subscription(*, merchant, plan):
    subscription = (
        Subscription.objects.filter(
            merchant=merchant, status__in=[Subscription.Status.PENDING, Subscription.Status.ACTIVE]
        )
        .order_by("-created_at")
        .first()
    )
    if subscription is not None and subscription.plan_id == plan.id:
        return subscription
    if subscription is not None and subscription.status == Subscription.Status.ACTIVE:
        return subscription
    return Subscription.objects.create(
        merchant=merchant, plan=plan, status=Subscription.Status.PENDING
    )


def create_manual_payment(
    *, subscription, idempotency_key, payer_phone="", actor_user=None, request=None
):
    with transaction.atomic():
        payment = PaymentTransaction.objects.create(
            merchant=subscription.merchant,
            subscription=subscription,
            plan=subscription.plan,
            amount=subscription.plan.price,
            currency=subscription.plan.currency,
            provider=PaymentTransaction.Provider.MANUAL,
            status=PaymentTransaction.Status.PENDING,
            idempotency_key=idempotency_key,
            payer_phone=payer_phone,
        )
        SubscriptionEvent.objects.create(
            subscription=subscription,
            event_type="payment_initiated",
            from_status=subscription.status,
            to_status=subscription.status,
            actor=actor_user,
            metadata={"payment_id": str(payment.id), "provider": payment.provider},
        )
        log_action(
            request=request,
            action="payment.initiated",
            entity_type="payment_transaction",
            entity_id=payment.id,
            actor_user=actor_user,
            actor_type="user" if actor_user else "system",
            merchant=subscription.merchant,
        )
        return payment


def confirm_manual_payment(*, payment, admin_user, request=None):
    if payment.provider != PaymentTransaction.Provider.MANUAL:
        raise ValueError("Only manual payments can be confirmed manually")
    if payment.status != PaymentTransaction.Status.PENDING:
        raise ValueError("Payment is not pending")
    now = timezone.now()
    with transaction.atomic():
        payment.status = PaymentTransaction.Status.SUCCEEDED
        payment.confirmed_by = admin_user
        payment.confirmed_at = now
        payment.save(update_fields=["status", "confirmed_by", "confirmed_at", "updated_at"])

        subscription = Subscription.objects.select_for_update().get(id=payment.subscription_id)
        old_status = subscription.status
        start = subscription.current_period_start or now
        subscription.status = Subscription.Status.ACTIVE
        subscription.current_period_start = start
        subscription.current_period_end = start + timedelta(days=30)
        subscription.provider_reference = f"manual-{payment.id}"
        subscription.save(
            update_fields=[
                "status",
                "current_period_start",
                "current_period_end",
                "provider_reference",
                "updated_at",
            ]
        )
        SubscriptionEvent.objects.create(
            subscription=subscription,
            event_type="payment_confirmed",
            from_status=old_status,
            to_status=subscription.status,
            actor=admin_user,
            metadata={"payment_id": str(payment.id)},
        )
        SubscriptionEvent.objects.create(
            subscription=subscription,
            event_type="subscription_activated",
            from_status=old_status,
            to_status=subscription.status,
            actor=admin_user,
            metadata={"payment_id": str(payment.id)},
        )
        log_action(
            request=request,
            action="payment.confirmed",
            entity_type="payment_transaction",
            entity_id=payment.id,
            actor_user=admin_user,
            actor_type="user",
            merchant=subscription.merchant,
        )
        return payment
