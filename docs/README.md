# Café TLU — Quản lý quán café

Bài tập lớn học phần Python — Đề tài 5.

- **Backend**: Django REST Framework + JWT + MySQL 8 (Docker)
- **Desktop**: Tkinter/ttk mặc định, gọi REST API bằng JWT
- **Biểu đồ**: matplotlib nhúng trong tab Thống kê
- **Xuất báo cáo**: Excel `.xlsx` bằng openpyxl
- **Đóng gói**: PyInstaller; bộ cài Windows bằng Inno Setup 6

> Tài liệu: [Cài đặt và chạy](setup.md) · [Kịch bản demo](demo.md) ·
> [Báo cáo](bao-cao.md) ·
> [Hướng dẫn build/test Windows](huong-dan-test-windows.md) ·
> [Ảnh minh chứng](screenshots/README.md).

## Chức năng

- Đăng nhập JWT (access 8 giờ, refresh 1 ngày); tự làm mới access token khi gặp
  401; hết hạn thì xoá phiên và quay về màn hình đăng nhập.
- **Thực đơn**: CRUD món, tìm kiếm, lọc danh mục, phân trang 20 món/trang;
  chọn món để sửa hoặc bấm lại để bỏ chọn.
- **Danh mục** nhúng dưới form món (admin): thêm/đổi tên/xoá; combobox và bảng
  món được làm mới theo.
- **Đơn hàng**: danh sách, tìm kiếm/lọc trạng thái, tạo đơn nhiều món (chỉ món
  đang bán), cập nhật trạng thái, xoá đơn. Giá do server tự lấy theo thực đơn.
  Đơn mới luôn `pending`; chỉ đơn `pending` được sửa/xoá.
- **Thống kê** (admin): 4 chỉ số tổng quan, lọc khoảng ngày cho cả 4 API báo cáo,
  3 biểu đồ (doanh thu theo ngày, top món bán chạy, doanh thu theo danh mục).
  Doanh thu, số đơn và số món đã bán chỉ tính đơn `paid`.
- **Xuất Excel** (admin): nút **Xuất Excel** dùng đúng khoảng ngày đang lọc, tạo
  file 4 sheet: `Tổng quan`, `Doanh thu theo ngày`, `Top món bán chạy`,
  `Doanh thu theo danh mục`.
- **Người dùng** (chỉ admin): CRUD tài khoản, tìm kiếm/lọc vai trò, bật/tắt
  trạng thái hoạt động.
- **Seed data**: 6 danh mục, 49 món (5 món ngừng bán), 300 đơn của 300 tên
  khách khác nhau trải đều 90 ngày gần nhất (260 đơn đã thanh toán, 10 đơn
  chờ xử lý chỉ trong 10 ngày gần nhất, 30 đơn đã huỷ; mỗi ngày 3–4 đơn và có
  ít nhất một đơn đã thanh toán). Tài khoản: 1 quản lý, 4 nhân viên (3 đang
  làm, 1 đã nghỉ nên bị khoá).

### Phân quyền

| Chức năng | Quản trị (`admin`) | Nhân viên (`staff`) |
|---|---|---|
| Đăng nhập, xem thông tin phiên | Có | Có |
| Xem thực đơn, danh mục | Có | Có (chỉ đọc) |
| Thêm/sửa/xoá món, danh mục | Có | Không — API trả 403, giao diện ẩn form |
| Tạo đơn hàng | Có | Có |
| Xem/sửa/xoá đơn hàng | Tất cả đơn | Chỉ đơn do mình tạo; đơn người khác trả 404 |
| Xem thống kê, xuất Excel | Có | Không — API trả 403, giao diện không có tab |
| Quản lý tài khoản | Có | Không — API trả 403, giao diện không có tab |

Quyền được kiểm tra ở backend (`server/cafe/permissions.py`, `views.py`);
giao diện chỉ ẩn/hiện chức năng cho tương ứng. Tài khoản bị khoá không đăng nhập
được.

### Quy tắc báo cáo và file Excel

- Cả 4 báo cáo (`summary`, `revenue-by-day`, `top-items`, `by-category`) nhận
  `from`, `to` dạng `YYYY-MM-DD`. Mặc định là 90 ngày gần nhất, tính đến hôm
  nay. Thiếu ngày là dùng mặc định; ngày sai định dạng hoặc `from > to` trả 400.
- Lọc theo `Order.created_at` trong khoảng `[from 00:00, to + 1 ngày 00:00)`
  theo múi giờ `Asia/Ho_Chi_Minh`; chỉ cộng đơn `paid`.
- `menu_items_count` (Tổng số món) là toàn bộ thực đơn, không phụ thuộc khoảng
  ngày. Báo cáo không có dữ liệu trả `0` hoặc danh sách rỗng.
- `top-items` nhận `limit` từ 1 đến 50 (API mặc định 5); desktop xin top 10 cho
  biểu đồ, file Excel ghi tối đa 50 món.
- File xuất có `Content-Disposition` dạng attachment, tên mặc định
  `bao-cao-YYYYMMDD-YYYYMMDD.xlsx`.

## Cấu trúc

```text
compose.yaml                  # MySQL 8 + Django web (gunicorn)
server/                       # Django REST API, một app cafe
  cafe/models.py              # User, Category, MenuItem, Order, OrderItem
  cafe/serializers.py         # Kiểm tra dữ liệu vào/ra
  cafe/views.py               # CRUD, phân quyền, 4 báo cáo, xuất Excel
  cafe/services.py            # Lọc ngày, tính toán báo cáo từ đơn paid
  cafe/exports.py             # Tạo workbook 4 sheet bằng openpyxl
  cafe/permissions.py         # IsAdmin, IsAdminOrReadOnly
  test_api.py                 # Test API, phân quyền, báo cáo
  test_seed_data.py           # Test yêu cầu dữ liệu mẫu
desktop/                      # Client Tkinter/ttk
  main.py                     # Đăng nhập, cửa sổ chính, chuyển màn hình
  menu_view.py                # Thực đơn + quản lý danh mục
  orders_view.py              # Đơn hàng
  reports_view.py             # Thống kê + xuất Excel
  users_view.py               # Người dùng (admin)
  api_client.py               # Gọi API, lưu phiên, tự refresh token
  cafe_tlu.spec               # Cấu hình PyInstaller
  build.sh                    # Build trên macOS/Linux
  requirements-build.txt      # Thư viện chạy + PyInstaller
packaging/
  build_windows.ps1           # Build .exe và gọi Inno Setup trên Windows
  installer.iss               # Script tạo bộ cài (per-user)
docs/                         # Tài liệu, đề bài, báo cáo mẫu
```

## API chính

Tất cả endpoint (trừ `health`, `auth/login`, `auth/refresh`) yêu cầu header
`Authorization: Bearer <access>`. Các endpoint danh sách trả phân trang 20 dòng
kèm `count`, `next`, `previous`, `results`.

| Method | Endpoint | Mô tả / quyền |
|---|---|---|
| GET | `/api/health/` | Kiểm tra backend (công khai) |
| POST | `/api/auth/login/` | Đăng nhập, trả access/refresh token và vai trò |
| POST | `/api/auth/refresh/` | Làm mới access token |
| GET | `/api/auth/me/` | Người dùng hiện tại |
| CRUD | `/api/categories/` | Danh mục; ghi chỉ admin (`search`, `ordering`) |
| CRUD | `/api/items/` | Món; ghi chỉ admin (`search`, `category`, `is_available`, `ordering`) |
| CRUD | `/api/orders/` | Đơn; nhân viên chỉ thấy/sửa đơn của mình (`status`, `search`, `ordering`) |
| CRUD | `/api/users/` | Tài khoản, chỉ admin (`search`, `role`, `is_active`, `ordering`) |
| GET | `/api/reports/summary/` | Chỉ admin; nhận `from`, `to` |
| GET | `/api/reports/revenue-by-day/` | Chỉ admin; nhận `from`, `to` |
| GET | `/api/reports/top-items/` | Chỉ admin; `from`, `to`, `limit` |
| GET | `/api/reports/by-category/` | Chỉ admin; nhận `from`, `to` |
| GET | `/api/reports/export/` | Chỉ admin; tải file `.xlsx` theo `from`, `to` |

## Chạy nhanh

Yêu cầu: Python 3.12 (có Tkinter), Docker Desktop/Engine và Git. Chi tiết từng
hệ điều hành, cách sinh khoá bí mật và xử lý sự cố nằm trong
[Cài đặt và chạy](setup.md).

```bash
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
# Sửa DJANGO_SECRET_KEY trong .env bằng khoá ngẫu nhiên >= 32 ký tự
docker compose up --build -d
docker compose exec web python seed_data.py
python -m desktop.main         # sau khi đã cài requirements vào .venv
```

Tạo khoá bí mật: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
Container `web` chạy với `DJANGO_DEBUG=false`; nếu `DJANGO_SECRET_KEY` rỗng,
trùng `dev-insecure-change-me` hoặc ngắn hơn 32 ký tự thì khởi động báo lỗi
cấu hình. Luôn thay cả giá trị mẫu dài trong `.env.example` bằng khoá riêng.
API mặc định: `http://127.0.0.1:8000/api/`; đặt `CAFE_API_URL` nếu backend ở
địa chỉ khác. Dữ liệu MySQL nằm trong volume `mysql_data`, còn
`docker compose down -v` sẽ **xoá dữ liệu local**.

Nếu database đã có bộ đơn cũ và muốn tạo lại bộ 300 đơn/90 ngày, chạy
`docker compose exec web python seed_data.py --reset-orders` (lệnh này xoá toàn
bộ đơn hiện có).

Tài khoản demo: `admin/admin123` (quản lý); `staff/staff123`,
`staff2/staff123`, `staff3/staff123` (3 nhân viên đang làm); `locked/locked123`
(nhân viên đã nghỉ, tài khoản bị khoá, đăng nhập bị từ chối).

## Kiểm thử

Test backend dùng SQLite, không cần Docker:

```bash
cd server
python -m pytest -o addopts='' -q    # kỳ vọng: 45 passed
python manage.py check
```

Bộ test gồm 45 trường hợp: health, xác thực và khoá tài khoản, refresh token,
phân quyền admin/staff, bộ lọc ngày và lỗi 400 cho cả 4 báo cáo, quy tắc đơn
hàng, báo cáo chỉ cộng đơn `paid`, xuất workbook 4 sheet, nhân viên chỉ đọc
thực đơn, chỉ thấy/sửa đơn của mình; kiểm tra seed có 300 khách/90 ngày và
1 quản lý + 4 nhân viên (1 tài khoản bị khoá). Giao diện desktop được kiểm thử
thủ công theo checklist; xem [demo.md](demo.md) và
[huong-dan-test-windows.md](huong-dan-test-windows.md).

`pytest` dùng SQLite nên không cần Docker; `manage.py check` đọc `.env` (mặc
định MySQL) nên cần backend/Docker đang chạy.

## Đóng gói desktop

```bash
# macOS/Linux: tạo dist/CafeTLU
bash desktop/build.sh

# Windows: tạo dist\CafeTLU.exe và bộ cài dist\installer\CafeTLU-Setup.exe
powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1
```

Build bằng `desktop/cafe_tlu.spec` và `desktop/requirements-build.txt`. Script
Windows cần Inno Setup 6 (`ISCC.exe`); nếu chưa cài, script vẫn tạo `.exe` và
báo thiếu bước tạo bộ cài. Bản build trên macOS đã chạy thử ở mức khởi động;
bộ cài Windows cần được build và kiểm thử trên máy Windows theo
[huong-dan-test-windows.md](huong-dan-test-windows.md). Các thư mục `dist/`,
`build/` không đưa vào git.

## Phạm vi hiện tại

Đã có quản lý thực đơn/danh mục, đơn hàng, phân quyền, báo cáo theo ngày và xuất
Excel. Chưa có ca làm việc/chốt ca, thanh toán idempotent, giao diện web quản
trị `/manager/`, triển khai public hay các tính năng AI/ML; đề bài không yêu
cầu các phần này.
