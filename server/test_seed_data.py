from collections import Counter
from datetime import timedelta

import pytest
from django.utils import timezone

from cafe.models import Category, MenuItem, Order, OrderItem, User


@pytest.mark.django_db
def test_seed_dataset_has_300_customers_over_90_days():
    from seed_data import (
        ORDER_COUNT,
        ORDER_DAYS,
        PENDING_DAYS,
        seed,
    )

    Order.objects.create(
        customer_name="Khách cũ", status=Order.Status.PAID
    )
    seed(reset_orders=True)

    assert Category.objects.count() == 6
    assert MenuItem.objects.count() == 49
    assert Order.objects.count() == ORDER_COUNT == 300
    assert (
        Order.objects.exclude(customer_name="")
        .values("customer_name")
        .distinct()
        .count()
        == ORDER_COUNT
    )
    assert Order.objects.filter(status=Order.Status.PAID).count() == 260
    assert Order.objects.filter(status=Order.Status.PENDING).count() == 10
    assert Order.objects.filter(status=Order.Status.CANCELLED).count() == 30

    local_dates = {
        timezone.localtime(created_at).date()
        for created_at in Order.objects.values_list("created_at", flat=True)
    }
    today = timezone.localdate()
    assert len(local_dates) == ORDER_DAYS == 90
    assert min(local_dates) == today - timedelta(days=ORDER_DAYS - 1)
    assert max(local_dates) == today
    assert set(Counter(
        timezone.localtime(created_at).date()
        for created_at in Order.objects.values_list(
            "created_at", flat=True
        )
    ).values()) == {3, 4}

    paid_dates = {
        timezone.localtime(created_at).date()
        for created_at in Order.objects.filter(
            status=Order.Status.PAID
        ).values_list("created_at", flat=True)
    }
    assert paid_dates == local_dates

    pending_dates = {
        timezone.localtime(created_at).date()
        for created_at in Order.objects.filter(
            status=Order.Status.PENDING
        ).values_list("created_at", flat=True)
    }
    assert len(pending_dates) == PENDING_DAYS == 10
    assert min(pending_dates) == today - timedelta(
        days=PENDING_DAYS - 1
    )
    assert max(pending_dates) == today

    used_items = set(OrderItem.objects.values_list("menu_item_id", flat=True))
    assert used_items == set(MenuItem.objects.values_list("id", flat=True))
    assert Order.objects.filter(note="").exists()
    assert Order.objects.exclude(note="").exists()
    assert OrderItem.objects.values_list("quantity", flat=True).distinct().count() >= 3
    assert not Order.objects.filter(items__isnull=True).exists()


@pytest.mark.django_db
def test_seed_has_one_manager_and_four_staff_with_one_locked():
    from seed_data import RECENT_ORDER_DAYS, seed

    seed(reset_orders=True)

    managers = User.objects.filter(role=User.Role.ADMIN)
    staff = User.objects.filter(role=User.Role.STAFF)
    assert managers.count() == 1
    assert managers.get().username == "admin"
    assert managers.get().is_active
    assert staff.count() == 4
    assert set(
        staff.filter(is_active=True).values_list("username", flat=True)
    ) == {"staff", "staff2", "staff3"}
    former_employee = staff.get(is_active=False)
    assert former_employee.username == "locked"

    creators = set(
        Order.objects.values_list("created_by__username", flat=True)
    )
    assert creators == {"admin", "staff", "staff2", "staff3", "locked"}
    former_dates = {
        timezone.localtime(created_at).date()
        for created_at in Order.objects.filter(
            created_by=former_employee
        ).values_list("created_at", flat=True)
    }
    assert former_dates
    assert max(former_dates) <= timezone.localdate() - timedelta(
        days=RECENT_ORDER_DAYS
    )
