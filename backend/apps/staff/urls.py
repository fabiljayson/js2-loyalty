from django.urls import path

from . import views

urlpatterns = [
    path(
        "merchants/me/staff",
        views.StaffListView.as_view(),
        name="staff-list",
    ),
    path(
        "merchants/me/staff/<uuid:membership_id>/profile",
        views.StaffProfileUpdateView.as_view(),
        name="staff-profile-update",
    ),
]
