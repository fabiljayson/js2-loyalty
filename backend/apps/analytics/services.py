from datetime import timedelta

from django.db.models import Count, Sum
from django.utils import timezone

from apps.loyalty.models import LoyaltyCard, LoyaltyProgram, StampTransaction
from apps.merchants.models import Merchant
from apps.rewards.models import Reward, RewardRedemption

from .models import Notification


def notify_user(*, user, notification_type, title, body="", merchant=None, data=None):
    return Notification.objects.create(
        user=user,
        merchant=merchant,
        type=notification_type,
        title=title,
        body=body,
        data=data or {},
    )


def merchant_dashboard_stats(merchant):
    now = timezone.now()
    day_ago = now - timedelta(days=1)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    cards = LoyaltyCard.objects.filter(merchant=merchant)
    stamps = StampTransaction.objects.filter(merchant=merchant, type=StampTransaction.Type.EARN)
    redemptions = RewardRedemption.objects.filter(merchant=merchant)

    return {
        "active_programs": LoyaltyProgram.objects.filter(
            merchant=merchant, status=LoyaltyProgram.Status.ACTIVE
        ).count(),
        "total_cards": cards.count(),
        "active_cards": cards.filter(status=LoyaltyCard.Status.ACTIVE).count(),
        "completed_cards": cards.filter(status=LoyaltyCard.Status.COMPLETED).count(),
        "unique_customers": cards.values("customer_id").distinct().count(),
        "stamps_today": stamps.filter(occurred_at__gte=day_ago).count(),
        "stamps_7d": stamps.filter(occurred_at__gte=week_ago).count(),
        "stamps_30d": stamps.filter(occurred_at__gte=month_ago).count(),
        "stamps_30d_total": stamps.filter(occurred_at__gte=month_ago).aggregate(
            total=Sum("stamps_delta")
        )["total"]
        or 0,
        "rewards_unlocked": Reward.objects.filter(card__merchant=merchant).count(),
        "rewards_redeemed": redemptions.filter(status=RewardRedemption.Status.COMPLETED).count(),
        "redemptions_30d": redemptions.filter(created_at__gte=month_ago).count(),
    }


def platform_stats():
    from apps.accounts.models import User
    from apps.billing.models import PaymentTransaction, Subscription
    from apps.customers.models import CustomerProfile

    return {
        "merchants_total": Merchant.objects.count(),
        "merchants_active": Merchant.objects.filter(status=Merchant.Status.ACTIVE).count(),
        "merchants_pending": Merchant.objects.filter(status=Merchant.Status.PENDING).count(),
        "users_total": User.objects.count(),
        "customers_total": CustomerProfile.objects.count(),
        "loyalty_cards_total": LoyaltyCard.objects.count(),
        "stamp_transactions_total": StampTransaction.objects.count(),
        "subscriptions_by_status": dict(
            Subscription.objects.values_list("status").annotate(total=Count("id"))
        ),
        "payments_succeeded_total": PaymentTransaction.objects.filter(
            status=PaymentTransaction.Status.SUCCEEDED
        ).aggregate(total=Sum("amount"))["total"]
        or 0,
        "unread_notifications": Notification.objects.filter(read_at__isnull=True).count(),
    }
