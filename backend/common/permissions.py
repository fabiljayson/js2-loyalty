from rest_framework import permissions


class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)


class IsCustomer(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        profile = getattr(request.user, "customer_profile", None)
        return bool(profile and profile.status == "active")


class IsMerchantMember(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.merchant_memberships.filter(status="active").exists()


class IsMerchantAdmin(permissions.BasePermission):
    admin_roles = {"owner", "admin"}

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.merchant_memberships.filter(
            status="active", role__in=self.admin_roles
        ).exists()
