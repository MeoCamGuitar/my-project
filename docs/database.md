# Database Café TLU

## Khởi tạo bằng MySQL Workbench

1. Mở **MySQL Community Local** hoặc kết nối MySQL 8.4 trên máy dev.
2. Mở [schema.sql](../database/schema.sql) trong SQL Editor và chạy toàn bộ tệp để tạo DB `cafetlu` và các bảng.
3. Chạy [seed.sql](../database/seed.sql) để thêm 30 món mẫu gồm 12 món ăn và 18 đồ uống.
4. Trên DB dev/test, có thể chạy thêm [seed_sales.sql](../database/seed_sales.sql) để có dữ liệu đăng nhập demo, đơn hàng, doanh thu và ca bán.
5. Trong **Schemas**, bấm làm mới rồi mở `cafetlu` để xem dữ liệu. Có thể chạy lại hai tệp seed trên cùng DB. Các món đã có giữ nguyên và đơn demo đã nạp không bị nhân đôi.

## Dữ liệu bán hàng demo

Tệp `seed_sales.sql` tạo 3 tài khoản ứng dụng, 56 ca đã đóng, 184 đơn đã thanh toán và 368 dòng chi tiết. Khi xem báo cáo, chọn khoảng **07/09/2026–01/11/2026** theo giờ Việt Nam. Mỗi ngày thường có ba đơn, mỗi ngày cuối tuần có bốn đơn.

| Tài khoản ứng dụng | Vai trò |
|---|---|
| `demo_manager` | Quản lý |
| `demo_staff_linh` | Nhân viên |
| `demo_staff_minh` | Nhân viên |

Mật khẩu chung cho ba tài khoản demo là `CafeTLU-Demo-2026!`. DB lưu giá trị băm dạng `scrypt$N$r$p$salt_hex$key_hex`. Các tài khoản này dành cho màn hình đăng nhập Tkinter khi tính năng đó được triển khai. Workbench dùng tài khoản MySQL riêng.

## Các bảng

| Mốc dùng | Bảng | Dữ liệu và quan hệ |
|---|---|---|
| M1 | `menu_categories` | Danh mục Đồ ăn và Đồ uống. Một nhóm có thể chứa nhiều món. |
| M1 | `menu_items` | Mã duy nhất, tên, nhóm, giá nguyên dương tính bằng đồng và cờ đang bán. |
| M2 | `accounts` | Tên đăng nhập duy nhất, mật khẩu băm, vai trò `staff` hoặc `manager` và cờ kích hoạt. |
| M3 | `orders` | Thu ngân và thời điểm thanh toán. Từ M4, đơn mới có ca bán. |
| M3 | `order_items` | Một dòng cho mỗi món trong đơn. Lưu số lượng, tên và đơn giá tại thời điểm bán để giữ lịch sử khi đổi thực đơn. |
| M4 | `shifts` | Người mở ca, giờ mở, giờ đóng và ràng buộc mỗi thu ngân có tối đa một ca đang mở. |

Khi triển khai thanh toán, Service lưu đơn và toàn bộ chi tiết trong một giao dịch, yêu cầu ít nhất một dòng và ghi giờ theo UTC. Từ M4, Service yêu cầu ca đang mở của thu ngân cho đơn mới. Đơn trước M4 có thể để trống ca. Khóa ngoại giữ món từng bán để bảo toàn lịch sử. Với món đó, dùng trạng thái ngừng bán khi muốn bỏ khỏi thực đơn.
