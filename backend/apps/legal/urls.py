from django.urls import path

from . import views

urlpatterns = [
    path("legal/documents", views.LegalDocumentListView.as_view(), name="legal-documents"),
    path(
        "legal/documents/<slug:slug>",
        views.LegalDocumentDetailView.as_view(),
        name="legal-document-detail",
    ),
    path("legal/acceptances", views.LegalAcceptanceCreateView.as_view(), name="legal-acceptances"),
]
