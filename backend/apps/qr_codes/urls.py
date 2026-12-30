from django.urls import path

from . import views

urlpatterns = [
    path(
        "customers/me/cards/<uuid:card_id>/qr-token",
        views.CustomerQRTokenView.as_view(),
        name="customer-qr-token",
    ),
    path("staff/stamps", views.StaffStampView.as_view(), name="staff-stamps"),
]
