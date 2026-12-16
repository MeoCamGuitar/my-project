from decimal import Decimal

import pytest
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


def test_top_items_report(api, staff_user, paid_order):
    api.force_authenticate(staff_user)
    response = api.get("/api/reports/top-items/")
    assert response.status_code == 200
    assert response.data[0]["quantity"] == 2
    assert float(response.data[0]["revenue"]) == 58000.0


def test_by_category_report(api, staff_user, paid_order):
    api.force_authenticate(staff_user)
    response = api.get("/api/reports/by-category/")
    assert response.status_code == 200
    assert response.data[0]["category"] == "Cà phê"
    assert response.data[0]["quantity"] == 2


@pytest.mark.django_db
def test_reports_only_count_paid_orders(api, staff_user, paid_order, menu_item):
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
    api.force_authenticate(staff_user)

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
