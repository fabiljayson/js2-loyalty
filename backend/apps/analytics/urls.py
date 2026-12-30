from django.urls import path

from . import views

urlpatterns = [
    path("notifications", views.NotificationListView.as_view(), name="notifications"),
    path(
        "notifications/read-all",
        views.NotificationReadAllView.as_view(),
        name="notifications-read-all",
    ),
    path(
        "notifications/<uuid:notification_id>/read",
        views.NotificationMarkReadView.as_view(),
        name="notification-read",
    ),
    path(
        "merchants/me/dashboard",
        views.MerchantDashboardView.as_view(),
        name="merchant-dashboard",
    ),
    path("admin/analytics", views.AdminAnalyticsView.as_view(), name="admin-analytics"),
]
