from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_action
from apps.billing.services import plan_limit_for
from apps.merchants.invites import _admin_membership, _error
from apps.merchants.models import MerchantLocation


class MerchantLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = MerchantLocation
        fields = [
            "id",
            "name",
            "slug",
            "address",
            "city",
            "country",
            "phone",
            "latitude",
            "longitude",
            "status",
            "is_primary",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_slug(self, value):
        merchant = self.context["merchant"]
        queryset = MerchantLocation.objects.filter(merchant=merchant, slug=value)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError("This location slug is already used by the merchant.")
        return value


class MerchantLocationListCreateView(APIView):
    def get(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        locations = MerchantLocation.objects.filter(merchant=membership.merchant).order_by("name")
        serializer = MerchantLocationSerializer(
            locations, many=True, context={"merchant": membership.merchant}
        )
        return Response({"results": serializer.data})

    def post(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        limit = plan_limit_for(membership.merchant, "max_locations")
        if (
            limit is not None
            and MerchantLocation.objects.filter(merchant=membership.merchant).count() >= limit
        ):
            return _error(
                "PLAN_LIMIT", "Location limit reached for your plan.", status.HTTP_400_BAD_REQUEST
            )
        serializer = MerchantLocationSerializer(
            data=request.data, context={"merchant": membership.merchant}
        )
        serializer.is_valid(raise_exception=True)
        location = serializer.save(merchant=membership.merchant)
        log_action(
            request=request,
            action="merchant_location.created",
            entity_type="merchant_location",
            entity_id=location.id,
            actor_user=request.user,
            actor_type="user",
            merchant=membership.merchant,
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class MerchantLocationDetailView(APIView):
    def _get_location(self, request, location_id):
        membership = _admin_membership(request)
        if membership is None:
            return None, _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        location = MerchantLocation.objects.filter(
            merchant=membership.merchant, id=location_id
        ).first()
        if location is None:
            return None, _error(
                "LOCATION_NOT_FOUND", "Location not found.", status.HTTP_404_NOT_FOUND
            )
        return (membership, location), None

    def get(self, request, location_id):
        result, error = self._get_location(request, location_id)
        if error:
            return error
        membership, location = result
        serializer = MerchantLocationSerializer(location, context={"merchant": membership.merchant})
        return Response(serializer.data)

    def patch(self, request, location_id):
        result, error = self._get_location(request, location_id)
        if error:
            return error
        membership, location = result
        serializer = MerchantLocationSerializer(
            location, data=request.data, partial=True, context={"merchant": membership.merchant}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, location_id):
        result, error = self._get_location(request, location_id)
        if error:
            return error
        membership, location = result
        location.delete()
        log_action(
            request=request,
            action="merchant_location.deleted",
            entity_type="merchant_location",
            entity_id=location.id,
            actor_user=request.user,
            actor_type="user",
            merchant=membership.merchant,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
