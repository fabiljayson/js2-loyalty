from apps.audit.models import AuditLog


def log_action(
    *,
    action,
    entity_type,
    entity_id=None,
    actor_user=None,
    actor_type=AuditLog.ActorType.SYSTEM,
    merchant=None,
    metadata=None,
    request=None,
):
    ip_address = None
    user_agent = ""
    if request is not None:
        ip_address = request.META.get("REMOTE_ADDR")
        user_agent = request.META.get("HTTP_USER_AGENT", "")[:512]

    return AuditLog.objects.create(
        actor_user=actor_user,
        actor_type=actor_type,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        merchant=merchant,
        metadata=metadata or {},
        ip_address=ip_address,
        user_agent=user_agent,
    )
