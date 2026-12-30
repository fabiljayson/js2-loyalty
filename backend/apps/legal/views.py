from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.legal.models import LegalAcceptance, LegalDocument, LegalDocumentVersion
from apps.legal.serializers import (
    LegalAcceptanceCreateSerializer,
    LegalDocumentDetailSerializer,
    LegalDocumentSerializer,
)


class LegalDocumentListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        documents = LegalDocument.objects.prefetch_related("versions").order_by("slug")
        serializer = LegalDocumentSerializer(documents, many=True)
        return Response({"results": serializer.data})


class LegalDocumentDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        document = LegalDocument.objects.filter(slug=slug).prefetch_related("versions").first()
        if document is None:
            return Response(
                {
                    "error": {
                        "code": "NOT_FOUND",
                        "message": "Legal document not found.",
                        "details": {},
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        locale = request.query_params.get("locale", "en")
        serializer = LegalDocumentDetailSerializer(document, context={"locale": locale})
        return Response(serializer.data)


class LegalAcceptanceCreateView(APIView):
    def post(self, request):
        serializer = LegalAcceptanceCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        version_ids = serializer.validated_data["document_version_ids"]
        versions = LegalDocumentVersion.objects.filter(
            id__in=version_ids, status=LegalDocumentVersion.Status.PUBLISHED
        )

        created = 0
        for version in versions:
            _, was_created = LegalAcceptance.objects.get_or_create(
                user=request.user,
                document_version=version,
                defaults={
                    "ip_address": request.META.get("REMOTE_ADDR"),
                    "user_agent": request.META.get("HTTP_USER_AGENT", "")[:512],
                    "context": "web",
                },
            )
            created += int(was_created)

        return Response(
            {"accepted": created, "requested": len(version_ids)}, status=status.HTTP_201_CREATED
        )
