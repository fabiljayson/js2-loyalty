from django.urls import path

from . import views

urlpatterns = [
    path(
        "merchants/me/programs",
        views.MerchantProgramListCreateView.as_view(),
        name="merchant-programs",
    ),
    path(
        "merchants/me/programs/<uuid:program_id>/publish",
        views.MerchantProgramPublishView.as_view(),
        name="merchant-program-publish",
    ),
    path(
        "customers/me/programs", views.CustomerProgramListView.as_view(), name="customer-programs"
    ),
    path("customers/me/cards", views.CustomerCardListCreateView.as_view(), name="customer-cards"),
    path(
        "merchants/me/stamp-transactions/<uuid:transaction_id>/reverse",
        views.MerchantStampReverseView.as_view(),
        name="merchant-stamp-reverse",
    ),
]
