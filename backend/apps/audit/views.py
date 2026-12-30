from django.db.models import Q
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import IsSuperAdmin

from .models import AuditLog
from .serializers import AuditLogSerializer


class AdminAuditLogListView(APIView):
    permission_classes = [IsSuperAdmin]

    def get(self, request):
        logs = AuditLog.objects.select_related("actor_user", "merchant").order_by("-created_at")
        action = request.query_params.get("action")
        entity_type = request.query_params.get("entity_type")
        merchant_id = request.query_params.get("merchant_id")
        search = request.query_params.get("q")
        if action:
            logs = logs.filter(action__icontains=action)
        if entity_type:
            logs = logs.filter(entity_type=entity_type)
        if merchant_id:
            logs = logs.filter(merchant_id=merchant_id)
        if search:
            logs = logs.filter(
                Q(action__icontains=search)
                | Q(entity_type__icontains=search)
                | Q(actor_user__email__icontains=search)
            )
        return Response({"results": AuditLogSerializer(logs[:200], many=True).data})
