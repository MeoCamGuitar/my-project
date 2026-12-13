from django.contrib.auth.models import Group, User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from menu.models import Category, MenuItem


class MenuPermissionTests(APITestCase):
    """Kiểm tra quyền đọc và ghi thực đơn theo vai trò."""

    def setUp(self):
        self.category = Category.objects.create(name='Đồ uống')
        self.item = MenuItem.objects.create(
            category=self.category,
            name='Cafe sữa',
            price=30000,
        )

        manager_group = Group.objects.create(name='Quản lý')
        employee_group = Group.objects.create(name='Nhân viên')

        self.manager = User.objects.create_user('manager', password='matkhau123')
        self.manager.groups.add(manager_group)
        self.employee = User.objects.create_user('employee', password='matkhau123')
        self.employee.groups.add(employee_group)

        self.manager_token = Token.objects.create(user=self.manager)
        self.employee_token = Token.objects.create(user=self.employee)

    def authenticate(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    def test_items_require_token(self):
        response = self.client.get('/api/v1/menu/items/')

        self.assertEqual(response.status_code, 401)

    def test_employee_can_search_items(self):
        self.authenticate(self.employee_token)

        response = self.client.get('/api/v1/menu/items/?search=cafe')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Cafe sữa')

    def test_employee_cannot_change_price(self):
        self.authenticate(self.employee_token)

        response = self.client.patch(
            f'/api/v1/menu/items/{self.item.id}/',
            {'price': '99000'},
            format='json',
        )

        self.assertEqual(response.status_code, 403)
        self.item.refresh_from_db()
        self.assertEqual(self.item.price, 30000)

    def test_employee_cannot_create_item(self):
        self.authenticate(self.employee_token)

        response = self.client.post(
            '/api/v1/menu/items/',
            {'category': self.category.id, 'name': 'Trà đào', 'price': '35000'},
            format='json',
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(MenuItem.objects.count(), 1)

    def test_employee_cannot_delete_item(self):
        self.authenticate(self.employee_token)

        response = self.client.delete(f'/api/v1/menu/items/{self.item.id}/')

        self.assertEqual(response.status_code, 403)
        self.assertTrue(MenuItem.objects.filter(id=self.item.id).exists())

    def test_employee_cannot_write_categories(self):
        self.authenticate(self.employee_token)

        response = self.client.post(
            '/api/v1/menu/categories/',
            {'name': 'Bánh'},
            format='json',
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Category.objects.count(), 1)

    def test_manager_can_change_price(self):
        self.authenticate(self.manager_token)

        response = self.client.patch(
            f'/api/v1/menu/items/{self.item.id}/',
            {'price': '35000'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.item.refresh_from_db()
        self.assertEqual(self.item.price, 35000)

    def test_manager_can_create_item(self):
        self.authenticate(self.manager_token)

        response = self.client.post(
            '/api/v1/menu/items/',
            {'category': self.category.id, 'name': 'Trà đào', 'price': '35000'},
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(MenuItem.objects.filter(name='Trà đào').exists())
