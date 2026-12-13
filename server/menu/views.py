# Dùng ViewSet DRF cho danh mục, CRUD món, tìm kiếm và lọc thực đơn.
from rest_framework import viewsets

from accounts.permissions import MenuPermission

from .models import Category, MenuItem
from .serializers import CategorySerializer, MenuItemSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet CRUD cho danh mục thực đơn."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [MenuPermission]


class MenuItemViewSet(viewsets.ModelViewSet):
    """ViewSet CRUD, tìm kiếm và lọc món trong thực đơn."""

    serializer_class = MenuItemSerializer
    permission_classes = [MenuPermission]

    def get_queryset(self):
        queryset = MenuItem.objects.select_related('category').all()
        search = self.request.query_params.get('search')
        category_id = self.request.query_params.get('category')
        is_active = self.request.query_params.get('is_active')

        if search:
            queryset = queryset.filter(name__icontains=search.strip())
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        return queryset
