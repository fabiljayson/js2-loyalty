from django.db import transaction
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.serializers import UserSerializer
from apps.audit.services import log_action
from apps.merchants.models import Merchant, MerchantMembership
from apps.merchants.serializers import MerchantSerializer, MerchantSignupSerializer
from common.permissions import IsSuperAdmin

ADMIN_ROLES = {MerchantMembership.Role.OWNER, MerchantMembership.Role.ADMIN}


class MerchantSignupView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = MerchantSignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if User.objects.filter(email__iexact=data["owner_email"]).exists():
            return Response(
                {
                    "error": {
                        "code": "EMAIL_TAKEN",
                        "message": "An account already exists for this email.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            user = User.objects.create_user(
                email=data["owner_email"],
                password=data["owner_password"],
                first_name=data.get("owner_first_name", ""),
                last_name=data.get("owner_last_name", ""),
                phone=data.get("phone", ""),
            )
            merchant = Merchant.objects.create(
                slug=data["slug"],
                legal_name=data["business_name"],
                display_name=data["business_name"],
                country=data.get("country", "CM"),
                phone=data.get("phone", ""),
                email=data["owner_email"],
                created_by=user,
            )
            membership = MerchantMembership.objects.create(
                merchant=merchant,
                user=user,
                role=MerchantMembership.Role.OWNER,
                status=MerchantMembership.Status.ACTIVE,
                joined_at=timezone.now(),
            )
            log_action(
                request=request,
                action="merchant.signup",
                entity_type="merchant",
                entity_id=merchant.id,
                actor_user=user,
                actor_type="user",
                merchant=merchant,
            )

        return Response(
            {
                "merchant": MerchantSerializer(merchant, context={"membership": membership}).data,
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MerchantMeView(APIView):
    def _membership(self, request):
        return (
            request.user.merchant_memberships.filter(
                status=MerchantMembership.Status.ACTIVE, role__in=ADMIN_ROLES
            )
            .select_related("merchant")
            .order_by("-created_at")
            .first()
        )

    def _not_found(self):
        return Response(
            {
                "error": {
                    "code": "MERCHANT_NOT_FOUND",
                    "message": "No merchant membership found.",
                    "details": {},
                }
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    def get(self, request):
        membership = self._membership(request)
        if membership is None:
            return self._not_found()
        return Response(
            MerchantSerializer(membership.merchant, context={"membership": membership}).data
        )

    def patch(self, request):
        membership = self._membership(request)
        if membership is None:
            return self._not_found()
        serializer = MerchantSerializer(membership.merchant, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            MerchantSerializer(membership.merchant, context={"membership": membership}).data
        )


class AdminMerchantListSerializer(serializers.ModelSerializer):
    owner_email = serializers.SerializerMethodField()

    class Meta:
        model = Merchant
        fields = [
            "id",
            "slug",
            "legal_name",
            "display_name",
            "status",
            "country",
            "email",
            "owner_email",
            "created_at",
        ]

    def get_owner_email(self, obj):
        owner = obj.memberships.filter(
            role=MerchantMembership.Role.OWNER, status=MerchantMembership.Status.ACTIVE
        ).first()
        return owner.user.email if owner else None


class AdminMerchantListView(APIView):
    permission_classes = [IsSuperAdmin]

    def get(self, request):
        merchants = (
            Merchant.objects.filter(deleted_at__isnull=True)
            .prefetch_related("memberships__user")
            .order_by("-created_at")
        )
        return Response({"results": AdminMerchantListSerializer(merchants, many=True).data})


class AdminMerchantStatusView(APIView):
    permission_classes = [IsSuperAdmin]
    ALLOWED_STATUSES = {Merchant.Status.ACTIVE, Merchant.Status.SUSPENDED}

    def post(self, request, merchant_id):
        new_status = request.data.get("status")
        if new_status not in self.ALLOWED_STATUSES:
            return Response(
                {
                    "error": {
                        "code": "INVALID_STATUS",
                        "message": "Status must be active or suspended.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        merchant = Merchant.objects.filter(id=merchant_id, deleted_at__isnull=True).first()
        if merchant is None:
            return Response(
                {"error": {"code": "NOT_FOUND", "message": "Merchant not found.", "details": {}}},
                status=status.HTTP_404_NOT_FOUND,
            )
        old_status = merchant.status
        merchant.status = new_status
        merchant.save(update_fields=["status", "updated_at"])
        log_action(
            request=request,
            action="admin.merchant_status_changed",
            entity_type="merchant",
            entity_id=merchant.id,
            actor_user=request.user,
            actor_type="user",
            merchant=merchant,
            metadata={"from": old_status, "to": new_status},
        )
        return Response(MerchantSerializer(merchant).data)
