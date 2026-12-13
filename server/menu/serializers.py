# Kiểm tra tên, giá, danh mục và trạng thái bán, rồi định dạng dữ liệu món cho API.
from rest_framework import serializers

from .models import Category, MenuItem


class CategorySerializer(serializers.ModelSerializer):
    """Serializer cho danh mục thực đơn."""

    class Meta:
        model = Category
        fields = ['id', 'name']


class MenuItemSerializer(serializers.ModelSerializer):
    """Serializer cho món trong thực đơn."""

    category_name = serializers.ReadOnlyField(source='category.name')

    class Meta:
        model = MenuItem
        fields = ['id', 'category', 'category_name', 'name', 'price', 'is_active']

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError('Giá món không được âm.')
        return value
