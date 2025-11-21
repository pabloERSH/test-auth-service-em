from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from auth_core.permissions import IsAuthenticatedCustom, IsAdminRole
from auth_core.serializers import AccessRuleSerializer
from auth_core.models import AccessRule
import logging


logger = logging.getLogger("auth_core")


class AccessRuleListCreateView(APIView):
    """
    GET  /api/v1/access/rules/     — список всех правил
    POST /api/v1/access/rules/     — создать новое правило
    """

    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

    def get(self, request):
        rules = AccessRule.objects.select_related("role", "element")
        serializer = AccessRuleSerializer(rules, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = AccessRuleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        rule = serializer.save()

        logger.info(f"{serializer.Meta.model.__name__} created id={rule.id}")
        return Response(
            {"detail": "Правило создано.", "rule": serializer.data},
            status=status.HTTP_201_CREATED,
        )


class AccessRuleDetailView(APIView):
    """
    GET    /api/v1/access/rules/<id>/   — получить правило
    PATCH  /api/v1/access/rules/<id>/   — обновить правило
    DELETE /api/v1/access/rules/<id>/   — удалить правило
    """

    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

    def get_object(self, id):
        return (
            AccessRule.objects.select_related("role", "element").filter(id=id).first()
        )

    def get(self, request, id):
        rule = self.get_object(id)
        if not rule:
            return Response({"detail": "Правило не найдено."}, status=404)

        return Response(AccessRuleSerializer(rule).data)

    def patch(self, request, id):
        rule = self.get_object(id)
        if not rule:
            return Response({"detail": "Правило не найдено."}, status=404)

        serializer = AccessRuleSerializer(rule, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        rule = serializer.save()

        logger.info(f"{serializer.Meta.model.__name__} updated id={rule.id}")
        return Response(
            {"detail": "Правило обновлено.", "rule": serializer.data},
        )

    def delete(self, request, id):
        rule = self.get_object(id)
        if not rule:
            return Response({"detail": "Правило не найдено."}, status=404)

        rule.delete()

        logger.warning(f"AccessRule deleted id={id}")
        return Response({"detail": "Правило удалено."}, status=204)
