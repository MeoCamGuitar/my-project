from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from cafe.views import (
    CategoryViewSet,
    LoginView,
    MeView,
    MenuItemViewSet,
    OrderViewSet,
    RevenueByCategoryView,
    ReportExportView,
    RevenueByDayView,
    SummaryView,
    TopItemsView,
    UserViewSet,
)

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("categories", CategoryViewSet, basename="category")
router.register("items", MenuItemViewSet, basename="item")
router.register("orders", OrderViewSet, basename="order")

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/me/", MeView.as_view(), name="me"),
    path("reports/summary/", SummaryView.as_view(), name="report-summary"),
    path(
        "reports/revenue-by-day/",
        RevenueByDayView.as_view(),
        name="report-revenue-by-day",
    ),
    path("reports/top-items/", TopItemsView.as_view(), name="report-top-items"),
    path(
        "reports/by-category/",
        RevenueByCategoryView.as_view(),
        name="report-by-category",
    ),
    path(
        "reports/export/",
        ReportExportView.as_view(),
        name="report-export",
    ),
    path("", include(router.urls)),
]
