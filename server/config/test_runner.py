# Tìm test trong các app kể cả khi chạy manage.py từ thư mục gốc.
from django.test.runner import DiscoverRunner


class ServerTestRunner(DiscoverRunner):
    """Mặc định chạy test của các app trong server/ khi không truyền nhãn."""

    def build_suite(self, test_labels=None, extra_tests=None, **kwargs):
        if not test_labels:
            test_labels = ['accounts', 'menu', 'sales', 'reports']
        return super().build_suite(
            test_labels,
            extra_tests=extra_tests,
            **kwargs,
        )
