# Kịch bản demo Café TLU

Kịch bản dùng để thuyết trình và kiểm thử thủ công giao diện desktop. Mỗi bước
ghi rõ thao tác và kết quả mong đợi; cột “Đạt” dành cho người demo tự đánh dấu.

## 1. Chuẩn bị

1. Chạy backend và nạp dữ liệu mẫu theo [setup.md](setup.md) (mục 3). Nếu
   muốn số liệu đúng như seed ban đầu, chỉ khi chấp nhận xoá dữ liệu local:
   `docker compose down -v`, sau đó `docker compose up --build -d --wait` và
   `docker compose exec web python seed_data.py`.
2. Kiểm tra `http://127.0.0.1:8000/api/health/` trả `{"status": "ok"}`.
3. Chạy desktop từ thư mục gốc: `python -m desktop.main` (hoặc
   `.\.venv\Scripts\python.exe -m desktop.main` trên Windows). Nếu backend ở
   máy khác, đặt `CAFE_API_URL` như [setup.md](setup.md) (mục 5).
4. Dữ liệu seed sạch có **5 tài khoản** (1 quản lý, 4 nhân viên — trong đó 1
   tài khoản đã nghỉ bị khoá), **6 danh mục, 49 món** (5 món ngừng bán, 44 món
   còn bán) và **300 đơn của 300 tên khách khác nhau trong 90 ngày** (260 đơn
   đã thanh toán, 10 chờ xử lý chỉ trong 10 ngày gần nhất, 30 đã huỷ; mỗi
   ngày 3–4 đơn). Nếu đã thao tác thêm thì các con số này thay đổi.

Tài khoản dùng khi demo:

| Vai trò | Tên đăng nhập | Mật khẩu | Ghi chú |
|---|---|---|---|
| Quản lý | `admin` | `admin123` | Thấy 4 tab; họ tên Nguyễn Minh Anh |
| Nhân viên | `staff` | `staff123` | Thấy 2 tab; chỉ đơn của mình |
| Nhân viên | `staff2` | `staff123` | Cùng quyền `staff` |
| Nhân viên | `staff3` | `staff123` | Cùng quyền `staff` |
| Nhân viên đã nghỉ | `locked` | `locked123` | Tài khoản bị khoá, không đăng nhập được |

## 2. Kịch bản A — kiểm tra đăng nhập (khoảng 1 phút)

| # | Thao tác | Kết quả mong đợi | Đạt |
|---|---|---|---|
| A1 | Nhập `locked` / `locked123`, bấm **Đăng nhập** | Vẫn ở màn hình đăng nhập; báo `Sai tên đăng nhập hoặc mật khẩu.` | ☐ |
| A2 | Xoá mật khẩu, bấm **Đăng nhập** khi còn trống | Báo nhập đầy đủ tên đăng nhập và mật khẩu; không gọi API | ☐ |
| A3 | Nhập `admin` / `admin123`, bấm **Đăng nhập** | Cửa sổ chính mở; tiêu đề `Café TLU — Quản lý quán café`; thấy 4 tab: **Thực đơn**, **Đơn hàng**, **Thống kê**, **Người dùng** | ☐ |

## 3. Kịch bản B — quản trị viên

### B1. Thực đơn và danh mục (tab **Thực đơn**)

| # | Thao tác | Kết quả mong đợi | Đạt |
|---|---|---|---|
| B1.1 | Quan sát bảng món | 49 món, phân trang 20 món/trang: `Trang 1/3 · 49 món`; có cột trạng thái `Đang bán`/`Ngừng bán` | ☐ |
| B1.2 | Bấm `← Trước`/`Sau →` ở cuối bảng | Chuyển trang và xoay vòng được | ☐ |
| B1.3 | Gõ `cà phê` vào ô **Tìm món** (hoặc lọc combobox danh mục), bấm **Tìm** | Bảng chỉ còn các món khớp; bấm **Làm mới** để về danh sách đầy đủ | ☐ |
| B1.4 | Điền Tên món `Trà test`, chọn danh mục `Trà`, Giá `35000`, Đơn vị `ly`, tích **Còn bán**; bấm **Thêm món** | Form được làm sạch và bảng làm mới, có `Trà test` (tìm lại nếu đang ở trang khác) | ☐ |
| B1.5 | Chọn `Trà test`, sửa Giá thành `36000`, bấm **Cập nhật** | Báo cập nhật thành công; giá trong bảng là `36,000 đ` | ☐ |
| B1.6 | Chọn `Trà test`, bấm **Xoá**, xác nhận | Món biến mất khỏi bảng; tổng số món trở lại 49 | ☐ |
| B1.7 | Ở panel **Quản lý danh mục**: thêm danh mục tạm `Danh mục test`, đổi tên thành `Danh mục test 2`, rồi xoá danh mục tạm | Ba thao tác thành công; combobox lọc/form món và bảng món được cập nhật | ☐ |
| B1.8 | Bấm vào một dòng món đang trọn | Form điền dữ liệu món, dòng hiện `Đang sửa món #...`; bấm lại dòng đó thì bỏ chọn | ☐ |

Lưu ý: không xoá danh mục đang có món (backend chặn bằng `PROTECT` và giao
diện báo lỗi); chỉ xoá danh mục tạm vừa tạo khi nó đang rỗng. Khi demo xong,
xoá món/danh mục tạm để dữ liệu sạch.

### B2. Người dùng (tab **Người dùng**)

| # | Thao tác | Kết quả mong đợi | Đạt |
|---|---|---|---|
| B2.1 | Mở tab Người dùng | Có 5 tài khoản demo: 1 quản lý (`admin`) và 4 nhân viên (`staff`, `staff2`, `staff3`, `locked`); `locked` không tích **Đang hoạt động** | ☐ |
| B2.2 | Lọc theo vai trò/tìm `staff`, bấm **Tìm**; sau đó **Làm mới** | Danh sách lọc đúng; bỏ lọc trở lại 5 tài khoản | ☐ |
| B2.3 | Thêm tài khoản tạm `demo_user`, mật khẩu `demo123`, vai trò `Nhân viên`, tích **Đang hoạt động**; bấm **Thêm tài khoản** | Tài khoản xuất hiện trong bảng | ☐ |
| B2.4 | Chọn `demo_user`, bỏ tích **Đang hoạt động**, bấm **Cập nhật** | Trạng thái cập nhật; tài khoản này không đăng nhập được | ☐ |
| B2.5 | Chọn `demo_user`, bấm **Xoá**, xác nhận | Tài khoản biến mất; thử xoá `admin` đang đăng nhập sẽ bị chặn | ☐ |

### B3. Đơn hàng (tab **Đơn hàng**)

| # | Thao tác | Kết quả mong đợi | Đạt |
|---|---|---|---|
| B3.1 | Quan sát tab | Admin thấy tất cả 300 đơn seed (chưa tính đơn tạo thêm), lọc trạng thái và tìm kiếm được | ☐ |
| B3.2 | Ở panel **Tạo đơn hàng**: nhập Khách hàng `Khách demo`, Ghi chú `Mang đi`; chọn một món đang bán, Số lượng `2`, bấm **Thêm món**; thêm một món khác, Số lượng `1`, bấm **Thêm món** | Giỏ hàng có 2 dòng; cột tạm tính và dòng `Tổng: ... đ` bằng tổng tiền hai dòng | ☐ |
| B3.3 | Bấm **Tạo đơn** | Tạo đơn mới ở trạng thái **Chờ xử lý**; giỏ hàng được làm sạch; danh sách làm mới | ☐ |
| B3.4 | Chọn đơn vừa tạo, xem panel **Đơn đang chọn** (khách, ngày, các món, tổng tiền) | Tổng tiền bằng tổng các dòng; trạng thái `Chờ xử lý` | ☐ |
| B3.5 | Chọn trạng thái **Đã thanh toán**, bấm **Cập nhật trạng thái** | Trạng thái đổi thành `Đã thanh toán`; nút cập nhật trạng thái/xoá bị vô hiệu hoá; có dòng thông báo đơn đã khoá | ☐ |
| B3.6 | Chọn lại đơn vừa tạo, thử đổi trạng thái hoặc bấm **Xoá đơn** | Ứng dụng từ chối hoặc nút bị khoá; đơn đã thanh toán không sửa/xoá được | ☐ |
| B3.7 | Tạo đơn tạm khác có 1 món, chưa đổi trạng thái; chọn đơn, bấm **Xoá đơn**, xác nhận | Chỉ đơn **Chờ xử lý** bị xoá; danh sách làm mới | ☐ |
| B3.8 | Lần lượt lọc trạng thái **Đã huỷ** và **Chờ xử lý**, tìm theo tên khách | Lọc Đã huỷ thấy 30 đơn, Chờ xử lý thấy 10 đơn (tất cả trong 10 ngày gần nhất); tìm đúng khách; **Làm mới** để bỏ lọc | ☐ |
| B3.9 | Thử tạo đơn khi giỏ trống | Báo `Chưa có món` / cần thêm ít nhất một món; không tạo đơn | ☐ |

Lưu ý: combobox Món chỉ chứa món đang bán (44/49 món seed), không cho chọn
món ngừng bán. Không sửa trực tiếp giá ở client; server tự lấy giá hiện tại.
Đơn seed có sẵn đủ trạng thái để lọc thử; đơn chờ xử lý được giữ ít (10 đơn)
và chỉ nằm trong 10 ngày gần nhất.

### B4. Thống kê, biểu đồ và Excel (tab **Thống kê**)

| # | Thao tác | Kết quả mong đợi | Đạt |
|---|---|---|---|
| B4.1 | Mở tab Thống kê (mặc định 90 ngày gần nhất) | Hiện 4 chỉ số **Doanh thu**, **Đơn hàng**, **Món đã bán**, **Tổng số món**; 3 tab biểu đồ **Doanh thu theo ngày**, **Top món bán chạy**, **Doanh thu theo danh mục** | ☐ |
| B4.2 | Quan sát 3 biểu đồ | Có dữ liệu đường/thanh; số liệu doanh thu lớn hơn 0 với dữ liệu seed; trục, nhãn tiếng Việt hiển thị đúng | ☐ |
| B4.3 | Đổi `Từ ngày` = `2000-01-01`, `Đến ngày` = `2000-01-31`, bấm **Xem** | Doanh thu `0 đ`, Đơn hàng `0`, Món đã bán `0`; **Tổng số món vẫn là 49** (toàn bộ thực đơn); 3 biểu đồ báo `Không có dữ liệu` | ☐ |
| B4.4 | Nhập lại khoảng 90 ngày gần nhất (Từ ngày = hôm nay − 89, Đến ngày = hôm nay), bấm **Xem** | Số liệu và 3 biểu đồ hiện lại như ban đầu; không cần khởi động lại app | ☐ |
| B4.5 | Thử `Từ ngày` = `17-12-2026` hoặc Từ ngày > Đến ngày rồi bấm **Xem** | Báo ngày phải dạng `YYYY-MM-DD` hoặc Từ ngày phải trước Đến ngày; không gọi API/thay đổi biểu đồ | ☐ |
| B4.6 | Đặt lại khoảng ngày hợp lệ có dữ liệu, bấm **Xuất Excel**, chọn nơi lưu | Hộp thoại lưu gợi ý `bao-cao-YYYYMMDD-YYYYMMDD.xlsx`; báo `Xuất Excel thành công` kèm đường dẫn | ☐ |
| B4.7 | Mở file `.xlsx` vừa lưu | Có đúng 4 sheet: **Tổng quan**, **Doanh thu theo ngày**, **Top món bán chạy**, **Doanh thu theo danh mục**; số liệu khớp màn hình, ngày lọc đúng | ☐ |
| B4.8 | Bấm **Xuất Excel** rồi **Cancel** ở hộp thoại lưu | Không tạo file, không báo lỗi; quay lại giao diện bình thường | ☐ |

Quy tắc số liệu: doanh thu, số đơn và số món đã bán chỉ tính đơn **Đã thanh
toán** trong khoảng `from`–`to` (bao gồm cả hai ngày, theo giờ Việt Nam); đơn
Chờ xử lý/Đã huỷ không được cộng. `Tổng số món` là toàn bộ thực đơn.
Biểu đồ top món trên màn hình lấy tối đa 10 món; Excel ghi tối đa 50 món, nên
có thể nhiều dòng hơn nếu thực đơn có nhiều món bán.

## 4. Kịch bản C — nhân viên

| # | Thao tác | Kết quả mong đợi | Đạt |
|---|---|---|---|
| C1 | Bấm **Đăng xuất** ở góc trên bên phải | Quay về màn hình đăng nhập | ☐ |
| C2 | Đăng nhập `staff` / `staff123` | Cửa sổ chính chỉ có 2 tab: **Thực đơn (chỉ xem)**, **Đơn hàng của tôi**; không có Thống kê, Người dùng | ☐ |
| C3 | Ở tab Thực đơn (chỉ xem), tìm kiếm/lọc danh mục, chuyển trang; quan sát bên phải | Xem/tìm/lọc/phân trang được; **không** có form Thông tin món, nút Thêm/Cập nhật/Xoá món và panel Quản lý danh mục | ☐ |
| C4 | Mở tab **Đơn hàng của tôi** | Chỉ thấy các đơn do `staff` tạo; không thấy đơn do admin, `staff2`, `staff3` hay `locked` tạo | ☐ |
| C5 | Tạo một đơn tạm có 1 món như hướng dẫn B3.2–B3.3 | Tạo được đơn; đơn nằm trong danh sách của mình; nếu đăng nhập lại bằng admin thì admin thấy đơn này (admin thấy tất cả) | ☐ |
| C6 | Chọn một đơn `Chờ xử lý` **của mình**, đổi trạng thái sang **Đã huỷ**, bấm **Cập nhật trạng thái** | Cập nhật thành công rồi đơn bị khoá sửa/xoá | ☐ |
| C7 | Thử mở tab hoặc thao tác quản trị thực đơn | Không có nút nào để thêm/sửa/xoá món/danh mục; không có tab Thống kê/Người dùng | ☐ |

Kiểm chứng thêm ở mức API (tùy chọn): dùng access token của `staff`, gọi
`GET /api/reports/summary/`, `/api/users/` hoặc `/api/reports/export/` đều trả
**403**; gọi `PATCH`/`DELETE` một món hay danh mục trả **403**; gọi chi tiết
một đơn của admin trả **404**. Nhân viên vẫn `GET` được danh mục/món.

## 5. Kịch bản D — lỗi kết nối và phiên

| # | Thao tác | Kết quả mong đợi | Đạt |
|---|---|---|---|
| D1 | Khi đang đăng nhập, dừng backend (`docker compose stop web`); bấm **Làm mới** ở tab hiện tại (ví dụ Thực đơn) | Sau tối đa khoảng 15 giây, ứng dụng báo lỗi “Không kết nối được máy chủ: ...”, không đóng app/không treo | ☐ |
| D2 | Chạy lại `docker compose start web`, chờ vài giây, bấm **Làm mới** | Dữ liệu tải lại bình thường, không cần đăng nhập lại | ☐ |
| D3 | Đăng xuất rồi thử đăng nhập khi backend vẫn tắt | Ở màn hình đăng nhập báo `Không kết nối được máy chủ.` | ☐ |
| D4 | Bật lại backend và đăng nhập | Đăng nhập lại được | ☐ |

Không cần chờ hết hạn token (access 8 giờ, refresh 1 ngày) để demo. Nếu gặp
401 khi token hết hạn, desktop tự gọi refresh và gửi lại request; nếu refresh
thất bại thì xoá phiên và quay về màn hình đăng nhập.

## 6. Kịch bản E — kiểm tra Docker giữ dữ liệu (tùy chọn)

Chỉ làm khi muốn chứng minh dữ liệu không mất khi khởi động lại:

1. Ghi lại số danh mục/món/đơn/nhân viên đang thấy trong app.
2. Tắt và bật lại **không xoá volume**:

   ```bash
   docker compose down
   docker compose up -d --wait
   curl http://127.0.0.1:8000/api/health/
   ```

3. Mở lại app, đăng nhập admin, kiểm tra lại các tab Thực đơn/Đơn hàng/Người
   dùng. Với dữ liệu seed sạch: vẫn 6 danh mục, 49 món, 300 đơn, 5 tài khoản.
4. Không chạy `docker compose down -v` trong bước này vì `-v` xoá volume MySQL.

## 7. Dọn dẹp sau demo

- Xoá món/danh mục/tài khoản tạm, xoá các đơn chờ không cần dùng; đơn đã thanh
  toán không xoá được qua giao diện (đây là quy tắc khóa đơn).
- Muốn trở về dữ liệu seed sạch hoàn toàn: chỉ khi không cần giữ dữ liệu local,
  chạy `docker compose down -v`, sau đó `docker compose up --build -d --wait`
  và `docker compose exec web python seed_data.py`. Có thể tạo lại khoá
  `.env` cũ, không cần đổi.
- Ảnh chụp minh họa cần lưu thật trong `docs/screenshots/windows/` theo
  [screenshots/README.md](screenshots/README.md). Checklist bản cài Windows đầy
  đủ nằm trong [huong-dan-test-windows.md](huong-dan-test-windows.md).

## 8. Bảng tổng hợp bằng chứng

| Nhóm chức năng | Bằng chứng đề nghị |
|---|---|
| Đăng nhập/phân quyền | Ảnh màn hình báo lỗi `locked`; 4 tab admin; 2 tab staff |
| Thực đơn/danh mục | Ảnh tab Thực đơn có bảng + form + panel danh mục |
| Đơn hàng | Ảnh giỏ hàng/tạo đơn; đơn đã thanh toán bị khoá |
| Báo cáo | Ảnh tab Thống kê với 3 biểu đồ; ảnh thông báo xuất Excel |
| Excel | File `.xlsx` 4 sheet; ảnh hộp thoại lưu thành công |
| Kết nối | Ảnh thông báo lỗi khi backend tắt; làm mới thành công sau khi bật lại |
| Đóng gói (Windows) | Ảnh build `.exe`, ảnh bộ cài/Start Menu, kết quả checklist 13 bước |

Chỉ dùng ảnh chụp thật từ ứng dụng và dữ liệu demo; không dùng ảnh giả hay ảnh
minh họa do công cụ tạo.
