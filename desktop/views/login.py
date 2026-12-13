# Gọi API đăng nhập qua api_client và chọn màn hình theo vai trò nhận được.
import tkinter as tk
from tkinter import ttk

from ..api_client import ApiError


class LoginFrame(ttk.Frame):
    """Màn hình đăng nhập bằng tài khoản Django."""

    def __init__(self, app):
        super().__init__(app, padding=40)
        self.app = app
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        self.message = tk.StringVar()
        self._build()

    def _build(self):
        ttk.Label(
            self,
            text='Quản lý quán café TLU',
            font=('TkDefaultFont', 20, 'bold'),
        ).pack(pady=(40, 8))
        ttk.Label(self, text='Đăng nhập để tiếp tục').pack(pady=(0, 24))

        form = ttk.Frame(self)
        form.pack()
        ttk.Label(form, text='Tên đăng nhập').grid(row=0, column=0, sticky='w')
        username_entry = ttk.Entry(form, textvariable=self.username, width=32)
        username_entry.grid(row=1, column=0, pady=(4, 12))
        ttk.Label(form, text='Mật khẩu').grid(row=2, column=0, sticky='w')
        password_entry = ttk.Entry(
            form,
            textvariable=self.password,
            show='*',
            width=32,
        )
        password_entry.grid(row=3, column=0, pady=(4, 12))

        self.login_button = ttk.Button(
            form,
            text='Đăng nhập',
            command=self._login,
        )
        self.login_button.grid(row=4, column=0, sticky='ew')
        ttk.Label(
            form,
            textvariable=self.message,
            foreground='#b00020',
            wraplength=280,
        ).grid(row=5, column=0, pady=(12, 0))

        username_entry.bind('<Return>', lambda event: self._login())
        password_entry.bind('<Return>', lambda event: self._login())
        username_entry.focus_set()

    def _login(self):
        username = self.username.get().strip()
        password = self.password.get()
        if not username or not password:
            self.message.set('Nhập đủ tên đăng nhập và mật khẩu.')
            return

        self.login_button.config(state='disabled')
        self.message.set('Đang đăng nhập...')
        self.update_idletasks()
        try:
            self.app.api.login(username, password)
            user = self.app.api.me()
        except ApiError as exc:
            self.message.set(exc.message)
            self.login_button.config(state='normal')
            return

        self.app.handle_login(user)
