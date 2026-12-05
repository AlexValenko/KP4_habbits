from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Проверяет, является ли пользователь владельцем."""

    def has_object_permission(self, request, view, obj):
        if obj.owner == request.user:
            return True
        return False


class IsOwnProfile(BasePermission):
    """Разрешает пользователю редактировать свой профиль."""

    def has_object_permission(self, request, view, obj):
        return obj.pk == request.user.pk
