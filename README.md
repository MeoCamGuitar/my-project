# Café TLU

Ứng dụng desktop quản lý quán cà phê cho **đề tài số 5**. Bản cơ bản cho phép quản lý thực đơn, đăng nhập theo vai trò, xem báo cáo và cài đặt trên máy khác. Hiện dự án có khung mã Python và cấu hình VS Code. Danh sách bên dưới là kế hoạch triển khai.

[Đề bài và thang điểm](<Danh sach BTL hoc phan Python - TLU 2026.pdf>) · Đề tài ở trang 2, rubric ở trang 6.

**Mục lục** · [Công cụ](#công-cụ-và-phiên-bản) · [Cài môi trường](#thiết-lập-môi-trường) · [Kiến trúc](#kiến-trúc-và-thư-mục) · [Kế hoạch](#kế-hoạch-triển-khai) · [Phân công](#phân-công-nhóm-từ-m2) · [Git](#quản-lý-phiên-bản-bằng-git)

## Công cụ và phiên bản

| Công cụ | Phiên bản | Dùng để |
|---|---|---|
| Python | 3.14.9 | Chạy ứng dụng và xử lý nghiệp vụ. |
| Tkinter và `ttk` | Đi kèm Python. Tcl/Tk 9.0.4 trên Mac đã kiểm tra | Xây dựng giao diện desktop. |
| MySQL Community Server | 8.4.13 LTS | Lưu thực đơn, tài khoản, đơn hàng và dữ liệu báo cáo. |
| MySQL Connector/Python | 26.10.0 | Kết nối ứng dụng với MySQL. [PyPI](https://pypi.org/project/mysql-connector-python/26.10.0/) |
| `venv` và `pip` | `venv` đi kèm Python. `pip` 26.2.2 trên Mac đã kiểm tra | Tạo môi trường ảo và cài thư viện. |
| Visual Studio Code | 1.146.0 trên Mac đã kiểm tra | Chỉnh sửa, chạy và gỡ lỗi Python. |
| Git | 2.54.0 trên Mac đã kiểm tra | Quản lý nhánh, commit và tag phát hành. |
| PyInstaller | 6.22.3 | Đóng gói ứng dụng trên hệ điều hành đích. [PyPI](https://pypi.org/project/pyinstaller/6.22.3/) |
| Inno Setup | 6.7.4 | Tạo bộ cài `.exe` nếu demo trên Windows. [Lịch sử phát hành](https://jrsoftware.org/files/is6-whatsnew.htm) |
| `urllib.request` và `json` | Thư viện chuẩn Python 3.14.9 | Gọi API và đọc phản hồi ở M3. [Tài liệu Python](https://docs.python.org/3.14/library/urllib.request.html) |

## Thiết lập môi trường

### 1. Tạo môi trường ảo

Cài Python 3.14.9 và mở terminal tại thư mục chứa `main.py`. Mỗi thành viên tạo `.venv` trên máy của mình.

**macOS hoặc Linux với zsh/Bash**

```sh
python3.14 --version
python3.14 -m venv .venv
source .venv/bin/activate
```

**Windows với PowerShell**

```powershell
py -3.14 --version
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Nếu PowerShell chặn script kích hoạt, dùng trực tiếp `.\.venv\Scripts\python.exe` thay cho `python` trong các lệnh bên dưới. [Tài liệu venv](https://docs.python.org/3.14/library/venv.html)

### 2. Mở workspace trong VS Code

1. Chọn **File → Open Folder…**, rồi mở thư mục chứa `main.py`. VS Code đọc cấu hình trong `.vscode/`.
2. Cài extension **Python** của Microsoft (`ms-python.python`) theo đề xuất của workspace.
3. Workspace ưu tiên `.venv`. Nếu VS Code đã lưu một trình thông dịch khác, mở **Command Palette**, chọn **Python: Select Interpreter**, rồi chọn `.venv/bin/python` trên macOS/Linux hoặc `.venv\Scripts\python.exe` trên Windows.
4. Mở **Terminal → New Terminal**. Nếu môi trường chưa tự kích hoạt, dùng lệnh kích hoạt ở bước 1.

[Tài liệu môi trường Python trong VS Code](https://code.visualstudio.com/docs/python/environments)

### 3. Kiểm tra và cài thư viện

```sh
python --version
python -m pip --version
python -m tkinter
```

Xác nhận Python là **3.14.9**, đường dẫn của `pip` nằm trong `.venv` và cửa sổ Tkinter mở được. Đóng cửa sổ rồi cài thư viện cần cho đầu việc đang làm.

```sh
# Khi bắt đầu kết nối MySQL
python -m pip install -r requirements.txt

# Khi chuẩn bị đóng gói
python -m pip install pyinstaller==6.22.3
```

Kích hoạt lại `.venv` khi mở terminal mới nếu cần. Chạy `python main.py` sau khi triển khai điểm khởi chạy và dùng `deactivate` khi muốn thoát khỏi môi trường.

### 4. Chuẩn bị MySQL khi làm M1

MySQL Server chạy riêng. Sau khi nhóm hoàn thành các tệp SQL ở M1.2, mỗi thành viên chạy `database/schema.sql` rồi `database/seed.sql` để có dữ liệu mẫu trên máy mình. Cấu hình ứng dụng với địa chỉ máy chủ, cổng, tên DB và tài khoản MySQL. Ở M4, hai máy cài ứng dụng sẽ dùng cùng máy chủ để kiểm tra dữ liệu dùng chung.

## Kiến trúc và thư mục

Ứng dụng dùng **kiến trúc phân lớp**. Tkinter gọi lớp nghiệp vụ để kiểm tra dữ liệu và quyền. Lớp truy vấn dùng kết nối từ `db.py` để đọc, ghi MySQL. Ví dụ khi quản lý bấm **Lưu món**, luồng chạy theo thứ tự **UI → Service → Repository → MySQL**. Kết quả trả về UI để tải lại danh sách hoặc báo lỗi.

Cây dưới đây là khung thư mục hiện tại. Các tệp Python và SQL đang để trống cho các task triển khai. Các thư mục chưa có nội dung dùng `.gitkeep` để được giữ lại khi đưa lên Git.

```text
cafeTLU/
├── .vscode/
│   ├── settings.json
│   └── extensions.json
├── cafetlu/
│   ├── __init__.py
│   ├── app.py
│   ├── demo.py
│   ├── db.py
│   ├── ui/
│   ├── services/
│   ├── repositories/
│   ├── api_client/
│   └── assets/
│       ├── images/
│       └── icons/
├── database/
│   ├── schema.sql
│   └── seed.sql
├── docs/
├── packaging/
├── main.py
├── requirements.txt
├── .gitignore
├── README.md
└── Danh sach BTL hoc phan Python - TLU 2026.pdf
```

| Đường dẫn | Trách nhiệm |
|---|---|
| `main.py`, `cafetlu/app.py` | Khởi chạy app, tạo cửa sổ chính, quản lý phiên và điều hướng. |
| `cafetlu/__init__.py`, `cafetlu/demo.py` | Khai báo gói Python và điểm chạy thử khi phát triển. |
| `cafetlu/ui/` | Màn hình Tkinter, biểu mẫu và hiển thị phản hồi. |
| `cafetlu/services/` | Xác thực, kiểm tra quyền, kiểm tra dữ liệu và xử lý nghiệp vụ. |
| `cafetlu/repositories/`, `cafetlu/db.py` | Chứa truy vấn và quản lý kết nối MySQL. |
| `cafetlu/api_client/` | Gọi HTTP, xử lý thời gian chờ và kiểm tra phản hồi JSON. |
| `cafetlu/assets/` | `images/` chứa logo và ảnh mặc định. `icons/` chứa biểu tượng. Khai báo tài nguyên đã dùng trong cấu hình PyInstaller. |
| `database/` | SQL tạo bảng, dữ liệu mẫu và tệp nâng cấp khi schema thay đổi. |
| `docs/`, `packaging/` | Labguide, ảnh minh họa, hướng dẫn chạy và cấu hình tạo bộ cài. |
| `.vscode/`, `requirements.txt`, `.gitignore` | Cấu hình workspace, phiên bản thư viện và danh sách tệp cục bộ loại khỏi Git. |

## Kế hoạch triển khai

**M2 là bản đủ yêu cầu đề tài.** M3–M5 là các hướng mở rộng nhóm chọn, trong đó việc gọi API được đề bài khuyến khích. Điểm thực tế còn phụ thuộc vào chất lượng chức năng, giao diện, labguide và phần bảo vệ.

| Milestone | Mốc điểm | Tag dự kiến | Bàn giao |
|---|---:|---|---|
| [M1](#m1--bản-chạy-thử) | 5 | `v0.1.0` | Xem và thêm món từ Tkinter vào MySQL. |
| [M2](#m2--bản-đủ-yêu-cầu) | 6–7 | `v1.0.0` | CRUD, tìm kiếm, phân quyền, báo cáo thực đơn, bộ cài và labguide. |
| [M3](#m3--đơn-hàng-và-api) | 8 | `v1.1.0` | Đơn hàng, doanh thu, API thực đơn và giao diện hoàn thiện. |
| [M4](#m4--vận-hành-và-triển-khai) | 9 | `v1.2.0` | Ca bán, xuất Excel và bản cài chạy trên máy khác. |
| [M5](#m5--dự-báo-bán-hàng) | 10 | `v1.3.0` | Dự báo trong ứng dụng và báo cáo đánh giá. |

Dùng mã đầu việc để tạo nhánh Git và bàn giao. Đánh dấu sau khi đã kiểm tra kết quả ghi trong task. Mỗi milestone kế thừa các chức năng đã chạy ở mốc trước.

### M1 — Bản chạy thử

Cả nhóm thực hiện theo thứ tự **môi trường → cấu trúc bảng → truy vấn → giao diện**. Có thể dựng bố cục Tkinter trong lúc viết truy vấn.

#### M1.1 — Môi trường và kho Git

- [ ] **M1.1.1** Tạo `.venv` và chọn Python 3.14.9 trong VS Code. Kiểm tra `pip` nằm trong `.venv`.
- [ ] **M1.1.2** Cài MySQL Connector/Python. Mở cửa sổ thử Tkinter và xác nhận import được `mysql.connector`.
- [ ] **M1.1.3** Khởi tạo `main`, kết nối kho từ xa và cấp quyền nhóm. Nhờ một thành viên clone, tạo nhánh và mở yêu cầu hợp nhất thử.

#### M1.2 — Khởi tạo dữ liệu

- [ ] **M1.2.1** Thiết kế bảng món với mã duy nhất, tên, nhóm đồ ăn hoặc đồ uống và giá nguyên dương tính bằng đồng.
- [ ] **M1.2.2** Viết `schema.sql` và `seed.sql` với ít nhất một món mỗi nhóm.
- [ ] **M1.2.3** Chạy hai tệp trên DB rỗng, đối chiếu dữ liệu và ghi lệnh vào labguide.

#### M1.3 — Kết nối và truy vấn

- [ ] **M1.3.1** Đọc cấu hình kết nối cục bộ. Kiểm tra thông báo khi thiếu cấu hình hoặc MySQL chưa chạy.
- [ ] **M1.3.2** Viết truy vấn trả mã, tên, nhóm và giá. Đối chiếu với dữ liệu mẫu.
- [ ] **M1.3.3** Thêm món bằng truy vấn có tham số. Kiểm tra mã trùng báo lỗi và số dòng giữ nguyên.

#### M1.4 — Giao diện chạy thử

- [ ] **M1.4.1** Mở Tkinter từ `main.py`, tải thực đơn bằng `ttk.Treeview` và báo lỗi nếu tải thất bại.
- [ ] **M1.4.2** Nối biểu mẫu **Thêm món** với nghiệp vụ. Giữ dữ liệu nhập khi có lỗi và tải lại danh sách sau khi lưu.
- [ ] **M1.4.3** Ghi cách chạy và luồng lưu món vào labguide. Thêm món rồi mở lại app để xác nhận dữ liệu còn trong MySQL.

**Hoàn thành khi** Một thành viên có thể tự khởi tạo MySQL theo labguide và chạy demo xem, thêm món.

### M2 — Bản đủ yêu cầu

Bắt đầu [phân công nhóm 4 người](#phân-công-nhóm-từ-m2). Chốt cách gọi giữa các lớp trước khi ghép thực đơn, đăng nhập và báo cáo. Kiểm tra quyền trước khi tạo bản cài.

#### M2.1 — CRUD và tìm kiếm

- [ ] **M2.1.1** Hiển thị chi tiết món được chọn. Kiểm tra tình huống chưa chọn dòng.
- [ ] **M2.1.2** Tìm theo mã hoặc tên và lọc theo nhóm. Thử kết hợp hai bộ lọc, kết quả rỗng và xóa bộ lọc.
- [ ] **M2.1.3** Mở biểu mẫu sửa với dữ liệu hiện tại, giữ nguyên mã món. Thử lưu và thử hủy thay đổi.
- [ ] **M2.1.4** Xác nhận xóa theo tên món. Thử xác nhận, hủy và từ chối xóa món có dữ liệu tham chiếu.
- [ ] **M2.1.5** Dùng chung quy tắc thêm và sửa. Thử tên rỗng, nhóm sai, giá bằng 0, giá có chữ và mã trùng khi thêm.

#### M2.2 — Đăng nhập và phân quyền

- [ ] **M2.2.1** Tạo bảng tài khoản với tên đăng nhập duy nhất, mật khẩu băm và vai trò. Chuẩn bị hai tài khoản mẫu.
- [ ] **M2.2.2** Xác minh mật khẩu với giá trị băm. Hiển thị thông báo chung khi đăng nhập sai.
- [ ] **M2.2.3** Mở thực đơn sau khi đăng nhập. Xóa phiên khi đăng xuất rồi thử đăng nhập bằng vai trò khác.
- [ ] **M2.2.4** Cho nhân viên xem và tìm món. Quản lý cũng có thể thêm, sửa, xóa món và xem báo cáo. Kiểm tra các nút theo từng vai trò.
- [ ] **M2.2.5** Gọi thao tác ghi dữ liệu và xem báo cáo ở lớp nghiệp vụ bằng cả hai vai trò. Xác nhận nhân viên bị từ chối.

#### M2.3 — Báo cáo thực đơn

- [ ] **M2.3.1** Truy vấn tổng số món và số món theo từng nhóm. Đối chiếu với dữ liệu mẫu.
- [ ] **M2.3.2** Tạo màn hình báo cáo có bộ lọc theo nhóm. Tải lại khi đổi bộ lọc và hiển thị 0 khi rỗng.
- [ ] **M2.3.3** Đổi nhóm một món rồi đối chiếu lại số đếm. Thử mất kết nối và kiểm tra thao tác thử lại.

#### M2.4 — Đóng gói và cài đặt

- [ ] **M2.4.1** Tạo bản build PyInstaller trên hệ điều hành demo, kèm tài nguyên giao diện đã sử dụng.
- [ ] **M2.4.2** Tạo bộ cài, kèm SQL và hướng dẫn khởi tạo MySQL. Dùng Inno Setup nếu demo trên Windows.
- [ ] **M2.4.3** Cho nhập và thử cấu hình MySQL khi mở lần đầu. Kiểm tra có thể sửa cấu hình sau khi kết nối thất bại.
- [ ] **M2.4.4** Trên máy chưa cài Python, cài bản đóng gói, kết nối MySQL, đăng nhập và sửa một món.

#### M2.5 — Labguide và bảo vệ

- [ ] **M2.5.1** Viết hướng dẫn theo labguide của giảng viên, từ môi trường và SQL đến xây dựng chức năng, đóng gói và cài thử. Nhờ một thành viên làm lại theo hướng dẫn.
- [ ] **M2.5.2** Chuẩn bị dữ liệu và kịch bản demo cho hai vai trò, gồm một ca bị từ chối quyền.
- [ ] **M2.5.3** Mỗi thành viên ghi phần mình thực hiện, luồng cần giải thích và cách đối chiếu dữ liệu.

**Hoàn thành khi** Bản cài chạy trên máy thử. Nhóm demo CRUD, tìm kiếm, báo cáo và quyền của cả hai vai trò theo labguide.

### M3 — Đơn hàng và API

Hoàn thành ghi đơn trước khi đối chiếu doanh thu. Có thể phát triển API song song sau khi thống nhất định dạng phản hồi.

#### M3.1 — Đơn hàng và thanh toán

- [ ] **M3.1.1** Thêm bảng đơn và chi tiết đơn với thời điểm thanh toán, món, số lượng và đơn giá lúc bán. Thử nâng cấp từ DB M2.
- [ ] **M3.1.2** Làm màn hình chọn món, nhập số lượng, bỏ dòng và xem tổng tiền. Thử đơn rỗng và số lượng bằng 0.
- [ ] **M3.1.3** Lưu đơn và chi tiết trong một giao dịch MySQL. Thử lỗi khi lưu một dòng để xác nhận giao dịch được hoàn tác.
- [ ] **M3.1.4** Đổi giá thực đơn sau khi thanh toán và kiểm tra đơn cũ giữ nguyên đơn giá.

#### M3.2 — Báo cáo doanh thu

- [ ] **M3.2.1** Tính số đơn, doanh thu và món bán chạy từ đơn đã thanh toán. Kiểm tra ngày đầu và ngày cuối của bộ lọc.
- [ ] **M3.2.2** Cho quản lý chọn khoảng ngày. Báo ngày sai và hiển thị 0 khi không có đơn.
- [ ] **M3.2.3** Đối chiếu báo cáo với các đơn có tổng tính tay, kể cả sau khi đổi giá thực đơn.

#### M3.3 — API thực đơn

- [ ] **M3.3.1** Chuẩn bị `GET /api/mon` chỉ đọc, có tham số từ khóa và nhóm. Ghi các trường trả về và ví dụ danh sách rỗng.
- [ ] **M3.3.2** Gọi API bằng URL cấu hình được, đặt thời gian chờ và kiểm tra mã, tên, nhóm, giá trong JSON.
- [ ] **M3.3.3** Thêm nút **Tải thực đơn qua API**. Hiện trạng thái đang tải, giữ cửa sổ phản hồi và cập nhật danh sách khi thành công.
- [ ] **M3.3.4** Thử mất kết nối, hết thời gian chờ, lỗi máy chủ và JSON sai. Kiểm tra danh sách cũ được giữ và có thể thử lại.

#### M3.4 — Giao diện và tài liệu

- [ ] **M3.4.1** Thống nhất nhãn, nút, thông báo lỗi và trạng thái rỗng ở màn hình thực đơn, đơn hàng và báo cáo.
- [ ] **M3.4.2** Thêm ảnh các bước vào labguide, cập nhật bộ cài và mở thử các màn hình mới từ bản cài.

**Hoàn thành khi** Demo được luồng lập đơn, đối chiếu doanh thu và tải thực đơn qua API. Tkinter vẫn phản hồi khi API chậm hoặc lỗi.

### M4 — Vận hành và triển khai

Có thể làm trước phần xuất Excel theo ngày. Xuất theo ca cần dữ liệu từ báo cáo ca. Chuẩn bị máy chủ song song với việc làm bộ cài.

#### M4.1 — Ca bán

- [ ] **M4.1.1** Lưu nhân viên, giờ mở và đóng ca, rồi liên kết đơn với ca. Kiểm tra dữ liệu đơn cũ sau khi nâng cấp.
- [ ] **M4.1.2** Cho nhân viên mở, đóng ca và gắn đơn đã thanh toán với ca hiện tại. Thử mở ca trùng và thanh toán khi chưa mở ca.
- [ ] **M4.1.3** Cho quản lý xem số đơn và doanh thu theo ca. Tạo đơn ở hai ca để kiểm tra số liệu.

#### M4.2 — Xuất Excel

- [ ] **M4.2.1** Chốt cột dữ liệu và cách ghi khoảng ngày hoặc ca đang lọc.
- [ ] **M4.2.2** Xuất tệp `.xlsx` đến vị trí người dùng chọn. Kiểm tra thông báo khi không ghi được.
- [ ] **M4.2.3** Mở tệp Excel và đối chiếu số dòng, số đơn, doanh thu với bộ lọc trên app.

#### M4.3 — Máy chủ demo

- [ ] **M4.3.1** Chạy MySQL và API trên máy chủ demo. Khởi tạo từ SQL và cấp tài khoản giới hạn trong DB dự án.
- [ ] **M4.3.2** Cài app trên hai máy dùng chung máy chủ. Sửa món ở máy thứ nhất rồi tải lại ở máy thứ hai để kiểm tra.
- [ ] **M4.3.3** Ghi cách khởi động dịch vụ, cấu hình máy khách và xử lý mất kết nối. Nhờ một thành viên chạy lại theo hướng dẫn.

**Hoàn thành khi** Hai máy nhìn thấy cùng dữ liệu MySQL, đơn được ghi đúng ca và tệp Excel khớp báo cáo trong app.

### M5 — Dự báo bán hàng

Dùng dữ liệu đơn đã thanh toán từ M3. Đánh giá dự báo trên dữ liệu chưa dùng để huấn luyện trước khi đưa vào app.

#### M5.1 — Dữ liệu dự báo

- [ ] **M5.1.1** Tổng hợp lượng bán theo ngày và thống nhất cách xử lý ngày không có doanh số.
- [ ] **M5.1.2** Chia dữ liệu theo thời gian, ghi rõ khoảng huấn luyện và khoảng đánh giá.

#### M5.2 — Mô hình và kiểm chứng

- [ ] **M5.2.1** Tạo dự báo cơ sở bằng lượng bán trung bình theo thứ trong tuần từ dữ liệu huấn luyện.
- [ ] **M5.2.2** Huấn luyện mô hình, dự báo cùng các ngày đánh giá và ghi lại tham số để chạy lại.
- [ ] **M5.2.3** So sánh sai số tuyệt đối trung bình (MAE) trên cùng tập ngày. Ghi trường hợp mô hình cho kết quả kém hơn dự báo cơ sở.

#### M5.3 — Tích hợp và bảo vệ

- [ ] **M5.3.1** Hiển thị ngày và lượng bán dự báo cho quản lý. Báo khi dữ liệu chưa đủ.
- [ ] **M5.3.2** Ghi nguồn dữ liệu, kết quả so sánh và giới hạn của mô hình, kèm một ví dụ đối chiếu.
- [ ] **M5.3.3** Chạy lại đăng nhập, thực đơn, đơn hàng, báo cáo và dự báo từ bản cài dùng khi bảo vệ.

**Hoàn thành khi** Quản lý xem được dự báo từ bản cài. Nhóm giải thích được cách chia dữ liệu, sai số và giới hạn của mô hình.

## Phân công nhóm từ M2

Ở M1, cả nhóm cùng chạy thử luồng Tkinter → MySQL. Từ M2, mặc định phân **1 người phát triển, 2 người sửa lỗi, 1 người kiểm thử**. Nhóm có thể đổi vai khi bàn giao xong một task hoặc khi việc đang chờ thay đổi.

| Tình huống | Phân công gợi ý |
|---|---|
| Có tính năng đang làm và lỗi cần sửa | Một người phát triển tiếp, hai người chia lỗi theo phần liên quan như nghiệp vụ/MySQL và Tkinter/tích hợp, một người kiểm thử. |
| Ít lỗi, còn nhiều tính năng | Chuyển một người sửa lỗi sang task mới có thể làm độc lập. Người còn lại xử lý lỗi phát sinh hoặc chuẩn bị dữ liệu mẫu và bản cài. |
| Nhiều thay đổi đang chờ kiểm thử | Hai người chia nhau thử tính năng mới và chạy lại các luồng cũ. Hai người còn lại sửa lỗi và tiếp tục phần phát triển phù hợp. |
| Có lỗi chặn luồng chính | Ưu tiên sửa lỗi gây mất dữ liệu, sai quyền hoặc chặn demo. Ghép cặp nếu lỗi đi qua nhiều lớp và giao một người phụ trách bản sửa. |

Mỗi task có **một người phụ trách** và **một người khác kiểm tra** trước khi hợp nhất. Khi bàn giao, ghi mã task, nhánh hoặc commit, dữ liệu cần để thử và kết quả mong đợi. Nếu đổi người phụ trách, ghi thêm phần đã xong và việc còn lại ngay trên task hoặc PR.

Ví dụ ở M2, một người làm **Tìm kiếm và lọc** trong lúc người khác kiểm thử **Sửa món**. Nếu phát hiện giá sai vẫn được lưu, người phụ trách nghiệp vụ nhận lỗi. Người còn lại có thể kiểm tra bước tải lại danh sách hoặc chuyển sang làm một phần báo cáo thực đơn độc lập. Người kiểm thử chạy lại ca nhập giá sai khi có bản sửa.

## Quản lý phiên bản bằng Git

**Luồng hằng ngày** · Lấy `main` mới nhất → tạo nhánh theo mã task → commit → đẩy nhánh → kiểm thử và duyệt → hợp nhất. `main` là bản tích hợp chung của nhóm. `origin` là tên Git dùng để gọi kho từ xa.

### 1. Tạo kho nhóm ở M1.1.3

**Một người làm một lần.** Tạo kho từ xa trống trên dịch vụ nhóm chọn, rồi cấp quyền cho ba thành viên còn lại. Trong terminal tại thư mục hiện có `README.md`, thay `URL_KHO_GIT` bằng URL clone của kho đó. Nếu Git yêu cầu danh tính khi commit, thiết lập tên và email theo thông báo.

```sh
git init -b main
git add -- README.md .gitignore .vscode main.py requirements.txt cafetlu database docs packaging
git add -- "Danh sach BTL hoc phan Python - TLU 2026.pdf"
git diff --staged --name-only
git commit -m "M1.1.3: Khởi tạo kho Café TLU"
git remote add origin "URL_KHO_GIT"
git push -u origin main
```

Kiểm tra danh sách staged trước khi commit. Tệp PDF đi cùng README để thành viên mở được liên kết đề bài sau khi clone. Sau lần push đầu tiên, bật bảo vệ `main` và yêu cầu người duyệt nếu dịch vụ hỗ trợ.

**Các thành viên còn lại** mở terminal ở thư mục cha muốn đặt dự án, rồi chạy:

```sh
git clone "URL_KHO_GIT" cafeTLU
cd cafeTLU
git status
```

`git status` cần báo đang ở nhánh `main`. Tiếp theo, làm theo mục [Thiết lập môi trường](#thiết-lập-môi-trường).

### 2. Làm một task từ đầu đến cuối

Ví dụ với **M2.1.3 — Sửa món**. Trước khi đổi nhánh, chạy `git status`. Nếu có việc đang làm dở, lưu phần đó vào commit trên nhánh hiện tại trước khi chuyển sang task khác.

```sh
git switch main
git pull --ff-only
git switch -c feature/M2.1.3-sua-mon
```

Dùng `feature/` cho tính năng, `fix/` cho bản sửa lỗi và `docs/` cho tài liệu. Mỗi nhánh xử lý một task hoặc một lỗi để dễ duyệt.

Sau khi làm xong, mở **Source Control** trong VS Code và bấm **Stage Changes** cho từng tệp liên quan, kể cả tệp mới cần đưa vào kho. Sau đó chạy:

```sh
git diff --staged
git commit -m "M2.1.3: Thêm biểu mẫu sửa món"
git push -u origin HEAD
```

Trên trang kho Git, mở **Pull Request (PR)** hoặc **Merge Request (MR)** từ nhánh của task vào `main`. Ghi mã task, thay đổi chính, dữ liệu cần để thử và cách kiểm tra. Ví dụ **chọn một món → sửa giá → lưu → tải lại danh sách và kiểm tra giá mới**. Đính kèm ảnh nếu đổi giao diện và hướng dẫn chạy SQL nếu đổi schema.

Khi cần chỉnh thêm, stage và commit tiếp trên cùng nhánh rồi chạy `git push`. PR sẽ tự cập nhật. Sau khi người kiểm thử xác nhận và một thành viên khác duyệt, hợp nhất vào `main`, đánh dấu task và xóa nhánh trên trang kho.

### 3. Bàn giao và sửa lỗi từ M2

| Phát hiện lỗi ở đâu | Mở nhánh sửa từ đâu | Hợp nhất vào đâu |
|---|---|---|
| Tính năng đang kiểm thử trong PR | Nhánh của tính năng | Nhánh của tính năng để PR hiện có nhận bản sửa. |
| Lỗi đã có trong bản tích hợp | `main` mới nhất | `main` qua một PR riêng. |

Người kiểm thử ghi **mã task, nhánh hoặc commit, các bước tái hiện, kết quả mong đợi và kết quả thực tế**. Người nhận sửa tạo nhánh như `fix/M2.1.3-gia-khong-hop-le` và dẫn lại lỗi trong PR. Người kiểm thử chạy lại bước tái hiện và các luồng liên quan trước khi hợp nhất. Nếu Git báo xung đột ở phần hai người cùng sửa, hai người thống nhất nội dung cần giữ rồi chạy lại ca kiểm thử liên quan.

### 4. Chia sẻ mã và thay đổi MySQL

- **Đưa lên Git** mã nguồn, cấu hình VS Code, khai báo thư viện, tài liệu, cấu hình đóng gói và SQL tạo bảng, dữ liệu mẫu.
- **Giữ cục bộ** thư mục `.venv/`, `build/`, `dist/`, tệp `.env`, mật khẩu và bản sao DB thật. SQL chia sẻ chỉ chứa cấu trúc và dữ liệu mẫu.
- **Khi đổi schema sau một bản phát hành**, commit SQL nâng cấp cùng mã nguồn. Ghi rõ phiên bản cần nâng cấp và thứ tự chạy. Thử trên cả DB mới và DB còn dữ liệu từ bản trước.

### 5. Chốt phiên bản demo

Lấy tag từ [bảng milestone](#kế-hoạch-triển-khai). Sau khi các PR đã hợp nhất, cập nhật `main` và ghi lại mã commit để cả nhóm kiểm thử đúng một bản:

```sh
git switch main
git pull --ff-only
git rev-parse origin/main
```

Khi bản đó đạt tiêu chí hoàn thành, thay `MA_COMMIT_DA_KIEM_THU` bằng mã vừa xác nhận. Ví dụ chốt M2:

```sh
git tag -a v1.0.0 MA_COMMIT_DA_KIEM_THU -m "M2: Hoàn thành yêu cầu đề tài"
git push origin v1.0.0
```

Tạo bộ cài từ commit đã đánh tag. Kèm bộ cài, hướng dẫn chạy và bước cập nhật DB trong ghi chú phát hành. Nếu phát hành bản chỉ sửa lỗi của M2, dùng tag mới như `v1.0.1`.
