from django.urls import path

from . import views

urlpatterns = [
    path("auth/register/merchant", views.MerchantSignupView.as_view(), name="merchant-signup"),
    path("merchants/me", views.MerchantMeView.as_view(), name="merchant-me"),
]
