from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from cafe.models import MenuItem, Order, OrderItem

# Dữ liệu demo trải dài 3 tháng, nên mặc định báo cáo cũng lấy 90 ngày.
DEFAULT_REPORT_DAYS = 90


def parse_date_range(query_params):
    today = timezone.localdate()
    date_from = _parse_date(
        query_params.get("from"),
        today - timedelta(days=DEFAULT_REPORT_DAYS - 1),
        "from",
    )
    date_to = _parse_date(query_params.get("to"), today, "to")
    if date_from > date_to:
        raise ValidationError(
            {"detail": "Từ ngày phải trước hoặc bằng Đến ngày."}
        )
    return date_from, date_to


def _parse_date(value, default, field_name):
    if not value:
        return default
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            {field_name: "Ngày không hợp lệ, cần dạng YYYY-MM-DD."}
        ) from exc


def _date_bounds(date_from, date_to):
    tz = timezone.get_current_timezone()
    start = timezone.make_aware(
        datetime.combine(date_from, time.min), tz
    )
    end = timezone.make_aware(
        datetime.combine(date_to + timedelta(days=1), time.min), tz
    )
    return start, end


def paid_items_in_range(date_from, date_to):
    start, end = _date_bounds(date_from, date_to)
    return OrderItem.objects.filter(
        order__status=Order.Status.PAID,
        order__created_at__gte=start,
        order__created_at__lt=end,
    )


def revenue_sum():
    return Sum(
        ExpressionWrapper(
            F("quantity") * F("unit_price"),
            output_field=DecimalField(max_digits=14, decimal_places=2),
        )
    )


def get_summary(date_from, date_to):
    start, end = _date_bounds(date_from, date_to)
    totals = paid_items_in_range(date_from, date_to).aggregate(
        total_revenue=revenue_sum(),
        total_items_sold=Sum("quantity"),
    )
    return {
        "total_revenue": totals["total_revenue"] or Decimal("0.00"),
        "total_orders": Order.objects.filter(
            status=Order.Status.PAID,
            created_at__gte=start,
            created_at__lt=end,
        ).count(),
        "total_items_sold": totals["total_items_sold"] or 0,
        "menu_items_count": MenuItem.objects.count(),
    }


def get_revenue_by_day(date_from, date_to):
    rows = (
        paid_items_in_range(date_from, date_to)
        .annotate(day=TruncDate("order__created_at"))
        .values("day")
        .annotate(
            revenue=revenue_sum(),
            orders=Count("order", distinct=True),
        )
        .order_by("day")
    )
    return [
        {
            "date": row["day"].isoformat(),
            "revenue": row["revenue"] or Decimal("0.00"),
            "orders": row["orders"],
        }
        for row in rows
    ]


def get_top_items(date_from, date_to, limit=5):
    rows = (
        paid_items_in_range(date_from, date_to)
        .values("menu_item_id", "menu_item__name")
        .annotate(total_quantity=Sum("quantity"), revenue=revenue_sum())
        .order_by("-total_quantity")
        [:limit]
    )
    return [
        {
            "menu_item_id": row["menu_item_id"],
            "name": row["menu_item__name"],
            "quantity": row["total_quantity"],
            "revenue": row["revenue"] or Decimal("0.00"),
        }
        for row in rows
    ]


def get_revenue_by_category(date_from, date_to):
    rows = (
        paid_items_in_range(date_from, date_to)
        .values("menu_item__category__name")
        .annotate(total_quantity=Sum("quantity"), revenue=revenue_sum())
        .order_by("-revenue")
    )
    return [
        {
            "category": row["menu_item__category__name"],
            "quantity": row["total_quantity"],
            "revenue": row["revenue"] or Decimal("0.00"),
        }
        for row in rows
    ]
