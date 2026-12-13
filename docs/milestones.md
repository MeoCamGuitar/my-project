# Lộ trình triển khai đề 5

Mục tiêu là hoàn thành ứng dụng quản lý quán café TLU hướng tới mức 9. Tkinter phục vụ thao tác tại quầy. Django REST Framework (DRF) cung cấp API JSON cho Tkinter, Django render trang quản lý và MySQL lưu dữ liệu khi triển khai. Docker Compose và bộ cài Windows giúp người chấm dựng lại hệ thống. Xem [kiến trúc và hợp đồng API](architecture.md).

**Cập nhật lần cuối · 13/12/2026.** Mốc 1 đang hoàn thiện trên **SQLite**. Đã có đăng nhập token, danh mục, món, tìm kiếm, phân quyền ghi và 8 test API đạt. Tkinter đã nối màn hình đăng nhập và thực đơn, gọi API thật bằng dữ liệu mẫu. MySQL, Docker Compose, bán hàng, báo cáo và bộ cài Windows chưa triển khai.

**Việc tiếp theo.** Hoàn thành Mốc 2 trên SQLite: màn hình sửa/xóa món, báo cáo danh mục và test CRUD đầy đủ. Sau đó mới chuyển sang MySQL, dựng Compose và đóng gói.

## Mốc 0 · Chốt cách kết nối và môi trường demo

- [ ] Xác nhận với giảng viên rằng luồng Tkinter → API Django → MySQL đáp ứng yêu cầu kết nối MySQL của đề 5.
- [ ] Chọn máy hoặc máy ảo Windows để thử bộ cài và môi trường chạy Django, MySQL khi demo.
- [ ] Rà soát bảng quyền, mô hình dữ liệu và cách xác thực DRF trong `architecture.md`. Ghi lại các điểm cần điều chỉnh sau khi chốt với giảng viên.

**Hoàn thành khi** cách kết nối được thống nhất và biết sẽ cài, chạy và chấm thử ở đâu.

## Mốc 1 · Chạy được luồng đầu tiên

- [x] Khởi tạo Django và DRF trong `server/`, khai báo thư viện, thêm `.env.example` và đưa `.env` vào `.gitignore`. Áp dụng migration trên SQLite.
- [x] Viết model danh mục và món, API cấp token, thông tin tài khoản, thêm món và tìm món dưới `/api/v1/`.
- [x] Chặn quyền tạo, sửa, xóa thực đơn của nhân viên bằng `MenuPermission`. Test xác nhận `PATCH` bằng token nhân viên trả `403` và giá trong DB giữ nguyên.
- [x] Thêm lệnh `seed_demo` để nạp nhóm vai trò, tài khoản quản lý/nhân viên và năm món mẫu; chạy lại không tạo trùng.
- [ ] Chuyển môi trường kiểm tra sang MySQL, chạy migration, nạp `seed_demo` rồi thử lại luồng API.
- [x] Mở cửa sổ Tkinter từ `desktop/__main__.py`, nối màn hình đăng nhập và thực đơn tới API bằng `desktop/api_client.py`. Đã kiểm tra khởi tạo widget và smoke test API thật; cần thao tác tay trên máy có màn hình.
- [ ] Làm thử bản đóng gói Tkinter và khởi động Django cùng MySQL bằng Compose để phát hiện sớm lỗi môi trường.

**Hoàn thành khi** quản lý đăng nhập trên Tkinter, thêm một món, mở lại ứng dụng và tìm được món đã lưu trong MySQL.

## Mốc 2 · Hoàn thiện chức năng bắt buộc

Nền tảng vai trò và quyền ghi đã có từ Mốc 1. Phần còn lại là hoàn thiện thao tác trên desktop và báo cáo danh mục.

- [ ] Hoàn thiện thêm, xem, sửa và xóa món chưa phát sinh giao dịch. Tìm theo tên và lọc theo danh mục hoặc trạng thái bán. API đã hỗ trợ CRUD; Tkinter mới có thêm và tìm món.
- [ ] Bổ sung đầy đủ vai trò nhân viên trên desktop. Nhân viên tra cứu thực đơn; quản lý sửa được món và giá. Quyền server đã được kiểm tra; màn hình sửa/xóa chưa có.
- [ ] Tạo báo cáo danh mục trên desktop với số món đang bán và ngừng bán. Kiểm tra nhập liệu, thông báo lỗi và trường hợp tìm kiếm không có kết quả.
- [ ] Dùng `APITestCase` để kiểm tra đầy đủ CRUD và báo cáo. Hiện có 8 test nền tảng cho token, quyền ghi và tìm món.

**Hoàn thành khi** cả hai vai trò chạy đúng trên dữ liệu MySQL và yêu cầu sửa giá gửi từ tài khoản nhân viên bị API từ chối. Bộ cài và tài liệu trong Mốc 5 hoàn tất phần bàn giao bắt buộc của đề.

## Mốc 3 · Bán hàng và chốt ca

- [ ] Xây luồng mở ca, lập đơn, chỉnh số lượng, thanh toán tiền mặt và chốt ca.
- [ ] Lưu đơn giá tại thời điểm bán. Ghi nhận thanh toán trong giao dịch MySQL và xử lý yêu cầu xác nhận lặp để doanh thu chỉ tăng một lần.
- [ ] Khi chốt ca, tính tiền dự kiến bằng tiền đầu ca cộng tổng đơn đã thanh toán tiền mặt. Tính chênh lệch bằng tiền thực đếm trừ tiền dự kiến.

**Hoàn thành khi** kiểm thử xác nhận thanh toán lặp, đổi giá sau bán và chốt ca đều đạt. Với tiền đầu ca **200.000 đồng**, một đơn **85.000 đồng** và tiền thực đếm **280.000 đồng**, hệ thống phải cho **285.000 đồng** tiền dự kiến và **−5.000 đồng** chênh lệch.

## Mốc 4 · Báo cáo quản lý và xuất Excel

- [ ] Hoàn thiện báo cáo trên Tkinter và trang quản lý Django. Cho phép lọc theo ngày hoặc ca, xem doanh thu, số đơn đã thanh toán và món bán chạy.
- [ ] Dùng chung phần tổng hợp trong `server/reports/services.py` cho màn hình, biểu đồ và tệp Excel. Dùng `openpyxl` để tạo tệp xuất.
- [ ] Chuẩn bị dữ liệu mẫu có hai ca và ít nhất một đơn chưa thanh toán. Kiểm tra phạm vi ngày, quyền xem báo cáo và kết quả khi không có dữ liệu.

**Hoàn thành khi** cùng một bộ lọc cho số liệu khớp giữa desktop, trang Django, tệp Excel và các đơn mẫu. Đơn chưa thanh toán được loại khỏi doanh thu.

## Mốc 5 · Đóng gói, triển khai và bảo vệ

- [ ] Hoàn thiện `packaging/desktop.spec` và `packaging/installer.iss`. Tạo bộ cài Windows bằng PyInstaller và Inno Setup, rồi thử cài trên máy hoặc máy ảo chưa có Python.
- [ ] Triển khai Django và MySQL bằng Docker Compose trên máy chủ demo. Kiểm tra kết nối từ máy tại quầy, nạp dữ liệu mẫu và xác nhận dữ liệu còn sau khi khởi động lại.
- [ ] Hoàn thiện `setup.md` với các bước cấu hình, migration, tạo dữ liệu mẫu, dựng máy chủ và cài desktop. Lưu ảnh các bước chính trong `screenshots/`.
- [ ] Ghi kịch bản và số liệu mong đợi vào `demo.md`. Chạy thử từ đăng nhập, kiểm tra quyền, thanh toán đến chốt ca và xuất Excel.

**Hoàn thành khi** một người khác có thể dựng lại bản demo theo tài liệu, cài ứng dụng và đối chiếu được số liệu. Khi bảo vệ, giải thích được phần tự làm, cách phân quyền, cách tính doanh thu và cách triển khai. Bộ cài, bản triển khai, luồng nghiệp vụ mở rộng và tài liệu là các kết quả cần trình bày khi nhắm mức 9.
