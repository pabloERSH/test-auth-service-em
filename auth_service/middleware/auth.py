from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser
from auth_core.models import Session
from typing import Optional
from django.conf import settings


class AuthMiddleware(MiddlewareMixin):
    """
    Кастомная аутентификация на основе пользовательских сессий.
    Определяет request.user по session token из Cookie или Authorization Bearer.
    """

    COOKIE_NAME = getattr(settings, "AUTH_SESSION_COOKIE", "sessionid")
    AUTH_HEADER = "HTTP_AUTHORIZATION"

    def _get_token(self, request) -> Optional[str]:
        """
        Извлекает токен:
        1) Authorization: Bearer <token>
        2) Cookie: sessionid=<token>
        Возвращает None, если не найден.
        """
        # Проверяем Authorization header
        auth_header = request.META.get(self.AUTH_HEADER, "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:].strip()
            if token:
                return token

        # Проверяем Cookie
        token = request.COOKIES.get(self.COOKIE_NAME)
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
