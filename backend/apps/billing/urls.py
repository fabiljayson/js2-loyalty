from django.urls import path

from . import views

urlpatterns = [
    path("public/plans", views.PublicPlanListView.as_view(), name="public-plans"),
    path(
        "merchants/me/subscription",
        views.MerchantSubscriptionView.as_view(),
        name="merchant-subscription",
    ),
    path(
        "merchants/me/invoices",
        views.MerchantInvoiceListView.as_view(),
        name="merchant-invoices",
    ),
    path(
        "admin/payments",
        views.AdminPaymentListView.as_view(),
        name="admin-payments",
    ),
    path(
        "admin/payments/<uuid:payment_id>/confirm",
        views.AdminPaymentConfirmView.as_view(),
        name="admin-payment-confirm",
    ),
]
