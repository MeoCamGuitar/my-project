from datetime import date, timedelta
from math import ceil
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import matplotlib

matplotlib.use("TkAgg")

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from desktop.api_client import ApiError, api, show_api_error

DEFAULT_REPORT_DAYS = 90


def _money(value):
    try:
        return f"{float(value):,.0f} đ"
    except (TypeError, ValueError):
        return str(value)


def _count(value):
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return str(value)


def _tick_positions(count, max_ticks=10):
    if count <= 0:
        return []
    step = max(1, ceil(count / max_ticks))
    positions = list(range(0, count, step))
    if positions[-1] != count - 1:
        positions.append(count - 1)
    return positions


class ReportsView(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=16)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self._build_summary()
        self._build_filters()
        self._build_charts()
        self.refresh()

    def _build_summary(self):
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.summary_labels = {}
        metrics = (
            ("total_revenue", "Doanh thu"),
            ("total_orders", "Đơn hàng"),
            ("total_items_sold", "Món đã bán"),
            ("menu_items_count", "Tổng số món"),
        )
        for column, (key, title) in enumerate(metrics):
            label = ttk.Label(bar, text=f"{title}: —")
            label.grid(row=0, column=column, sticky="w", padx=(0, 18))
            self.summary_labels[key] = (label, title)
        bar.columnconfigure(len(metrics), weight=1)

    def _build_filters(self):
        bar = ttk.Frame(self)
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        today = date.today()
        ttk.Label(bar, text="Từ ngày").pack(side="left")
        self.from_entry = ttk.Entry(bar, width=12)
        self.from_entry.insert(
            0,
            (today - timedelta(days=DEFAULT_REPORT_DAYS - 1)).isoformat(),
        )
        self.from_entry.pack(side="left", padx=(6, 12))
        ttk.Label(bar, text="Đến ngày").pack(side="left")
        self.to_entry = ttk.Entry(bar, width=12)
        self.to_entry.insert(0, today.isoformat())
        self.to_entry.pack(side="left", padx=(6, 12))
        ttk.Button(bar, text="Xem", command=self.refresh).pack(side="left")
        ttk.Button(
            bar, text="Xuất Excel", command=self.export_excel
        ).pack(side="left", padx=(8, 0))
        self.status = ttk.Label(bar, text="")
        self.status.pack(side="left", padx=(12, 0))

    def _build_charts(self):
        notebook = ttk.Notebook(self)
        notebook.grid(row=2, column=0, sticky="nsew")
        self.day_tab = ttk.Frame(notebook, padding=4)
        self.top_tab = ttk.Frame(notebook, padding=4)
        self.category_tab = ttk.Frame(notebook, padding=4)
        notebook.add(self.day_tab, text="Doanh thu theo ngày")
        notebook.add(self.top_tab, text="Top món bán chạy")
        notebook.add(self.category_tab, text="Doanh thu theo danh mục")
        self.day_figure, self.day_axes, self.day_canvas = self._make_chart(
            self.day_tab
        )
        self.top_figure, self.top_axes, self.top_canvas = self._make_chart(
            self.top_tab
        )
        self.category_figure, self.category_axes, self.category_canvas = (
            self._make_chart(self.category_tab)
        )

    @staticmethod
    def _make_chart(parent):
        figure = Figure(figsize=(7, 4), dpi=100)
        axes = figure.add_subplot(111)
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return figure, axes, canvas

    def _date_range(self):
        try:
            start = date.fromisoformat(self.from_entry.get().strip())
            end = date.fromisoformat(self.to_entry.get().strip())
        except ValueError as exc:
            raise ValueError("Ngày phải có dạng YYYY-MM-DD.") from exc
        if start > end:
            raise ValueError("Từ ngày phải trước Đến ngày.")
        return start, end

    def refresh(self):
        try:
            start, end = self._date_range()
        except ValueError as exc:
            self.status.configure(text=str(exc))
            return
        self.status.configure(text="")
        date_params = {
            "from": start.isoformat(),
            "to": end.isoformat(),
        }
        try:
            summary = api.get("reports/summary", **date_params)
            by_day = api.get(
                "reports/revenue-by-day",
                **date_params,
            )
            top_items = api.get(
                "reports/top-items", limit=10, **date_params
            )
            by_category = api.get(
                "reports/by-category", **date_params
            )
        except ApiError as exc:
            show_api_error(self, "Lỗi tải thống kê", exc)
            return
        self._update_summary(summary)
        self._draw_by_day(by_day["results"])
        self._draw_top_items(top_items)
        self._draw_by_category(by_category)

    def export_excel(self):
        try:
            start, end = self._date_range()
        except ValueError as exc:
            self.status.configure(text=str(exc))
            return
        date_params = {
            "from": start.isoformat(),
            "to": end.isoformat(),
        }
        try:
            content = api.download("reports/export", **date_params)
        except ApiError as exc:
            show_api_error(self, "Lỗi xuất Excel", exc)
            return
        default_name = (
            f"bao-cao-{start:%Y%m%d}-{end:%Y%m%d}.xlsx"
        )
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Lưu báo cáo Excel",
            defaultextension=".xlsx",
            initialfile=default_name,
            filetypes=[("Excel workbook", "*.xlsx")],
        )
        if not path:
            return
        try:
            Path(path).write_bytes(content)
        except OSError as exc:
            messagebox.showerror(
                "Lỗi lưu tệp",
                f"Không ghi được tệp:\n{exc}",
                parent=self,
            )
            return
        self.status.configure(text=f"Đã xuất: {Path(path).name}")
        messagebox.showinfo(
            "Xuất Excel thành công",
            f"Đã lưu báo cáo tại:\n{path}",
            parent=self,
        )

    def _update_summary(self, summary):
        values = {
            "total_revenue": _money(summary["total_revenue"]),
            "total_orders": _count(summary["total_orders"]),
            "total_items_sold": _count(summary["total_items_sold"]),
            "menu_items_count": _count(summary["menu_items_count"]),
        }
        for key, (label, title) in self.summary_labels.items():
            label.configure(text=f"{title}: {values[key]}")

    @staticmethod
    def _empty_message(axes):
        axes.text(
            0.5,
            0.5,
            "Không có dữ liệu",
            ha="center",
            va="center",
            transform=axes.transAxes,
        )

    def _draw_by_day(self, rows):
        axes = self.day_axes
        axes.clear()
        if rows:
            labels = [f"{row['date'][8:10]}/{row['date'][5:7]}" for row in rows]
            values = [float(row["revenue"]) / 1_000_000 for row in rows]
            marker_options = (
                {"marker": "o", "markersize": 4}
                if len(rows) <= 31
                else {}
            )
            axes.plot(
                range(len(rows)),
                values,
                linewidth=1.5,
                **marker_options,
            )
            tick_positions = _tick_positions(len(labels))
            axes.set_xticks(tick_positions)
            axes.set_xticklabels(
                [labels[index] for index in tick_positions], fontsize=8
            )
            axes.set_ylabel("Triệu đồng")
            axes.grid(axis="y", alpha=0.3)
        else:
            self._empty_message(axes)
        axes.set_title("Doanh thu theo ngày")
        self.day_figure.tight_layout()
        self.day_canvas.draw()

    def _draw_top_items(self, rows):
        axes = self.top_axes
        axes.clear()
        if rows:
            data = rows[::-1]
            names = [row["name"] for row in data]
            quantities = [row["quantity"] for row in data]
            axes.barh(names, quantities)
            axes.set_xlabel("Số lượng")
            for index, value in enumerate(quantities):
                axes.text(value, index, f" {value}", va="center", fontsize=8)
            axes.tick_params(axis="y", labelsize=8)
        else:
            self._empty_message(axes)
        axes.set_title("Top món bán chạy")
        self.top_figure.tight_layout()
        self.top_canvas.draw()

    def _draw_by_category(self, rows):
        axes = self.category_axes
        axes.clear()
        if rows:
            names = [row["category"] for row in rows]
            values = [float(row["revenue"]) / 1_000_000 for row in rows]
            axes.bar(names, values)
            axes.set_ylabel("Triệu đồng")
            axes.tick_params(axis="x", labelsize=8)
            for index, value in enumerate(values):
                axes.text(
                    index,
                    value,
                    f"{value:.1f}",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                )
        else:
            self._empty_message(axes)
        axes.set_title("Doanh thu theo danh mục")
        self.category_figure.tight_layout()
        self.category_canvas.draw()
