from django.contrib.auth import authenticate, login, logout
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.accounts.serializers import LoginSerializer, RegisterSerializer, UserSerializer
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
