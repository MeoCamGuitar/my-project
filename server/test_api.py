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
