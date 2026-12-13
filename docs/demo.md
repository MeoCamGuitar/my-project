# Kịch bản demo

Cập nhật 13/12/2026. Hiện tại chỉ **Mốc 1** chạy trên SQLite. Kịch bản đầy đủ cho Mốc 3–5 được giữ ở cuối tài liệu để dùng khi các chức năng đã hoàn thành.

## Chuẩn bị

```sh
source .venv/bin/activate
python server/manage.py migrate
python server/manage.py seed_demo
python server/manage.py runserver
```

Mở terminal khác:

```sh
source .venv/bin/activate
python -m desktop
```

Dữ liệu mẫu gồm tài khoản **manager / manager123**, **employee / employee123**, hai danh mục và năm món.

## Demo hiện tại · Mốc 1 trên SQLite

| Bước | Thao tác | Kết quả mong đợi |
|---|---|---|
| 1 | Đăng nhập bằng **manager / manager123**. | Mở màn hình thực đơn, hiển thị 5 món mẫu và có ô **Thêm món**. |
| 2 | Nhập `cà phê` vào ô tìm và nhấn **Tìm**. | Danh sách còn **Cà phê đen** và **Cà phê sữa**. |
| 3 | Nhấn **Tải lại**, thêm món **Trà sen**, giá **32000**, chọn danh mục **Đồ uống**. | Món mới xuất hiện trong bảng. |
| 4 | Đóng ứng dụng, mở lại và tìm `Trà sen`. | Món vẫn còn trong SQLite. |
| 5 | Đăng xuất và đăng nhập bằng **employee / employee123**. | Màn hình thực đơn không có ô **Thêm món**. |
| 6 | Dùng token nhân viên gửi `PATCH /api/v1/menu/items/{id}/` với giá mới. | API trả `403`; giá trong DB không đổi. |

Đây là phần đã được kiểm chứng bằng smoke test API và dựng widget Tkinter. Cần thao tác tay trên máy có màn hình để xác nhận trực tiếp giao diện.

## Kịch bản đầy đủ · Mốc 3–5

Kịch bản dưới đây dành cho bản hoàn chỉnh. Chuẩn bị một tài khoản nhân viên, một tài khoản quản lý, một danh mục, cà phê giá **30.000 đồng** và bánh giá **25.000 đồng**.

| Bước | Thao tác | Kết quả mong đợi |
|---|---|---|
| 1 | Cài Tkinter trên Windows, cấu hình địa chỉ HTTPS và đăng nhập bằng tài khoản nhân viên. | Desktop lấy token qua API DRF và mở được màn hình thực đơn. |
| 2 | Dùng token nhân viên thử sửa giá món qua API. | Máy chủ trả `403`. Giá món giữ nguyên. |
| 3 | Mở ca với **200.000 đồng**. Tạo đơn gồm hai cà phê và một bánh, thanh toán rồi gửi lại yêu cầu xác nhận. | Đơn ghi nhận **85.000 đồng**. Lần xác nhận thứ hai trả lại kết quả của đơn. |
| 4 | Dùng tài khoản quản lý đổi giá cà phê thành **35.000 đồng**, rồi xem lại đơn cũ. | Đơn cũ vẫn dùng đơn giá **30.000 đồng** mỗi ly và giữ tổng **85.000 đồng**. |
| 5 | Chốt ca với tiền thực đếm **280.000 đồng**. | Tiền dự kiến **285.000 đồng**. Chênh lệch **−5.000 đồng**. |
| 6 | Mở trang `/manager/`, lọc theo ca vừa chốt và tải tệp Excel. | Doanh thu, số đơn và món bán chạy khớp với báo cáo desktop khi dùng cùng bộ lọc. |
