from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.merchants.invites import _admin_membership, _error
from common.permissions import IsSuperAdmin

from .models import Notification
from .serializers import NotificationSerializer
from .services import merchant_dashboard_stats, platform_stats


class NotificationListView(APIView):
    def get(self, request):
        notifications = Notification.objects.filter(user=request.user)
        if request.query_params.get("unread") == "1":
            notifications = notifications.filter(read_at__isnull=True)
        return Response({"results": NotificationSerializer(notifications[:100], many=True).data})


class NotificationMarkReadView(APIView):
    def post(self, request, notification_id):
        notification = Notification.objects.filter(id=notification_id, user=request.user).first()
        if notification is None:
            return _error("NOT_FOUND", "Notification not found.", status.HTTP_404_NOT_FOUND)
        if notification.read_at is None:
            notification.read_at = timezone.now()
            notification.save(update_fields=["read_at"])
        return Response(NotificationSerializer(notification).data)


class NotificationReadAllView(APIView):
    def post(self, request):
        updated = Notification.objects.filter(user=request.user, read_at__isnull=True).update(
            read_at=timezone.now()
        )
        return Response({"marked_read": updated})


class MerchantDashboardView(APIView):
    def get(self, request):
        membership = _admin_membership(request)
        if membership is None:
            return _error(
                "MERCHANT_NOT_FOUND", "No merchant membership found.", status.HTTP_404_NOT_FOUND
            )
        return Response({"stats": merchant_dashboard_stats(membership.merchant)})


class AdminAnalyticsView(APIView):
    permission_classes = [IsSuperAdmin]

    def get(self, request):
        return Response({"stats": platform_stats()})
