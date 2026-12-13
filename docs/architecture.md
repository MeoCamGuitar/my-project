# Kiến trúc ứng dụng quản lý café TLU

Cập nhật 13/12/2026. Trạng thái hiện tại là **Mốc 1 trên SQLite**: đăng nhập, quản lý thực đơn, phân quyền và Tkinter đã chạy. MySQL, bán hàng, báo cáo và bộ cài Windows thuộc các mốc sau. Xem [lộ trình](milestones.md).

## Thành phần

```text
Tkinter desktop ── HTTP/JSON /api/v1/ ──> Django REST Framework
                                                │
                                                ├─ accounts: token, vai trò, quyền
                                                ├─ menu: danh mục, món
                                                ├─ sales: ca, đơn, thanh toán (dự kiến)
                                                ├─ reports: tổng hợp, Excel (dự kiến)
                                                └─ Django ORM ──> SQLite (dev) / MySQL (demo)
```

| Thành phần | Trạng thái | Trách nhiệm |
|---|---|---|
| `desktop/` | Đã có cho thực đơn | Tkinter hiển thị đăng nhập, tìm món và thêm món. `api_client.py` giữ token trong bộ nhớ, gửi JSON và chuyển lỗi HTTP thành thông báo. Các màn hình bán hàng, ca và báo cáo là khung. |
| `server/accounts/` | Đã có | Cấp token, trả tài khoản và vai trò, kiểm tra quyền theo nhóm. |
| `server/menu/` | Đã có | Model, serializer, ViewSet và bộ lọc cho danh mục và món. |
| `server/sales/` | Khung | Sẽ xử lý ca, đơn, thanh toán và chốt ca. |
| `server/reports/` | Khung | Sẽ tổng hợp số liệu dùng chung cho desktop, trang quản lý và Excel. |
| `server/config/` | Đã có | Cấu hình Django, DRF, SQLite/MySQL và route API. Trang `/manager/` chưa gắn. |

Luồng hiện tại:

1. Tkinter gửi `POST /api/v1/auth/token/` và nhận token DRF.
2. Tkinter gọi `GET /api/v1/auth/me/` để lấy vai trò.
3. Màn hình thực đơn gọi `GET /api/v1/menu/items/?search=...` để tải danh sách.
4. Quản lý gọi `POST /api/v1/menu/items/` để thêm món; nhân viên bị chặn ở server với `403`.

## Xác thực và phân quyền

Tkinter đăng nhập bằng tên người dùng và mật khẩu để nhận token. Các yêu cầu tiếp theo gửi `Authorization: Token <token>`. DRF dùng `TokenAuthentication` và `IsAuthenticated` làm mặc định.

`MenuPermission` cho phép mọi tài khoản đăng nhập đọc thực đơn. Thao tác ghi chỉ cho tài khoản thuộc nhóm **Quản lý** hoặc superuser. Nhóm **Nhân viên** chỉ đọc. Quyền được kiểm tra tại server, không dựa vào việc ẩn nút trên giao diện.

Bảng dưới là thiết kế đầy đủ; các dòng ca, đơn và báo cáo chưa triển khai.

| Thao tác | Nhân viên | Quản lý |
|---|---|---|
| Đăng nhập, xem và tìm món | Có | Có |
| Thêm, sửa, ngừng bán hoặc xóa món | Không | Có |
| Mở ca, lập đơn, hủy đơn chờ, thanh toán, chốt ca | Chỉ ca của mình | Không |
| Xem chi tiết ca và đơn | Chỉ ca của mình | Toàn quán |
| Xem doanh thu và xuất Excel | Không | Có |

## Hợp đồng API

Các route dưới tiền tố `/api/v1/`.

| Phương thức và đường dẫn | Trạng thái | Chức năng |
|---|---|---|
| `POST /auth/token/` | Đã có | Nhận thông tin đăng nhập, trả token. |
| `GET /auth/me/` | Đã có | Trả tài khoản, cờ superuser và danh sách vai trò. |
| `GET /menu/categories/` | Đã có | Xem danh mục. |
| `POST /menu/categories/` | Đã có | Thêm danh mục; chỉ quản lý. |
| `GET /menu/items/?search=...` | Đã có | Tìm theo tên, lọc theo `category` hoặc `is_active`. |
| `GET /menu/items/{id}/` | Đã có | Xem chi tiết món. |
| `POST /menu/items/` | Đã có | Thêm món; chỉ quản lý. |
| `PATCH /menu/items/{id}/` | Đã có | Sửa món hoặc giá; chỉ quản lý. |
| `DELETE /menu/items/{id}/` | Đã có | Xóa món; chỉ quản lý. |
| `POST /shifts/`, `POST /shifts/{id}/close/` | Dự kiến | Mở và chốt ca. |
| `POST /orders/`, `POST /orders/{id}/cancel/`, `POST /orders/{id}/pay/` | Dự kiến | Lập đơn, hủy đơn chờ và thanh toán. |
| `GET /reports/menu/`, `GET /reports/sales/` | Dự kiến | Báo cáo thực đơn và doanh thu. |

Khi tạo món, gửi `category` là ID danh mục cùng `name`, `price` và `is_active`. Tkinter xử lý `400` để hiển thị lỗi dữ liệu, `401` để đăng nhập lại và `403` để báo thiếu quyền. Khi có API ca, yêu cầu xem ca của người khác sẽ trả `404` sau khi lọc theo người dùng.

## Dữ liệu

Đã triển khai:

- `Category`: tên danh mục duy nhất.
- `MenuItem`: thuộc một danh mục, có tên, giá nguyên không âm và trạng thái đang bán. Xóa danh mục bị chặn nếu còn món.

Dự kiến:

- `Shift`: người mở ca, trạng thái, giờ mở/đóng, tiền đầu ca và tiền thực đếm.
- `Order`: thuộc một ca, trạng thái, giờ tạo và giờ thanh toán.
- `OrderItem`: món, số lượng và đơn giá tại thời điểm bán.

Mỗi nhân viên có tối đa một ca đang mở. Đơn chuyển từ đang chờ sang đã thanh toán hoặc đã hủy. Món đã phát sinh trong đơn được chuyển sang ngừng bán thay vì xóa để giữ lịch sử.

## Quy tắc nghiệp vụ dự kiến

- Đơn lưu đơn giá tại thời điểm bán; đổi giá thực đơn không làm thay đổi đơn cũ.
- Thanh toán chạy trong transaction và xác nhận lặp trả lại kết quả đã ghi, doanh thu chỉ tăng một lần.
- Khi chốt ca, tiền dự kiến bằng tiền đầu ca cộng tổng đơn đã thanh toán tiền mặt; chênh lệch bằng tiền thực đếm trừ tiền dự kiến.
- Báo cáo doanh thu chỉ tính đơn đã thanh toán. Desktop, trang quản lý và tệp Excel dùng chung phần tổng hợp.

## Triển khai và kiểm chứng

Môi trường phát triển dùng SQLite. Khi có MySQL, đổi `.env`, chạy migration và `seed_demo`, sau đó kiểm tra lại API và Tkinter. Bản demo cuối dùng Docker Compose cho Django và MySQL, còn máy quầy chạy bộ cài Tkinter.

Kiểm thử hiện có 8 `APITestCase` cho yêu cầu thiếu token, quyền đọc, quyền ghi và tìm món. Các mốc sau cần bổ sung test cho ca, thanh toán lặp, đơn giá lịch sử, chốt ca và số liệu báo cáo.
