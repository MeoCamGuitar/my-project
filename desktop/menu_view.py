import tkinter as tk
from tkinter import messagebox, ttk

from desktop.api_client import ApiError, api, session, show_api_error

PAGE_SIZE = 20
COLUMNS = ("id", "name", "category", "price", "unit", "status")
HEADINGS = {"id": "ID", "name": "Tên món", "category": "Danh mục", "price": "Giá", "unit": "Đơn vị", "status": "Trạng thái"}
WIDTHS = {"id": 50, "name": 220, "category": 130, "price": 110, "unit": 70, "status": 110}


def _button(parent, text, command):
    return ttk.Button(parent, text=text, command=command)


def _label(parent, text):
    return ttk.Label(parent, text=text)


class MenuView(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=16)
        self.can_manage = session.is_admin
        self.page, self.total_pages, self.total_count = 1, 1, 0
        self.selected_id = None
        self.categories = []
        self.category_by_name = {}
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self._build_toolbar()
        self._build_table()
        self._build_form()
        if not self.can_manage:
            self.right.grid_remove()
        self._build_pagination()
        self.refresh()

    def _build_toolbar(self):
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.search_placeholder = "Tìm món"
        self.search_entry = tk.Entry(bar, width=24, fg="gray")
        self.search_entry.insert(0, self.search_placeholder)
        self.search_entry.pack(side="left", padx=(0, 8))
        self.search_entry.bind("<FocusIn>", self._clear_search_placeholder)
        self.search_entry.bind("<FocusOut>", self._restore_search_placeholder)
        self.search_entry.bind("<Return>", lambda _event: self.handle_search())
        _label(bar, "Danh mục").pack(side="left", padx=(0, 4))
        self.category_filter = ttk.Combobox(bar, state="readonly", width=20)
        self.category_filter.pack(side="left", padx=(0, 8))
        self.category_filter.bind("<<ComboboxSelected>>", lambda _event: self.handle_search())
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
        right_padding = (0, 16) if self.can_manage else 0
        wrap.grid(row=1, column=0, sticky="nsew", padx=right_padding)
        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(wrap, columns=COLUMNS, show="headings", selectmode="browse", height=14)
        for column in COLUMNS:
            self.tree.heading(column, text=HEADINGS[column])
            self.tree.column(column, width=WIDTHS[column], anchor="center" if column in ("id", "unit", "status") else "w")
        self.tree.grid(row=0, column=0, sticky="nsew")
        if self.can_manage:
            self.tree.bind("<<TreeviewSelect>>", self.on_select)
            self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<Configure>", self.resize_columns)

    def resize_columns(self, _event=None):
        width = self.tree.winfo_width()
        if width <= 1:
            return
        ratios = {"id": 0.07, "category": 0.18, "price": 0.15, "unit": 0.10, "status": 0.17}
        minimums = {"id": 40, "name": 120, "category": 90, "price": 85, "unit": 55, "status": 85}
        used = 0
        for column, ratio in ratios.items():
            column_width = max(minimums[column], int(width * ratio))
            self.tree.column(column, width=column_width, minwidth=minimums[column], stretch=False)
            used += column_width
        self.tree.column("name", width=max(minimums["name"], width - used - 2), minwidth=minimums["name"], stretch=False)

    def _build_form(self):
        self.right = ttk.Frame(self)
        self.right.grid(row=1, column=1, sticky="new")
        self.right.columnconfigure(0, weight=1)
        panel = ttk.Labelframe(self.right, text="Thông tin món", padding=(10, 6))
        panel.grid(row=0, column=0, sticky="ew")
        panel.columnconfigure(1, weight=1)

        _label(panel, "Tên món").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=2)
        self.name_entry = ttk.Entry(panel, width=20)
        self.name_entry.grid(row=0, column=1, sticky="ew", pady=2)

        _label(panel, "Danh mục").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=2)
        self.category_combo = ttk.Combobox(panel, state="readonly", width=18)
        self.category_combo.grid(row=1, column=1, sticky="ew", pady=2)

        _label(panel, "Giá (đ)").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=2)
        price_row = ttk.Frame(panel)
        price_row.grid(row=2, column=1, sticky="ew", pady=2)
        price_row.columnconfigure(0, weight=1)
        self.price_entry = ttk.Entry(price_row, width=8)
        self.price_entry.grid(row=0, column=0, sticky="ew")
        _label(price_row, "Đơn vị").grid(row=0, column=1, padx=(8, 4))
        self.unit_entry = ttk.Entry(price_row, width=5)
        self.unit_entry.grid(row=0, column=2)
        self.unit_entry.insert(0, "ly")

        _label(panel, "Mô tả").grid(row=3, column=0, sticky="nw", padx=(0, 8), pady=2)
        self.description_text = tk.Text(panel, height=2, width=20, wrap="word")
        self.description_text.grid(row=3, column=1, sticky="ew", pady=2)

        self.available_var = tk.BooleanVar(value=True)
        status_row = ttk.Frame(panel)
        status_row.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(1, 2))
        ttk.Checkbutton(status_row, text="Còn bán", variable=self.available_var).pack(side="left")
        self.form_status = ttk.Label(status_row, text="")
        self.form_status.pack(side="left", padx=(10, 0))

        actions = ttk.Frame(panel)
        actions.grid(row=5, column=0, columnspan=2, sticky="ew")
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        _button(actions, "Thêm món", self.handle_create).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 4))
        _button(actions, "Cập nhật", self.handle_update).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))
        _button(actions, "Xoá", self.handle_delete).grid(row=1, column=0, sticky="ew", padx=(0, 4))
        _button(actions, "Làm sạch", self.handle_clear).grid(row=1, column=1, sticky="ew", padx=(4, 0))

        self.category_panel = CategoryManager(self.right, on_change=self.refresh)
        self.category_panel.grid(row=1, column=0, sticky="ew", pady=(8, 0))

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
        try:
            self.categories = api.list_categories()
        except ApiError as exc:
            show_api_error(self, "Lỗi tải danh mục", exc)
            return
        self._update_category_options()
        self._load_items()

    def _update_category_options(self):
        self.category_by_name = {category["name"]: category["id"] for category in self.categories}
        names = [category["name"] for category in self.categories]
        filter_values = ["Tất cả"] + names
        self.category_filter.configure(values=filter_values)
        if self.category_filter.get() not in filter_values:
            self.category_filter.set("Tất cả")
        self.category_combo.configure(values=names)
        if self.category_combo.get() not in names:
            self.category_combo.set("")

    def _load_items(self):
        params = {"page": self.page, "ordering": "id"}
        term = self._search_term()
        if term:
            params["search"] = term
        category_name = self.category_filter.get()
        if category_name and category_name != "Tất cả":
            params["category"] = self.category_by_name[category_name]
        try:
            data = api.get("items", **params)
        except ApiError as exc:
            show_api_error(self, "Lỗi tải thực đơn", exc)
            return
        self.total_count = data["count"]
        results = data["results"]
        if not results and self.page > 1:
            self.page -= 1
            self._load_items()
            return
        self.tree.delete(*self.tree.get_children())
        for row in results:
            self.tree.insert("", "end", iid=str(row["id"]), values=(row["id"], row["name"], row["category_name"], self._format_price(row["price"]), row["unit"], "Đang bán" if row["is_available"] else "Ngừng bán"))
        self.total_pages = max(1, (self.total_count + PAGE_SIZE - 1) // PAGE_SIZE)
        self.page_label.configure(text=f"Trang {self.page}/{self.total_pages} · {self.total_count} món")

    @staticmethod
    def _format_price(value):
        try:
            return f"{float(value):,.0f} đ"
        except (TypeError, ValueError):
            return str(value)

    def handle_search(self):
        self.page = 1
        self._load_items()

    def prev_page(self):
        self.page = self.page - 1 if self.page > 1 else self.total_pages
        self._load_items()

    def next_page(self):
        self.page = self.page + 1 if self.page < self.total_pages else 1
        self._load_items()

    def on_tree_click(self, event):
        if not self.can_manage:
            return None
        row_id = self.tree.identify_row(event.y)
        if row_id and self.selected_id is not None and row_id == str(self.selected_id):
            self.handle_clear()
            return "break"
        return None

    def on_select(self, _event=None):
        if not self.can_manage:
            return
        selection = self.tree.selection()
        if not selection:
            return
        item_id = int(selection[0])
        try:
            row = api.get(f"items/{item_id}/")
        except ApiError as exc:
            show_api_error(self, "Lỗi tải món", exc)
            return
        self.selected_id = item_id
        self._fill_form(row)
        self.form_status.configure(text=f"Đang sửa món #{item_id}")

    def _fill_form(self, row):
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, row["name"])
        self.category_combo.set(row["category_name"])
        self.price_entry.delete(0, "end")
        self.price_entry.insert(0, f"{float(row['price']):.0f}")
        self.unit_entry.delete(0, "end")
        self.unit_entry.insert(0, row["unit"])
        self.description_text.delete("1.0", "end")
        self.description_text.insert("1.0", row["description"])
        self.available_var.set(bool(row["is_available"]))

    def _collect_form(self):
        name = self.name_entry.get().strip()
        category_name = self.category_combo.get().strip()
        price_raw = self.price_entry.get().strip().replace(",", "").replace(" ", "")
        unit = self.unit_entry.get().strip() or "ly"
        description = self.description_text.get("1.0", "end").strip()
        if not name:
            raise ValueError("Nhập tên món.")
        if category_name not in self.category_by_name:
            raise ValueError("Chọn danh mục cho món.")
        try:
            price = float(price_raw)
        except ValueError as exc:
            raise ValueError("Giá không hợp lệ.") from exc
        if price <= 0:
            raise ValueError("Giá phải lớn hơn 0.")
        return {"name": name, "category": self.category_by_name[category_name], "price": f"{price:.0f}", "unit": unit, "description": description, "is_available": bool(self.available_var.get())}

    def _submit(self, action, title):
        try:
            action()
        except ApiError as exc:
            show_api_error(self, title, exc)
            return False
        return True

    def handle_create(self):
        try:
            payload = self._collect_form()
        except ValueError as exc:
            self.form_status.configure(text=str(exc))
            return
        if not self._submit(lambda: api.post("items", payload), "Không thêm được món"):
            return
        self.handle_clear()
        self.page = 1
        self.refresh()

    def handle_update(self):
        if self.selected_id is None:
            self.form_status.configure(text="Chọn một món để cập nhật.")
            return
        try:
            payload = self._collect_form()
        except ValueError as exc:
            self.form_status.configure(text=str(exc))
            return
        if not self._submit(lambda: api.patch(f"items/{self.selected_id}/", payload), "Không cập nhật được"):
            return
        self.selected_id = None
        self.refresh()
        self.form_status.configure(text="Đã cập nhật món.")

    def handle_delete(self):
        if self.selected_id is None:
            self.form_status.configure(text="Chọn một món để xoá.")
            return
        if not messagebox.askyesno("Xoá món", f"Xoá món #{self.selected_id}?", parent=self):
            return
        if not self._submit(lambda: api.delete(f"items/{self.selected_id}/"), "Không xoá được"):
            return
        self.handle_clear()
        self.refresh()

    def handle_clear(self):
        self.selected_id = None
        self.name_entry.delete(0, "end")
        self.category_combo.set("")
        self.price_entry.delete(0, "end")
        self.unit_entry.delete(0, "end")
        self.unit_entry.insert(0, "ly")
        self.description_text.delete("1.0", "end")
        self.available_var.set(True)
        self.form_status.configure(text="")
        self.tree.selection_remove(*self.tree.selection())


class CategoryManager(ttk.Frame):
    def __init__(self, master, on_change):
        super().__init__(master)
        self.on_change = on_change
        self.selected_id = None
        panel = ttk.Labelframe(self, text="Quản lý danh mục", padding=(8, 6))
        panel.pack(fill="x")
        panel.columnconfigure(1, weight=1)
        _label(panel, "Tên danh mục").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.name_entry = ttk.Entry(panel)
        self.name_entry.grid(row=0, column=1, sticky="ew")
        tree_wrap = ttk.Frame(panel)
        tree_wrap.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 2))
        tree_wrap.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(tree_wrap, columns=("id", "name"), show="headings", height=4, selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Tên danh mục")
        self.tree.column("id", width=44, anchor="center")
        self.tree.column("name", width=180)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.grid(row=0, column=1, sticky="ns")
        self.status = _label(panel, "")
        self.status.grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 2))
        buttons = ttk.Frame(panel)
        buttons.grid(row=3, column=0, columnspan=2, sticky="ew")
        _button(buttons, "Thêm", self.add_category).pack(side="left")
        _button(buttons, "Đổi tên", self.rename_category).pack(side="left", padx=8)
        _button(buttons, "Xoá", self.delete_category).pack(side="left")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<Configure>", self.resize_columns)
        self.name_entry.bind("<Return>", lambda _event: self.add_category())
        self.reload()

    def resize_columns(self, _event=None):
        width = self.tree.winfo_width()
        if width <= 1:
            return
        id_width = max(44, int(width * 0.14))
        self.tree.column("id", width=id_width, minwidth=44, stretch=False)
        self.tree.column("name", width=max(120, width - id_width - 2), minwidth=120, stretch=True)

    def reload(self):
        try:
            categories = api.list_categories()
        except ApiError as exc:
            show_api_error(self, "Lỗi tải danh mục", exc)
            return
        self.tree.delete(*self.tree.get_children())
        for category in categories:
            self.tree.insert("", "end", iid=str(category["id"]), values=(category["id"], category["name"]))

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        category_id = int(selection[0])
        values = self.tree.item(selection[0], "values")
        self.selected_id = category_id
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, values[1])
        self.status.configure(text=f"Đang sửa danh mục #{category_id}")

    def on_tree_click(self, event):
        row_id = self.tree.identify_row(event.y)
        if not row_id:
            return None
        if self.selected_id is not None and row_id == str(self.selected_id):
            self.clear_form()
            return "break"
        return None

    def clear_form(self):
        self.selected_id = None
        self.name_entry.delete(0, "end")
        self.status.configure(text="")
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())

    def _submit(self, action, title):
        try:
            action()
        except ApiError as exc:
            show_api_error(self, title, exc)
            return False
        return True

    def add_category(self):
        name = self.name_entry.get().strip()
        if not name:
            self.status.configure(text="Nhập tên danh mục.")
            return
        if not self._submit(lambda: api.post("categories", {"name": name}), "Không thêm được"):
            return
        self.clear_form()
        self.reload()
        self.on_change()

    def rename_category(self):
        if self.selected_id is None:
            self.status.configure(text="Chọn một danh mục để đổi tên.")
            return
        name = self.name_entry.get().strip()
        if not name:
            self.status.configure(text="Nhập tên mới.")
            return
        if not self._submit(lambda: api.patch(f"categories/{self.selected_id}/", {"name": name}), "Không đổi được"):
            return
        self.clear_form()
        self.reload()
        self.on_change()

    def delete_category(self):
        if self.selected_id is None:
            self.status.configure(text="Chọn một danh mục để xoá.")
            return
        if not messagebox.askyesno("Xoá danh mục", f"Xoá danh mục #{self.selected_id}?", parent=self):
            return
        if not self._submit(lambda: api.delete(f"categories/{self.selected_id}/"), "Không xoá được"):
            return
        self.clear_form()
        self.reload()
        self.on_change()
