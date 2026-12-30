from rest_framework import serializers

from apps.accounts.models import User
from apps.customers.models import CustomerProfile


class UserSerializer(serializers.ModelSerializer):
    has_2fa = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone",
            "is_superuser",
            "has_2fa",
            "date_joined",
        ]
        read_only_fields = ["id", "email", "is_superuser", "date_joined"]

    def get_has_2fa(self, obj):
        device = getattr(obj, "two_factor_device", None)
        return device is not None and device.confirmed


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=12)

    class Meta:
        model = User
        fields = ["email", "password", "first_name", "last_name", "phone"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        display_name = " ".join(part for part in [user.first_name, user.last_name] if part).strip()
        CustomerProfile.objects.create(user=user, display_name=display_name or user.email)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=12)
