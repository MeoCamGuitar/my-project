import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from desktop.api_client import ApiError, api, show_api_error

PAGE_SIZE = 20
STATUS_LABELS = {
    "pending": "Chờ xử lý",
    "paid": "Đã thanh toán",
    "cancelled": "Đã huỷ",
}
STATUS_VALUES = {label: value for value, label in STATUS_LABELS.items()}
COLUMNS = ("id", "customer", "status", "total", "created_at")
HEADINGS = {
    "id": "ID",
    "customer": "Khách hàng",
    "status": "Trạng thái",
    "total": "Tổng tiền",
    "created_at": "Ngày tạo",
}
WIDTHS = {
    "id": 45,
    "customer": 140,
    "status": 100,
    "total": 100,
    "created_at": 120,
}


def _button(parent, text, command):
    return ttk.Button(parent, text=text, command=command)


def _label(parent, text):
    return ttk.Label(parent, text=text)


def _money(value):
    try:
        return f"{float(value):,.0f} đ"
    except (TypeError, ValueError):
        return str(value)


def _date_text(value):
    try:
        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        ).strftime("%d/%m/%Y %H:%M")
    except (TypeError, ValueError):
        return str(value)


class OrdersView(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=16)
        self.page, self.total_pages, self.total_count = 1, 1, 0
        self.selected_id = None
        self.selected_status = None
        self.items_by_name = {}
        self.cart = {}
        self.orders_by_id = {}
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self._build_toolbar()
        self._build_table()
        self._build_panels()
        self._build_pagination()
        self.refresh()

    def _build_toolbar(self):
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.search_placeholder = "Tìm đơn hàng"
        self.search_entry = tk.Entry(bar, width=24, fg="gray")
        self.search_entry.insert(0, self.search_placeholder)
        self.search_entry.pack(side="left", padx=(0, 8))
        self.search_entry.bind("<FocusIn>", self._clear_search_placeholder)
        self.search_entry.bind("<FocusOut>", self._restore_search_placeholder)
        self.search_entry.bind("<Return>", lambda _event: self.handle_search())
        _label(bar, "Trạng thái").pack(side="left", padx=(0, 4))
        self.status_filter = ttk.Combobox(bar, state="readonly", width=15)
        self.status_filter.configure(values=["Tất cả"] + list(STATUS_LABELS.values()))
        self.status_filter.set("Tất cả")
        self.status_filter.pack(side="left", padx=(0, 8))
        self.status_filter.bind(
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
                anchor="w" if column == "customer" else "center",
            )
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<Configure>", self.resize_columns)

    def resize_columns(self, _event=None):
        width = self.tree.winfo_width()
        if width <= 1:
            return
        ratios = {"id": 0.08, "status": 0.19, "total": 0.20, "created_at": 0.25}
        minimums = {
            "id": 40,
            "customer": 110,
            "status": 85,
            "total": 85,
            "created_at": 105,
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
            "customer",
            width=max(minimums["customer"], width - used - 2),
            minwidth=minimums["customer"],
            stretch=False,
        )

    def _build_panels(self):
        self.right = ttk.Frame(self)
        self.right.grid(row=1, column=1, sticky="new")
        self.right.columnconfigure(0, weight=1)

        create = ttk.Labelframe(self.right, text="Tạo đơn hàng", padding=(10, 6))
        create.grid(row=0, column=0, sticky="ew")
        create.columnconfigure(1, weight=1)
        _label(create, "Khách hàng").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.customer_entry = ttk.Entry(create, width=20)
        self.customer_entry.grid(row=0, column=1, sticky="ew", pady=2)
        _label(create, "Ghi chú").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.note_entry = ttk.Entry(create, width=20)
        self.note_entry.grid(row=1, column=1, sticky="ew", pady=2)
        _label(create, "Món").grid(
            row=2, column=0, sticky="w", padx=(0, 8), pady=2
        )
        self.item_combo = ttk.Combobox(create, state="readonly", width=26)
        self.item_combo.grid(row=2, column=1, sticky="ew", pady=2)
        _label(create, "Số lượng").grid(
            row=3, column=0, sticky="w", padx=(0, 8), pady=2
        )
        qty_row = ttk.Frame(create)
        qty_row.grid(row=3, column=1, sticky="ew", pady=2)
        self.qty_entry = ttk.Entry(qty_row, width=6)
        self.qty_entry.insert(0, "1")
        self.qty_entry.pack(side="left")
        _button(qty_row, "Thêm món", self.add_to_cart).pack(
            side="left", padx=(8, 0)
        )
        cart_wrap = ttk.Frame(create)
        cart_wrap.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(6, 2))
        cart_wrap.columnconfigure(0, weight=1)
        self.cart_tree = ttk.Treeview(
            cart_wrap,
            columns=("name", "quantity", "subtotal"),
            show="headings",
            height=3,
            selectmode="browse",
        )
        self.cart_tree.heading("name", text="Món")
        self.cart_tree.heading("quantity", text="SL")
        self.cart_tree.heading("subtotal", text="Tạm tính")
        self.cart_tree.column("name", width=130)
        self.cart_tree.column("quantity", width=45, anchor="center")
        self.cart_tree.column("subtotal", width=85, anchor="e")
        self.cart_tree.grid(row=0, column=0, sticky="ew")
        cart_scroll = ttk.Scrollbar(
            cart_wrap, orient="vertical", command=self.cart_tree.yview
        )
        self.cart_tree.configure(yscrollcommand=cart_scroll.set)
        cart_scroll.grid(row=0, column=1, sticky="ns")
        summary_row = ttk.Frame(create)
        summary_row.grid(row=5, column=0, columnspan=2, sticky="ew")
        self.remove_cart_btn = _button(
            summary_row, "Bỏ món", self.remove_cart_item
        )
        self.remove_cart_btn.pack(side="left")
        self.total_label = _label(summary_row, "Tổng: 0 đ")
        self.total_label.pack(side="right")
        actions = ttk.Frame(create)
        actions.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        _button(actions, "Tạo đơn", self.handle_create).grid(
            row=0, column=0, sticky="ew", padx=(0, 4)
        )
        _button(actions, "Làm sạch", self.clear_order_form).grid(
            row=0, column=1, sticky="ew", padx=(4, 0)
        )

        selected = ttk.Labelframe(
            self.right, text="Đơn đang chọn", padding=(10, 6)
        )
        selected.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        selected.columnconfigure(1, weight=1)
        self.order_info = ttk.Label(
            selected, text="Chưa chọn đơn.", wraplength=260, justify="left"
        )
        self.order_info.grid(row=0, column=0, columnspan=2, sticky="w")
        _label(selected, "Trạng thái").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=(6, 2)
        )
        self.status_combo = ttk.Combobox(selected, state="readonly", width=16)
        self.status_combo.configure(values=list(STATUS_LABELS.values()))
        self.status_combo.grid(row=1, column=1, sticky="ew", pady=(6, 2))
        sel_actions = ttk.Frame(selected)
        sel_actions.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        sel_actions.columnconfigure(0, weight=1)
        sel_actions.columnconfigure(1, weight=1)
        self.update_status_btn = _button(
            sel_actions, "Cập nhật trạng thái", self.handle_update_status
        )
        self.update_status_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.delete_order_btn = _button(
            sel_actions, "Xoá đơn", self.handle_delete_order
        )
        self.delete_order_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        self._refresh_cart()
        self._set_order_action_state(locked=False)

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
        if self._load_items():
            self._load_orders()

    def _load_items(self):
        try:
            items = api.list_all("items", ordering="id", is_available="true")
        except ApiError as exc:
            show_api_error(self, "Lỗi tải thực đơn", exc)
            return False
        self.items_by_name = {item["name"]: item for item in items}
        names = list(self.items_by_name)
        self.item_combo.configure(values=names)
        if self.item_combo.get() not in names:
            self.item_combo.set(names[0] if names else "")
        return True

    def _load_orders(self):
        if self.selected_id is not None:
            self.clear_selected()
        params = {"page": self.page, "ordering": "-id"}
        term = self._search_term()
        if term:
            params["search"] = term
        status_label = self.status_filter.get()
        if status_label in STATUS_VALUES:
            params["status"] = STATUS_VALUES[status_label]
        try:
            data = api.get("orders", **params)
        except ApiError as exc:
            show_api_error(self, "Lỗi tải đơn hàng", exc)
            return
        self.total_count = data["count"]
        results = data["results"]
        if not results and self.page > 1:
            self.page -= 1
            self._load_orders()
            return
        self.orders_by_id = {row["id"]: row for row in results}
        self.tree.delete(*self.tree.get_children())
        for row in results:
            customer = row.get("customer_name") or "Khách lẻ"
            self.tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(
                    row["id"],
                    customer,
                    STATUS_LABELS.get(row["status"], row["status"]),
                    _money(row["total"]),
                    _date_text(row["created_at"]),
                ),
            )
        self.total_pages = max(1, (self.total_count + PAGE_SIZE - 1) // PAGE_SIZE)
        self.page_label.configure(
            text=f"Trang {self.page}/{self.total_pages} · {self.total_count} đơn"
        )

    def handle_search(self):
        self.page = 1
        self._load_orders()

    def prev_page(self):
        self.page = self.page - 1 if self.page > 1 else self.total_pages
        self._load_orders()

    def next_page(self):
        self.page = self.page + 1 if self.page < self.total_pages else 1
        self._load_orders()

    def add_to_cart(self):
        name = self.item_combo.get()
        if name not in self.items_by_name:
            messagebox.showwarning("Thiếu thông tin", "Chọn món.", parent=self)
            return
        try:
            quantity = int(self.qty_entry.get().strip())
        except ValueError:
            quantity = 0
        if quantity <= 0:
            messagebox.showwarning(
                "Sai số lượng", "Số lượng phải lớn hơn 0.", parent=self
            )
            return
        item = self.items_by_name[name]
        item_id = item["id"]
        if item_id in self.cart:
            self.cart[item_id]["quantity"] += quantity
        else:
            self.cart[item_id] = {
                "name": item["name"],
                "price": float(item["price"]),
                "quantity": quantity,
            }
        self.qty_entry.delete(0, "end")
        self.qty_entry.insert(0, "1")
        self._refresh_cart()

    def remove_cart_item(self):
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showinfo("Chọn món", "Chọn món cần bỏ.", parent=self)
            return
        self.cart.pop(int(selection[0]), None)
        self._refresh_cart()

    def _refresh_cart(self):
        self.cart_tree.delete(*self.cart_tree.get_children())
        total = 0
        for item_id, item in sorted(self.cart.items()):
            subtotal = item["price"] * item["quantity"]
            total += subtotal
            self.cart_tree.insert(
                "",
                "end",
                iid=str(item_id),
                values=(
                    item["name"],
                    item["quantity"],
                    _money(subtotal),
                ),
            )
        self.total_label.configure(text=f"Tổng: {_money(total)}")
        self._update_cart_actions()

    def _update_cart_actions(self):
        self.remove_cart_btn.configure(
            state="normal" if self.cart else "disabled"
        )

    def clear_order_form(self):
        self.customer_entry.delete(0, "end")
        self.note_entry.delete(0, "end")
        self.qty_entry.delete(0, "end")
        self.qty_entry.insert(0, "1")
        self.cart.clear()
        self._refresh_cart()

    def _submit(self, action, title):
        try:
            action()
        except ApiError as exc:
            show_api_error(self, title, exc)
            return False
        return True

    def handle_create(self):
        if not self.cart:
            messagebox.showwarning(
                "Chưa có món", "Thêm ít nhất một món.", parent=self
            )
            return
        payload = {
            "customer_name": self.customer_entry.get().strip(),
            "note": self.note_entry.get().strip(),
            "status": "pending",
            "items": [
                {"menu_item": item_id, "quantity": item["quantity"]}
                for item_id, item in self.cart.items()
            ],
        }
        if not self._submit(
            lambda: api.post("orders", payload), "Không tạo được đơn"
        ):
            return
        self.clear_order_form()
        self.page = 1
        self.refresh()

    def on_tree_click(self, event):
        row_id = self.tree.identify_row(event.y)
        if (
            row_id
            and self.selected_id is not None
            and row_id == str(self.selected_id)
        ):
            self.clear_selected()
            return "break"
        return None

    def _set_order_action_state(self, locked=False):
        enabled = self.selected_id is not None and not locked
        state = "normal" if enabled else "disabled"
        self.update_status_btn.configure(state=state)
        self.delete_order_btn.configure(state=state)
        self.status_combo.configure(
            state="readonly" if enabled else "disabled"
        )

    def clear_selected(self):
        self.selected_id = None
        self.selected_status = None
        self.order_info.configure(text="Chưa chọn đơn.")
        self.status_combo.set("")
        self._set_order_action_state(locked=False)
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        self._load_order_detail(int(selection[0]))

    def _load_order_detail(self, order_id):
        try:
            order = api.get(f"orders/{order_id}/")
        except ApiError as exc:
            show_api_error(self, "Lỗi tải đơn", exc)
            return
        self.selected_id = order_id
        self.selected_status = order["status"]
        self._show_order(order)

    def _show_order(self, order):
        items_text = (
            ", ".join(
                f"{item['menu_item_name']} x{item['quantity']}"
                for item in order["items"]
            )
            or "Không có món"
        )
        customer = order.get("customer_name") or "Khách lẻ"
        locked = order["status"] != "pending"
        lines = [
            f"Đơn #{order['id']} · {customer} · Tổng {_money(order['total'])}",
            f"Món: {items_text}",
        ]
        if order.get("note"):
            lines.append(f"Ghi chú: {order['note']}")
        if locked:
            lines.append("Đơn đã thanh toán/huỷ: không thể sửa hoặc xoá.")
        self.order_info.configure(text="\n".join(lines))
        self.status_combo.set(
            STATUS_LABELS.get(order["status"], order["status"])
        )
        self._set_order_action_state(locked=locked)

    def handle_update_status(self):
        if self.selected_id is None:
            messagebox.showinfo(
                "Chọn đơn", "Chọn một đơn để cập nhật.", parent=self
            )
            return
        if self.selected_status != "pending":
            messagebox.showinfo(
                "Đơn đã khoá",
                "Chỉ cập nhật được đơn đang chờ xử lý.",
                parent=self,
            )
            return
        status_label = self.status_combo.get()
        if status_label not in STATUS_VALUES:
            messagebox.showwarning(
                "Thiếu thông tin", "Chọn trạng thái.", parent=self
            )
            return
        order_id = self.selected_id
        if not self._submit(
            lambda: api.patch(
                f"orders/{order_id}/", {"status": STATUS_VALUES[status_label]}
            ),
            "Không cập nhật được",
        ):
            return
        self._load_orders()
        if self.tree.exists(str(order_id)):
            self.tree.selection_set(str(order_id))
            self.tree.see(str(order_id))
        self._load_order_detail(order_id)

    def handle_delete_order(self):
        if self.selected_id is None:
            messagebox.showinfo("Chọn đơn", "Chọn một đơn để xoá.", parent=self)
            return
        if self.selected_status != "pending":
            messagebox.showinfo(
                "Đơn đã khoá",
                "Chỉ xoá được đơn đang chờ xử lý.",
                parent=self,
            )
            return
        if not messagebox.askyesno(
            "Xoá đơn", f"Xoá đơn #{self.selected_id}?", parent=self
        ):
            return
        if not self._submit(
            lambda: api.delete(f"orders/{self.selected_id}/"), "Không xoá được"
        ):
            return
        self.clear_selected()
        self.refresh()
