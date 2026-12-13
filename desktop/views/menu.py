# Hiển thị thực đơn và thao tác tìm kiếm, quản lý món theo quyền.
import tkinter as tk
from tkinter import ttk

from ..api_client import ApiError

MANAGER_GROUP = 'Quản lý'


class MenuFrame(ttk.Frame):
    """Màn hình tìm kiếm thực đơn và thêm món cho quản lý."""

    def __init__(self, app):
        super().__init__(app, padding=16)
        self.app = app
        self.search = tk.StringVar()
        self.status = tk.StringVar()
        self.item_name = tk.StringVar()
        self.item_price = tk.StringVar()
        self.category_name = tk.StringVar()
        self.is_active = tk.BooleanVar(value=True)
        self.category_ids = {}
        self._build()
        if self._is_manager():
            self._load_categories()
        self._load_items()

    def _build(self):
        header = ttk.Frame(self)
        header.pack(fill='x')

        ttk.Label(
            header,
            text='Thực đơn',
            font=('TkDefaultFont', 18, 'bold'),
        ).pack(side='left')
        ttk.Button(
            header,
            text='Đăng xuất',
            command=self.app.logout,
        ).pack(side='right')

        user = self.app.user or {}
        roles = ', '.join(user.get('roles') or []) or 'Không có vai trò'
        ttk.Label(
            header,
            text=f"{user.get('username', '')} · {roles}",
        ).pack(side='right', padx=12)

        search_bar = ttk.Frame(self)
        search_bar.pack(fill='x', pady=12)
        ttk.Label(search_bar, text='Tìm món').pack(side='left')
        search_entry = ttk.Entry(
            search_bar,
            textvariable=self.search,
            width=32,
        )
        search_entry.pack(side='left', padx=8)
        search_entry.bind('<Return>', lambda event: self._load_items())
        ttk.Button(search_bar, text='Tìm', command=self._load_items).pack(
            side='left'
        )
        ttk.Button(
            search_bar,
            text='Tải lại',
            command=self._reset_search,
        ).pack(side='left', padx=8)

        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill='both', expand=True)

        columns = ('name', 'category', 'price', 'active')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=14,
        )
        self.tree.heading('name', text='Tên món')
        self.tree.heading('category', text='Danh mục')
        self.tree.heading('price', text='Giá')
        self.tree.heading('active', text='Trạng thái')
        self.tree.column('name', width=280)
        self.tree.column('category', width=160)
        self.tree.column('price', width=110, anchor='e')
        self.tree.column('active', width=110, anchor='center')

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient='vertical',
            command=self.tree.yview,
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        if self._is_manager():
            self._build_add_form()

        ttk.Label(self, textvariable=self.status).pack(
            fill='x',
            pady=(8, 0),
        )

    def _build_add_form(self):
        form = ttk.LabelFrame(self, text='Thêm món', padding=12)
        form.pack(fill='x', pady=(12, 0))

        ttk.Label(form, text='Danh mục').grid(row=0, column=0, sticky='w')
        self.category_combo = ttk.Combobox(
            form,
            textvariable=self.category_name,
            state='readonly',
            width=22,
        )
        self.category_combo.grid(row=1, column=0, padx=(0, 12))

        ttk.Label(form, text='Tên món').grid(row=0, column=1, sticky='w')
        ttk.Entry(form, textvariable=self.item_name, width=26).grid(
            row=1,
            column=1,
            padx=(0, 12),
        )

        ttk.Label(form, text='Giá').grid(row=0, column=2, sticky='w')
        ttk.Entry(form, textvariable=self.item_price, width=14).grid(
            row=1,
            column=2,
            padx=(0, 12),
        )

        ttk.Checkbutton(
            form,
            text='Đang bán',
            variable=self.is_active,
        ).grid(row=1, column=3, padx=(0, 12))
        ttk.Button(form, text='Thêm món', command=self._add_item).grid(
            row=1,
            column=4,
        )

    def _is_manager(self):
        user = self.app.user or {}
        return bool(user.get('is_superuser')) or MANAGER_GROUP in (
            user.get('roles') or []
        )

    def _load_categories(self):
        try:
            categories = self.app.api.list_categories()
        except ApiError as exc:
            self.status.set(exc.message)
            return

        self.category_ids = {category['name']: category['id'] for category in categories}
        names = list(self.category_ids)
        self.category_combo['values'] = names
        if names and self.category_name.get() not in names:
            self.category_name.set(names[0])

    def _load_items(self):
        try:
            items = self.app.api.list_items(self.search.get().strip())
        except ApiError as exc:
            self.status.set(exc.message)
            return

        for row in self.tree.get_children():
            self.tree.delete(row)
        for item in items:
            self.tree.insert(
                '',
                'end',
                values=(
                    item.get('name', ''),
                    item.get('category_name', ''),
                    self._format_price(item.get('price')),
                    'Đang bán' if item.get('is_active') else 'Ngừng bán',
                ),
            )
        self.status.set(f'{len(items)} món')

    def _reset_search(self):
        self.search.set('')
        self._load_items()

    def _add_item(self):
        name = self.item_name.get().strip()
        category_name = self.category_name.get()
        price_text = (
            self.item_price.get().strip().replace('.', '').replace(',', '')
        )

        if not name:
            self.status.set('Nhập tên món.')
            return
        if category_name not in self.category_ids:
            self.status.set('Chọn danh mục cho món.')
            return
        if not price_text.isdigit():
            self.status.set('Giá món phải là số nguyên không âm.')
            return

        try:
            self.app.api.create_item(
                name=name,
                price=int(price_text),
                category_id=self.category_ids[category_name],
                is_active=self.is_active.get(),
            )
        except ApiError as exc:
            self.status.set(exc.message)
            return

        self.item_name.set('')
        self.item_price.set('')
        self.search.set('')
        self._load_items()
        self.status.set(f'Đã thêm món {name}.')

    @staticmethod
    def _format_price(value):
        try:
            return f'{int(float(value)):,}'.replace(',', '.')
        except (TypeError, ValueError):
            return str(value)
