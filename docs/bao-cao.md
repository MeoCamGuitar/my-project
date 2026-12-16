# Báo cáo BTL Python — Đề tài 5: Quản lý quán Café TLU

> Tài liệu cập nhật theo trạng thái code hiện tại.

## Chương 1. Tổng quan dự án

- **1.1. Đề tài dự án**: Quản lý quán café — thực đơn, danh mục, đơn hàng, thống kê doanh thu, phân quyền.
- **1.2. Thông tin dự án**: Bài tập lớn học phần Python, đề tài 5.
- **1.3. Kiến trúc hệ thống**:
  - Desktop Tkinter/ttk gọi REST API bằng JWT.
  - Backend Django REST Framework, một app `cafe`.
  - Database MySQL 8 chạy bằng Docker (khi test/local mặc định SQLite).
- **1.4. Công nghệ sử dụng**:
  - Backend: Django 4.2, DRF, SimpleJWT, PyMySQL, gunicorn.
  - Desktop: Tkinter/ttk mặc định, requests, matplotlib (biểu đồ tab Thống kê).
  - Khác: Docker Compose, PyInstaller, pytest.

## Chương 2. Cài đặt dự án

- **2.1. Cài đặt môi trường Python**: Python 3.12, tạo `.venv`.
- **2.2. Cài đặt Django REST Framework**: `server/requirements.txt`, cấu hình trong `config/settings.py`.
- **2.3. Cài đặt MySQL bằng Docker**: `compose.yaml` gồm service `db` (MySQL 8) và `web` (Django + gunicorn).
- **2.4. Cài đặt desktop**: `pip install -r desktop/requirements.txt` (Tkinter, requests, matplotlib).

## Chương 3. Triển khai dự án

### 3.1. Backend (một app `cafe`)

- **3.1.1. Models** (`server/cafe/models.py`):
  - `User`: kế thừa `AbstractUser`, có `role` (`admin`/`staff`), `is_admin_role`.
  - `Category`: tên duy nhất, mô tả, `created_at`.
  - `MenuItem`: tên, `category` (PROTECT), giá, đơn vị, mô tả, `is_available`, thời gian tạo/cập nhật.
  - `Order`: khách hàng, ghi chú, trạng thái (`pending`/`paid`/`cancelled`), người tạo, `total`.
  - `OrderItem`: đơn (CASCADE), món (PROTECT), số lượng, đơn giá, `subtotal`.
- **3.1.2. Serializers** (`serializers.py`): Login, User (băm mật khẩu), Category, MenuItem (kèm `category_name`), OrderItem (kiểm tra món đang bán và số lượng > 0; `menu_item_name`, `subtotal`), Order (lồng `items`, `total`, `created_by_name`; tạo/cập nhật trong transaction).
- **3.1.3. ViewSets và routers** (`views.py`, `urls.py`): `UserViewSet`, `CategoryViewSet`, `MenuItemViewSet`, `OrderViewSet`; lọc `category`, `is_available`, `status`, `role`, `is_active` trong `get_queryset()`; tìm kiếm và sắp xếp dùng filter của DRF; phân trang 20.
- **3.1.4. Xác thực JWT và phân quyền**: `LoginView` cấp access (8 giờ) + refresh (1 ngày); mặc định yêu cầu đăng nhập; `IsAdmin` bảo vệ `/api/users/`.
- **3.1.5. API thống kê** (chỉ tính các đơn trạng thái `paid`):
  - `summary`: tổng doanh thu, tổng đơn đã thanh toán, món đã bán (đều tính trên đơn `paid`), số món trong thực đơn.
  - `revenue-by-day`: doanh thu và số đơn theo ngày (mặc định 30 ngày).
  - `top-items`: top món bán chạy theo số lượng.
  - `by-category`: doanh thu theo danh mục.
- **3.1.6. Dữ liệu mẫu và kiểm thử**:
  - `seed_data.py`: 6 danh mục, 49 món (5 món `is_available=false`, thứ tự ID ngẫu nhiên), 45 đơn hàng đủ 3 trạng thái `pending`/`paid`/`cancelled` (có khách lẻ, ghi chú, người tạo admin/staff khác nhau), 3 tài khoản `admin/admin123`, `staff/staff123`, `locked/locked123` (bị khoá).
  - `test_api.py`: 15 test pytest cho health, đăng nhập/tài khoản khoá, refresh token, phân quyền, lọc người dùng, tạo đơn, validate món ngừng bán/số lượng, cập nhật trạng thái đơn, báo cáo chỉ tính đơn `paid`.
  - Cấu hình gọn: không middleware, chỉ JSON renderer, không Swagger/django-filter.

### 3.2. Desktop

- **3.2.1. Đăng nhập** (`desktop/main.py`): cửa sổ nhỏ 460×480 cố định, gọi `/api/auth/login/`, lưu JWT vào `Session`, hiển thị lỗi ngắn gọn; `api_client.py` tự làm mới access token khi gặp 401, nếu refresh thất bại thì xoá phiên và tự quay về màn hình đăng nhập kèm thông báo.
- **3.2.2. Quản lý thực đơn** (`desktop/menu_view.py`): tab Thực đơn gồm CRUD món, ô tìm kiếm có placeholder “Tìm món”, lọc danh mục, nút Tìm/Làm mới, bảng món co giãn cột, phân trang 20 món/trang xoay vòng, chọn món để sửa / bấm lại để bỏ chọn.
- **3.2.3. Tìm kiếm**: đã gộp vào tab Thực đơn (tìm theo tên/mô tả, lọc danh mục).
- **3.2.4. Quản lý danh mục**: panel nhúng ngay dưới form Thông tin món; thêm/đổi tên/xoá danh mục, cập nhật combobox và bảng món; không mở cửa sổ mới.
- **3.2.5. Đơn hàng** (`desktop/orders_view.py`): danh sách đơn phân trang 20, tìm kiếm/lọc theo trạng thái, chọn đơn để xem chi tiết; tạo đơn nhiều món với giỏ hàng tạm (combobox chỉ hiển thị món đang bán, chọn món, số lượng, bỏ món, tính tổng); cập nhật trạng thái `pending`/`paid`/`cancelled`; xoá đơn.
- **3.2.6. Thống kê** (`desktop/reports_view.py`): hiển thị 4 chỉ số tổng quan (chỉ tính đơn `paid`), lọc khoảng ngày `from`/`to`; 3 biểu đồ matplotlib nhúng: doanh thu theo ngày, top món bán chạy, doanh thu theo danh mục.
- **3.2.7. Người dùng** (`desktop/users_view.py`): chỉ admin thấy tab; danh sách tài khoản phân trang, tìm kiếm/lọc vai trò, thêm tài khoản, cập nhật họ tên/email/vai trò/trạng thái/mật khẩu (bỏ trống mật khẩu khi sửa để giữ mật khẩu cũ), xoá tài khoản (chặn xoá tài khoản đang đăng nhập).
- **3.2.8. Phân quyền giao diện**: admin thấy thêm tab Người dùng; nhân viên chỉ có Thực đơn, Đơn hàng, Thống kê.
- **3.2.9. Giao diện**: dùng theme mặc định của Tkinter/ttk, không dùng theme/thư viện ngoài.

## Chương 4. Deploy và đóng gói

- **4.1. Deploy backend bằng Docker**: `compose.yaml` chạy MySQL + Django; `web` tự migrate rồi chạy gunicorn cổng 8000; cấu hình qua `.env`.
- **4.2. Đóng gói desktop bằng PyInstaller**: `desktop/build.sh` + `desktop/cafe_tlu.spec`, xuất app `CafeTLU` trong `dist/`.
- **4.3. Hướng dẫn sử dụng**: chạy backend, seed data, chạy `python -m desktop.main`, đăng nhập bằng tài khoản demo, sử dụng các tab Thực đơn, Đơn hàng, Thống kê và Người dùng (admin).

## Phụ lục

- **Danh sách API**: health, auth login/refresh/me, categories, items, orders, users, reports summary/revenue-by-day/top-items/by-category.
- **Test case**:
  - Đăng nhập đúng/sai, truy cập API không token (401).
  - Staff gọi `/api/users/` (403), admin gọi được (200).
  - Tạo đơn tự tính tổng tiền và đơn giá.
  - Báo cáo top món, theo danh mục, doanh thu theo ngày; đơn `pending`/`cancelled` không được cộng vào thống kê.
  - Tài khoản bị khoá không đăng nhập được; refresh token trả access token mới; món ngừng bán hoặc số lượng 0 bị từ chối khi tạo đơn.
  - Desktop: thêm/sửa/xoá món, tìm kiếm, lọc danh mục, phân trang xoay vòng, chọn/bỏ chọn món, CRUD danh mục.
  - Desktop: tạo đơn (chỉ chọn món đang bán), cập nhật trạng thái, xoá đơn; xem 3 biểu đồ thống kê theo khoảng ngày; CRUD tài khoản và phân quyền admin/staff; tự refresh token và tự logout khi phiên hết hạn.
- **Ảnh demo**: đặt trong `docs/`, đặt tên theo mục như `c2-01-cai-django.png`, `c3-01-login.png`, `c3-02-crud-mon.png`, `c3-03-thong-ke.png`, `c4-01-docker.png`.
