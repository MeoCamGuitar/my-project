import tkinter as tk
from tkinter import ttk

from desktop.api_client import ApiError, api, session
from desktop.menu_view import MenuView
from desktop.orders_view import OrdersView
from desktop.reports_view import ReportsView
from desktop.users_view import UsersView

LOGIN_SIZE = (460, 480)
MAIN_SIZE = (1100, 720)
ROLE_LABELS = {"admin": "Quản trị", "staff": "Nhân viên"}


class LoginFrame(ttk.Frame):
    def __init__(self, master, on_success):
        super().__init__(master, padding=28)
        self.on_success = on_success
        card = ttk.Frame(self, padding=32)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ttk.Label(card, text="Café TLU").pack(pady=(0, 4))
        ttk.Label(card, text="Đăng nhập để quản lý quán café").pack(pady=(0, 24))
        self.username_entry = self._add_field(card, "Tên đăng nhập", 12)
        self.password_entry = self._add_field(card, "Mật khẩu", 20, show="*")
        ttk.Button(card, text="Đăng nhập", command=self.handle_login).pack(fill="x")
        self.status_label = ttk.Label(card, text="")
        self.status_label.pack(pady=(12, 0))
        self.username_entry.focus_set()

    def _add_field(self, parent, text, bottom, show=""):
        ttk.Label(parent, text=text).pack(anchor="w")
        entry = ttk.Entry(parent, width=32, show=show)
        entry.pack(pady=(4, bottom), fill="x")
        entry.bind("<Return>", lambda _event: self.handle_login())
        return entry

    def handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        if not username or not password:
            self.status_label.configure(text="Nhập đầy đủ tên đăng nhập và mật khẩu.")
            return
        try:
            api.login(username, password)
        except ApiError as exc:
            self.status_label.configure(text=short_error_message(str(exc)))
            return
        self.on_success()


def short_error_message(message):
    if message.startswith("Không kết nối được"):
        return "Không kết nối được máy chủ."
    first_line = message.splitlines()[0].strip()
    return first_line[:57] + "..." if len(first_line) > 60 else first_line


class MainWindow(ttk.Frame):
    def __init__(self, master, on_logout):
        super().__init__(master)
        self.on_logout = on_logout
        self._build_header()
        self._build_tabs()

    def _build_header(self):
        header = ttk.Frame(self, padding=(24, 16))
        header.pack(fill="x")
        ttk.Label(header, text="Café TLU").pack(side="left")
        role_label = ROLE_LABELS.get(session.role, session.role)
        ttk.Label(header, text=f"{session.display_name} · {role_label}").pack(side="left", padx=16)
        ttk.Button(header, text="Đăng xuất", command=self.handle_logout).pack(side="right")

    def _build_tabs(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        if session.is_admin:
            notebook.add(MenuView(notebook), text="Thực đơn")
            notebook.add(OrdersView(notebook), text="Đơn hàng")
            notebook.add(ReportsView(notebook), text="Thống kê")
            notebook.add(UsersView(notebook), text="Người dùng")
        else:
            notebook.add(MenuView(notebook), text="Thực đơn (chỉ xem)")
            notebook.add(OrdersView(notebook), text="Đơn hàng của tôi")

    def handle_logout(self):
        session.clear()
        self.on_logout()


class CafeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.current = None
        api.on_session_expired = self.handle_session_expired
        self.show_login()

    def swap(self, frame):
        if self.current:
            self.current.destroy()
        self.current = frame
        frame.pack(fill="both", expand=True)

    def resize_window(self, width, height, resizable, min_size):
        self.minsize(1, 1)
        self.resizable(resizable, resizable)
        x = max(0, (self.winfo_screenwidth() - width) // 2)
        y = max(0, (self.winfo_screenheight() - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(*min_size)

    def show_login(self, message=""):
        self.title("Đăng nhập — Café TLU")
        self.resize_window(*LOGIN_SIZE, resizable=False, min_size=LOGIN_SIZE)
        frame = LoginFrame(self, on_success=self.show_main)
        self.swap(frame)
        if message:
            frame.status_label.configure(text=message)

    def handle_session_expired(self):
        self.show_login(message="Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.")

    def show_main(self):
        self.title("Café TLU — Quản lý quán café")
        self.resize_window(*MAIN_SIZE, resizable=True, min_size=(1100, 700))
        self.swap(MainWindow(self, on_logout=self.show_login))


def main():
    CafeApp().mainloop()


if __name__ == "__main__":
    main()
