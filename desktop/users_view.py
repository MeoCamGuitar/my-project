import tkinter as tk
from tkinter import messagebox, ttk

from desktop.api_client import ApiError, api, session, show_api_error

PAGE_SIZE = 20
ROLE_LABELS = {"admin": "Quản trị", "staff": "Nhân viên"}
ROLE_VALUES = {label: value for value, label in ROLE_LABELS.items()}
COLUMNS = ("id", "username", "full_name", "role", "active")
HEADINGS = {
    "id": "ID",
    "username": "Tài khoản",
    "full_name": "Họ tên",
    "role": "Vai trò",
    "active": "Trạng thái",
}
WIDTHS = {
    "id": 45,
    "username": 100,
    "full_name": 130,
    "role": 85,
    "active": 90,
}


def _button(parent, text, command):
    return ttk.Button(parent, text=text, command=command)


def _label(parent, text):
    return ttk.Label(parent, text=text)


class UsersView(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=16)
        self.page, self.total_pages, self.total_count = 1, 1, 0
        self.selected_id = None
        self.users_by_id = {}
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self._build_toolbar()
        self._build_table()
        self._build_form()
        self._build_pagination()
        self.refresh()

    def _build_toolbar(self):
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.search_placeholder = "Tìm tài khoản"
        self.search_entry = tk.Entry(bar, width=24, fg="gray")
        self.search_entry.insert(0, self.search_placeholder)
        self.search_entry.pack(side="left", padx=(0, 8))
        self.search_entry.bind("<FocusIn>", self._clear_search_placeholder)
        self.search_entry.bind("<FocusOut>", self._restore_search_placeholder)
        self.search_entry.bind("<Return>", lambda _event: self.handle_search())
        _label(bar, "Vai trò").pack(side="left", padx=(0, 4))
        self.role_filter = ttk.Combobox(bar, state="readonly", width=15)
        self.role_filter.configure(values=["Tất cả"] + list(ROLE_LABELS.values()))
        self.role_filter.set("Tất cả")
        self.role_filter.pack(side="left", padx=(0, 8))
        self.role_filter.bind(
            "<<ComboboxSelected>>", lambda _event: self.handle_search()
        )
        _button(bar, "Tìm", self.handle_search).pack(side="left")
        _button(bar, "Làm mới", self.refresh).pack(side="left", padx=8)

    def _clear_search_placeholder(self, _event=None):
        if self.search_entry.get() == self.search_placeholder:
            self.search_entry.delete(0, "end")
            self.search_entry.configure(fg="black")

    def _restore_search_placeholder(self, _event=None):
        if not self.search_entry.get().strip():
            self.search_entry.delete(0, "end")
            self.search_entry.insert(0, self.search_placeholder)
            self.search_entry.configure(fg="gray")

    def _search_term(self):
        value = self.search_entry.get().strip()
        return "" if value == self.search_placeholder else value

    def _build_table(self):
        wrap = ttk.Frame(self)
        wrap.grid(row=1, column=0, sticky="nsew", padx=(0, 16))
        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(
            wrap,
            columns=COLUMNS,
            show="headings",
            selectmode="browse",
            height=14,
        )
        for column in COLUMNS:
            self.tree.heading(column, text=HEADINGS[column])
            self.tree.column(
                column,
                width=WIDTHS[column],
                anchor="w" if column in ("username", "full_name") else "center",
            )
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<Configure>", self.resize_columns)

    def resize_columns(self, _event=None):
        width = self.tree.winfo_width()
        if width <= 1:
            return
        ratios = {"id": 0.08, "role": 0.19, "active": 0.20, "username": 0.24}
        minimums = {
            "id": 40,
            "username": 90,
            "full_name": 110,
            "role": 80,
            "active": 85,
        }
        used = 0
        for column, ratio in ratios.items():
            column_width = max(minimums[column], int(width * ratio))
            self.tree.column(
                column,
                width=column_width,
                minwidth=minimums[column],
                stretch=False,
            )
            used += column_width
        self.tree.column(
            "full_name",
            width=max(minimums["full_name"], width - used - 2),
            minwidth=minimums["full_name"],
            stretch=False,
        )

    def _build_form(self):
        panel = ttk.Labelframe(self, text="Thông tin tài khoản", padding=(10, 6))
        panel.grid(row=1, column=1, sticky="new")
        panel.columnconfigure(1, weight=1)
        _label(panel, "Tài khoản").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.username_entry = ttk.Entry(panel, width=20)
        self.username_entry.grid(row=0, column=1, sticky="ew", pady=2)
        _label(panel, "Mật khẩu").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.password_entry = ttk.Entry(panel, width=20, show="*")
        self.password_entry.grid(row=1, column=1, sticky="ew", pady=2)
        _label(panel, "Tên").grid(
            row=2, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.first_name_entry = ttk.Entry(panel, width=10)
        self.first_name_entry.grid(row=2, column=1, sticky="ew", pady=2)
        _label(panel, "Họ").grid(
            row=3, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.last_name_entry = ttk.Entry(panel, width=10)
        self.last_name_entry.grid(row=3, column=1, sticky="ew", pady=2)
        _label(panel, "Email").grid(
            row=4, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.email_entry = ttk.Entry(panel, width=20)
        self.email_entry.grid(row=4, column=1, sticky="ew", pady=2)
        _label(panel, "Vai trò").grid(
            row=5, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.role_combo = ttk.Combobox(panel, state="readonly", width=18)
        self.role_combo.configure(values=list(ROLE_LABELS.values()))
        self.role_combo.grid(row=5, column=1, sticky="ew", pady=2)
        self.active_var = tk.BooleanVar(value=True)
        status_row = ttk.Frame(panel)
        status_row.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(4, 2))
        ttk.Checkbutton(
            status_row, text="Đang hoạt động", variable=self.active_var
        ).pack(side="left")
        self.form_status = _label(status_row, "")
        self.form_status.pack(side="left", padx=(10, 0))
        actions = ttk.Frame(panel)
        actions.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        _button(actions, "Thêm tài khoản", self.handle_create).grid(
            row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 4)
        )
        _button(actions, "Cập nhật", self.handle_update).grid(
            row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 4)
        )
        _button(actions, "Xoá", self.handle_delete).grid(
            row=1, column=0, sticky="ew", padx=(0, 4)
        )
        _button(actions, "Làm sạch", self.handle_clear).grid(
            row=1, column=1, sticky="ew", padx=(4, 0)
        )

    def _build_pagination(self):
        bar = ttk.Frame(self)
        bar.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        self.prev_btn = _button(bar, "← Trước", self.prev_page)
        self.prev_btn.pack(side="left")
        self.page_label = _label(bar, "")
        self.page_label.pack(side="left", padx=12)
        self.next_btn = _button(bar, "Sau →", self.next_page)
        self.next_btn.pack(side="left")

    def refresh(self):
        params = {"page": self.page, "ordering": "id"}
        term = self._search_term()
        if term:
            params["search"] = term
        role_label = self.role_filter.get()
        if role_label in ROLE_VALUES:
            params["role"] = ROLE_VALUES[role_label]
        try:
            data = api.get("users", **params)
        except ApiError as exc:
            show_api_error(self, "Lỗi tải tài khoản", exc)
            return
        self.total_count = data["count"]
        results = data["results"]
        if not results and self.page > 1:
            self.page -= 1
            self.refresh()
            return
        self.users_by_id = {user["id"]: user for user in results}
        self.tree.delete(*self.tree.get_children())
        for user in results:
            full_name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
            self.tree.insert(
                "",
                "end",
                iid=str(user["id"]),
                values=(
                    user["id"],
                    user["username"],
                    full_name or "—",
                    ROLE_LABELS.get(user["role"], user["role"]),
                    "Đang hoạt động" if user["is_active"] else "Tạm khoá",
                ),
            )
        self.total_pages = max(1, (self.total_count + PAGE_SIZE - 1) // PAGE_SIZE)
        self.page_label.configure(
            text=f"Trang {self.page}/{self.total_pages} · {self.total_count} tài khoản"
        )

    def handle_search(self):
        self.page = 1
        self.refresh()

    def prev_page(self):
        self.page = self.page - 1 if self.page > 1 else self.total_pages
        self.refresh()

    def next_page(self):
        self.page = self.page + 1 if self.page < self.total_pages else 1
        self.refresh()

    def on_tree_click(self, event):
        row_id = self.tree.identify_row(event.y)
        if (
            row_id
            and self.selected_id is not None
            and row_id == str(self.selected_id)
        ):
            self.handle_clear()
            return "break"
        return None

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        user = self.users_by_id.get(int(selection[0]))
        if not user:
            return
        self.selected_id = user["id"]
        self._fill_form(user)
        self.form_status.configure(text=f"Đang sửa tài khoản #{self.selected_id}")

    def _fill_form(self, user):
        self.username_entry.delete(0, "end")
        self.username_entry.insert(0, user["username"])
        self.password_entry.delete(0, "end")
        self.first_name_entry.delete(0, "end")
        self.first_name_entry.insert(0, user.get("first_name", ""))
        self.last_name_entry.delete(0, "end")
        self.last_name_entry.insert(0, user.get("last_name", ""))
        self.email_entry.delete(0, "end")
        self.email_entry.insert(0, user.get("email", ""))
        self.role_combo.set(ROLE_LABELS.get(user["role"], user["role"]))
        self.active_var.set(bool(user["is_active"]))

    def _collect_form(self, require_password=False):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        first_name = self.first_name_entry.get().strip()
        last_name = self.last_name_entry.get().strip()
        email = self.email_entry.get().strip()
        role_label = self.role_combo.get().strip()
        if not username:
            raise ValueError("Nhập tên tài khoản.")
        if role_label not in ROLE_VALUES:
            raise ValueError("Chọn vai trò.")
        if require_password and len(password) < 6:
            raise ValueError("Mật khẩu tối thiểu 6 ký tự.")
        if password and len(password) < 6:
            raise ValueError("Mật khẩu tối thiểu 6 ký tự.")
        payload = {
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "role": ROLE_VALUES[role_label],
            "is_active": bool(self.active_var.get()),
        }
        if password:
            payload["password"] = password
        return payload

    def _submit(self, action, title):
        try:
            action()
        except ApiError as exc:
            show_api_error(self, title, exc)
            return False
        return True

    def handle_create(self):
        try:
            payload = self._collect_form(require_password=True)
        except ValueError as exc:
            self.form_status.configure(text=str(exc))
            return
        if not self._submit(
            lambda: api.post("users", payload), "Không thêm được tài khoản"
        ):
            return
        self.handle_clear()
        self.refresh()

    def handle_update(self):
        if self.selected_id is None:
            self.form_status.configure(text="Chọn một tài khoản để cập nhật.")
            return
        try:
            payload = self._collect_form()
        except ValueError as exc:
            self.form_status.configure(text=str(exc))
            return
        if not self._submit(
            lambda: api.patch(f"users/{self.selected_id}/", payload),
            "Không cập nhật được",
        ):
            return
        self.selected_id = None
        self.refresh()
        self.form_status.configure(text="Đã cập nhật tài khoản.")

    def handle_delete(self):
        if self.selected_id is None:
            self.form_status.configure(text="Chọn một tài khoản để xoá.")
            return
        user = self.users_by_id.get(self.selected_id)
        if user and user["username"] == session.username:
            self.form_status.configure(
                text="Không thể xoá tài khoản đang đăng nhập."
            )
            return
        username = user["username"] if user else f"#{self.selected_id}"
        if not messagebox.askyesno(
            "Xoá tài khoản", f"Xoá tài khoản {username}?", parent=self
        ):
            return
        if not self._submit(
            lambda: api.delete(f"users/{self.selected_id}/"),
            "Không xoá được",
        ):
            return
        self.handle_clear()
        self.refresh()

    def handle_clear(self):
        self.selected_id = None
        self.username_entry.delete(0, "end")
        self.password_entry.delete(0, "end")
        self.first_name_entry.delete(0, "end")
        self.last_name_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.role_combo.set("")
        self.active_var.set(True)
        self.form_status.configure(text="")
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())
