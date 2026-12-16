from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import authenticate
from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from cafe.models import Category, MenuItem, Order, OrderItem, User
from cafe.serializers import (
    CategorySerializer,
    LoginSerializer,
    MenuItemSerializer,
    OrderSerializer,
    UserSerializer,
)


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_admin_role)


def health(request):
    return JsonResponse({"status": "ok"})


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            request,
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        if user is None or not user.is_active:
            return Response(
                {"detail": "Sai tên đăng nhập hoặc mật khẩu."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "username": user.get_username(),
                "full_name": user.get_full_name(),
                "role": user.effective_role,
            }
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]
    search_fields = ["username", "first_name", "last_name", "email"]
    ordering_fields = ["id", "username", "role"]

    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.query_params.get("role")
        if role:
            queryset = queryset.filter(role=role)
        is_active = self.request.query_params.get("is_active")
        if is_active:
            queryset = queryset.filter(is_active=is_active.lower() in {"true", "1"})
        return queryset


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    search_fields = ["name"]
    ordering_fields = ["id", "name", "created_at"]


class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.select_related("category")
    serializer_class = MenuItemSerializer
    search_fields = ["name", "description"]
    ordering_fields = ["id", "name", "price", "created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category_id=category)
        is_available = self.request.query_params.get("is_available")
        if is_available:
            queryset = queryset.filter(is_available=is_available.lower() in {"true", "1"})
        return queryset


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.select_related("created_by").prefetch_related(
        "items__menu_item"
    )
    serializer_class = OrderSerializer
    search_fields = ["customer_name", "note"]
    ordering_fields = ["id", "created_at", "status"]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_value = self.request.query_params.get("status")
        if status_value:
            queryset = queryset.filter(status=status_value)
        return queryset

    def destroy(self, request, *args, **kwargs):
        order = self.get_object()
        if order.status != Order.Status.PENDING:
            return Response(
                {"detail": "Chỉ xoá được đơn đang chờ xử lý."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)


def revenue_sum():
    return Sum(
        ExpressionWrapper(
            F("quantity") * F("unit_price"),
            output_field=DecimalField(max_digits=14, decimal_places=2),
        )
    )


def paid_items():
    return OrderItem.objects.filter(order__status=Order.Status.PAID)


def parse_date(value, default):
    if not value:
        return default
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return default


def parse_date_range(request):
    today = date.today()
    date_from = parse_date(
        request.query_params.get("from"), today - timedelta(days=29)
    )
    date_to = parse_date(request.query_params.get("to"), today)
    return date_from, date_to


class SummaryView(APIView):
    def get(self, request):
        totals = paid_items().aggregate(
            total_revenue=revenue_sum(),
            total_items_sold=Sum("quantity"),
        )
        return Response(
            {
                "total_revenue": totals["total_revenue"] or Decimal("0.00"),
                "total_orders": Order.objects.filter(
                    status=Order.Status.PAID
                ).count(),
                "total_items_sold": totals["total_items_sold"] or 0,
                "menu_items_count": MenuItem.objects.count(),
            }
        )


class RevenueByDayView(APIView):
    def get(self, request):
        date_from, date_to = parse_date_range(request)
        rows = (
            paid_items().filter(
                order__created_at__date__range=(date_from, date_to)
            )
            .annotate(day=TruncDate("order__created_at"))
            .values("day")
            .annotate(
                revenue=revenue_sum(),
                orders=Count("order", distinct=True),
            )
            .order_by("day")
        )
        return Response(
            {
                "from": date_from.isoformat(),
                "to": date_to.isoformat(),
                "results": [
                    {
                        "date": row["day"].isoformat(),
                        "revenue": row["revenue"] or Decimal("0.00"),
                        "orders": row["orders"],
                    }
                    for row in rows
                ],
            }
        )


class TopItemsView(APIView):
    def get(self, request):
        try:
            limit = max(1, min(int(request.query_params.get("limit", 5)), 50))
        except (TypeError, ValueError):
            limit = 5
        rows = (
            paid_items().values("menu_item_id", "menu_item__name")
            .annotate(total_quantity=Sum("quantity"), revenue=revenue_sum())
            .order_by("-total_quantity")[:limit]
        )
        return Response(
            [
                {
                    "menu_item_id": row["menu_item_id"],
                    "name": row["menu_item__name"],
                    "quantity": row["total_quantity"],
                    "revenue": row["revenue"] or Decimal("0.00"),
                }
                for row in rows
            ]
        )


class RevenueByCategoryView(APIView):
    def get(self, request):
        rows = (
            paid_items().values("menu_item__category__name")
            .annotate(total_quantity=Sum("quantity"), revenue=revenue_sum())
            .order_by("-revenue")
        )
        return Response(
            [
                {
                    "category": row["menu_item__category__name"],
                    "quantity": row["total_quantity"],
                    "revenue": row["revenue"] or Decimal("0.00"),
                }
                for row in rows
            ]
        )
