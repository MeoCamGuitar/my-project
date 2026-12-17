import os
from dataclasses import dataclass

import requests


@dataclass
class Session:
    access: str = ""
    refresh: str = ""
    username: str = ""
    full_name: str = ""
    role: str = ""

    @property
    def is_admin(self):
        return self.role == "admin"

    @property
    def display_name(self):
        return self.full_name or self.username or "Người dùng"

    def clear(self):
        self.access = ""
        self.refresh = ""
        self.username = ""
        self.full_name = ""
        self.role = ""


session = Session()


class ApiError(Exception):
    pass


class SessionExpired(ApiError):
    pass


def show_api_error(parent, title, error):
    if isinstance(error, SessionExpired):
        return
    from tkinter import messagebox

    messagebox.showerror(title, str(error), parent=parent)


class ApiClient:
    def __init__(self, base_url=None):
        self.base_url = (
            base_url
            or os.environ.get("CAFE_API_URL")
            or "http://127.0.0.1:8000/api"
        ).rstrip("/")
        self.on_session_expired = None

    def _send(self, method, url, auth, **kwargs):
        headers = kwargs.pop("headers", {})
        if auth and session.access:
            headers["Authorization"] = f"Bearer {session.access}"
        try:
            return requests.request(
                method, url, headers=headers, timeout=15, **kwargs
            )
        except requests.RequestException as exc:
            raise ApiError(f"Không kết nối được máy chủ: {exc}") from exc

    def _refresh_token(self):
        if not session.refresh:
            return False
        try:
            response = requests.post(
                f"{self.base_url}/auth/refresh/",
                json={"refresh": session.refresh},
                timeout=15,
            )
        except requests.RequestException:
            return False
        if not response.ok:
            return False
        try:
            data = response.json()
        except ValueError:
            return False
        access = data.get("access")
        if not access:
            return False
        session.access = access
        if data.get("refresh"):
            session.refresh = data["refresh"]
        return True

    def _expire_session(self):
        session.clear()
        if self.on_session_expired:
            self.on_session_expired()
        raise SessionExpired("Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.")

    def request(self, method, path, auth=True, **kwargs):
        if not path.endswith("/"):
            path += "/"
        url = f"{self.base_url}/{path.lstrip('/')}"
        response = self._send(method, url, auth, **kwargs)
        if response.status_code == 401:
            if not auth:
                raise ApiError(self._extract_error(response))
            if not self._refresh_token():
                self._expire_session()
            response = self._send(method, url, auth, **kwargs)
            if response.status_code == 401:
                self._expire_session()
        if not response.ok:
            raise ApiError(self._extract_error(response))
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    def download(self, path, **params):
        if not path.endswith("/"):
            path += "/"
        url = f"{self.base_url}/{path.lstrip('/')}"
        response = self._send("GET", url, True, params=params)
        if response.status_code == 401:
            if not self._refresh_token():
                self._expire_session()
            response = self._send("GET", url, True, params=params)
            if response.status_code == 401:
                self._expire_session()
        if not response.ok:
            raise ApiError(self._extract_error(response))
        return response.content

    @staticmethod
    def _extract_error(response):
        try:
            data = response.json()
        except ValueError:
            return f"Lỗi {response.status_code}"
        if isinstance(data, dict):
            if "detail" in data:
                return str(data["detail"])
            messages = []
            for field, value in data.items():
                if isinstance(value, (list, tuple)):
                    value = ", ".join(map(str, value))
                messages.append(f"{field}: {value}")
            if messages:
                return "\n".join(messages)
        return f"Lỗi {response.status_code}"

    def login(self, username, password):
        data = self.request(
            "POST",
            "auth/login/",
            auth=False,
            json={"username": username, "password": password},
        )
        session.access = data.get("access", "")
        session.refresh = data.get("refresh", "")
        session.username = data.get("username", "")
        session.full_name = data.get("full_name", "")
        session.role = data.get("role", "")
        return session

    def list_all(self, path, **params):
        results = []
        page = 1
        while True:
            data = self.get(path, page=page, **params)
            results.extend(data["results"])
            if not data.get("next"):
                return results
            page += 1

    def list_categories(self):
        return self.list_all("categories", ordering="id")

    def get(self, path, **params):
        return self.request("GET", path, params=params)

    def post(self, path, payload):
        return self.request("POST", path, json=payload)

    def put(self, path, payload):
        return self.request("PUT", path, json=payload)

    def patch(self, path, payload):
        return self.request("PATCH", path, json=payload)

    def delete(self, path):
        return self.request("DELETE", path)


api = ApiClient()
