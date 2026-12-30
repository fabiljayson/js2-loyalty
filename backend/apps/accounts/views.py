from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.accounts import two_factor
from apps.accounts.models import RecoveryCode, TwoFactorDevice
from apps.accounts.serializers import (
    LoginSerializer,
    PasswordChangeSerializer,
    RegisterSerializer,
    UserSerializer,
)
from apps.audit.services import log_action


class CustomerRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        log_action(
            request=request,
            action="auth.register",
            entity_type="user",
            entity_id=user.id,
            actor_user=user,
            actor_type="user",
        )
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            request,
            username=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        if user is None or not user.is_active:
            log_action(
                request=request,
                action="auth.login_failed",
                entity_type="user",
                metadata={"email": serializer.validated_data["email"]},
            )
            return Response(
                {
                    "error": {
                        "code": "INVALID_CREDENTIALS",
                        "message": "Invalid email or password.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        login(request, user)
        log_action(
            request=request,
            action="auth.login_success",
            entity_type="user",
            entity_id=user.id,
            actor_user=user,
            actor_type="user",
        )
        return Response(UserSerializer(user).data)


class LogoutView(APIView):
    def post(self, request):
        user = request.user
        logout(request)
        log_action(
            request=request,
            action="auth.logout",
            entity_type="user",
            entity_id=user.id,
            actor_user=user,
            actor_type="user",
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class TwoFactorSetupView(APIView):
    def post(self, request):
        secret = two_factor.new_secret()
        TwoFactorDevice.objects.update_or_create(
            user=request.user,
            defaults={"secret_encrypted": two_factor.encrypt_secret(secret), "confirmed": False},
        )
        return Response(
            {
                "secret": secret,
                "provisioning_uri": two_factor.provisioning_uri(secret, request.user.email),
            }
        )


class TwoFactorEnableView(APIView):
    def post(self, request):
        device = getattr(request.user, "two_factor_device", None)
        if device is None:
            return Response(
                {"error": {"code": "NOT_FOUND", "message": "Run 2FA setup first.", "details": {}}},
                status=status.HTTP_404_NOT_FOUND,
            )
        secret = two_factor.decrypt_secret(device.secret_encrypted)
        if not two_factor.verify_totp(secret, request.data.get("code", "")):
            return Response(
                {
                    "error": {
                        "code": "INVALID_CODE",
                        "message": "Invalid authenticator code.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        device.confirmed = True
        device.save(update_fields=["confirmed", "updated_at"])
        RecoveryCode.objects.filter(user=request.user).delete()
        raw_codes = two_factor.generate_recovery_codes()
        for code in raw_codes:
            RecoveryCode.objects.create(
                user=request.user, code_hash=two_factor.hash_recovery_code(code)
            )
        log_action(
            request=request,
            action="auth.2fa_enabled",
            entity_type="user",
            entity_id=request.user.id,
            actor_user=request.user,
            actor_type="user",
        )
        return Response({"recovery_codes": raw_codes})


class TwoFactorDisableView(APIView):
    def post(self, request):
        device = getattr(request.user, "two_factor_device", None)
        if device is None or not device.confirmed:
            return Response(
                {"error": {"code": "NOT_FOUND", "message": "2FA is not enabled.", "details": {}}},
                status=status.HTTP_404_NOT_FOUND,
            )
        if not request.user.check_password(request.data.get("password", "")):
            return Response(
                {
                    "error": {
                        "code": "INVALID_PASSWORD",
                        "message": "Invalid password.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        secret = two_factor.decrypt_secret(device.secret_encrypted)
        if not two_factor.verify_totp(secret, request.data.get("code", "")):
            return Response(
                {
                    "error": {
                        "code": "INVALID_CODE",
                        "message": "Invalid authenticator code.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        device.delete()
        RecoveryCode.objects.filter(user=request.user).delete()
        log_action(
            request=request,
            action="auth.2fa_disabled",
            entity_type="user",
            entity_id=request.user.id,
            actor_user=request.user,
            actor_type="user",
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordChangeView(APIView):
    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {
                    "error": {
                        "code": "INVALID_PASSWORD",
                        "message": "Current password is incorrect.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            validate_password(serializer.validated_data["new_password"], user=request.user)
        except DjangoValidationError as exc:
            return Response(
                {
                    "error": {
                        "code": "INVALID_PASSWORD",
                        "message": "; ".join(exc.messages),
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        log_action(
            request=request,
            action="auth.password_changed",
            entity_type="user",
            entity_id=request.user.id,
            actor_user=request.user,
            actor_type="user",
        )
        return Response(UserSerializer(request.user).data)
