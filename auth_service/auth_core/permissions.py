from rest_framework.permissions import BasePermission
from rest_framework.exceptions import NotAuthenticated
from rest_framework.exceptions import PermissionDenied
from auth_core.services.permission_checker import PermissionChecker
import logging


logger = logging.getLogger("auth_core")


class IsAuthenticatedCustom(BasePermission):
    def has_permission(self, request, view) -> bool:
        user = request.user  # добавлено через AuthMiddleware

        if not user or user.is_anonymous:
            raise NotAuthenticated("Пользователь не аутентифицирован.")

        if not user.is_active:
            raise NotAuthenticated("Пользователь деактивирован.")

        return True


class HasAccessPermission(BasePermission):
    """
    Универсальная проверка прав доступа.
    Использование:
        permission_classes = [IsAuthenticatedCustom, HasAccessPermission("users", "read")]
    """

    def __init__(self, element_code: str, action: str, owner_field: str = None):
        self.element_code = element_code
        self.action = action
        self.owner_field = owner_field

    def has_object_permission(self, request, view, obj) -> bool:
        """
        Проверка прав на конкретный объект (update/delete/read).
        Например, разрешить update только если obj.user_id == request.user.id.
        """

        is_owner = False
        if self.owner_field:
            owner_value = getattr(obj, self.owner_field, None)
            is_owner = owner_value == request.user

        allowed = PermissionChecker.check_access(
            request.user,
            self.element_code,
            self.action,
            is_owner=is_owner,
        )

        if not allowed:
            raise PermissionDenied("У вас нет прав на выполнение этой операции.")

        return True

    def has_permission(self, request, view) -> bool:
        """
        Для методов без объекта (например, GET list или POST create)
        """
        logger.debug(
            f"Has permission check: user={request.user.email} element={self.element_code} action={self.action}"
        )

        allowed = PermissionChecker.check_access(
            request.user,
            self.element_code,
            self.action,
            is_owner=False,
        )

        if not allowed:
            raise PermissionDenied("У вас нет прав на доступ к этому ресурсу.")

        return True


class IsAdminRole(BasePermission):
    """
    Разрешает доступ только пользователям с ролью 'admin'.
    """

    def has_permission(self, request, view):
        user = request.user

        if user.is_anonymous or not user.is_active:
            return False

        if not user.role:
            return False

        if user.role.name != "admin":
            raise PermissionDenied("Доступ запрещён. Требуется роль администратора.")

        return True
