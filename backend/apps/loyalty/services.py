from django.db import transaction
from django.utils import timezone

from apps.audit.services import log_action

from .models import LoyaltyCard, LoyaltyProgram, LoyaltyRule, ProgramVersion, StampTransaction


def create_program_with_version(*, merchant, data, actor_user=None, request=None):
    with transaction.atomic():
        program = LoyaltyProgram.objects.create(
            merchant=merchant,
            name=data["name"],
            description=data.get("description", ""),
            status=LoyaltyProgram.Status.DRAFT,
        )
        version = ProgramVersion.objects.create(
            program=program,
            version=1,
            status=ProgramVersion.Status.ACTIVE,
            stamp_target=data.get("stamp_target", 10),
            reward_validity_days=data.get("reward_validity_days"),
            change_summary="Initial version",
            published_at=timezone.now(),
        )
        LoyaltyRule.objects.create(
            version=version, trigger=LoyaltyRule.Trigger.VISIT, stamps_per_event=1
        )
        program.current_version = version
        program.save(update_fields=["current_version", "updated_at"])
        log_action(
            request=request,
            action="loyalty.program_created",
            entity_type="loyalty_program",
            entity_id=program.id,
            actor_user=actor_user,
            actor_type="user" if actor_user else "system",
            merchant=merchant,
        )
        return program


def publish_program(*, program, actor_user=None, request=None):
    if program.current_version is None:
        raise ValueError("Program has no current version")
    with transaction.atomic():
        program.status = LoyaltyProgram.Status.ACTIVE
        program.save(update_fields=["status", "updated_at"])
        log_action(
            request=request,
            action="loyalty.program_published",
            entity_type="loyalty_program",
            entity_id=program.id,
            actor_user=actor_user,
            actor_type="user" if actor_user else "system",
            merchant=program.merchant,
        )
        return program


def enroll_customer(*, profile, program):
    if program.status != LoyaltyProgram.Status.ACTIVE or program.current_version is None:
        raise ValueError("Program is not open for enrollment")
    active_card = LoyaltyCard.objects.filter(
        customer=profile, program=program, status=LoyaltyCard.Status.ACTIVE
    ).first()
    if active_card is not None:
        return active_card, False
    with transaction.atomic():
        last_cycle = (
            LoyaltyCard.objects.filter(customer=profile, program=program)
            .order_by("-cycle_number")
            .values_list("cycle_number", flat=True)
            .first()
            or 0
        )
        card = LoyaltyCard.objects.create(
            customer=profile,
            program=program,
            merchant=program.merchant,
            enrolled_version=program.current_version,
            cycle_number=last_cycle + 1,
            status=LoyaltyCard.Status.ACTIVE,
        )
        return card, True


def reverse_stamp_transaction(*, txn, actor_user=None, request=None):
    if txn.type != StampTransaction.Type.EARN:
        raise ValueError("Only earn transactions can be reversed")
    reversal_key = f"reversal-{txn.id}"
    if StampTransaction.objects.filter(
        merchant=txn.merchant, idempotency_key=reversal_key
    ).exists():
        raise ValueError("This transaction was already reversed")
    with transaction.atomic():
        card = LoyaltyCard.objects.select_for_update().get(id=txn.card_id)
        reversal = StampTransaction.objects.create(
            merchant=txn.merchant,
            card=card,
            program_version=txn.program_version,
            rule=txn.rule,
            type=StampTransaction.Type.REVERSAL,
            stamps_delta=-txn.stamps_delta,
            purchase_amount=txn.purchase_amount,
            location=txn.location,
            actor_user=actor_user,
            idempotency_key=reversal_key,
            external_reference=str(txn.id),
        )
        card.stamps_count = max(0, card.stamps_count + reversal.stamps_delta)
        if (
            card.status == LoyaltyCard.Status.COMPLETED
            and card.stamps_count < card.enrolled_version.stamp_target
        ):
            card.status = LoyaltyCard.Status.ACTIVE
            card.completed_at = None
        card.save(update_fields=["stamps_count", "status", "completed_at", "updated_at"])
        log_action(
            request=request,
            action="stamp.reversed",
            entity_type="stamp_transaction",
            entity_id=reversal.id,
            actor_user=actor_user,
            actor_type="user" if actor_user else "system",
            merchant=txn.merchant,
        )
        return reversal
