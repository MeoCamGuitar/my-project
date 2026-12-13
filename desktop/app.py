# Tạo cửa sổ Tkinter và điều hướng giữa các màn hình.
import tkinter as tk

from .api_client import ApiClient
from .views.login import LoginFrame
from .views.menu import MenuFrame


class CafeApp(tk.Tk):
    """Cửa sổ chính, điều hướng giữa đăng nhập và thực đơn."""

    def __init__(self):
        super().__init__()
        self.title('Quản lý quán café TLU')
        self.geometry('920x620')
        self.minsize(760, 520)
        self.api = ApiClient()
        self.user = None
        self.current_frame = None
        self.show_login()

    def _show_frame(self, frame_class):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame_class(self)
        self.current_frame.pack(fill='both', expand=True)

    def show_login(self):
        self.user = None
        self._show_frame(LoginFrame)

    def show_menu(self):
        self._show_frame(MenuFrame)

    def handle_login(self, user):
        self.user = user
        self.show_menu()

    def logout(self):
        self.api.logout()
        self.show_login()
