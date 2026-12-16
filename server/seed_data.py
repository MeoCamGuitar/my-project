import os
import random
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
server_dir = Path(__file__).resolve().parent
load_dotenv(server_dir.parent / ".env")
load_dotenv(server_dir / ".env", override=True)

import django

django.setup()

from django.utils import timezone

from cafe.models import Category, MenuItem, Order, OrderItem, User

CATEGORIES = [
    ("Cà phê", "Cà phê pha máy và truyền thống"),
    ("Trà", "Trà trái cây, trà nguyên vị"),
    ("Trà sữa", "Trà sữa các vị"),
    ("Nước ép", "Nước ép trái cây tươi"),
    ("Bánh ngọt", "Bánh dùng kèm"),
    ("Ăn vặt", "Đồ ăn vặt"),
]

ITEMS = [
    ("Cà phê đen", "Cà phê", "25000", "ly"),
    ("Cà phê sữa", "Cà phê", "29000", "ly"),
    ("Bạc xỉu", "Cà phê", "32000", "ly"),
    ("Espresso", "Cà phê", "35000", "ly"),
    ("Trà đào cam sả", "Trà", "39000", "ly"),
    ("Trà xanh chanh", "Trà", "30000", "ly"),
    ("Trà đào", "Trà", "35000", "ly"),
    ("Trà vải lài", "Trà", "45000", "ly"),
    ("Trà nhãn sen", "Trà", "45000", "ly"),
    ("Trà lài đác thơm", "Trà", "45000", "ly"),
    ("Lục trà đào hồng macchiato", "Trà", "50000", "ly"),
    ("Trà ô long kiwi", "Trà", "35000", "ly"),
    ("Dương chi cam lộ", "Trà", "30000", "ly"),
    ("Hồng trà kem", "Trà", "30000", "ly"),
    ("Trà sữa trân châu", "Trà sữa", "35000", "ly"),
    ("Trà sữa truyền thống", "Trà sữa", "35000", "ly"),
    ("Trà sữa ô long", "Trà sữa", "40000", "ly"),
    ("Trà sữa lài", "Trà sữa", "35000", "ly"),
    ("Trà sữa đào hồng", "Trà sữa", "40000", "ly"),
    ("Trà sữa vải", "Trà sữa", "40000", "ly"),
    ("Trà sữa khoai môn", "Trà sữa", "45000", "ly"),
    ("Trà sữa trân châu đường đen", "Trà sữa", "40000", "ly"),
    ("Trà sữa 3Q", "Trà sữa", "35000", "ly"),
    ("Trà sữa bá vương", "Trà sữa", "35000", "ly"),
    ("Nước cam", "Nước ép", "35000", "ly"),
    ("Nước dưa hấu", "Nước ép", "30000", "ly"),
    ("Nước ép táo", "Nước ép", "38000", "ly"),
    ("Bánh croissant", "Bánh ngọt", "28000", "cái"),
    ("Bánh tiramisu", "Bánh ngọt", "45000", "miếng"),
    ("Bánh mì chảo", "Bánh ngọt", "40000", "phần"),
    ("Bánh tart trứng", "Bánh ngọt", "20000", "cái"),
    ("Gà rán", "Ăn vặt", "37000", "miếng"),
    ("Gà rán giòn cay", "Ăn vặt", "45000", "miếng"),
    ("Gà rán Tender", "Ăn vặt", "42000", "phần"),
    ("Gà viên", "Ăn vặt", "30000", "phần"),
    ("Khoai tây chiên", "Ăn vặt", "25000", "phần"),
    ("Khoai tây lắc phô mai", "Ăn vặt", "36000", "phần"),
    ("Khoai tây nghiền", "Ăn vặt", "13000", "phần"),
    ("Bánh khoai tây", "Ăn vặt", "28000", "phần"),
    ("Phô mai viên", "Ăn vặt", "38000", "phần"),
    ("Mực vòng", "Ăn vặt", "28000", "phần"),
    ("Burger gà", "Ăn vặt", "45000", "cái"),
    ("Súp gà", "Ăn vặt", "15000", "ly"),
    ("Súp ngô", "Ăn vặt", "25000", "ly"),
    ("Chân gà rút xương", "Ăn vặt", "25000", "gói"),
    ("Chân gà ủ vị", "Ăn vặt", "45000", "gói"),
    ("Cơm cháy chà bông", "Ăn vặt", "18000", "gói"),
    ("Cơm cháy khô gà", "Ăn vặt", "20000", "gói"),
    ("Cơm cháy nước mắm", "Ăn vặt", "18000", "gói"),
]

UNAVAILABLE_ITEMS = [
    "Trà sữa bá vương",
    "Bánh khoai tây",
    "Mực vòng",
    "Súp ngô",
    "Cơm cháy nước mắm",
]

ORDER_NOTES = ["Ít đá", "Ít đường", "Mang đi", "Không đá", "Giao nhanh"]

DEMO_USERS = [
    ("admin", "admin123", User.Role.ADMIN, "Quản", "Trị", True),
    ("staff", "staff123", User.Role.STAFF, "Nhân", "Viên", True),
    ("locked", "locked123", User.Role.STAFF, "Tài", "Khoản", False),
]


def create_orders(users):
    rng = random.Random(42)
    menu_items = list(MenuItem.objects.all())
    now = timezone.now()
    for index in range(45):
        created_at = now - timedelta(
            days=rng.randint(0, 29), hours=rng.randint(0, 10)
        )
        status = rng.choices(
            [Order.Status.PAID, Order.Status.PENDING, Order.Status.CANCELLED],
            weights=[60, 25, 15],
        )[0]
        customer_name = "" if index % 7 == 0 else f"Khách {index + 1}"
        note = ORDER_NOTES[index % len(ORDER_NOTES)] if index % 3 == 0 else ""
        creator = users["admin"] if index % 5 == 0 else users["staff"]
        order = Order.objects.create(
            customer_name=customer_name,
            note=note,
            status=status,
            created_by=creator,
        )
        for menu_item in rng.sample(menu_items, rng.randint(1, 4)):
            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=rng.randint(1, 3),
                unit_price=menu_item.price,
            )
        Order.objects.filter(pk=order.pk).update(created_at=created_at)


def seed():
    categories = {}
    for name, description in CATEGORIES:
        category, _ = Category.objects.get_or_create(
            name=name, defaults={"description": description}
        )
        categories[name] = category

    items = list(ITEMS)
    random.shuffle(items)
    for name, category_name, price, unit in items:
        MenuItem.objects.get_or_create(
            name=name,
            defaults={
                "category": categories[category_name],
                "price": price,
                "unit": unit,
            },
        )
    MenuItem.objects.filter(name__in=UNAVAILABLE_ITEMS).update(is_available=False)

    users = {}
    for username, password, role, first_name, last_name, is_active in DEMO_USERS:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "role": role,
                "first_name": first_name,
                "last_name": last_name,
                "is_active": is_active,
                "is_staff": role == User.Role.ADMIN,
                "is_superuser": role == User.Role.ADMIN,
            },
        )
        if created:
            user.set_password(password)
            user.save()
        users[username] = user

    if not Order.objects.exists():
        create_orders(users)

    print(
        f"Seed xong: {Category.objects.count()} danh mục, "
        f"{MenuItem.objects.count()} món, "
        f"{Order.objects.count()} đơn hàng."
    )
    print(
        "Tài khoản demo: admin/admin123 (admin), "
        "staff/staff123 (staff), locked/locked123 (bị khoá)."
    )


if __name__ == "__main__":
    seed()
