# Mô tả dữ liệu danh mục, món và trạng thái bán.
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    """Danh mục đồ uống hoặc món ăn trong thực đơn."""

    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """Món ăn hoặc thức uống thuộc một danh mục."""

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='items',
    )
    name = models.CharField(max_length=150)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        validators=[MinValueValidator(0)],
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.price})'
