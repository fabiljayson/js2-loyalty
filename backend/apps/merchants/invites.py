from django.contrib.auth import login
from django.core import signing
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.serializers import UserSerializer
from apps.audit.services import log_action
from apps.billing.services import plan_limit_for
from apps.merchants.models import MerchantMembership
from apps.merchants.serializers import MerchantSerializer

INVITE_SALT = "js2-staff-invite"
INVITE_MAX_AGE = 7 * 24 * 60 * 60
INVITABLE_ROLES = {MerchantMembership.Role.ADMIN, MerchantMembership.Role.STAFF}
ADMIN_ROLES = {MerchantMembership.Role.OWNER, MerchantMembership.Role.ADMIN}


class StaffInviteSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(
        choices=[MerchantMembership.Role.ADMIN, MerchantMembership.Role.STAFF],
        default=MerchantMembership.Role.STAFF,
    )


class StaffInviteAcceptSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, min_length=12, required=False)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)


def _admin_membership(request):
    return (
        request.user.merchant_memberships.filter(
            status=MerchantMembership.Status.ACTIVE, role__in=ADMIN_ROLES
        )
        .select_related("merchant")
        .order_by("-created_at")
        .first()
    )


def _error(code, message, status_code):
    return Response(
        {"error": {"code": code, "message": message, "details": {}}}, status=status_code
    )


class StaffInviteCreateView(APIView):
    def post(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )

        serializer = StaffInviteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower()
        role = serializer.validated_data["role"]

        if MerchantMembership.objects.filter(
            merchant=membership.merchant, user__email__iexact=email
        ).exists():
            return _error(
                "MEMBERSHIP_EXISTS",
                "This user is already a member of the merchant.",
                status.HTTP_400_BAD_REQUEST,
            )

        staff_limit = plan_limit_for(membership.merchant, "max_staff_members")
        if (
            staff_limit is not None
            and MerchantMembership.objects.filter(
                merchant=membership.merchant,
                role=MerchantMembership.Role.STAFF,
                status=MerchantMembership.Status.ACTIVE,
            ).count()
            >= staff_limit
        ):
            return _error(
                "PLAN_LIMIT", "Staff limit reached for your plan.", status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            user = User(email=email)
            user.set_unusable_password()
            user.save()

        invite = MerchantMembership.objects.create(
            merchant=membership.merchant,
            user=user,
            role=role,
            status=MerchantMembership.Status.INVITED,
            invited_by=request.user,
        )
        token = signing.dumps(
            {"membership_id": str(invite.id), "email": email},
            salt=INVITE_SALT,
        )
        log_action(
            request=request,
            action="staff.invite_created",
            entity_type="merchant_membership",
            entity_id=invite.id,
            actor_user=request.user,
            actor_type="user",
            merchant=membership.merchant,
            metadata={"email": email, "role": role},
        )
        return Response(
            {
                "id": str(invite.id),
                "email": email,
                "role": role,
                "status": invite.status,
                "invite_token": token,
                "expires_in_seconds": INVITE_MAX_AGE,
            },
            status=status.HTTP_201_CREATED,
        )


class StaffInviteAcceptView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = StaffInviteAcceptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            payload = signing.loads(
                serializer.validated_data["token"], salt=INVITE_SALT, max_age=INVITE_MAX_AGE
            )
        except signing.BadSignature:
            return _error(
                "INVALID_INVITE",
                "This invitation link is invalid or expired.",
                status.HTTP_400_BAD_REQUEST,
            )

        invite = (
            MerchantMembership.objects.select_related("merchant", "user")
            .filter(id=payload.get("membership_id"), status=MerchantMembership.Status.INVITED)
            .first()
        )
        if invite is None or invite.user.email.lower() != payload.get("email", "").lower():
            return _error(
                "INVALID_INVITE",
                "This invitation link is invalid or expired.",
                status.HTTP_400_BAD_REQUEST,
            )

        user = invite.user
        if request.user.is_authenticated and request.user.id != user.id:
            return _error(
                "FORBIDDEN", "Log in with the invited account to accept.", status.HTTP_403_FORBIDDEN
            )

        if user.has_usable_password():
            if not request.user.is_authenticated:
                return _error(
                    "AUTH_REQUIRED",
                    "Log in to accept this invitation.",
                    status.HTTP_401_UNAUTHORIZED,
                )
        else:
            password = serializer.validated_data.get("password")
            if not password:
                return _error(
                    "PASSWORD_REQUIRED",
                    "A password is required to activate this account.",
                    status.HTTP_400_BAD_REQUEST,
                )
            user.set_password(password)

        if serializer.validated_data.get("first_name"):
            user.first_name = serializer.validated_data["first_name"]
        if serializer.validated_data.get("last_name"):
            user.last_name = serializer.validated_data["last_name"]
        user.save()

        invite.status = MerchantMembership.Status.ACTIVE
        invite.joined_at = timezone.now()
        invite.save(update_fields=["status", "joined_at", "updated_at"])

        if not request.user.is_authenticated:
            login(request, user)
        log_action(
            request=request,
            action="staff.invite_accepted",
            entity_type="merchant_membership",
            entity_id=invite.id,
            actor_user=user,
            actor_type="user",
            merchant=invite.merchant,
        )
        return Response(
            {
                "user": UserSerializer(user).data,
                "merchant": MerchantSerializer(
                    invite.merchant, context={"membership": invite}
                ).data,
            }
        )
