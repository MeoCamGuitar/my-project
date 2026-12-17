from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from cafe.services import (
    get_revenue_by_category,
    get_revenue_by_day,
    get_summary,
    get_top_items,
)

PRIMARY = "6F4E37"
PRIMARY_DARK = "4E3425"
TEXT = "2E241E"
MUTED = "7D6E63"
BORDER_COLOR = "D9CBBF"

TITLE_FONT = Font(name="Calibri", size=16, bold=True, color=PRIMARY_DARK)
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=11, color=TEXT)
MUTED_FONT = Font(name="Calibri", size=10, italic=True, color=MUTED)
HEADER_FILL = PatternFill("solid", fgColor=PRIMARY)
THIN_SIDE = Side(style="thin", color=BORDER_COLOR)
CELL_BORDER = Border(
    left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE
)
MONEY_FORMAT = "#,##0"


def _style_table_header(worksheet, row, column_count):
    for column in range(1, column_count + 1):
        cell = worksheet.cell(row=row, column=column)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.border = CELL_BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center")
    worksheet.freeze_panes = worksheet.cell(row=row + 1, column=1)


def _autofit(worksheet, minimum=14, maximum=42):
    for column_cells in worksheet.columns:
        column_index = column_cells[0].column
        length = max(
            len(str(cell.value)) if cell.value is not None else 0
            for cell in column_cells
        )
        width = max(minimum, min(maximum, length + 2))
        worksheet.column_dimensions[get_column_letter(column_index)].width = (
            width
        )


def _write_table(
    worksheet, headers, rows, money_columns=(), center_columns=()
):
    worksheet.append(list(headers))
    for row in rows:
        worksheet.append(list(row))
    _style_table_header(worksheet, 1, len(headers))
    for row_index in range(2, len(rows) + 2):
        for column_index in range(1, len(headers) + 1):
            cell = worksheet.cell(row=row_index, column=column_index)
            cell.font = BODY_FONT
            cell.border = CELL_BORDER
            if column_index in money_columns:
                cell.number_format = MONEY_FORMAT
                cell.alignment = Alignment(horizontal="right")
            elif column_index in center_columns:
                cell.alignment = Alignment(horizontal="center")
    worksheet.sheet_view.showGridLines = False
    _autofit(worksheet)


def _build_summary_sheet(worksheet, date_from, date_to, summary):
    worksheet.title = "Tổng quan"
    worksheet.sheet_view.showGridLines = False
    worksheet.merge_cells("A1:B1")
    title_cell = worksheet["A1"]
    title_cell.value = "BÁO CÁO DOANH THU CAFÉ TLU"
    title_cell.font = TITLE_FONT
    title_cell.alignment = Alignment(horizontal="center")
    worksheet.row_dimensions[1].height = 26

    info_rows = [
        ("Từ ngày", date_from.isoformat()),
        ("Đến ngày", date_to.isoformat()),
    ]
    for row_index, (label, value) in enumerate(info_rows, start=2):
        worksheet.cell(row=row_index, column=1, value=label).font = BODY_FONT
        worksheet.cell(row=row_index, column=2, value=value).font = BODY_FONT

    header_row = 5
    worksheet.cell(row=header_row, column=1, value="Chỉ số")
    worksheet.cell(row=header_row, column=2, value="Giá trị")
    _style_table_header(worksheet, header_row, 2)
    metrics = [
        ("Doanh thu", summary["total_revenue"], MONEY_FORMAT),
        ("Số đơn đã thanh toán", summary["total_orders"], "0"),
        ("Số món đã bán", summary["total_items_sold"], "0"),
        (
            "Tổng số món trong thực đơn",
            summary["menu_items_count"],
            "0",
        ),
    ]
    for offset, (label, value, number_format) in enumerate(metrics, start=1):
        row_index = header_row + offset
        label_cell = worksheet.cell(
            row=row_index, column=1, value=label
        )
        value_cell = worksheet.cell(
            row=row_index, column=2, value=float(value)
            if number_format == MONEY_FORMAT
            else int(value)
        )
        label_cell.font = BODY_FONT
        value_cell.font = BODY_FONT
        label_cell.border = CELL_BORDER
        value_cell.border = CELL_BORDER
        value_cell.number_format = number_format
        value_cell.alignment = Alignment(horizontal="right")

    note_row = header_row + len(metrics) + 2
    worksheet.merge_cells(
        start_row=note_row, start_column=1, end_row=note_row, end_column=2
    )
    note_cell = worksheet.cell(
        row=note_row,
        column=1,
        value=(
            "Chỉ tính các đơn đã thanh toán trong khoảng ngày đã chọn. "
            "Tổng số món là toàn bộ thực đơn."
        ),
    )
    note_cell.font = MUTED_FONT
    worksheet.column_dimensions["A"].width = 34
    worksheet.column_dimensions["B"].width = 24


def build_report_workbook(date_from, date_to):
    workbook = Workbook()
    summary = get_summary(date_from, date_to)
    _build_summary_sheet(
        workbook.active, date_from, date_to, summary
    )

    day_sheet = workbook.create_sheet("Doanh thu theo ngày")
    day_rows = [
        (row["date"], int(row["orders"]), float(row["revenue"]))
        for row in get_revenue_by_day(date_from, date_to)
    ]
    _write_table(
        day_sheet,
        ("Ngày", "Số đơn đã thanh toán", "Doanh thu (đ)"),
        day_rows,
        money_columns={3},
        center_columns={1, 2},
    )

    top_sheet = workbook.create_sheet("Top món bán chạy")
    top_rows = [
        (row["name"], int(row["quantity"]), float(row["revenue"]))
        for row in get_top_items(date_from, date_to, limit=50)
    ]
    _write_table(
        top_sheet,
        ("Món", "Số lượng đã bán", "Doanh thu (đ)"),
        top_rows,
        money_columns={3},
        center_columns={2},
    )

    category_sheet = workbook.create_sheet("Doanh thu theo danh mục")
    category_rows = [
        (row["category"], int(row["quantity"]), float(row["revenue"]))
        for row in get_revenue_by_category(date_from, date_to)
    ]
    _write_table(
        category_sheet,
        ("Danh mục", "Số lượng đã bán", "Doanh thu (đ)"),
        category_rows,
        money_columns={3},
        center_columns={2},
    )
    return workbook
