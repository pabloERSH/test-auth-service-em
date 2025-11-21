from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from auth_core.permissions import IsAuthenticatedCustom, IsAdminRole
from auth_core.serializers import RoleSerializer
from auth_core.models import Role
import logging


logger = logging.getLogger("auth_core")


class RoleListCreateView(APIView):
    """
    GET  /api/v1/access/roles/     — список ролей
    POST /api/v1/access/roles/     — создание роли
    """

    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

    def get(self, request):
        roles = Role.objects.all()
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = RoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        role = serializer.save()

        logger.info(f"{serializer.Meta.model.__name__} created id={role.id}")
        return Response(
            {
                "detail": "Роль создана.",
                "role": RoleSerializer(role).data,
            },
            status=status.HTTP_201_CREATED,
        )


class RoleDetailView(APIView):
    """
    GET    /api/v1/access/roles/<id>/   — получить роль
    PATCH  /api/v1/access/roles/<id>/   — обновить
    DELETE /api/v1/access/roles/<id>/   — удалить
    """

    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

    def get_object(self, id):
        return Role.objects.filter(id=id).first()

    def get(self, request, id):
        role = self.get_object(id)
        if not role:
            return Response({"detail": "Роль не найдена."}, status=404)

        return Response(RoleSerializer(role).data)

    def patch(self, request, id):
        role = self.get_object(id)
        if not role:
            return Response({"detail": "Роль не найдена."}, status=404)

        serializer = RoleSerializer(role, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        role = serializer.save()

        logger.info(f"{serializer.Meta.model.__name__} updated id={role.id}")
        return Response(
            {
                "detail": "Роль обновлена.",
                "role": serializer.data,
            }
        )

    def delete(self, request, id):
        role = self.get_object(id)
        if not role:
            return Response({"detail": "Роль не найдена."}, status=404)

        role.delete()

        logger.warning(f"Role deleted id={id}")
        return Response({"detail": "Роль удалена."}, status=204)
