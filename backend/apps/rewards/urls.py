from django.urls import path

from . import views

urlpatterns = [
    path(
        "merchants/me/rewards",
        views.MerchantRewardDefinitionListCreateView.as_view(),
        name="merchant-rewards",
    ),
    path("customers/me/rewards", views.CustomerRewardListView.as_view(), name="customer-rewards"),
    path("staff/redemptions", views.StaffRedemptionView.as_view(), name="staff-redemptions"),
]
