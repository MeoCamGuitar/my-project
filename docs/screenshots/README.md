# Ảnh minh chứng cho báo cáo

## Trạng thái hiện tại

**Chưa có ảnh chụp giao diện nào** trong thư mục này tại thời điểm cập nhật
17/12/2026. Thư mục `windows/` được tạo sẵn để thành viên nhóm bổ sung ảnh sau
khi chạy checklist trên máy Windows. Không dùng ảnh giả, ảnh AI, ảnh chỉnh sửa
hay ảnh chụp từ nguồn khác để thay thế ảnh thật.

Công cụ chụp cửa sổ Tkinter trong phiên làm việc trên macOS không trả về ảnh
khả dụng, vì vậy đợt cập nhật này không có ảnh minh chứng mới. Khi có ảnh thật,
chèn ảnh vào [bao-cao.md](../bao-cao.md) theo đúng tên file bên dưới.

## Ảnh cần chụp trên Windows

Chụp ở cửa sổ ứng dụng Café TLU đang chạy với dữ liệu seed. Không chụp khi
đang mở file `.env`, token, mật khẩu thật hay thông tin cá nhân. Ảnh đặt trong
`docs/screenshots/windows/`, định dạng PNG.

| Tên file đề nghị | Nội dung cần thấy | Bước tương ứng |
|---|---|---|
| `windows-01-build-ok.png` | PowerShell sau khi build thành công, thấy `CafeTLU.exe` và `CafeTLU-Setup.exe` | [Hướng dẫn Windows](../huong-dan-test-windows.md) mục 2 |
| `windows-02-login.png` | Cửa sổ đăng nhập Café TLU (mật khẩu đã che) | checklist bước 1 |
| `windows-03-admin-menu.png` | Tài khoản admin: 4 tab, bảng thực đơn, form món và panel Quản lý danh mục | checklist bước 3–4 |
| `windows-04-admin-orders.png` | Tab Đơn hàng với giỏ hàng/tạo đơn và chi tiết một đơn | checklist bước 6 |
| `windows-05-reports.png` | Tab Thống kê có 4 chỉ số, bộ lọc ngày và biểu đồ (nên chụp đủ 3 biểu đồ) | checklist bước 7 |
| `windows-06-excel-saved.png` | Hộp thoại “Xuất Excel thành công” hoặc hộp thoại lưu file | checklist bước 8 |
| `windows-06-excel-workbook.png` | Workbook vừa mở, thấy tên 4 sheet: Tổng quan, Doanh thu theo ngày, Top món bán chạy, Doanh thu theo danh mục | checklist bước 8 |
| `windows-07-staff-readonly.png` | Tài khoản staff: chỉ 2 tab, thực đơn không có form thêm/sửa/xoá | checklist bước 9–11 |
| `windows-08-connection-error.png` | Thông báo lỗi kết nối khi backend tắt, ứng dụng không treo | checklist bước 12 |
| `windows-09-installer.png` | (Nếu có) Màn hình bộ cài hoặc Start Menu sau khi cài trên máy sạch | checklist bước 13 |

Có thể đổi tên khác miễn là mô tả rõ nội dung, nhưng cập nhật lại bảng và các
liên kết trong báo cáo. Ảnh chụp màn hình đầy đủ cửa sổ, chữ đọc được; tránh
ảnh chụp toàn bộ desktop chứa thông tin riêng tư.

## Sau khi có ảnh

1. Kiểm tra ảnh mở được và không lộ khoá bí mật, token hay dữ liệu cá nhân.
2. Điền kết quả Đạt/Không đạt vào checklist 13 bước trong
   [huong-dan-test-windows.md](../huong-dan-test-windows.md).
3. Chèn ảnh vào [bao-cao.md](../bao-cao.md) trong mục 4.3 (và các mục liên quan)
   bằng cú pháp ảnh Markdown với đường dẫn tương đối từ `docs/bao-cao.md`, ví
   dụ `screenshots/windows/windows-05-reports.png`. Thay bằng file ảnh thật đã
   chép vào thư mục; không chèn liên kết tới file không tồn tại.

4. Nếu có ảnh bộ cài, ghi rõ phiên bản Windows đã test (Windows 10/11 64-bit),
   kết quả build, kết quả cài và gỡ cài đặt.

Không đưa ảnh chụp bị lỗi/giả vào báo cáo như bằng chứng “Đạt”; ghi rõ lỗi
trong checklist để nhóm sửa.
