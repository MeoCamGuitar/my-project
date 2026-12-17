# Cài đặt và chạy Café TLU

Tài liệu này dành cho người chạy dự án từ mã nguồn trên macOS, Linux hoặc
Windows. Kịch bản thao tác và kết quả mong đợi nằm trong [demo.md](demo.md);
riêng build và kiểm thử bộ cài Windows có hướng dẫn chi tiết tại
[huong-dan-test-windows.md](huong-dan-test-windows.md).

## 1. Yêu cầu

- **Git** để lấy mã nguồn.
- **Python 3.12** có Tkinter. Trên Windows nên cài bản 64-bit từ python.org và
  chọn `tcl/tk and IDLE`.
- **Docker Desktop** (macOS/Windows, bật WSL2 trên Windows) hoặc Docker Engine
  kèm Compose plugin (Linux). Có thể kiểm tra bằng `docker compose version` và
  `docker info`.
- **Inno Setup 6** chỉ cần khi muốn tạo bộ cài Windows; xem mục 8.

Kiểm tra nhanh Python/Tkinter trước khi tạo môi trường:

```bash
python --version
python -c "import tkinter; print(tkinter.TkVersion)"
```

Trên macOS/Linux có thể dùng `python3.12` thay cho `python`. Nếu Python thiếu
Tkinter:

- macOS (Homebrew): `brew install python@3.12 python-tk@3.12`
- Ubuntu/Debian: cài gói `python3.12-tk` và `python3.12-venv` tương ứng với
  bản Python 3.12 của hệ thống.
- Windows: cài lại Python 3.12 từ python.org, chọn `tcl/tk and IDLE`.

## 2. Lấy mã nguồn và tạo file cấu hình

```bash
git clone git@github.com:Haianh4705/cafeTLU.git
cd cafeTLU
```

Có thể dùng URL HTTPS thay cho SSH nếu tài khoản không cấu hình khoá SSH. Mọi
lệnh trong tài liệu này chạy tại thư mục gốc dự án (nơi có `compose.yaml`).

Tạo `.env` từ mẫu (`.env` đã nằm trong `.gitignore`, không commit lên git):

```bash
cp .env.example .env
```

PowerShell:

```powershell
Copy-Item .env.example .env
```

Sinh một khoá bí mật ngẫu nhiên rồi thay giá trị `DJANGO_SECRET_KEY` trong
`.env`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

- `DJANGO_SECRET_KEY`: khoá riêng, tối thiểu 32 ký tự. **Không dùng giá trị
  mẫu** khi triển khai thật. Container `web` chạy với `DJANGO_DEBUG=false`;
  nếu khoá rỗng, là `dev-insecure-change-me` hoặc ngắn hơn 32 ký tự thì Django
  dừng khi khởi động và in lỗi `ImproperlyConfigured`.
- `DJANGO_ALLOWED_HOSTS`: mặc định `*` phù hợp chạy local. Khi backend được
  máy khác trong LAN gọi tới, nên đặt danh sách host/IP cụ thể, ví dụ
  `127.0.0.1,localhost,192.168.1.20`.
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_ROOT_PASSWORD`: giá trị mặc định
  dành cho môi trường dev local. Có thể đổi trước lần khởi động đầu tiên; nếu
  volume đã được tạo thì đổi `.env` không tự đổi mật khẩu trong MySQL.
- `CAFE_API_URL`: biến của desktop, **không tự nạp từ `.env`**; xem mục 5.

## 3. Chạy backend bằng Docker

Khởi động Docker Desktop (macOS/Windows). Tại thư mục gốc dự án:

```bash
docker compose up --build -d --wait
docker compose ps
docker compose exec web python seed_data.py
```

Kỳ vọng: `db` ở trạng thái `Up (healthy)`, `web` ở trạng thái `Up` (service
web không có healthcheck riêng); seed hiện tại in ra **6 danh mục, 49 món,
300 đơn hàng của 300 tên khách trong 90 ngày** (260 đã thanh toán, 10 chờ xử
lý trong 10 ngày gần nhất, 30 đã huỷ) và 5 tài khoản demo. Lần chạy sau vẫn
chạy được lệnh seed (với dữ liệu đã có thì không tạo thêm đơn).

Kiểm tra API (macOS/Linux):

```bash
curl http://127.0.0.1:8000/api/health/
```

Windows PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health/
```

Kết quả mong đợi: `{"status": "ok"}`. API gốc là
`http://127.0.0.1:8000/api/`; web tự chạy `migrate` rồi gunicorn cổng 8000.
Xem log nếu web chưa lên: `docker compose logs --tail=50 web`.

Tài khoản demo:

| Tài khoản | Mật khẩu | Họ tên | Vai trò |
|---|---|---|---|
| `admin` | `admin123` | Nguyễn Minh Anh | Quản lý: 4 tab, toàn quyền |
| `staff` | `staff123` | Trần Thu Hà | Nhân viên đang làm |
| `staff2` | `staff123` | Lê Quốc Bảo | Nhân viên đang làm |
| `staff3` | `staff123` | Phạm Ngọc Mai | Nhân viên đang làm |
| `locked` | `locked123` | Đỗ Văn Hùng | Nhân viên đã nghỉ, tài khoản bị khoá |

Ba nhân viên đang làm và nhân viên đã nghỉ tạo thành 4 tài khoản nhân viên;
chỉ `admin` có vai trò quản lý. Nhân viên chỉ thấy/sửa đơn do mình tạo; tài
khoản `locked` bị từ chối đăng nhập.

Tạo thêm tài khoản quản trị nếu cần:
`docker compose exec web python manage.py createsuperuser`. Tài khoản superuser
được xem là admin nhờ `is_admin_role`.

### Dừng, giữ dữ liệu và reset dữ liệu

```bash
docker compose down           # dừng; volume mysql_data vẫn giữ dữ liệu
docker compose up -d          # chạy lại
```

Chỉ khi muốn xoá **toàn bộ dữ liệu MySQL local** để bắt đầu lại:

```bash
docker compose down -v
docker compose up --build -d --wait
docker compose exec web python seed_data.py
```

`down -v` xoá volume, không dùng nếu đang có dữ liệu cần giữ.

Nếu database đã có bộ dữ liệu cũ và muốn tạo lại đúng bộ 300 đơn/90 ngày mà
không xoá volume, chạy:

```bash
docker compose exec web python seed_data.py --reset-orders
```

Lệnh này **xoá toàn bộ đơn hàng hiện có** rồi tạo lại dữ liệu mẫu; chỉ dùng khi
chấp nhận mất đơn đang có. Nếu không dùng cờ, seed giữ nguyên các đơn đã tồn
tại và chỉ bổ sung danh mục/món/tài khoản còn thiếu.

## 4. Tạo môi trường Python cho desktop và test

Nên dùng một `.venv` ở thư mục gốc. Thư viện desktop và backend có thể cài
chung vào đó.

**macOS/Linux:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r server/requirements.txt -r desktop/requirements.txt
```

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r server\requirements.txt -r desktop\requirements.txt
```

Nếu PowerShell chặn kích hoạt: chạy
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` rồi
`.\.venv\Scripts\Activate.ps1`, hoặc dùng trực tiếp đường dẫn
`.\.venv\Scripts\python.exe` như trên. Tkinter đi kèm Python, không cài bằng
pip. Các gói chính gồm Django/DRF/SimpleJWT, openpyxl (server), requests,
matplotlib (desktop). `desktop/requirements-build.txt` chỉ cần khi build.

## 5. Chạy desktop từ mã nguồn

Bảo đảm backend đang chạy, kích hoạt `.venv` rồi chạy **từ thư mục gốc dự án**
(nơi có thư mục `desktop/`):

```bash
python -m desktop.main
```

Windows (không cần kích hoạt):

```powershell
.\.venv\Scripts\python.exe -m desktop.main
```

Địa chỉ mặc định là `http://127.0.0.1:8000/api`. Nếu backend ở máy khác trong
cùng mạng LAN, đặt biến `CAFE_API_URL` trước khi chạy:

```bash
# macOS/Linux
CAFE_API_URL=http://192.168.1.20:8000/api python -m desktop.main
```

```powershell
# Windows PowerShell
$env:CAFE_API_URL = "http://192.168.1.20:8000/api"
.\.venv\Scripts\python.exe -m desktop.main
```

Máy chủ cần nghe được trên mạng, mở cổng 8000 (tường lửa) và
`DJANGO_ALLOWED_HOSTS` cho phép IP/tên máy đó. Với bản cài Windows, đặt biến
trong cùng cửa sổ PowerShell rồi chạy
`& "$env:LOCALAPPDATA\Programs\CafeTLU\CafeTLU.exe"`.

## 6. Kiểm thử backend

pytest dùng `server/config/test_settings.py` (SQLite), không cần Docker. Từ
thư mục gốc:

```bash
cd server
../.venv/bin/python -m pytest -o addopts='' -q
../.venv/bin/python manage.py check
cd ..
```

Windows PowerShell:

```powershell
cd server
..\.venv\Scripts\python.exe -m pytest -o addopts='' -q
..\.venv\Scripts\python.exe manage.py check
cd ..
```

Kỳ vọng: **45 passed**; `manage.py check` không báo lỗi. `manage.py check` đọc
cấu hình trong `.env` (mặc định MySQL), vì vậy hãy khởi động Docker trước.
Có thể kiểm tra cú pháp toàn bộ mã nguồn bằng
`python -m compileall -q desktop server` tại thư mục gốc. Giao diện desktop
được kiểm thử thủ công theo [demo.md](demo.md) hoặc checklist trong hướng dẫn
Windows.

## 7. Build desktop bằng PyInstaller

### macOS/Linux

```bash
bash desktop/build.sh
```

Script chọn `.venv/bin/python` nếu có, cài `desktop/requirements-build.txt`
(rồi PyInstaller) và chạy `desktop/cafe_tlu.spec`. Kết quả một file thực thi
`dist/CafeTLU`. Trên macOS (Apple Silicon) bản build đã được tạo và chạy thử
ở mức khởi động. Script dùng chung cho Linux nhưng chưa được kiểm thử trên
Linux. Các thư mục `dist/`, `build/` được `.gitignore`.

### Windows

Chuẩn bị Python 3.12 64-bit ở `.venv` và Inno Setup 6 (cài từ
jrsoftware.org hoặc `winget install --id JRSoftware.InnoSetup -e`). Chạy
PowerShell tại thư mục gốc:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1
```

Script thực hiện:

1. Cài `desktop\requirements-build.txt` và chạy PyInstaller theo
   `desktop\cafe_tlu.spec`, tạo `dist\CafeTLU.exe`.
2. Tìm `ISCC.exe` của Inno Setup 6 và biên dịch `packaging\installer.iss`.
3. Tạo bộ cài `dist\installer\CafeTLU-Setup.exe` (cài theo người dùng vào
   `%LOCALAPPDATA%\Programs\CafeTLU`, không cần quyền admin; tạo lối tắt Start
   Menu và tùy chọn lối tắt Desktop).

Nếu chưa cài Inno Setup, script vẫn tạo `CafeTLU.exe` nhưng cảnh báo thiếu
bước tạo bộ cài. Có thể mở `packaging\installer.iss` bằng Inno Setup IDE và
bấm **Compile**, hoặc chạy `ISCC.exe packaging\installer.iss` sau khi đã có
`dist\CafeTLU.exe`. Không thể tạo `.exe`/bộ cài Windows đáng tin cậy từ
macOS/Linux; cần build trên Windows. Bản `.exe` và bộ cài **chưa được kiểm
chứng trong lần cập nhật này** — xem mục 8.

## 8. Kiểm thử bộ cài trên Windows

Làm theo [huong-dan-test-windows.md](huong-dan-test-windows.md): build trên
máy Windows, chép **chỉ** `CafeTLU-Setup.exe` sang máy Windows sạch (không cần
Python), chạy bộ cài, mở app từ Start Menu và thực hiện checklist 13 bước
(đăng nhập, 4 tab admin, thực đơn, người dùng, đơn hàng, báo cáo, xuất Excel,
nhân viên chỉ xem, lỗi kết nối, gỡ cài đặt). Lưu ảnh thật vào
`docs/screenshots/windows/` theo quy ước trong
[screenshots/README.md](screenshots/README.md). Không dùng ảnh giả.

## 9. Xử lý sự cố thường gặp

| Hiện tượng | Cách kiểm tra / xử lý |
|---|---|
| `docker compose up` dừng với lỗi `DJANGO_SECRET_KEY...` | `.env` thiếu (Compose rơi về `dev-insecure-change-me`) hoặc khoá rỗng/ngắn hơn 32 ký tự. Sinh khoá mới, cập nhật `.env`, chạy lại `docker compose up -d`. Cũng phải thay giá trị mẫu dài trong `.env.example` dù nó không bị guard chặn. |
| Cổng 8000/3306 đã bị chiếm | Dừng ứng dụng đang dùng cổng, hoặc sửa cổng publish trong `compose.yaml` (và `CAFE_API_URL` tương ứng). |
| `curl`/PowerShell không gọi được health | `docker compose ps` phải thấy `web` là `Up` và `db` healthy; xem `docker compose logs --tail=50 web`; chờ vài giây sau khi up. |
| App báo “Không kết nối được máy chủ” | Kiểm tra backend bằng health; kiểm tra `CAFE_API_URL` và cổng/tường lửa nếu backend khác máy. |
| `ModuleNotFoundError: desktop` | Chạy `python -m desktop.main` từ thư mục gốc dự án, không đứng trong `desktop/`. |
| `No module named tkinter` | Cài lại Python có Tcl/Tk (mục 1), tạo lại `.venv`. |
| Desktop không đăng nhập được tài khoản demo | Chạy `docker compose exec web python seed_data.py`; kiểm tra mật khẩu và tài khoản `locked` bị khoá là đúng thiết kế. |
| Build Windows không tìm thấy `ISCC.exe` | Cài Inno Setup 6 rồi chạy lại script, hoặc mở `packaging\installer.iss` bằng IDE để Compile. |
| Cần reset dữ liệu demo | Chỉ dùng khi chấp nhận mất dữ liệu local: `docker compose down -v` rồi up và seed lại (mục 3). |

## 10. Tài liệu liên quan

- [README.md](README.md) — tổng quan, chức năng, phân quyền, API.
- [demo.md](demo.md) — kịch bản demo admin/nhân viên và kết quả mong đợi.
- [bao-cao.md](bao-cao.md) — báo cáo bài tập lớn.
- [huong-dan-test-windows.md](huong-dan-test-windows.md) — build/kiểm thử Windows.
- [screenshots/README.md](screenshots/README.md) — quy ước ảnh minh chứng.
