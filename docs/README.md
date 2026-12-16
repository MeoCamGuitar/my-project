# Café TLU — Quản lý quán café

Bài tập lớn học phần Python — Đề tài 5.

- **Backend**: Django REST Framework + JWT + MySQL (Docker)
- **Desktop**: Tkinter/ttk mặc định, gọi REST API bằng JWT
- **Biểu đồ**: matplotlib (nhúng trong tab Thống kê)
- **Đóng gói**: PyInstaller
- **Giao diện**: mặc định của Tkinter

> Tất cả tài liệu nằm trong thư mục `docs/` (README, báo cáo, đề bài, báo cáo mẫu).

## Chức năng

- Đăng nhập JWT, phân quyền admin/nhân viên; tự làm mới access token, hết phiên tự quay về màn hình đăng nhập
- Tab **Thực đơn**: CRUD món, tìm kiếm, lọc danh mục, phân trang 20 món/trang có xoay vòng, chọn món để sửa / bấm lại để bỏ chọn
- **Quản lý danh mục** nhúng ngay dưới form món (thêm/đổi tên/xoá, đồng bộ combobox và bảng món)
- Tab **Đơn hàng**: danh sách đơn, tìm kiếm/lọc trạng thái, tạo đơn nhiều món (chỉ chọn món đang bán), cập nhật trạng thái, xoá đơn
- Tab **Thống kê**: 4 chỉ số tổng quan, lọc khoảng ngày, 3 biểu đồ (doanh thu theo ngày, top món bán chạy, doanh thu theo danh mục); doanh thu, đơn hàng, món đã bán chỉ tính đơn `paid`
- Tab **Người dùng** (chỉ admin): CRUD tài khoản, tìm kiếm/lọc vai trò, bật/tắt trạng thái hoạt động
- Seed data: 6 danh mục, 49 món (5 món ngừng bán, thứ tự ID ngẫu nhiên), 45 đơn hàng đủ 3 trạng thái (chờ xử lý / đã thanh toán / đã huỷ), 3 tài khoản demo

## Cấu trúc

```
compose.yaml        # MySQL + Django web
server/             # Django REST API (một app cafe)
desktop/            # Tkinter client
docs/               # README, báo cáo, đề bài, báo cáo mẫu
```

## Kiến trúc

**Backend** (`server/`) — Django REST Framework, một app `cafe`:

- `models.py`: User, Category, MenuItem, Order, OrderItem
- `serializers.py`: chuyển dữ liệu model ↔ JSON
- `views.py`: xác thực, phân quyền, CRUD và API thống kê
- `urls.py`: tập hợp endpoint dưới `/api/`
- `config/settings.py`: cấu hình Django (không middleware, chỉ JSON API, phân trang 20)

**Desktop** (`desktop/`) — Tkinter/ttk gọi REST API bằng JWT:

- `main.py`: cửa sổ đăng nhập, cửa sổ chính và chuyển màn hình
- `menu_view.py`: tab Thực đơn và panel quản lý danh mục nhúng
- `orders_view.py`: tab Đơn hàng (danh sách, tạo đơn, cập nhật trạng thái, xoá)
- `reports_view.py`: tab Thống kê (biểu đồ matplotlib)
- `users_view.py`: tab Người dùng (chỉ admin)
- `api_client.py`: gọi API và lưu phiên đăng nhập

## API chính

| Method | Endpoint | Mô tả |
|---|---|---|
| GET | `/api/health/` | Kiểm tra backend |
| POST | `/api/auth/login/` | Đăng nhập, trả access/refresh token |
| POST | `/api/auth/refresh/` | Làm mới access token |
| GET | `/api/auth/me/` | Thông tin người dùng hiện tại |
| CRUD | `/api/categories/` | Danh mục (`ordering`, `search`, phân trang) |
| CRUD | `/api/items/` | Món (`search`, `category`, `is_available`, `ordering`) |
| CRUD | `/api/orders/` | Đơn hàng (`status`, `search`, `ordering`) |
| CRUD | `/api/users/` | Tài khoản (chỉ admin; lọc `role`, `is_active`, `search`) |
| GET | `/api/reports/summary/` | Tổng doanh thu, tổng đơn, món bán, số món |
| GET | `/api/reports/revenue-by-day/` | Doanh thu theo ngày (`from`, `to`) |
| GET | `/api/reports/top-items/` | Món bán chạy (`limit`) |
| GET | `/api/reports/by-category/` | Doanh thu theo danh mục |

## Chạy backend

Trên **Windows PowerShell**:

```powershell
Copy-Item .env.example .env
docker compose up --build -d
```

Trên **macOS/Linux**:

```bash
cp .env.example .env
docker compose up --build -d
```

- API: http://localhost:8000/api/

Nạp dữ liệu mẫu (chạy được trên cả Windows PowerShell và macOS/Linux):

```bash
docker compose exec web python seed_data.py
```

Tài khoản demo: `admin/admin123` (quản trị), `staff/staff123` (nhân viên), `locked/locked123` (tài khoản bị khoá, đăng nhập sẽ bị từ chối).

Reset dữ liệu về seed sạch:

```bash
docker compose down -v
docker compose up --build -d
docker compose exec web python seed_data.py
```

Tạo tài khoản quản trị:

```bash
docker compose exec web python manage.py createsuperuser
```

Dừng backend: `docker compose down`.

## Chạy desktop

Nên **tạo và kích hoạt môi trường ảo `.venv` trước** khi cài thư viện và chạy app để không cài trực tiếp vào Python hệ thống.

### Windows (PowerShell)

Cài Docker Desktop (bật WSL2) và Python 3.12 từ python.org (bản cài đặt có sẵn Tkinter).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r desktop\requirements.txt
python -m desktop.main
```

Nếu PowerShell chặn `Activate.ps1`:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Hoặc chạy trực tiếp bằng Python trong venv mà không cần kích hoạt:

```powershell
.\.venv\Scripts\python.exe -m pip install -r desktop\requirements.txt
.\.venv\Scripts\python.exe -m desktop.main
```

### macOS/Linux

```bash
brew install python@3.12 python-tk@3.12
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r desktop/requirements.txt
python -m desktop.main
```

Đặt `CAFE_API_URL` nếu backend chạy ở địa chỉ khác (mặc định `http://127.0.0.1:8000/api`).

## Kiểm thử backend

Test mặc định dùng SQLite, không cần Docker:

```bash
cd server
python -m pytest
```

## Đóng gói desktop

```bash
bash desktop/build.sh
```

Bản build nằm trong `dist/` (dùng `desktop/cafe_tlu.spec`).
