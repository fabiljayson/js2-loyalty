from django.urls import path

from . import views

urlpatterns = [
    path("auth/register/customer", views.CustomerRegisterView.as_view(), name="customer-register"),
    path("auth/login", views.LoginView.as_view(), name="login"),
    path("auth/logout", views.LogoutView.as_view(), name="logout"),
    path("auth/me", views.MeView.as_view(), name="me"),
    path("auth/2fa/setup", views.TwoFactorSetupView.as_view(), name="2fa-setup"),
    path("auth/2fa/enable", views.TwoFactorEnableView.as_view(), name="2fa-enable"),
    path("auth/2fa/disable", views.TwoFactorDisableView.as_view(), name="2fa-disable"),
    path("auth/password/change", views.PasswordChangeView.as_view(), name="password-change"),
]
