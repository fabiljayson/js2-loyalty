from datetime import timedelta

from django.utils import timezone

from apps.analytics.models import Notification
from apps.analytics.services import notify_user

from .models import Reward, RewardDefinition


def unlock_rewards_for_card(card):
    definitions = RewardDefinition.objects.filter(
        program_version=card.enrolled_version, is_active=True
    )
    now = timezone.now()
    created = []
    for definition in definitions:
        expires_at = (
            now + timedelta(days=definition.validity_days) if definition.validity_days else None
        )
        reward, was_created = Reward.objects.get_or_create(
            card=card,
            definition=definition,
            defaults={
                "status": Reward.Status.UNLOCKED,
                "unlocked_at": now,
                "expires_at": expires_at,
            },
        )
        if was_created:
            created.append(reward)
            notify_user(
                user=card.customer.user,
                notification_type=Notification.Type.REWARD_UNLOCKED,
                title=f"Reward unlocked: {definition.name}",
                body="Your reward is ready to redeem.",
                merchant=card.merchant,
                data={"reward_id": str(reward.id), "card_id": str(card.id)},
            )
    return created
