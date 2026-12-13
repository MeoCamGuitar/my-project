# Gắn API DRF dưới /api/v1/ và gắn trang quản lý Django dưới /manager/.
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('accounts.urls')),
    path('api/v1/menu/', include('menu.urls')),
]
