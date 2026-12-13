# Khai báo hai đường dẫn DRF /auth/token/ và /auth/me/ dưới tiền tố /api/v1/.
from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from .views import MeView

urlpatterns = [
    path('token/', obtain_auth_token, name='auth-token'),
    path('me/', MeView.as_view(), name='auth-me'),
]
