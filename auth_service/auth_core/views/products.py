from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from auth_core.models import Product
from auth_core.serializers import ProductSerializer
from auth_core.permissions import IsAuthenticatedCustom, HasAccessPermission
from django.shortcuts import get_object_or_404
import logging

logger = logging.getLogger("auth_core")


class ProductListCreateView(APIView):
    """
    GET  /api/v1/products/  — список товаров
    POST /api/v1/products/  — создание товара
    """

    permission_classes = [IsAuthenticatedCustom]

    def get(self, request):
        # Если у роли есть read_all_permission, то показать все
        # Иначе показать только свои
        rules = request.user.role.access_rules.filter(element__code="products").first()
        read_all = rules.read_all_permission if rules else False

        qs = (
            Product.objects.all()
            if read_all
            else Product.objects.filter(owner=request.user)
        )

        serializer = ProductSerializer(qs, many=True)
        return Response(serializer.data)

    def post(self, request):
        HasAccessPermission("products", "create").has_permission(request, self)

        serializer = ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save(owner=request.user)

        logger.info(f"Product created id={obj.id}")

        return Response(ProductSerializer(obj).data, status=status.HTTP_201_CREATED)


class ProductDetailView(APIView):
    """
    GET    /api/v1/products/<id>/   — получить товар
    PATCH  /api/v1/products/<id>/   — обновить товар (если есть права)
    DELETE /api/v1/products/<id>/   — удалить товар
    """

    permission_classes = [IsAuthenticatedCustom]

    def get(self, request, id):
        obj = get_object_or_404(Product, pk=id)

        perm = HasAccessPermission("products", "read", owner_field="owner")
        perm.has_object_permission(request, self, obj)

        serializer = ProductSerializer(obj)
        return Response(serializer.data)

    def patch(self, request, id):
        obj = get_object_or_404(Product, pk=id)

        perm = HasAccessPermission("products", "update", owner_field="owner")
        perm.has_object_permission(request, self, obj)

        serializer = ProductSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_obj = serializer.save()

        logger.info(f"Product updated id={updated_obj.id}")

        return Response(serializer.data)

    def delete(self, request, id):
        obj = get_object_or_404(Product, pk=id)

        perm = HasAccessPermission("products", "delete", owner_field="owner")
        perm.has_object_permission(request, self, obj)

        obj_id = obj.id
        obj.delete()

        logger.info(f"Product deleted id={obj_id}")

        return Response(status=status.HTTP_204_NO_CONTENT)
