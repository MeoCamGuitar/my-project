import argparse
import os
import random
from collections import Counter
from datetime import datetime, time, timedelta
from itertools import product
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

ORDER_COUNT = 300
ORDER_DAYS = 90
RECENT_ORDER_DAYS = 30
PENDING_DAYS = 10
CANCELLED_DAYS = 30
RANDOM_SEED = 42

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

ORDER_NOTES = [
    "Ít đá",
    "Ít đường",
    "Không đá",
    "Không ngọt",
    "Mang đi",
    "Uống tại quán",
    "Giao nhanh",
    "Thêm sữa",
    "Ít cà phê",
    "Nhiều đá",
    "Không đường",
    "Cho thêm ống hút",
    "Đóng gói riêng",
    "Giao trước 9h",
    "Gọi trước khi giao",
]

CUSTOMER_FAMILY_NAMES = [
    "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
    "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý", "Đinh", "Trương",
    "Cao", "Mai", "Lâm", "Tạ", "Thái", "La", "Kiều", "Tôn",
]

CUSTOMER_MIDDLE_NAMES = [
    "Văn", "Thị", "Minh", "Ngọc", "Thanh", "Quốc", "Bảo", "Gia", "Hoàng",
    "Thu", "Anh", "Đức", "Hải", "Khánh", "Phương", "Trọng", "Thành",
    "Nhật", "Mỹ", "Kim", "Hồng", "Tuấn", "Tâm", "Diệu", "Hạnh", "Bích",
    "Xuân", "Công", "Trung", "Duy",
]

CUSTOMER_GIVEN_NAMES = [
    "An", "Anh", "Bảo", "Bình", "Châu", "Chi", "Dũng", "Duy", "Đạt",
    "Giang", "Hà", "Hải", "Hạnh", "Hiếu", "Hoa", "Hoàng", "Hùng", "Hương",
    "Khang", "Khoa", "Khôi", "Lan", "Linh", "Long", "Mai", "Minh", "My",
    "Nam", "Ngân", "Nghĩa", "Ngọc", "Nhi", "Như", "Nhung", "Phong", "Phúc",
    "Phương", "Quân", "Quang", "Quỳnh", "Sang", "Sơn", "Tâm", "Tân", "Thảo",
    "Thắng", "Thiện", "Thư", "Thương", "Tiến", "Toàn", "Trang", "Trâm",
    "Trung", "Tuấn", "Tùng", "Uyên", "Vân", "Việt", "Vy", "Xuân", "Yến",
]

BUSY_HOUR_WEIGHTS = {
    7: 3,
    8: 4,
    9: 8,
    10: 10,
    11: 9,
    12: 8,
    13: 10,
    14: 8,
    15: 9,
    16: 7,
    17: 8,
    18: 7,
    19: 7,
    20: 6,
    21: 4,
}

DEMO_USERS = [
    ("admin", "admin123", User.Role.ADMIN, "Nguyễn Minh Anh", "", True),
    ("staff", "staff123", User.Role.STAFF, "Trần Thu Hà", "", True),
    ("staff2", "staff123", User.Role.STAFF, "Lê Quốc Bảo", "", True),
    ("staff3", "staff123", User.Role.STAFF, "Phạm Ngọc Mai", "", True),
    ("locked", "locked123", User.Role.STAFF, "Đỗ Văn Hùng", "", False),
]


def _daily_counts():
    days = [
        ORDER_DAYS - 1 - (index * ORDER_DAYS // ORDER_COUNT)
        for index in range(ORDER_COUNT)
    ]
    counts = Counter(days)
    if len(counts) != ORDER_DAYS or min(counts.values()) < 2:
        raise ValueError("Cần ít nhất 2 đơn mỗi ngày cho lịch seed hiện tại.")
    return counts


def _build_status_plan(daily_counts, rng):
    pending_days = set(range(PENDING_DAYS))
    cancelled_days = set(
        rng.sample(
            range(PENDING_DAYS, ORDER_DAYS),
            CANCELLED_DAYS,
        )
    )
    status_plan = {}
    for days_ago, count in daily_counts.items():
        statuses = [Order.Status.PAID] * count
        if days_ago in pending_days:
            statuses[-1] = Order.Status.PENDING
        elif days_ago in cancelled_days:
            statuses[-1] = Order.Status.CANCELLED
        status_plan[days_ago] = statuses
    return status_plan


def _order_times(rng, day, days_ago, count, now, tz):
    if days_ago == 0:
        day_start = timezone.make_aware(datetime.combine(day, time.min), tz)
        opening = timezone.make_aware(
            datetime.combine(day, time(hour=7)), tz
        )
        start = opening if opening < now else day_start
        span_seconds = int((now - start).total_seconds())
        if span_seconds < count + 1:
            return sorted(
                max(day_start, now - timedelta(seconds=index))
                for index in range(count)
            )
        return sorted(
            start
            + timedelta(
                seconds=int(span_seconds * (index + 1) / (count + 1))
            )
            for index in range(count)
        )

    hours = rng.choices(
        list(BUSY_HOUR_WEIGHTS),
        weights=list(BUSY_HOUR_WEIGHTS.values()),
        k=count,
    )
    return sorted(
        timezone.make_aware(
            datetime.combine(
                day, time(hour, rng.randrange(60), rng.randrange(60))
            ),
            tz,
        )
        for hour in hours
    )


def _build_order_specs(rng, now, daily_counts, status_plan):
    today = now.date()
    tz = timezone.get_current_timezone()
    specs = []
    for days_ago in range(ORDER_DAYS - 1, -1, -1):
        day = today - timedelta(days=days_ago)
        times = _order_times(
            rng,
            day,
            days_ago,
            daily_counts[days_ago],
            now,
            tz,
        )
        for moment, status in zip(
            times, status_plan[days_ago]
        ):
            specs.append(
                {
                    "days_ago": days_ago,
                    "created_at": moment,
                    "status": status,
                }
            )
    return specs


def _customer_names(rng):
    all_names = [
        " ".join(parts)
        for parts in product(
            CUSTOMER_FAMILY_NAMES,
            CUSTOMER_MIDDLE_NAMES,
            CUSTOMER_GIVEN_NAMES,
        )
    ]
    return rng.sample(all_names, ORDER_COUNT)


def _assign_creators(rng, specs, users):
    active_pool = [
        users[username] for username in ("admin", "staff", "staff2", "staff3")
    ]
    active_weights = [10, 30, 30, 30]
    all_pool = active_pool + [users["locked"]]
    all_weights = [10, 25, 25, 25, 15]
    for index, spec in enumerate(specs):
        if index < len(all_pool):
            spec["created_by"] = all_pool[index]
        elif spec["days_ago"] >= RECENT_ORDER_DAYS:
            spec["created_by"] = rng.choices(
                all_pool, weights=all_weights, k=1
            )[0]
        else:
            spec["created_by"] = rng.choices(
                active_pool, weights=active_weights, k=1
            )[0]


def _build_item_plan(rng, specs, menu_items):
    item_by_id = {item.id: item for item in menu_items}
    all_item_ids = [item.id for item in menu_items]
    rng.shuffle(all_item_ids)
    available_ids = [item.id for item in menu_items if item.is_available]
    plan = []
    for index, spec in enumerate(specs):
        item_count = rng.choices(
            [1, 2, 3, 4, 5], weights=[25, 30, 25, 15, 5], k=1
        )[0]
        required = all_item_ids[index] if index < len(all_item_ids) else None
        picks = [] if required is None else [required]
        pool = (
            available_ids
            if spec["days_ago"] < RECENT_ORDER_DAYS
            else all_item_ids
        )
        remaining = [item_id for item_id in pool if item_id not in picks]
        picks.extend(rng.sample(remaining, item_count - len(picks)))
        plan.append(
            [
                (
                    item_by_id[item_id],
                    rng.choices(
                        [1, 2, 3, 4], weights=[58, 27, 12, 3], k=1
                    )[0],
                )
                for item_id in picks
            ]
        )
    return plan


def create_orders(users):
    rng = random.Random(RANDOM_SEED)
    menu_items = list(MenuItem.objects.order_by("id"))
    now = timezone.localtime()
    daily_counts = _daily_counts()
    status_plan = _build_status_plan(daily_counts, rng)
    specs = _build_order_specs(rng, now, daily_counts, status_plan)
    customer_names = _customer_names(rng)
    _assign_creators(rng, specs, users)
    item_plan = _build_item_plan(rng, specs, menu_items)

    for index, spec in enumerate(specs):
        note = (
            "" if rng.random() < 0.45 else rng.choice(ORDER_NOTES)
        )
        order = Order.objects.create(
            customer_name=customer_names[index],
            note=note,
            status=spec["status"],
            created_by=spec["created_by"],
        )
        OrderItem.objects.bulk_create(
            [
                OrderItem(
                    order=order,
                    menu_item=menu_item,
                    quantity=quantity,
                    unit_price=menu_item.price,
                )
                for menu_item, quantity in item_plan[index]
            ]
        )
        Order.objects.filter(pk=order.pk).update(
            created_at=spec["created_at"]
        )


def _seed_users():
    users = {}
    for username, password, role, first_name, last_name, is_active in DEMO_USERS:
        defaults = {
            "role": role,
            "first_name": first_name,
            "last_name": last_name,
            "is_active": is_active,
            "is_staff": role == User.Role.ADMIN,
            "is_superuser": role == User.Role.ADMIN,
        }
        user, created = User.objects.get_or_create(
            username=username, defaults=defaults
        )
        if created:
            user.set_password(password)
            user.save()
        else:
            changed_fields = []
            for field, value in defaults.items():
                if getattr(user, field) != value:
                    setattr(user, field, value)
                    changed_fields.append(field)
            if changed_fields:
                user.save(update_fields=changed_fields)
        users[username] = user
    return users


def seed(reset_orders=False):
    rng = random.Random(RANDOM_SEED)
    categories = {}
    for name, description in CATEGORIES:
        category, _ = Category.objects.get_or_create(
            name=name, defaults={"description": description}
        )
        categories[name] = category

    items = list(ITEMS)
    rng.shuffle(items)
    for name, category_name, price, unit in items:
        MenuItem.objects.get_or_create(
            name=name,
            defaults={
                "category": categories[category_name],
                "price": price,
                "unit": unit,
            },
        )
    MenuItem.objects.filter(name__in=UNAVAILABLE_ITEMS).update(
        is_available=False
    )

    users = _seed_users()
    if reset_orders:
        removed_orders = Order.objects.count()
        Order.objects.all().delete()
        print(f"Đã xoá {removed_orders} đơn hàng cũ để tạo lại dữ liệu mẫu.")
    if reset_orders or not Order.objects.exists():
        create_orders(users)
    else:
        print(
            "Đã có đơn hàng, giữ nguyên dữ liệu. Dùng --reset-orders "
            "nếu muốn tạo lại bộ 300 đơn trong 3 tháng."
        )

    order_count = Order.objects.count()
    customer_count = (
        Order.objects.exclude(customer_name="")
        .values("customer_name")
        .distinct()
        .count()
    )
    active_staff = User.objects.filter(
        role=User.Role.STAFF, is_active=True
    ).count()
    inactive_staff = User.objects.filter(
        role=User.Role.STAFF, is_active=False
    ).count()
    print(
        f"Seed xong: {Category.objects.count()} danh mục, "
        f"{MenuItem.objects.count()} món, {order_count} đơn hàng, "
        f"{customer_count} tên khách."
    )
    print(
        f"Tài khoản: {User.objects.filter(role=User.Role.ADMIN).count()} "
        f"quản lý, {active_staff} nhân viên đang hoạt động, "
        f"{inactive_staff} nhân viên đã khoá."
    )
    print(
        "Đăng nhập: admin/admin123 (quản lý); "
        "staff/staff123, staff2/staff123, staff3/staff123 (nhân viên); "
        "locked/locked123 (đã nghỉ, bị khoá)."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Nạp dữ liệu mẫu Café TLU."
    )
    parser.add_argument(
        "--reset-orders",
        action="store_true",
        help=(
            "Xoá toàn bộ đơn hàng hiện có rồi tạo lại bộ 300 đơn "
            "trong 90 ngày."
        ),
    )
    args = parser.parse_args()
    seed(reset_orders=args.reset_orders)
