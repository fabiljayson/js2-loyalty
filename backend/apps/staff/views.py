from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.merchants.invites import _admin_membership, _error
from apps.merchants.models import MerchantLocation, MerchantMembership

from .models import StaffProfile


class StaffProfileSerializer(serializers.ModelSerializer):
    membership_id = serializers.UUIDField(read_only=True)
    email = serializers.CharField(source="membership.user.email", read_only=True)
    role = serializers.CharField(source="membership.role", read_only=True)
    location_ids = serializers.SerializerMethodField()

    class Meta:
        model = StaffProfile
        fields = [
            "id",
            "membership_id",
            "email",
            "role",
            "can_scan",
            "can_redeem",
            "can_view_transactions",
            "has_all_locations",
            "is_active",
            "location_ids",
        ]

    def get_location_ids(self, obj):
        return [str(location.id) for location in obj.locations.all()]


class StaffProfileUpdateSerializer(serializers.Serializer):
    can_scan = serializers.BooleanField(required=False)
    can_redeem = serializers.BooleanField(required=False)
    can_view_transactions = serializers.BooleanField(required=False)
    has_all_locations = serializers.BooleanField(required=False)
    is_active = serializers.BooleanField(required=False)
    location_ids = serializers.ListField(child=serializers.UUIDField(), required=False)


class StaffMemberSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    email = serializers.CharField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    profile = serializers.SerializerMethodField()

    class Meta:
        model = MerchantMembership
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "status",
            "joined_at",
            "profile",
        ]

    def get_profile(self, obj):
        profile = getattr(obj, "staff_profile", None)
        if profile is None:
            return None
        return StaffProfileSerializer(profile).data


class StaffListView(APIView):
    def get(self, request):
        membership_admin = _admin_membership(request)
        if membership_admin is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        members = (
            MerchantMembership.objects.filter(merchant=membership_admin.merchant)
            .select_related("user", "staff_profile")
            .prefetch_related("staff_profile__locations")
            .order_by("-created_at")
        )
        return Response({"results": StaffMemberSerializer(members, many=True).data})


class StaffProfileUpdateView(APIView):
    def post(self, request, membership_id):
        membership_admin = _admin_membership(request)
        if membership_admin is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        membership = (
            MerchantMembership.objects.filter(
                merchant=membership_admin.merchant,
                id=membership_id,
                status=MerchantMembership.Status.ACTIVE,
            )
            .select_related("user")
            .first()
        )
        if membership is None or membership.role != MerchantMembership.Role.STAFF:
            return _error("NOT_FOUND", "Staff membership not found.", status.HTTP_404_NOT_FOUND)

        serializer = StaffProfileUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        profile, _ = StaffProfile.objects.get_or_create(membership=membership)
        for field in [
            "can_scan",
            "can_redeem",
            "can_view_transactions",
            "has_all_locations",
            "is_active",
        ]:
            if field in data:
                setattr(profile, field, data[field])
        profile.save()
        if "location_ids" in data:
            locations = MerchantLocation.objects.filter(
                merchant=membership.merchant, id__in=data["location_ids"]
            )
            profile.locations.set(locations)
        return Response(StaffProfileSerializer(profile).data)
