from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import NotAuthenticated
from auth_core.serializers import (
    UserRegistrationSerializer,
    LoginSerializer,
    UserSerializer,
    UserUpdateSerializer,
    SoftDeleteSerializer,
)
from auth_core.permissions import IsAuthenticatedCustom
from auth_core.models import Session
import logging


logger = logging.getLogger("auth_core")


class RegisterView(APIView):
    """
    POST /api/v1/auth/register/
    """

    def post(self, request):
        logger.info(f"Register attempt email={request.data.get('email')}")
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        logger.info(f"User registered: {user.email}")
        return Response(
            {"detail": "Регистрация успешна", "user": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """
    POST /api/v1/auth/login/
    """

    def post(self, request):
        email = request.data.get("email")
        logger.info(f"Login attempt email={email}")

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        raw_token, session = Session.objects.create_session(user)

        response_data = {
            "detail": "Авторизация успешна",
            "token": raw_token,
        }

        response = Response(response_data, status=status.HTTP_200_OK)

        response.set_cookie(
            key="sessionid",
            value=raw_token,
            httponly=True,
            secure=False,  # True если HTTPS
            samesite="Lax",
        )

        logger.info(f"Login success user email={email}")
        return response


class LogoutView(APIView):
    """
    POST /api/v1/auth/logout/
    """

    permission_classes = [IsAuthenticatedCustom]

    def post(self, request):
        session = getattr(request, "session_instance", None)
        if not session:
            raise NotAuthenticated("Сессия не найдена.")

        session.deactivate()

        logger.info(f"Logout success user email={request.user.email}")
        response = Response({"detail": "Вы успешно вышли из системы."})
        response.delete_cookie("sessionid")
        return response


class ProfileView(APIView):
    """
    GET    /api/v1/auth/profile/   - получить профиль
    PATCH  /api/v1/auth/profile/   - обновить профиль
    DELETE /api/v1/auth/profile/   - мягко удалить пользователя
    """

    permission_classes = [IsAuthenticatedCustom]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserUpdateSerializer(
            instance=request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        update = serializer.save()

        logger.info(f"Profile update success user email={update.email}")
        return Response(
            {
                "detail": "Профиль обновлён.",
                "user": UserSerializer(request.user).data,
            }
        )

    def delete(self, request):
        serializer = SoftDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.soft_delete()

        session = getattr(request, "session_instance", None)
        if session:
            session.deactivate()

        logger.warning(f"Profile soft delete success user email={user.email}")
        response = Response({"detail": "Аккаунт помечен как удалён."})
        response.delete_cookie("sessionid")
        return response
