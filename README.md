# Café TLU

Ứng dụng quản lý quán cà phê cho bài tập lớn đề tài 5. Giao diện desktop dùng **Tkinter**, backend dùng **Django REST Framework**, dữ liệu phát triển trên **SQLite** và sẽ chuyển sang **MySQL** khi triển khai.

[Đề bài và thang điểm](docs/de-bai-BTL-Python-TLU-2026.pdf) · [Kiến trúc](docs/architecture.md) · [Lộ trình](docs/milestones.md) · [Cài đặt](docs/setup.md) · [Kịch bản demo](docs/demo.md)

## Trạng thái hiện tại

**Mốc 1 — đang hoàn thiện trên SQLite.** Luồng đăng nhập, xem/tìm thực đơn và thêm món từ Tkinter qua API đã chạy. Phân quyền Quản lý/Nhân viên được kiểm tra ở server với 8 test API. MySQL, Docker Compose, bán hàng, báo cáo và bộ cài Windows chưa triển khai.

| Hạng mục | Trạng thái |
|---|---|
| Django, DRF, token authentication | Đã xong |
| Danh mục, món, tìm kiếm và lọc | Đã xong |
| Phân quyền ghi thực đơn theo vai trò | Đã xong, có test |
| Tkinter đăng nhập và màn hình thực đơn | Đã xong phần Mốc 1 |
| Dữ liệu mẫu bằng `seed_demo` | Đã xong |
| MySQL và Docker Compose | Chưa kiểm tra |
| Bán hàng, chốt ca, báo cáo, Excel | Chưa triển khai |
| Bộ cài Windows | Chưa triển khai |

## Chức năng hiện có

- Đăng nhập bằng token DRF và lấy vai trò qua `/api/v1/auth/me/`.
- Xem, tìm và lọc món theo tên, danh mục hoặc trạng thái bán.
- Quản lý được thêm, sửa, xóa danh mục và món qua API; Tkinter hiện hỗ trợ thêm món.
- Nhân viên chỉ xem và tìm món; mọi thao tác ghi trả `403`.
- `seed_demo` tạo nhóm vai trò, tài khoản, danh mục và năm món mẫu.
- 8 test `APITestCase` cho token, quyền ghi và tìm món.

## Kiến trúc

```text
Tkinter desktop ── HTTP/JSON /api/v1/ ──> Django REST Framework
                                                │
                                                ├─ accounts: token, vai trò
                                                ├─ menu: danh mục, món
                                                └─ Django ORM ──> SQLite (dev) / MySQL (demo)
```

`server/sales/` và `server/reports/` đang là khung cho Mốc 3–4. Trang quản lý `/manager/` và bộ cài Windows thuộc các mốc sau.

## Cấu trúc

```text
.
├── desktop/            # Tkinter: app, api_client, views
├── server/             # Django: config, accounts, menu, sales, reports
├── docs/               # kiến trúc, lộ trình, cài đặt, demo, đề bài
├── packaging/          # PyInstaller và Inno Setup (khung)
├── .env.example        # mẫu cấu hình SQLite/MySQL
└── compose.yaml        # khung Docker Compose
```

## Chạy nhanh trên SQLite

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r server/requirements.txt -r desktop/requirements.txt
cp .env.example .env
python server/manage.py migrate
python server/manage.py seed_demo
python server/manage.py runserver
```

Mở terminal khác để chạy desktop:

```sh
source .venv/bin/activate
python -m desktop
```

Ứng dụng mặc định gọi `http://127.0.0.1:8000/api/v1/`. Đặt biến môi trường `CAFE_API_URL` nếu API ở địa chỉ khác.

## Tài khoản mẫu

| Vai trò | Tên đăng nhập | Mật khẩu | Quyền |
|---|---|---|---|
| Quản lý | `manager` | `manager123` | Xem và ghi thực đơn |
| Nhân viên | `employee` | `employee123` | Chỉ xem và tìm món |

Đổi mật khẩu trước khi dùng ngoài môi trường demo. Chạy `python server/manage.py seed_demo --reset-passwords` để đặt lại mật khẩu mẫu.

## Kiểm thử

```sh
source .venv/bin/activate
python server/manage.py check
python server/manage.py test
```

Runner tự tìm test trong `accounts`, `menu`, `sales`, `reports`. Hiện có 8 test và tất cả đạt.

## Lộ trình

| Mốc | Nội dung | Trạng thái |
|---|---|---|
| Mốc 1 | Đăng nhập, thực đơn, thêm món trên SQLite | Gần xong, còn MySQL và Compose |
| Mốc 2 | CRUD đầy đủ, vai trò nhân viên, báo cáo danh mục | Chưa |
| Mốc 3 | Ca bán, đơn hàng, thanh toán | Chưa |
| Mốc 4 | Báo cáo doanh thu và xuất Excel | Chưa |
| Mốc 5 | Đóng gói Windows, Docker Compose, demo | Chưa |

Chi tiết và tiêu chí hoàn thành nằm trong [lộ trình triển khai](docs/milestones.md).
