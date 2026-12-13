# Tạo tài khoản và thực đơn mẫu để chạy thử trên SQLite hoặc MySQL.
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from menu.models import Category, MenuItem

DEMO_USERS = [
    ('manager', 'manager123', 'Quản lý'),
    ('employee', 'employee123', 'Nhân viên'),
]

DEMO_MENU = {
    'Đồ uống': [
        ('Cà phê đen', 25000),
        ('Cà phê sữa', 30000),
        ('Trà đào', 35000),
    ],
    'Bánh': [
        ('Bánh mì', 25000),
        ('Bánh ngọt', 30000),
    ],
}


class Command(BaseCommand):
    """Nạp tài khoản, nhóm vai trò và món mẫu một cách lặp lại được."""

    help = 'Tạo tài khoản và dữ liệu thực đơn mẫu trên database hiện tại.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset-passwords',
            action='store_true',
            help='Đặt lại mật khẩu của tài khoản mẫu đã tồn tại.',
        )

    def handle(self, *args, **options):
        for username, password, role in DEMO_USERS:
            group, _ = Group.objects.get_or_create(name=role)
            user, created = User.objects.get_or_create(username=username)
            if created or options['reset_passwords']:
                user.set_password(password)
                user.save()
            user.groups.add(group)
            action = 'Đã tạo' if created else 'Đã có'
            self.stdout.write(f'{action} tài khoản {username} ({role}).')

        for category_name, items in DEMO_MENU.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for name, price in items:
                _, created = MenuItem.objects.get_or_create(
                    category=category,
                    name=name,
                    defaults={'price': price},
                )
                if created:
                    self.stdout.write(f'Đã thêm món {name} ({price}).')

        self.stdout.write(self.style.SUCCESS('Dữ liệu mẫu đã sẵn sàng.'))
