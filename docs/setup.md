# Cài đặt và chạy thử

Cập nhật 13/12/2026. Backend và Tkinter đã chạy trên SQLite. MySQL, Docker Compose và bộ cài Windows chưa triển khai.

## Yêu cầu

- Python 3.9 trở lên, có Tkinter đi kèm.
- SQLite cho môi trường phát triển; MySQL 8 khi chuyển sang môi trường demo.
- Windows hoặc máy ảo Windows để thử bộ cài ở Mốc 5.

## 1. Tạo môi trường và cài thư viện

Chạy từ thư mục gốc:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r server/requirements.txt
python -m pip install -r desktop/requirements.txt
```

Trên Windows PowerShell, kích hoạt bằng `.\.venv\Scripts\Activate.ps1`.

## 2. Cấu hình

```sh
cp .env.example .env
```

Giữ `DB_ENGINE=sqlite` cho môi trường phát triển. Các biến `DJANGO_*` và `DB_*` được đọc từ `.env`. Tệp `.env` đã nằm trong `.gitignore`.

Tkinter đọc biến `CAFE_API_URL` nếu cần đổi địa chỉ API. Mặc định là `http://127.0.0.1:8000/api/v1/`.

## 3. Chạy backend

```sh
python server/manage.py check
python server/manage.py migrate
python server/manage.py runserver
```

API chạy tại `http://127.0.0.1:8000/api/v1/`.

## 4. Nạp dữ liệu mẫu

Mở terminal khác có `.venv` đang hoạt động:

```sh
python server/manage.py seed_demo
```

Lệnh tạo:

- Nhóm **Quản lý** và **Nhân viên**.
- Tài khoản **manager / manager123** và **employee / employee123**.
- Danh mục **Đồ uống**, **Bánh** và năm món mẫu.

Chạy lại nhiều lần không tạo trùng. Thêm `--reset-passwords` nếu cần đặt lại mật khẩu tài khoản mẫu. Đổi mật khẩu trước khi dùng ngoài môi trường demo.

## 5. Chạy Tkinter

```sh
source .venv/bin/activate
python -m desktop
```

Đăng nhập bằng **manager / manager123** để thấy ô thêm món, hoặc **employee / employee123** để chỉ xem và tìm món. Superuser cũng có quyền quản lý.

Nếu chưa có tài khoản superuser, tạo bằng `python server/manage.py createsuperuser`.

## 6. Kiểm thử

```sh
source .venv/bin/activate
python server/manage.py test
```

Runner tự tìm test trong `accounts`, `menu`, `sales`, `reports`. Hiện có 8 test API và tất cả đạt. Kiểm tra import Tkinter bằng `python -B -m desktop`; mở cửa sổ Tk thử bằng `python -m tkinter`.

## 7. Kiểm tra API thủ công

1. Gửi `POST /api/v1/auth/token/` với `username` và `password`.
2. Gửi token trong header `Authorization: Token <token>`.
3. Gửi `GET /api/v1/menu/items/?search=cafe` để tìm món.
4. Gửi `POST /api/v1/menu/items/` với `category` là ID danh mục, `name`, `price`, `is_active` bằng token quản lý.
5. Gửi lại bước 4 bằng token nhân viên và kiểm tra kết quả `403`.

## 8. Chuyển sang MySQL

Phần này chưa được kiểm chứng trên máy hiện tại vì chưa có MySQL.

1. Tạo database MySQL và cập nhật `.env`:

```dotenv
DB_ENGINE=mysql
DB_NAME=cafe_tlu
DB_USER=...
DB_PASSWORD=...
DB_HOST=127.0.0.1
DB_PORT=3306
```

2. Chạy `python server/manage.py migrate`.
3. Chạy `python server/manage.py seed_demo`.
4. Lặp lại các bước kiểm tra API và Tkinter ở trên.
5. Ghi kết quả thực tế vào [lộ trình](milestones.md).

## 9. Docker Compose và bộ cài · Mốc 5

`compose.yaml`, `packaging/desktop.spec` và `packaging/installer.iss` hiện vẫn là khung.

1. Hoàn thiện Compose để chạy Django và MySQL, kiểm tra volume lưu dữ liệu sau khi khởi động lại.
2. Đóng gói Tkinter bằng PyInstaller và tạo bộ cài Windows bằng Inno Setup.
3. Thử cài trên máy Windows chưa có Python.
4. Chạy [kịch bản demo](demo.md) từ bản đã cài.

## Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `401 Unauthorized` | Token sai hoặc đã hết hiệu lực; đăng nhập lại. |
| `403 Forbidden` khi ghi thực đơn | Tài khoản không thuộc nhóm Quản lý và không phải superuser. |
| `Không kết nối được máy chủ API` | Django chưa chạy hoặc `CAFE_API_URL` sai. |
| Tkinter không mở | Kiểm tra `python -m tkinter`; trên Linux cần môi trường đồ họa. |
| Test không được tìm thấy | Chạy `python server/manage.py test` từ thư mục gốc; runner tự thêm nhãn app. |
