from django.urls import include, path

urlpatterns = [
    path("v1/", include("apps.accounts.urls")),
    path("v1/", include("apps.merchants.urls")),
    path("v1/", include("apps.legal.urls")),
    path("v1/", include("apps.loyalty.urls")),
    path("v1/", include("apps.qr_codes.urls")),
    path("v1/", include("apps.rewards.urls")),
    path("v1/", include("apps.staff.urls")),
    path("v1/", include("apps.billing.urls")),
    path("v1/", include("apps.analytics.urls")),
    path("v1/", include("apps.audit.urls")),
]
