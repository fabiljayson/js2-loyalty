from django.urls import path

from . import invites, locations, views

urlpatterns = [
    path("auth/register/merchant", views.MerchantSignupView.as_view(), name="merchant-signup"),
    path("merchants/me", views.MerchantMeView.as_view(), name="merchant-me"),
    path(
        "merchants/me/staff/invitations",
        invites.StaffInviteCreateView.as_view(),
        name="staff-invite-create",
    ),
    path("invitations/accept", invites.StaffInviteAcceptView.as_view(), name="staff-invite-accept"),
    path(
        "merchants/me/locations",
        locations.MerchantLocationListCreateView.as_view(),
        name="merchant-locations",
    ),
    path(
        "merchants/me/locations/<uuid:location_id>",
        locations.MerchantLocationDetailView.as_view(),
        name="merchant-location-detail",
    ),
]
