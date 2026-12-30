import hashlib
import hmac
import secrets
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import QRToken

TOKEN_TTL_SECONDS = getattr(settings, "QR_TOKEN_TTL_SECONDS", 60)


def _hash(raw_token):
    return hmac.new(settings.SECRET_KEY.encode(), raw_token.encode(), hashlib.sha256).hexdigest()


def issue_token(*, card, user, request=None):
    now = timezone.now()
    expires_at = now + timedelta(seconds=TOKEN_TTL_SECONDS)
    QRToken.objects.filter(card=card, status=QRToken.Status.ACTIVE).update(
        status=QRToken.Status.REVOKED
    )
    raw_token = secrets.token_urlsafe(32)
    QRToken.objects.create(
        card=card,
        token_hash=_hash(raw_token),
        status=QRToken.Status.ACTIVE,
        expires_at=expires_at,
        created_by=user,
        issued_ip=request.META.get("REMOTE_ADDR") if request else None,
        user_agent=(request.META.get("HTTP_USER_AGENT", "")[:512] if request else ""),
    )
    return raw_token, expires_at


def resolve_token(raw_token):
    if not raw_token:
        return None
    token = (
        QRToken.objects.select_related("card__merchant", "card__program", "card__customer__user")
        .filter(token_hash=_hash(raw_token))
        .first()
    )
    if token is None:
        return None
    now = timezone.now()
    if token.status == QRToken.Status.ACTIVE and token.expires_at <= now:
        token.status = QRToken.Status.EXPIRED
        token.save(update_fields=["status", "updated_at"])
        return None
    if token.status != QRToken.Status.ACTIVE:
        return None
    return token
