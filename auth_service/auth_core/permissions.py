from rest_framework.permissions import BasePermission
from rest_framework.exceptions import NotAuthenticated


class IsAuthenticatedCustom(BasePermission):
    def has_permission(self, request, view) -> bool:
        user = request.user # добавлено через AuthMiddleware

        if not user or user.is_anonymous:
            raise NotAuthenticated("Пользователь не аутентифицирован.")
        
        if not user.is_active:
            raise NotAuthenticated("Пользователь деактивирован.")

        return True
    