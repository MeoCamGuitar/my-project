from io import BytesIO

from django.contrib.auth import authenticate
from django.http import HttpResponse, JsonResponse
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from cafe.models import Category, MenuItem, Order, User
from cafe.permissions import IsAdmin, IsAdminOrReadOnly
from cafe.exports import build_report_workbook
from cafe.serializers import (
    CategorySerializer,
    LoginSerializer,
    MenuItemSerializer,
    OrderSerializer,
    UserSerializer,
)
from cafe.services import (
    get_revenue_by_category,
    get_revenue_by_day,
    get_summary,
    get_top_items,
    parse_date_range,
)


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
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]
    ordering_fields = ["id", "name", "created_at"]


class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.select_related("category")
    serializer_class = MenuItemSerializer
    permission_classes = [IsAdminOrReadOnly]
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
    permission_classes = [IsAuthenticated]
    search_fields = ["customer_name", "note"]
    ordering_fields = ["id", "created_at", "status"]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_authenticated and not user.is_admin_role:
            queryset = queryset.filter(created_by=user)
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


class SummaryView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        date_from, date_to = parse_date_range(request.query_params)
        return Response(get_summary(date_from, date_to))


class RevenueByDayView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        date_from, date_to = parse_date_range(request.query_params)
        return Response(
            {
                "from": date_from.isoformat(),
                "to": date_to.isoformat(),
                "results": get_revenue_by_day(date_from, date_to),
            }
        )


class TopItemsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        date_from, date_to = parse_date_range(request.query_params)
        try:
            limit = max(1, min(int(request.query_params.get("limit", 5)), 50))
        except (TypeError, ValueError):
            limit = 5
        return Response(get_top_items(date_from, date_to, limit))


class RevenueByCategoryView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        date_from, date_to = parse_date_range(request.query_params)
        return Response(get_revenue_by_category(date_from, date_to))


class ReportExportView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        date_from, date_to = parse_date_range(request.query_params)
        workbook = build_report_workbook(date_from, date_to)
        buffer = BytesIO()
        workbook.save(buffer)
        filename = (
            f"bao-cao-{date_from:%Y%m%d}-{date_to:%Y%m%d}.xlsx"
        )
        response = HttpResponse(
            buffer.getvalue(),
            content_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
        )
        response["Content-Disposition"] = (
            f'attachment; filename="{filename}"'
        )
        return response
