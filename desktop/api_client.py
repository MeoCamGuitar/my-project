# Gọi API JSON /api/v1/ qua HTTPS, giữ token DRF trong bộ nhớ và xử lý lỗi HTTP.
import os

import requests

DEFAULT_API_URL = 'http://127.0.0.1:8000/api/v1/'


class ApiError(Exception):
    """Lỗi API kèm mã HTTP và dữ liệu trả về."""

    def __init__(self, message, status_code=None, details=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details


class ApiClient:
    """Gửi yêu cầu tới Django REST Framework và giữ token trong bộ nhớ."""

    def __init__(self, base_url=None):
        base_url = base_url or os.getenv('CAFE_API_URL', DEFAULT_API_URL)
        self.base_url = base_url.rstrip('/') + '/'
        self.token = None
        self.session = requests.Session()

    @property
    def is_authenticated(self):
        return self.token is not None

    def login(self, username, password):
        data = self._request(
            'POST',
            'auth/token/',
            authenticated=False,
            json={'username': username, 'password': password},
        )
        self.token = data['token']
        return data

    def logout(self):
        self.token = None

    def me(self):
        return self._request('GET', 'auth/me/')

    def list_categories(self):
        return self._as_list(self._request('GET', 'menu/categories/'))

    def create_category(self, name):
        return self._request('POST', 'menu/categories/', json={'name': name})

    def list_items(self, search=''):
        params = {'search': search} if search else None
        return self._as_list(self._request('GET', 'menu/items/', params=params))

    def create_item(self, name, price, category_id, is_active=True):
        return self._request(
            'POST',
            'menu/items/',
            json={
                'name': name,
                'price': str(price),
                'category': category_id,
                'is_active': is_active,
            },
        )

    def _request(self, method, path, authenticated=True, **kwargs):
        headers = kwargs.pop('headers', {})
        if authenticated and self.token:
            headers['Authorization'] = f'Token {self.token}'
        try:
            response = self.session.request(
                method,
                self.base_url + path,
                headers=headers,
                timeout=15,
                **kwargs,
            )
        except requests.RequestException as exc:
            raise ApiError('Không kết nối được máy chủ API.') from exc

        if response.status_code == 401:
            self.token = None
        if response.status_code >= 400:
            raise ApiError(
                self._error_message(response),
                status_code=response.status_code,
                details=self._response_data(response),
            )
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    @staticmethod
    def _as_list(data):
        if isinstance(data, dict) and 'results' in data:
            return data['results']
        return data or []

    @classmethod
    def _error_message(cls, response):
        data = cls._response_data(response)
        if isinstance(data, dict):
            if 'detail' in data:
                return str(data['detail'])
            parts = []
            for field, errors in data.items():
                if isinstance(errors, (list, tuple)):
                    errors = ', '.join(str(error) for error in errors)
                parts.append(f'{field}: {errors}')
            if parts:
                return '; '.join(parts)
        return f'Máy chủ trả lỗi {response.status_code}.'

    @staticmethod
    def _response_data(response):
        try:
            return response.json()
        except ValueError:
            return response.text
