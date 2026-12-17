# Báo cáo BTL Python — Đề tài 5: Quản lý quán Café TLU

> Cập nhật theo mã nguồn ngày 17/12/2026. Hướng dẫn chạy và kịch bản demo nằm
> trong [setup.md](setup.md) và [demo.md](demo.md).

## 1. Tổng quan dự án

### 1.1. Đề tài và mục tiêu

Quản lý quán café: thực đơn, danh mục, đơn hàng, thống kê doanh thu, xuất báo
cáo Excel và phân quyền quản trị/nhân viên. Đây là bài tập lớn học phần Python,
đề tài 5.

### 1.2. Kiến trúc

```text
Tkinter/ttk desktop  --HTTP JSON + JWT-->  Django REST API  -->  MySQL 8 (Docker)
       matplotlib, openpyxl (xử lý file phía desktop)
```

- **Desktop**: Tkinter/ttk mặc định, gọi REST API bằng `requests`; biểu đồ nhúng
  bằng matplotlib; lưu file Excel do server trả về.
- **Backend**: Django REST Framework, một app `cafe`; xác thực SimpleJWT; phân
  quyền ở cả viewset và báo cáo.
- **Dữ liệu**: MySQL 8 chạy trong Docker Compose khi chạy thật; pytest dùng
  SQLite độc lập để test nhanh.

### 1.3. Công nghệ sử dụng

- Backend: Python 3.12, Django 4.2, DRF, SimpleJWT, PyMySQL, python-dotenv,
  gunicorn, openpyxl; test bằng pytest/pytest-django.
- Desktop: Tkinter/ttk mặc định, requests, matplotlib (không dùng theme hay thư
  viện giao diện ngoài).
- Khác: Docker Compose, MySQL 8.0, PyInstaller 6, Inno Setup 6 (cho Windows).

## 2. Cài đặt dự án

- **2.1. Môi trường Python**: Python 3.12 có Tkinter; tạo `.venv`; cài
  `server/requirements.txt` và `desktop/requirements.txt`.
- **2.2. Cấu hình**: sao chép `.env.example` thành `.env`; đặt
  `DJANGO_SECRET_KEY` ngẫu nhiên tối thiểu 32 ký tự, `DJANGO_ALLOWED_HOSTS`,
  thông tin MySQL. File `.env` bị `.gitignore` và không được nộp kèm mã nguồn.
- **2.3. MySQL + backend bằng Docker**: `compose.yaml` gồm service `db`
  (`mysql:8.0`, volume `mysql_data`, healthcheck) và service `web` (build
  `server/`, chạy `migrate` rồi gunicorn cổng 8000).
- **2.4. Desktop**: `pip install -r desktop/requirements.txt`; chạy
  `python -m desktop.main` tại thư mục gốc dự án.

Chi tiết lệnh cho macOS/Linux/Windows có trong [setup.md](setup.md).

## 3. Triển khai dự án

### 3.1. Backend (một app `cafe`)

#### 3.1.1. Models (`server/cafe/models.py`)

- `User`: kế thừa `AbstractUser`, có `role` (`admin`/`staff`),
  `is_admin_role` (gồm cả superuser) và `effective_role`.
- `Category`: tên duy nhất, mô tả, `created_at`.
- `MenuItem`: tên, `category` (PROTECT), giá, đơn vị, mô tả, `is_available`,
  thời gian tạo/cập nhật.
- `Order`: khách hàng, ghi chú, trạng thái `pending`/`paid`/`cancelled`, người
  tạo (`SET_NULL`), `created_at`; tổng tiền là thuộc tính tính từ các dòng.
- `OrderItem`: đơn (CASCADE), món (PROTECT), số lượng, đơn giá, thành tiền.

#### 3.1.2. Serializer và quy tắc đơn hàng (`serializers.py`)

- User: băm mật khẩu khi tạo/cập nhật; bỏ trống mật khẩu khi sửa thì giữ mật
  khẩu cũ.
- OrderItem: món phải đang bán, số lượng nguyên dương; `unit_price` chỉ đọc.
- Order tạo/cập nhật trong transaction; server tự gán `created_by` cho người
  đang đăng nhập và tự lấy đơn giá hiện tại của món.
- Đơn mới phải có ít nhất một món và ở trạng thái `pending`. Chỉ đơn
  `pending` được sửa hoặc xoá; đơn `paid`/`cancelled` bị khoá. Xoá đơn là xoá
  bản ghi khỏi DB, các dòng con CASCADE; món/danh mục được bảo vệ bằng PROTECT.

#### 3.1.3. ViewSet, tìm kiếm và phân trang (`views.py`, `urls.py`)

- `UserViewSet`, `CategoryViewSet`, `MenuItemViewSet`, `OrderViewSet` với bộ
  lọc `role`, `is_active`, `category`, `is_available`, `status`; tìm kiếm và
  sắp xếp bằng SearchFilter/OrderingFilter của DRF; phân trang 20 dòng.
- `OrderViewSet` lọc queryset theo `created_by` nếu người dùng không phải
  admin: nhân viên không thấy, không sửa được đơn người khác (trả 404). Admin
  thấy và quản lý tất cả đơn.

#### 3.1.4. Xác thực JWT và phân quyền

- `LoginView` kiểm tra tài khoản qua `authenticate`, từ chối tài khoản bị khoá
  với 401; trả access (8 giờ) và refresh (1 ngày), kèm họ tên/vai trò.
- Mặc định mọi API yêu cầu JWT; `IsAdmin` bảo vệ `/api/users/`, toàn bộ báo
  cáo và `/api/reports/export/`.
- `IsAdminOrReadOnly` cho danh mục và món: nhân viên được `GET`, mọi thao tác
  ghi trả 403. `IsAdmin` chấp nhận cả superuser.
- Bảng quyền đầy đủ: [README.md](README.md#phân-quyền).

#### 3.1.5. Báo cáo thống kê

Service dùng chung `server/cafe/services.py`, chỉ tính các đơn `paid`:

- `summary`: doanh thu, số đơn đã thanh toán, số món đã bán, tổng số món trong
  thực đơn. Ba chỉ số đầu lọc theo ngày; **tổng số món là toàn bộ thực đơn**.
- `revenue-by-day`: doanh thu và số đơn theo từng ngày, trả trong
  `{from, to, results}`.
- `top-items`: xếp hạng món theo số lượng bán; `limit` API từ 1–50, mặc định 5.
- `by-category`: số lượng và doanh thu theo tên danh mục.
- `parse_date_range`: nhận `from`/`to` dạng `YYYY-MM-DD`; mặc định 90 ngày gần
  nhất (tính cả hôm nay); ngày không hợp lệ hoặc `from > to` trả lỗi 400. Lọc
  theo `Order.created_at` trong nửa khoảng `[from 00:00, to + 1 ngày 00:00)`
  theo múi giờ `Asia/Ho_Chi_Minh`. Khoảng không có dữ liệu trả 0/danh sách
  rỗng, không lỗi.
- Bốn API báo cáo đều nhận `from`/`to`; phân quyền admin được kiểm tra trong
  từng view.

#### 3.1.6. Xuất báo cáo Excel

- `server/cafe/exports.py` dùng openpyxl tạo workbook trực tiếp trong bộ nhớ.
- `GET /api/reports/export/?from=...&to=...` (chỉ admin) trả file
  `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`, tên
  `bao-cao-YYYYMMDD-YYYYMMDD.xlsx`.
- Workbook gồm đúng 4 sheet: `Tổng quan` (tiêu đề, ngày lọc, 4 chỉ số),
  `Doanh thu theo ngày`, `Top món bán chạy`, `Doanh thu theo danh mục`. File
  dùng cùng số liệu/khoảng ngày với báo cáo trên màn hình; sheet top món ghi
  tối đa 50 món. Có định dạng tiền, tiêu đề, đường kẻ và đóng băng dòng tiêu
  đề.
- Desktop gọi `ApiClient.download()` (tự refresh token khi 401), mở hộp thoại
  lưu với tên mặc định, ghi file và báo thành công/lỗi.

#### 3.1.7. Dữ liệu mẫu và kiểm thử

- `seed_data.py`: 6 danh mục, 49 món (5 món `is_available=false`, thứ tự ID
  ngẫu nhiên), **300 đơn của 300 tên khách khác nhau** trong **90 ngày** gần
  thời điểm seed. Dữ liệu có 260 đơn `paid`, 10 đơn `pending`, 30 đơn
  `cancelled`; mỗi ngày 3–4 đơn và có ít nhất một đơn `paid`; đơn `pending`
  chỉ nằm trong 10 ngày gần nhất. Cả 49 món đều xuất hiện trong các dòng đơn
  (số lượng 1–4), có đơn có ghi chú, người tạo gồm quản lý và nhân viên;
  nhân viên đã nghỉ chỉ có đơn cũ.
  `seed_data.py` idempotent với danh mục/món/tài khoản; không tạo thêm đơn nếu
  đã có, và có cờ `--reset-orders` để xoá các đơn hiện có rồi tạo lại bộ 300
  đơn. Tài khoản: `admin/admin123` (quản lý); `staff/staff123`,
  `staff2/staff123`, `staff3/staff123` (nhân viên đang làm);
  `locked/locked123` (nhân viên đã nghỉ, tài khoản bị khoá).
- `test_api.py` và `test_seed_data.py`: **45 test pytest** cho health, đăng nhập
  đúng/sai và tài khoản bị khoá, refresh token, bắt buộc xác thực, phân quyền
  admin/staff, lọc người dùng, tạo đơn và validate món ngừng bán/số lượng,
  không tin `unit_price` từ client, trạng thái đơn mới, không cho sửa/xoá đơn
  đã chốt, lọc ngày cho cả 4 báo cáo (gồm ngày sai/đảo ngược trả 400), chỉ cộng
  đơn `paid`, xuất workbook 4 sheet, nhân viên chỉ đọc thực đơn và chỉ
  thấy/sửa đơn của mình; seed tạo đúng 300 khách/90 ngày, 260/10/30 theo trạng
  thái, đơn chờ chỉ trong 10 ngày gần nhất và 1 quản lý + 4 nhân viên (1 tài
  khoản bị khoá). Chạy bằng SQLite qua
  `server/config/test_settings.py`, không cần Docker.
- Kết quả kiểm tra 17/12/2026: `pytest` **45 passed**, `manage.py check` không
  có lỗi, `compileall` thành công.

#### 3.1.8. Cấu hình gọn và an toàn

- Không middleware, chỉ JSON renderer, không Swagger/django-filter; múi giờ
  `Asia/Ho_Chi_Minh`; `USE_TZ=True`.
- Khi `DJANGO_DEBUG=false`, `settings.py` từ chối khoá bí mật rỗng, khoá mặc
  định `dev-insecure-change-me` hoặc khoá ngắn hơn 32 ký tự, kèm lệnh sinh
  khoá. `.env.example` hướng dẫn sinh khoá bằng `secrets.token_urlsafe(48)` và
  dùng giá trị mẫu đủ dài (vẫn phải thay khi triển khai thật).
- Container `web` chạy `DJANGO_DEBUG=false`, nên cần `.env` có khoá mạnh trước
  khi `docker compose up`.

### 3.2. Desktop

#### 3.2.1. Đăng nhập và phiên

- `main.py`: cửa sổ đăng nhập nhỏ, gọi `/api/auth/login/`, lưu JWT vào
  `Session`, báo lỗi ngắn gọn; đăng xuất xoá phiên và về màn hình đăng nhập.
- `api_client.py`: gắn Bearer token, timeout 15 giây; gặp 401 thì thử refresh
  một lần rồi gửi lại request; nếu refresh thất bại thì xoá phiên và quay về
  màn hình đăng nhập kèm thông báo. `CAFE_API_URL` đổi địa chỉ backend (mặc
  định `http://127.0.0.1:8000/api`).

#### 3.2.2. Thực đơn và danh mục (`menu_view.py`)

- Tab Thực đơn: CRUD món, ô tìm kiếm, lọc danh mục, nút Tìm/Làm mới, bảng co
  giãn cột, phân trang 20 món/trang, chọn món để sửa hoặc bấm lại để bỏ chọn.
- Panel **Quản lý danh mục** nhúng ngay dưới form món: thêm, đổi tên, xoá; làm
  mới combobox danh mục và bảng món. Không mở cửa sổ mới.
- Nhân viên chỉ xem: giao diện ẩn form món và panel danh mục, không bind sự
  kiện chọn dòng; backend vẫn trả 403 nếu gọi ghi.

#### 3.2.3. Đơn hàng (`orders_view.py`)

- Danh sách phân trang, tìm kiếm/lọc trạng thái; chọn đơn để xem chi tiết.
- Tạo đơn nhiều món bằng giỏ hàng tạm: combobox chỉ hiện món đang bán, nhập số
  lượng, thêm/bỏ món, hiển thị tổng tạm tính; tạo xong làm mới danh sách.
- Cập nhật trạng thái `Chờ xử lý`/`Đã thanh toán`/`Đã huỷ`; đơn đã thanh
  toán/huỷ bị khoá nút cập nhật và xoá; chỉ xoá được đơn chờ xử lý.

#### 3.2.4. Thống kê và xuất Excel (`reports_view.py`)

- Tab Thống kê (chỉ admin): 4 chỉ số tổng quan, hai ô `Từ ngày`/`Đến ngày`
  (mặc định 90 ngày gần nhất), nút **Xem** tải lại cả 4 báo cáo, nút **Xuất
  Excel**.
- Ba biểu đồ matplotlib nhúng: doanh thu theo ngày (đường), top 10 món bán chạy
  (thanh ngang), doanh thu theo danh mục (thanh đứng); có thông báo “Không có
  dữ liệu” khi khoảng ngày rỗng.
- Với khoảng lọc dài (ví dụ 90 ngày), biểu đồ doanh thu theo ngày lấy mẫu
  khoảng 10–11 mốc trục ngày và không vẽ marker dày để nhãn không chồng nhau.
- Ngày nhập sai hoặc `Từ ngày > Đến ngày` hiện lỗi tại chỗ, không gọi API.
- **Xuất Excel**: gọi `/api/reports/export/` theo đúng khoảng đang nhập; hộp
  thoại lưu tên `bao-cao-YYYYMMDD-YYYYMMDD.xlsx`; báo lỗi rõ ràng nếu không
  tải hoặc không ghi được file.

#### 3.2.5. Người dùng (`users_view.py`)

- Chỉ admin thấy tab: danh sách phân trang, tìm kiếm/lọc vai trò, thêm tài
  khoản, cập nhật họ tên/email/vai trò/trạng thái/mật khẩu (bỏ trống mật khẩu
  khi sửa để giữ mật khẩu cũ), xoá tài khoản (chặn xoá tài khoản đang đăng
  nhập).

#### 3.2.6. Giao diện và phân quyền phía desktop

- Admin: 4 tab `Thực đơn`, `Đơn hàng`, `Thống kê`, `Người dùng`.
- Nhân viên: 2 tab `Thực đơn (chỉ xem)`, `Đơn hàng của tôi`.
- Cửa sổ chính mặc định 1100×720, kích thước tối thiểu 1100×700. Các bộ lọc có
  nhãn Danh mục/Trạng thái/Vai trò; nút cập nhật trạng thái, xoá đơn bị vô hiệu
  hoá khi chưa chọn đơn và nút Bỏ món bị vô hiệu hoá khi giỏ hàng trống.
- Dùng hoàn toàn widget Tkinter/ttk mặc định; đã bỏ theme trang trí. Không
  import thư viện giao diện ngoài.

## 4. Triển khai, đóng gói và kiểm thử

### 4.1. Chạy bằng Docker và kiểm chứng dữ liệu

- `docker compose up --build -d` khởi động MySQL + web; web tự migrate rồi
  chạy gunicorn. `docker compose exec web python seed_data.py` nạp dữ liệu.
- Volume `mysql_data` giữ dữ liệu khi `docker compose down` rồi `up`.
- Đã kiểm chứng ngày 17/12/2026 với bộ dữ liệu mới: sau khi tạo lại seed và
  `down` (không dùng `-v`) rồi `up -d`, dữ liệu còn nguyên 5 tài khoản, 6 danh
  mục, 49 món, 300 đơn/300 tên khách; health trả 200; đăng nhập admin, xem báo
  cáo mặc định 90 ngày và tải Excel hoạt động. Xem thêm [setup.md](setup.md)
  để chạy lại và [demo.md](demo.md) để kiểm tra nhanh.

### 4.2. Đóng gói desktop

- **macOS/Linux**: `bash desktop/build.sh` cài
  `desktop/requirements-build.txt` rồi chạy PyInstaller theo
  `desktop/cafe_tlu.spec` (onefile, không console, gồm matplotlib TkAgg). Đã
  build thành công trên macOS (Apple Silicon), tạo `dist/CafeTLU` và chạy thử
  ở mức tiến trình khởi động. Artifact không nằm trong git.
- **Windows**: `packaging/build_windows.ps1` tạo `dist\CafeTLU.exe` bằng
  PyInstaller, sau đó gọi Inno Setup 6 với `packaging/installer.iss` để tạo bộ
  cài `dist\installer\CafeTLU-Setup.exe` (cài theo người dùng, lối tắt Start
  Menu, tùy chọn Desktop, không cần quyền admin). Nếu chưa cài Inno Setup,
  script vẫn tạo `.exe` và cảnh báo.
- **Giới hạn kiểm chứng**: bản `.exe` và bộ cài Windows chưa được build/kiểm
  thử trên Windows trong lần cập nhật này vì đang dùng macOS. Checklist build
  và test bộ cài trên máy sạch nằm trong
  [huong-dan-test-windows.md](huong-dan-test-windows.md); thành viên nhóm cần
  thực hiện và bổ sung ảnh thật.
- **Chưa triển khai**: ca làm việc/chốt ca, thanh toán idempotent, giao diện
  web `/manager/`, deploy public, AI/ML. Không tuyên bố các phần này đã có.

### 4.3. Bằng chứng và ảnh minh chứng

- Ảnh chụp giao diện Windows cần được thành viên nhóm thực hiện theo mục 4 của
  [huong-dan-test-windows.md](huong-dan-test-windows.md), lưu vào
  `docs/screenshots/windows/`; danh sách tên file gợi ý và trạng thái hiện tại
  xem tại [screenshots/README.md](screenshots/README.md).
- Không dùng ảnh giả/AI thay ảnh chụp thật. Khi có ảnh, chèn vào báo cáo theo
  mục: đăng nhập, thực đơn, thống kê, Excel, giao diện nhân viên.

## 5. Phụ lục

### 5.1. Danh sách API

- `GET /api/health/`
- `POST /api/auth/login/`, `POST /api/auth/refresh/`, `GET /api/auth/me/`
- CRUD `/api/categories/`, `/api/items/`, `/api/orders/`, `/api/users/`
- `GET /api/reports/summary/`, `revenue-by-day/`, `top-items/`, `by-category/`,
  `export/` (tất cả dưới `/api/reports/`, chỉ admin, nhận `from`, `to`)

### 5.2. Nhóm test case tự động (45 test)

- Health, đăng nhập đúng/sai, tài khoản bị khoá, refresh token, bắt buộc token
  (401).
- Staff gọi người dùng/báo cáo/xuất Excel (403), admin gọi được (200); staff
  đọc thực đơn/danh mục được, ghi bị 403; admin CRUD thực đơn/danh mục.
- Tạo đơn tự tính tổng tiền và đơn giá; bỏ qua `unit_price` client gửi; đơn
  mới phải `pending`, có ít nhất một món; món ngừng bán/số lượng ≤ 0 bị từ
  chối; chỉ sửa/xoá được đơn chờ; đơn đã trả không sửa/xoá được.
- Staff chỉ thấy/sửa đơn của mình, đơn người khác 404; admin thấy tất cả.
- 4 báo cáo cộng đúng đơn `paid`; lọc `from`/`to` áp cho cả 4 báo cáo; ngày
  sai/đảo ngược trả 400; khoảng rỗng trả 0/danh sách rỗng; workbook export có
  đúng 4 sheet và số liệu khớp.
- Seed tạo đúng 300 đơn/300 tên khách trong 90 ngày, 260/10/30 đơn theo trạng
  thái, có đủ 49 món, mỗi ngày 3–4 đơn và có ít nhất một đơn `paid`; 10 đơn
  chờ chỉ nằm trong 10 ngày gần nhất; 1 quản lý, 4 nhân viên trong đó 1 tài
  khoản bị khoá; tài khoản đã nghỉ không có đơn gần đây.
- Kiểm thử giao diện desktop là thủ công theo [demo.md](demo.md) và checklist
  Windows (chưa có test UI tự động, không tuyên bố ngược lại).

### 5.3. Ảnh demo

Ảnh cần chụp: đăng nhập, 4 tab của admin, form thực đơn/danh mục, báo cáo có
biểu đồ, hộp thoại lưu Excel, giao diện 2 tab của nhân viên và thông báo lỗi
kết nối. Danh sách file và quy ước đặt tên: [screenshots/README.md](screenshots/README.md).
