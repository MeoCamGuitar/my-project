# Kiểm tra quyền DRF theo nhóm Quản lý và Nhân viên.
from rest_framework.permissions import SAFE_METHODS, BasePermission

MANAGER_GROUP = 'Quản lý'
EMPLOYEE_GROUP = 'Nhân viên'


def has_group(user, group_name):
    """Trả về True nếu tài khoản thuộc nhóm hoặc là superuser."""
    return bool(
        user
        and user.is_authenticated
        and (user.is_superuser or user.groups.filter(name=group_name).exists())
    )


class IsManager(BasePermission):
    """Chỉ cho phép quản lý hoặc superuser."""

    message = 'Chỉ quản lý được thực hiện thao tác này.'

    def has_permission(self, request, view):
        return has_group(request.user, MANAGER_GROUP)


class MenuPermission(BasePermission):
    """Cho phép đọc thực đơn, chỉ quản lý được ghi."""

    message = 'Chỉ quản lý được thêm, sửa hoặc xóa thực đơn.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return has_group(request.user, MANAGER_GROUP)
