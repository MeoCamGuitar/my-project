from datetime import timedelta
from decimal import Decimal
from io import BytesIO

import pytest
from django.utils import timezone
from openpyxl import load_workbook
from rest_framework.test import APIClient

from cafe.models import Category, MenuItem, Order, OrderItem, User


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin2",
        password="secret123",
        role=User.Role.ADMIN,
        is_staff=True,
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="staff2", password="secret123", role=User.Role.STAFF
    )


@pytest.fixture
def menu_item(db):
    category = Category.objects.create(name="Cà phê")
    return MenuItem.objects.create(
        name="Cà phê sữa", category=category, price=Decimal("29000")
    )


@pytest.fixture
def paid_order(db, menu_item, staff_user):
    order = Order.objects.create(
        customer_name="Khách A",
        status=Order.Status.PAID,
        created_by=staff_user,
    )
    OrderItem.objects.create(
        order=order, menu_item=menu_item, quantity=2, unit_price=menu_item.price
    )
    return order


@pytest.mark.django_db
def test_health(client):
    response = client.get("/api/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.django_db
def test_login_returns_token_and_role(client):
    User.objects.create_user(
        username="admin", password="secret123", role=User.Role.ADMIN
    )
    response = client.post(
        "/api/auth/login/",
        data={"username": "admin", "password": "secret123"},
        content_type="application/json",
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "admin"
    assert body["access"]


def test_api_requires_authentication(api):
    response = api.get("/api/items/")
    assert response.status_code == 401


def test_staff_cannot_manage_users(api, staff_user):
    api.force_authenticate(staff_user)
    assert api.get("/api/users/").status_code == 403


def test_admin_can_list_users(api, admin_user):
    api.force_authenticate(admin_user)
    response = api.get("/api/users/")
    assert response.status_code == 200


def test_staff_can_create_order(api, staff_user, menu_item):
    api.force_authenticate(staff_user)
    response = api.post(
        "/api/orders/",
        {
            "customer_name": "Khách B",
            "items": [{"menu_item": menu_item.id, "quantity": 2}],
        },
        format="json",
    )
    assert response.status_code == 201
    assert float(response.data["total"]) == 58000.0
    assert response.data["items"][0]["unit_price"] == "29000.00"


def test_top_items_report(api, admin_user, paid_order):
    api.force_authenticate(admin_user)
    response = api.get("/api/reports/top-items/")
    assert response.status_code == 200
    assert response.data[0]["quantity"] == 2
    assert float(response.data[0]["revenue"]) == 58000.0


def test_by_category_report(api, admin_user, paid_order):
    api.force_authenticate(admin_user)
    response = api.get("/api/reports/by-category/")
    assert response.status_code == 200
    assert response.data[0]["category"] == "Cà phê"
    assert response.data[0]["quantity"] == 2


@pytest.mark.django_db
def test_reports_only_count_paid_orders(api, admin_user, staff_user, paid_order, menu_item):
    pending = Order.objects.create(
        status=Order.Status.PENDING, created_by=staff_user
    )
    OrderItem.objects.create(
        order=pending,
        menu_item=menu_item,
        quantity=3,
        unit_price=menu_item.price,
    )
    cancelled = Order.objects.create(
        status=Order.Status.CANCELLED, created_by=staff_user
    )
    OrderItem.objects.create(
        order=cancelled,
        menu_item=menu_item,
        quantity=4,
        unit_price=menu_item.price,
    )
    api.force_authenticate(admin_user)

    summary = api.get("/api/reports/summary/").data
    assert summary["total_orders"] == 1
    assert float(summary["total_revenue"]) == 58000.0
    assert summary["total_items_sold"] == 2
    assert summary["menu_items_count"] == 1

    by_day = api.get("/api/reports/revenue-by-day/").data["results"]
    assert len(by_day) == 1
    assert float(by_day[0]["revenue"]) == 58000.0
    assert by_day[0]["orders"] == 1

    top_items = api.get("/api/reports/top-items/").data
    assert top_items[0]["quantity"] == 2
    assert float(top_items[0]["revenue"]) == 58000.0

    by_category = api.get("/api/reports/by-category/").data
    assert by_category[0]["quantity"] == 2
    assert float(by_category[0]["revenue"]) == 58000.0


@pytest.mark.django_db
def test_admin_can_filter_users(api, admin_user, staff_user):
    locked = User.objects.create_user(
        username="locked2",
        password="secret123",
        role=User.Role.STAFF,
        is_active=False,
    )
    api.force_authenticate(admin_user)

    response = api.get("/api/users/?role=admin")
    assert response.status_code == 200
    assert [user["username"] for user in response.data["results"]] == ["admin2"]

    response = api.get("/api/users/?is_active=false")
    assert response.status_code == 200
    assert [user["username"] for user in response.data["results"]] == [
        locked.username
    ]


@pytest.mark.django_db
def test_unavailable_item_cannot_be_ordered(api, staff_user, menu_item):
    menu_item.is_available = False
    menu_item.save()
    api.force_authenticate(staff_user)
    response = api.post(
        "/api/orders/",
        {"items": [{"menu_item": menu_item.id, "quantity": 1}]},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_order_quantity_must_be_positive(api, staff_user, menu_item):
    api.force_authenticate(staff_user)
    response = api.post(
        "/api/orders/",
        {"items": [{"menu_item": menu_item.id, "quantity": 0}]},
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_staff_can_update_order_status(api, staff_user, menu_item):
    order = Order.objects.create(
        customer_name="Khách C", status=Order.Status.PENDING, created_by=staff_user
    )
    OrderItem.objects.create(
        order=order, menu_item=menu_item, quantity=1, unit_price=menu_item.price
    )
    api.force_authenticate(staff_user)
    response = api.patch(
        f"/api/orders/{order.id}/",
        {"status": Order.Status.CANCELLED},
        format="json",
    )
    assert response.status_code == 200
    order.refresh_from_db()
    assert order.status == Order.Status.CANCELLED


@pytest.mark.django_db
def test_paid_order_cannot_be_modified_or_deleted(api, staff_user, paid_order):
    api.force_authenticate(staff_user)
    patch = api.patch(
        f"/api/orders/{paid_order.id}/",
        {"status": Order.Status.CANCELLED},
        format="json",
    )
    assert patch.status_code == 400
    delete = api.delete(f"/api/orders/{paid_order.id}/")
    assert delete.status_code == 400
    paid_order.refresh_from_db()
    assert paid_order.status == Order.Status.PAID


@pytest.mark.django_db
def test_pending_order_can_be_deleted(api, staff_user):
    order = Order.objects.create(
        status=Order.Status.PENDING, created_by=staff_user
    )
    api.force_authenticate(staff_user)
    response = api.delete(f"/api/orders/{order.id}/")
    assert response.status_code == 204
    assert not Order.objects.filter(id=order.id).exists()


@pytest.mark.django_db
def test_order_ignores_client_unit_price(api, staff_user, menu_item):
    api.force_authenticate(staff_user)
    response = api.post(
        "/api/orders/",
        {
            "items": [
                {"menu_item": menu_item.id, "quantity": 2, "unit_price": "1.00"}
            ]
        },
        format="json",
    )
    assert response.status_code == 201
    assert response.data["items"][0]["unit_price"] == "29000.00"
    assert float(response.data["total"]) == 58000.0


@pytest.mark.django_db
def test_new_order_must_be_pending(api, staff_user, menu_item):
    api.force_authenticate(staff_user)
    response = api.post(
        "/api/orders/",
        {
            "status": Order.Status.PAID,
            "items": [{"menu_item": menu_item.id, "quantity": 1}],
        },
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_order_requires_at_least_one_item(api, staff_user):
    api.force_authenticate(staff_user)
    response = api.post("/api/orders/", {"items": []}, format="json")
    assert response.status_code == 400


@pytest.mark.django_db
def test_paid_order_cannot_be_emptied(api, staff_user, paid_order):
    api.force_authenticate(staff_user)
    response = api.patch(
        f"/api/orders/{paid_order.id}/", {"items": []}, format="json"
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_update_pending_order_items_uses_current_price(
    api, staff_user, menu_item
):
    order = Order.objects.create(
        status=Order.Status.PENDING, created_by=staff_user
    )
    api.force_authenticate(staff_user)
    response = api.patch(
        f"/api/orders/{order.id}/",
        {
            "items": [
                {"menu_item": menu_item.id, "quantity": 3, "unit_price": "1.00"}
            ]
        },
        format="json",
    )
    assert response.status_code == 200
    assert response.data["items"][0]["unit_price"] == "29000.00"
    assert float(response.data["total"]) == 87000.0


@pytest.mark.django_db
def test_superuser_login_returns_admin_role(client):
    User.objects.create_superuser(username="root", password="secret123")
    response = client.post(
        "/api/auth/login/",
        data={"username": "root", "password": "secret123"},
        content_type="application/json",
    )
    assert response.status_code == 200
    assert response.json()["role"] == "admin"


@pytest.mark.django_db
def test_locked_user_cannot_login(client):
    User.objects.create_user(
        username="locked",
        password="secret123",
        role=User.Role.STAFF,
        is_active=False,
    )
    response = client.post(
        "/api/auth/login/",
        data={"username": "locked", "password": "secret123"},
        content_type="application/json",
    )
    assert response.status_code == 401


@pytest.mark.django_db
def test_refresh_token_returns_new_access(client):
    User.objects.create_user(
        username="staff3", password="secret123", role=User.Role.STAFF
    )
    login = client.post(
        "/api/auth/login/",
        data={"username": "staff3", "password": "secret123"},
        content_type="application/json",
    )
    response = client.post(
        "/api/auth/refresh/",
        data={"refresh": login.json()["refresh"]},
        content_type="application/json",
    )
    assert response.status_code == 200
    assert response.json()["access"]


REPORT_URLS = [
    "/api/reports/summary/",
    "/api/reports/revenue-by-day/",
    "/api/reports/top-items/",
    "/api/reports/by-category/",
    "/api/reports/export/",
]


@pytest.mark.django_db
@pytest.mark.parametrize("url", REPORT_URLS)
def test_reports_require_admin(api, staff_user, url):
    api.force_authenticate(staff_user)
    assert api.get(url).status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("url", REPORT_URLS)
@pytest.mark.parametrize(
    "params",
    [
        {"from": "khong-phai-ngay"},
        {"from": "2026-02-02", "to": "2026-02-01"},
    ],
)
def test_invalid_report_dates_return_400(api, admin_user, url, params):
    api.force_authenticate(admin_user)
    assert api.get(url, params).status_code == 400


@pytest.mark.django_db
def test_report_date_range_applied_to_all_reports(
    api, admin_user, staff_user, menu_item
):
    recent_order = Order.objects.create(
        status=Order.Status.PAID, created_by=staff_user
    )
    OrderItem.objects.create(
        order=recent_order,
        menu_item=menu_item,
        quantity=2,
        unit_price=Decimal("29000.00"),
    )
    old_order = Order.objects.create(
        status=Order.Status.PAID, created_by=staff_user
    )
    OrderItem.objects.create(
        order=old_order,
        menu_item=menu_item,
        quantity=5,
        unit_price=Decimal("1000.00"),
    )
    Order.objects.filter(pk=old_order.pk).update(
        created_at=timezone.now() - timedelta(days=60)
    )
    api.force_authenticate(admin_user)
    today = timezone.localdate()
    recent_params = {
        "from": (today - timedelta(days=6)).isoformat(),
        "to": today.isoformat(),
    }

    summary = api.get("/api/reports/summary/", recent_params).data
    assert float(summary["total_revenue"]) == 58000.0
    assert summary["total_orders"] == 1
    assert summary["total_items_sold"] == 2
    assert summary["menu_items_count"] == 1

    top_items = api.get("/api/reports/top-items/", recent_params).data
    assert len(top_items) == 1
    assert top_items[0]["quantity"] == 2
    assert float(top_items[0]["revenue"]) == 58000.0

    by_category = api.get("/api/reports/by-category/", recent_params).data
    assert len(by_category) == 1
    assert by_category[0]["quantity"] == 2
    assert float(by_category[0]["revenue"]) == 58000.0

    by_day = api.get("/api/reports/revenue-by-day/", recent_params).data
    assert len(by_day["results"]) == 1
    assert float(by_day["results"][0]["revenue"]) == 58000.0

    # Mặc định báo cáo lấy 90 ngày, nên đơn 60 ngày trước cũng được tính.
    defaults = api.get("/api/reports/summary/").data
    assert float(defaults["total_revenue"]) == 63000.0
    assert defaults["total_orders"] == 2
    assert defaults["total_items_sold"] == 7

    old_params = {
        "from": (today - timedelta(days=90)).isoformat(),
        "to": (today - timedelta(days=45)).isoformat(),
    }
    old_summary = api.get("/api/reports/summary/", old_params).data
    assert float(old_summary["total_revenue"]) == 5000.0
    no_data_params = {
        "from": (today - timedelta(days=45)).isoformat(),
        "to": (today - timedelta(days=31)).isoformat(),
    }
    empty_summary = api.get("/api/reports/summary/", no_data_params).data
    assert float(empty_summary["total_revenue"]) == 0.0
    assert empty_summary["total_orders"] == 0
    assert empty_summary["total_items_sold"] == 0
    assert empty_summary["menu_items_count"] == 1
    assert api.get("/api/reports/top-items/", no_data_params).data == []
    assert api.get("/api/reports/by-category/", no_data_params).data == []
    empty_by_day = api.get(
        "/api/reports/revenue-by-day/", no_data_params
    ).data
    assert empty_by_day["results"] == []


@pytest.mark.django_db
def test_admin_can_export_report_workbook(
    api, admin_user, staff_user, menu_item
):
    recent_order = Order.objects.create(
        status=Order.Status.PAID, created_by=staff_user
    )
    OrderItem.objects.create(
        order=recent_order,
        menu_item=menu_item,
        quantity=2,
        unit_price=Decimal("29000.00"),
    )
    pending_order = Order.objects.create(
        status=Order.Status.PENDING, created_by=staff_user
    )
    OrderItem.objects.create(
        order=pending_order,
        menu_item=menu_item,
        quantity=4,
        unit_price=menu_item.price,
    )
    old_order = Order.objects.create(
        status=Order.Status.PAID, created_by=staff_user
    )
    OrderItem.objects.create(
        order=old_order,
        menu_item=menu_item,
        quantity=5,
        unit_price=Decimal("1000.00"),
    )
    Order.objects.filter(pk=old_order.pk).update(
        created_at=timezone.now() - timedelta(days=60)
    )
    today = timezone.localdate()
    params = {
        "from": (today - timedelta(days=6)).isoformat(),
        "to": today.isoformat(),
    }
    api.force_authenticate(admin_user)
    response = api.get("/api/reports/export/", params)
    assert response.status_code == 200
    assert (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        in response["Content-Type"]
    )
    filename = (
        f"bao-cao-{(today - timedelta(days=6)):%Y%m%d}-"
        f"{today:%Y%m%d}.xlsx"
    )
    assert (
        response["Content-Disposition"]
        == f'attachment; filename="{filename}"'
    )

    workbook = load_workbook(BytesIO(response.content))
    assert workbook.sheetnames == [
        "Tổng quan",
        "Doanh thu theo ngày",
        "Top món bán chạy",
        "Doanh thu theo danh mục",
    ]
    summary_sheet = workbook["Tổng quan"]
    metrics = {
        summary_sheet.cell(row=row, column=1).value: summary_sheet.cell(
            row=row, column=2
        ).value
        for row in range(6, 10)
    }
    assert metrics["Doanh thu"] == 58000.0
    assert metrics["Số đơn đã thanh toán"] == 1
    assert metrics["Số món đã bán"] == 2
    assert metrics["Tổng số món trong thực đơn"] == 1

    day_sheet = workbook["Doanh thu theo ngày"]
    assert day_sheet.cell(row=2, column=1).value == today.isoformat()
    assert day_sheet.cell(row=2, column=2).value == 1
    assert day_sheet.cell(row=2, column=3).value == 58000.0
    assert day_sheet.cell(row=3, column=1).value is None

    top_sheet = workbook["Top món bán chạy"]
    assert top_sheet.cell(row=2, column=1).value == "Cà phê sữa"
    assert top_sheet.cell(row=2, column=2).value == 2
    assert top_sheet.cell(row=2, column=3).value == 58000.0
    assert top_sheet.cell(row=3, column=1).value is None

    category_sheet = workbook["Doanh thu theo danh mục"]
    assert category_sheet.cell(row=2, column=1).value == "Cà phê"
    assert category_sheet.cell(row=2, column=2).value == 2
    assert category_sheet.cell(row=2, column=3).value == 58000.0


@pytest.mark.django_db
def test_staff_menu_read_only(api, staff_user, menu_item):
    api.force_authenticate(staff_user)
    assert api.get("/api/items/").status_code == 200
    assert api.get("/api/categories/").status_code == 200
    assert (
        api.post("/api/categories/", {"name": "Trà"}, format="json").status_code
        == 403
    )
    assert (
        api.post(
            "/api/items/",
            {
                "name": "Trà đào",
                "category": menu_item.category_id,
                "price": "35000",
            },
            format="json",
        ).status_code
        == 403
    )
    assert (
        api.patch(
            f"/api/items/{menu_item.id}/",
            {"price": "1000"},
            format="json",
        ).status_code
        == 403
    )
    assert api.delete(f"/api/items/{menu_item.id}/").status_code == 403
    assert (
        api.patch(
            f"/api/categories/{menu_item.category_id}/",
            {"name": "Khác"},
            format="json",
        ).status_code
        == 403
    )
    assert (
        api.delete(f"/api/categories/{menu_item.category_id}/").status_code
        == 403
    )
    menu_item.refresh_from_db()
    assert menu_item.price == Decimal("29000.00")


@pytest.mark.django_db
def test_admin_can_manage_menu(api, admin_user, menu_item):
    api.force_authenticate(admin_user)
    response = api.post(
        "/api/items/",
        {
            "name": "Trà đào",
            "category": menu_item.category_id,
            "price": "35000",
        },
        format="json",
    )
    assert response.status_code == 201
    created_id = response.data["id"]
    patch = api.patch(
        f"/api/items/{created_id}/", {"price": "36000"}, format="json"
    )
    assert patch.status_code == 200
    assert float(patch.data["price"]) == 36000.0
    assert api.delete(f"/api/items/{created_id}/").status_code == 204
    category = api.post(
        "/api/categories/", {"name": "Trà mới"}, format="json"
    )
    assert category.status_code == 201
    assert api.delete(
        f"/api/categories/{category.data['id']}/"
    ).status_code == 204


@pytest.mark.django_db
def test_staff_only_sees_and_edits_own_orders(
    api, staff_user, admin_user, menu_item
):
    other_staff = User.objects.create_user(
        username="staff_khac",
        password="secret123",
        role=User.Role.STAFF,
    )
    own_order = Order.objects.create(
        customer_name="Khách của tôi",
        status=Order.Status.PENDING,
        created_by=staff_user,
    )
    OrderItem.objects.create(
        order=own_order,
        menu_item=menu_item,
        quantity=1,
        unit_price=menu_item.price,
    )
    other_order = Order.objects.create(
        customer_name="Khách người khác",
        status=Order.Status.PENDING,
        created_by=other_staff,
    )
    OrderItem.objects.create(
        order=other_order,
        menu_item=menu_item,
        quantity=1,
        unit_price=menu_item.price,
    )
    api.force_authenticate(staff_user)
    listing = api.get("/api/orders/")
    assert listing.status_code == 200
    ids = [row["id"] for row in listing.data["results"]]
    assert own_order.id in ids
    assert other_order.id not in ids
    assert api.get(f"/api/orders/{other_order.id}/").status_code == 404
    assert (
        api.patch(
            f"/api/orders/{other_order.id}/",
            {"note": "Không được sửa"},
            format="json",
        ).status_code
        == 404
    )
    assert api.delete(f"/api/orders/{other_order.id}/").status_code == 404
    own_patch = api.patch(
        f"/api/orders/{own_order.id}/",
        {"note": "Ghi chú của tôi"},
        format="json",
    )
    assert own_patch.status_code == 200

    api.force_authenticate(admin_user)
    admin_ids = [row["id"] for row in api.get("/api/orders/").data["results"]]
    assert own_order.id in admin_ids
    assert other_order.id in admin_ids
