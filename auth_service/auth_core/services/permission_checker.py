from auth_core.models import BusinessElement, AccessRule


class PermissionChecker:
    @staticmethod
    def check_access(
        user, element_code: str, action: str, is_owner: bool = False
    ) -> bool:
        """
        Возвращает True/False для конкретного действия пользователя.
        """
        if user.is_superuser:
            return True

        if not user.role:
            return False

        try:
            element = BusinessElement.objects.get(code=element_code)
        except BusinessElement.DoesNotExist:
            return False

        rule = AccessRule.objects.filter(role=user.role, element=element).first()
        if not rule:
            return False

        return rule.has_permission(action, is_owner=is_owner)
