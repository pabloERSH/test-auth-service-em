from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser
from auth_core.models import Session
from typing import Optional


class AuthMiddleware(MiddlewareMixin):
    """
    Кастомная аутентификация на основе пользовательских сессий.
    Определяет request.user по session token из Cookie или Authorization Bearer.
    """

    def _get_token(self, request) -> Optional[str]:
        """
        Извлекает токен:
        1) Authorization: Bearer <token>
        2) Cookie: sessionid=<token>
        Возвращает None, если не найден.
        """
        # Проверяем Authorization header
        auth_header = request.headers.get("Authorization")
        if auth_header:
            prefix, token = auth_header.split()
            if prefix.lower() == "bearer":
                return token

        # Проверяем Cookie
        token = request.COOKIES.get("sessionid")
        if token:
            return token

        return None
    
    def process_request(self, request) -> None:
        request.user = AnonymousUser()
        token = self._get_token(request)

        if not token:
            return 

        session = Session.objects.validate_token(token)

        if session is None:
            return 

        request.user = session.user
        request.session_instance = session
