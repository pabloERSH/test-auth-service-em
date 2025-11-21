from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from auth_core.permissions import IsAuthenticatedCustom, IsAdminRole
from auth_core.serializers import BusinessElementSerializer
from auth_core.models import BusinessElement
import logging


logger = logging.getLogger("auth_core")


class BusinessElementListCreateView(APIView):
    """
    GET  /api/v1/access/elements/     — список элементов
    POST /api/v1/access/elements/     — создать элемент
    """

    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

    def get(self, request):
        elements = BusinessElement.objects.all()
        serializer = BusinessElementSerializer(elements, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BusinessElementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        element = serializer.save()

        logger.info(f"{serializer.Meta.model.__name__} created id={element.id}")
        return Response(
            {
                "detail": "Элемент создан.",
                "element": BusinessElementSerializer(element).data,
            },
            status=status.HTTP_201_CREATED,
        )


class BusinessElementDetailView(APIView):
    """
    GET    /api/v1/access/elements/<id>/   — получить элемент
    PATCH  /api/v1/access/elements/<id>/   — обновить элемент
    DELETE /api/v1/access/elements/<id>/   — удалить элемент
    """

    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

    def get_object(self, id):
        return BusinessElement.objects.filter(id=id).first()

    def get(self, request, id):
        element = self.get_object(id)
        if not element:
            return Response({"detail": "Элемент не найден."}, status=404)

        return Response(BusinessElementSerializer(element).data)

    def patch(self, request, id):
        element = self.get_object(id)
        if not element:
            return Response({"detail": "Элемент не найден."}, status=404)

        serializer = BusinessElementSerializer(element, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        element = serializer.save()

        logger.info(f"{serializer.Meta.model.__name__} updated id={element.id}")
        return Response(
            {
                "detail": "Элемент обновлён.",
                "element": serializer.data,
            }
        )

    def delete(self, request, id):
        element = self.get_object(id)
        if not element:
            return Response({"detail": "Элемент не найден."}, status=404)

        logger.warning(f"BusinessElement deleted id={id}")
        element.delete()
        return Response({"detail": "Элемент удалён."}, status=204)
