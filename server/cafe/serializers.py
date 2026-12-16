from django.db import transaction
from rest_framework import serializers

from cafe.models import Category, MenuItem, Order, OrderItem, User


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=False, min_length=6
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "password",
            "first_name",
            "last_name",
            "email",
            "role",
            "is_active",
        )

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save(update_fields=["password"])
        return user


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "description", "created_at")


class MenuItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = MenuItem
        fields = (
            "id",
            "name",
            "category",
            "category_name",
            "price",
            "unit",
            "description",
            "is_available",
            "created_at",
            "updated_at",
        )


class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(
        source="menu_item.name", read_only=True
    )
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = (
            "id",
            "menu_item",
            "menu_item_name",
            "quantity",
            "unit_price",
            "subtotal",
        )
        extra_kwargs = {"unit_price": {"read_only": True}}

    def validate_menu_item(self, value):
        if not value.is_available:
            raise serializers.ValidationError("Món này đang ngừng bán.")
        return value

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Số lượng phải lớn hơn 0.")
        return value

    def get_subtotal(self, obj):
        return obj.subtotal


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    total = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(
        source="created_by.username", read_only=True
    )

    class Meta:
        model = Order
        fields = (
            "id",
            "customer_name",
            "note",
            "status",
            "created_by",
            "created_by_name",
            "created_at",
            "items",
            "total",
        )
        read_only_fields = ("created_by", "created_at")

    def get_total(self, obj):
        return obj.total

    def validate(self, attrs):
        if self.instance is None:
            if attrs.get("status", Order.Status.PENDING) != Order.Status.PENDING:
                raise serializers.ValidationError(
                    {"status": "Đơn mới phải ở trạng thái chờ xử lý."}
                )
            if not attrs.get("items"):
                raise serializers.ValidationError(
                    {"items": "Đơn hàng phải có ít nhất một món."}
                )
            return attrs

        if self.instance.status != Order.Status.PENDING:
            raise serializers.ValidationError(
                "Chỉ sửa được đơn đang chờ xử lý."
            )
        if "items" in attrs and not attrs.get("items"):
            raise serializers.ValidationError(
                {"items": "Đơn hàng phải có ít nhất một món."}
            )
        return attrs

    def _save_items(self, order, items_data):
        order.items.all().delete()
        for item in items_data:
            menu_item = item["menu_item"]
            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=item.get("quantity", 1),
                unit_price=menu_item.price,
            )

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            validated_data["created_by"] = request.user
        order = Order.objects.create(**validated_data)
        self._save_items(order, items_data)
        return order

    @transaction.atomic
    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)
        instance = super().update(instance, validated_data)
        if items_data is not None:
            self._save_items(instance, items_data)
        return instance
