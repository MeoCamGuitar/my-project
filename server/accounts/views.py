# Xử lý yêu cầu cấp token DRF và trả tài khoản hiện tại cùng vai trò.
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


class MeView(APIView):
    """Trả về thông tin tài khoản đang đăng nhập và danh sách vai trò."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        roles = list(request.user.groups.values_list('name', flat=True))
        return Response({
            'id': request.user.id,
            'username': request.user.username,
            'is_superuser': request.user.is_superuser,
            'roles': roles,
        })
