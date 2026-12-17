# Hướng dẫn build và test báo cáo trên Windows

Tài liệu dành cho thành viên nhóm dùng máy Windows để build bộ cài và kiểm thử ứng dụng desktop Café TLU. Máy test nên là máy Windows 10/11 64-bit, không bắt buộc cài Python khi chỉ chạy bộ cài.

> Xem thêm [Cài đặt và chạy](setup.md), [Kịch bản demo](demo.md) và
> [quy ước ảnh minh chứng](screenshots/README.md).

## 1. Chuẩn bị mã nguồn và backend

### 1.1. Lấy mã nguồn

Sao chép hoặc clone repository mới nhất (sau khi nhóm đã đồng bộ các thay đổi) vào một thư mục trên Windows, ví dụ:

```powershell
cd $HOME\Desktop
git clone <địa-chỉ-repository> cafeTLU
cd cafeTLU
```

Nếu nhận mã nguồn dạng nén thì giải nén rồi mở PowerShell tại thư mục gốc dự án.

### 1.2. Chạy backend (chọn một trong hai cách)

**Cách A — Chạy backend ngay trên máy Windows bằng Docker Desktop** (khuyến nghị khi test bộ cài):

1. Cài Docker Desktop cho Windows, bật WSL2 và khởi động Docker Desktop đến khi biểu tượng báo đang chạy.
2. Tạo file cấu hình môi trường và sinh khoá bí mật đủ mạnh:

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

3. Mở `.env`, thay giá trị `DJANGO_SECRET_KEY` bằng khoá vừa sinh. Không dùng giá trị mẫu (kể cả giá trị mẫu dài) cho triển khai thật.
4. Khởi động MySQL + Django và nạp dữ liệu mẫu:

```powershell
docker compose up --build -d
docker compose exec web python seed_data.py
Invoke-RestMethod http://127.0.0.1:8000/api/health/
```

Kết quả mong đợi: lệnh cuối trả về `status: ok`; seed in ra 6 danh mục, 49 món, 300 đơn hàng của 300 tên khách trong 90 ngày (260 đã thanh toán, 10 chờ xử lý, 30 đã huỷ) và 5 tài khoản demo. Địa chỉ API mặc định của desktop là `http://127.0.0.1:8000/api` nên không cần cấu hình thêm.

**Cách B — Dùng backend đã chạy trên máy khác trong cùng mạng LAN:**

- Ghi lại địa chỉ IP máy chạy backend, ví dụ `http://192.168.1.20:8000/api`.
- Máy chủ phải cho phép truy cập cổng `8000` (tường lửa) và cấu hình `DJANGO_ALLOWED_HOSTS` phù hợp.
- Khi mở ứng dụng trên máy Windows, đặt biến môi trường trước khi chạy:

```powershell
$env:CAFE_API_URL = "http://192.168.1.20:8000/api"
& "$env:LOCALAPPDATA\Programs\CafeTLU\CafeTLU.exe"
```

## 2. Build ứng dụng và bộ cài trên Windows

### 2.1. Cài công cụ build

- Cài **Python 3.12 (64-bit)** từ python.org, chọn tùy chọn cài `tcl/tk và IDLE`. Không dùng bản Microsoft Store nếu bản đó thiếu Tkinter.
- Cài **Inno Setup 6** từ trang chủ jrsoftware.org (hoặc dùng `winget install --id JRSoftware.InnoSetup -e` nếu máy có winget). Mặc định Inno Setup cài `ISCC.exe` vào `C:\Program Files (x86)\Inno Setup 6\`.

### 2.2. Tạo môi trường và chạy script build

Mở PowerShell tại thư mục gốc dự án:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1
```

Script sẽ tự cài `desktop\requirements-build.txt`, chạy PyInstaller theo `desktop\cafe_tlu.spec`, sau đó gọi Inno Setup để đóng gói.

Kết quả mong đợi:

- `dist\CafeTLU.exe` — ứng dụng desktop một file.
- `dist\installer\CafeTLU-Setup.exe` — bộ cài Windows.

Nếu script báo không tìm thấy `ISCC.exe`, hãy cài Inno Setup 6 rồi chạy lại, hoặc mở `packaging\installer.iss` bằng Inno Setup IDE và bấm **Compile**.

**Lưu ý:** Không build `.exe` Windows từ macOS/Linux; phải build trên Windows hoặc máy ảo Windows. Hai file trên được tạo cục bộ, không nằm trong git.

## 3. Test bộ cài trên máy sạch (không cần Python)

### 3.1. Điều kiện

- Máy test Windows sạch **không cần cài Python** (nên là máy/VM khác với máy build, hoặc tắt Python tạm thời).
- Chuẩn bị sẵn một trong hai kết nối backend:
  - Backend chạy local bằng Docker Desktop theo Cách A, hoặc
  - Backend ở máy khác theo Cách B (nhớ đặt `CAFE_API_URL` trước khi mở app).

### 3.2. Cài đặt

1. Chép **chỉ file** `CafeTLU-Setup.exe` sang máy test (không cần chép thư mục mã nguồn hay Python).
2. Chạy `CafeTLU-Setup.exe`, làm theo hướng dẫn tới khi hoàn tất.
   - Bộ cài cài theo người dùng, mặc định vào `%LOCALAPPDATA%\Programs\CafeTLU`, không cần quyền admin.
   - Có thể chọn tạo lối tắt ngoài Desktop.
3. Kiểm tra có lối tắt trong Start Menu (và Desktop nếu đã chọn), sau đó mở **Café TLU**.
   - Nếu dùng backend ở máy khác và đã đặt `CAFE_API_URL` bằng `setx` trước đó, hãy đăng xuất/đăng nhập lại Windows hoặc chạy app từ PowerShell có đặt biến như Cách B.
4. Mở `Settings → Apps → Installed apps`, thử gỡ cài đặt sau khi test xong và xác nhận lối tắt bị xóa (tùy chọn).

### 3.3. Checklist kiểm thử chức năng

Đánh dấu từng bước Đạt/Không đạt và chụp ảnh màn hình minh chứng.

| # | Thao tác | Kết quả mong đợi | Đạt/Không | Ghi chú / ảnh |
|---|---|---|---|---|
| 1 | Mở app từ Start Menu | Hiện cửa sổ đăng nhập, không còn cửa sổ dòng lệnh đen | | |
| 2 | Đăng nhập `locked / locked123` | Bị từ chối, vẫn ở màn hình đăng nhập, báo sai tên đăng nhập hoặc mật khẩu | | |
| 3 | Đăng nhập `admin / admin123` | Vào màn hình chính, thấy 4 tab: Thực đơn, Đơn hàng, Thống kê, Người dùng | | |
| 4 | Tab Thực đơn: thêm một món tạm (ví dụ `Trà test`, giá `35000`), sửa giá thành `36000`, sau đó xóa món vừa tạo | Thao tác thành công, bảng cập nhật đúng | | |
| 5 | Tab Người dùng: thử thêm/xem danh sách tài khoản | Danh sách hiển thị 5 tài khoản demo: 1 quản lý, 3 nhân viên đang hoạt động và 1 nhân viên đã nghỉ bị khoá; có thể tìm kiếm/lọc | | |
| 6 | Tab Đơn hàng: tạo đơn có 2 món, kiểm tra tổng tiền; đổi trạng thái sang Đã thanh toán | Đơn được tạo, tổng tiền đúng; đơn đã thanh toán bị khóa không sửa/xóa được | | |
| 7 | Tab Thống kê: nhập khoảng ngày `from`/`to`, bấm **Xem** | 4 chỉ số và 3 biểu đồ hiển thị; đổi khoảng ngày thì số liệu thay đổi tương ứng | | |
| 8 | Tab Thống kê: bấm **Xuất Excel**, chọn nơi lưu | Hộp thoại lưu thành công; mở file `.xlsx` thấy 4 sheet: Tổng quan, Doanh thu theo ngày, Top món bán chạy, Doanh thu theo danh mục | | |
| 9 | Đăng xuất, đăng nhập `staff / staff123` | Chỉ thấy 2 tab: Thực đơn (chỉ xem), Đơn hàng của tôi; tab Thực đơn không có form thêm/sửa/xóa và panel danh mục | | |
| 10 | Nhân viên tạo một đơn hàng mới | Tạo được đơn; danh sách chỉ hiển thị đơn do nhân viên này tạo, không thấy đơn của admin/người khác | | |
| 11 | Nhân viên thử lọc Thực đơn, tìm kiếm, xem chi tiết đơn | Xem/tìm/lọc được thực đơn; không có nút sửa/xóa món/danh mục; không thấy tab Thống kê/Người dùng | | |
| 12 | Kiểm tra thông báo lỗi khi tắt backend rồi thử làm mới tab | Ứng dụng báo lỗi kết nối rõ ràng, không bị treo; bật lại backend thì làm mới được | | |
| 13 | Gỡ cài đặt (tùy chọn) | Ứng dụng và lối tắt được gỡ; chạy lại bộ cài cài lại được | | |

Ghi chú dữ liệu test:

- Tài khoản quản trị: `admin / admin123`
- Tài khoản nhân viên: `staff / staff123`, `staff2 / staff123`, `staff3 / staff123`
- Tài khoản nhân viên đã nghỉ, bị khóa: `locked / locked123`
- Nên xóa món tạm (`Trà test`) sau khi test để dữ liệu demo sạch.

## 4. Thu thập bằng chứng và báo lại

Vui lòng gửi lại cho nhóm:

1. Ảnh chụp cửa sổ PowerShell khi build thành công và tên hai file trong `dist\`.
2. Ảnh chụp màn hình đăng nhập admin, tab Thực đơn, tab Thống kê, hộp thoại lưu Excel.
3. Ảnh chụp giao diện nhân viên (2 tab) và file Excel vừa xuất.
4. Kết quả checklist ở mục 3.3, kèm mô tả lỗi nếu có (cửa sổ, nút bấm, thông báo lỗi, ảnh chụp).

Nên lưu ảnh vào thư mục `docs\screenshots\windows\` (tạo mới nếu chưa có) và đặt tên dễ hiểu, ví dụ:

- `windows-01-build-ok.png`
- `windows-02-login.png`
- `windows-03-admin-menu.png`
- `windows-04-staff-readonly.png`
- `windows-05-reports.png`
- `windows-06-excel-saved.png`

## 5. Xử lý sự cố thường gặp

| Hiện tượng | Cách kiểm tra / xử lý |
|---|---|
| Ứng dụng báo **Không kết nối được máy chủ** | Kiểm tra `curl.exe http://127.0.0.1:8000/api/health/`; xem Docker Desktop đang chạy; nếu backend khác máy, đặt `CAFE_API_URL` đúng IP và mở cổng 8000. |
| Nhân viên vẫn thấy tab Thống kê hoặc form sửa món | Kiểm tra đăng nhập đúng tài khoản `staff`; chụp màn hình gửi lại nhóm để đối chiếu phiên bản build. |
| Build báo thiếu `tkinter` | Cài lại Python 3.12 từ python.org, chọn `tcl/tk and IDLE`, tạo lại `.venv`. |
| Không tạo được bộ cài | Kiểm tra đã cài Inno Setup 6; mở `packaging\installer.iss` bằng Inno Setup IDE để xem lỗi, hoặc chạy lại `packaging\build_windows.ps1`. |
| Bộ cài không mở sau khi cài | Mở PowerShell, chạy trực tiếp `& "$env:LOCALAPPDATA\Programs\CafeTLU\CafeTLU.exe"` để xem có thông báo hệ thống; không được chạy từ thư mục mạng. |
| Cảnh báo khoá bí mật khi khởi động Docker | Kiểm tra `.env` có `DJANGO_SECRET_KEY` dài tối thiểu 32 ký tự và khác giá trị `dev-insecure-change-me`; khởi động lại bằng `docker compose up --build -d`. |
