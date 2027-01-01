# Đường nối và chữ: cách viết đúng, sửa theo hình mẫu

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc `agents/protocols/` thì theo các nơi đó.

Đi cùng `phan-tich-tung-hinh-mau.md` (mã H) và `../diagrams/chuan-ky-hieu-moi-loai.md` (nguồn chuẩn, mức tin cậy). Quy tắc đặt tên "động từ + đối tượng" là thông lệ, không phải UML bắt buộc.

## 1. Đường nối: chọn theo ý muốn nói

| Muốn nói | Sơ đồ | Đường | Đầu mũi tên | Chiều | Chữ trên đường |
|---|---|---|---|---|---|
| Người dùng được làm việc gì | use case | liền | không | không | không |
| Luôn làm kèm | use case | đứt | mở | UC gốc → UC được gộp | `«include»` |
| Chỉ làm thêm khi có điều kiện | use case | đứt | mở | UC mở rộng → UC gốc | `«extend»` |
| Vai con của vai cha | use case, class | liền | tam giác rỗng | con → cha | không |
| Bước kế tiếp | activity, flow | liền | mở | trước → sau | `[điều kiện]` nếu từ hình thoi |
| Gọi và chờ | sequence | liền | đặc | người gọi → người nhận | `createOrder(req)`, `POST /orders` |
| Gửi rồi đi tiếp (hàng đợi) | sequence | liền | mở | người gửi → người nhận | tên message |
| Trả kết quả | sequence | đứt | mở | ngược lại | tên dữ liệu |
| Gói, component cần cái khác | package, component | đứt | mở | bên dùng → bên được dùng | `«use»` |
| Hai khối giao tiếp | kiến trúc | liền | một đầu | bên khởi xướng → bên phụ thuộc | `việc [giao thức]` |
| Dữ liệu đi đâu | DFD | liền | một đầu | nguồn → đích | **danh từ** chỉ dữ liệu |
| Quan hệ bảng | ERD | liền | chân chim | không | `1`, `0..n` hoặc ký hiệu |
| Đi qua hai tổ chức | BPMN | đứt | | giữa hai pool | tên thông điệp |

Không dùng: đường hai đầu (hỏi ai khởi xướng); hình thoi aggregation làm khóa ngoại; chữ "Relation".

## 2. Chữ: viết theo loại phần tử

| Phần tử | Công thức | Đúng | Sai |
|---|---|---|---|
| Use case, bước, nút bấm | động từ + đối tượng | `Tìm học viên` | `Danh sách học viên`, `Xử lý` |
| Người, hệ thống, bảng, màn, gói | danh từ | `Kế toán`, `Kho đơn hàng` | `Lưu đơn` |
| Quyết định | câu hỏi có `?` | `Thông tin hợp lệ?` | `Kiểm tra thông tin` |
| Nhánh | câu trả lời | `[Có]`, `[Không]`, `[Quá hạn]` | hai nhánh cùng `Y` |
| Trạng thái | tình trạng | `Đang giao`, `Đã hủy` | `Giao hàng` |
| Dữ liệu trên đường | danh từ | `Danh sách học viên` | `Trả dữ liệu`, `Gửi lệnh` |

Một hình dùng một ngôn ngữ; mã nguồn (`RouterNode`, `POST /orders`) giữ nguyên.

## 3. Sửa theo từng hình

Cột "Trong mẫu" chép chữ đọc được trên hình. Cột "Nên viết" là đề xuất, chưa được người làm nghiệp vụ xác nhận.

| Hình | Trong mẫu | Nên viết | Đường |
|---|---|---|---|
| H2 | `Bài kiểm tra cuối khoá` (ô bước) | `Kiểm tra cuối khóa` | đường hai đầu tới kế toán → hai đường một chiều có tên dữ liệu |
| H3 | `Duyệt` (thoi) | `Đồng ý gia hạn?` | nhãn nhánh đủ cả `[Có]` và `[Không]` |
| H4 | `Danh sách người dùng`; `thôgn tin` | `Tìm người dùng`; `thông tin` | cây: đường không mũi tên |
| H6 | `Choose to Upload` (thoi) | `Đã kết nối mạng xã hội?` | |
| H8 | `Thêm mới`, `Sửa`, `Xóa` (gói) | đưa sang use case: `Thêm chương trình marketing` | gói phụ thuộc: đứt, đầu mở |
| H9 | `use`, nét liền | `«use»` | đứt, đầu mở |
| H10 | `Extends` (tác nhân); `Use` | bỏ chữ ở kế thừa; `«include»` hoặc `«extend»` | tác nhân: liền, không mũi tên |
| H10 | `Liệt kê các nhóm đã được gán cho một tài khoản` | `Xem nhóm của tài khoản` | |
| H11 | `Requet`; `LLM Processing`; `Managerment` | `Gửi yêu cầu`; `Gửi prompt [HTTPS]`; `Quản lý prompt` | mỗi đường một chiều, từ bên gọi |
| H12 | đường không chữ, hai đầu | ghi việc được gọi, ví dụ `Lấy cảnh` | một chiều; chưa biết ai gọi thì hỏi |
| H13 | `Scaper`, `sesion` | `Scraper`, `session` | |
| H14 | `(10) sent form to chat windows` | `10. Gửi form về cửa sổ chat` | 12 bước chuyển sang sequence |
| H16 | `Post Conent to SNS`; `images`, `voices` | `Đăng nội dung`; giữ nhãn dữ liệu (đúng) | |
| H17 | đường hai đầu, không chữ | `HTTPS 443` và giao thức tới DB, FTP (cần hỏi cổng) | một chiều từ bên mở kết nối |
| H18 | một đường có URL, năm đường trống | đường nào cũng ghi `phương thức /đường dẫn [HTTPS, JSON]` | chiều từ bên gọi (cần xác nhận AD hay ECMS) |
| H20 | `01`, `02`, `03` | tên dữ liệu: `Danh mục dùng chung` | DFD: một chiều |
| H26 | `Validat`, `Khưởi Tạo`, `lọi`, `Ngwofi`, `Chuỳen` | sửa chính tả | |
| H26 | `2.3 hỏi form dữ liệu cần tạo` | `getInputForm(contentType, inputs)` (tên minh họa, lấy tên thật từ mã) | gọi đồng bộ: đầu đặc; trả về: đứt |
| H26 | ghi chú "chạy lại cho đến khi..." | khung `loop [chưa xác định được loại]` | |
| H27 | `Đồng ý`; `Tìm kiếm lịch sử chat` | `Đồng ý kịch bản?`; `Tìm lịch sử chat?` | thanh join → thoi merge |
| H29 | `custom_state_felds`, `created_ad` | `custom_state_fields`, `created_at` | chân chim thay hình thoi |
| H31 | `real-time and Notification` | tên endpoint hoặc kênh thật | ghi `POST`, `GET` |
| H35 | `Add new`, `Delete` | `Thêm học viên`, `Xóa đã chọn` | |
| H36 | `Nhập từ khóa tìm kiếm...` ở ô chọn | `Chọn quận, huyện` | |
| H38 | `Content Creation falses`; `Analize` | `opt [tạo nội dung thất bại]`; `Analyze` | `Update Progress` một chiều |
| H43 | `Kiểm tra thông tin`; `Gửi lệnh`; `Trả dữ liệu` | `Thông tin hợp lệ?`; `Yêu cầu tìm kiếm`; `Lấy danh sách học viên` | `[Không]` quay lại ô nhập, có báo lỗi |
| H44 | `Relation` trên mọi đường | bỏ chữ, ghi bội số hai đầu | chân chim |
| H48 | hai nhánh `Y`; `Is succes`; `Pooling`; `Scaper Anything` | một câu hỏi, mỗi nhánh một đáp án; `Phân tích thành công?`; `Polling`; `Cào trang khác` | |
| H49, H50 | `State` (thoi), chỉ có `Success` | `Trạng thái job?` với `[Thành công]`, `[Lỗi]`, `[Quá hạn]` | đủ ba nhánh |

Hình không nằm trong bảng (khái niệm, biểu mẫu, ảnh màn thật, bản trùng): không có đường hay chữ cần sửa riêng ngoài nhận xét ở tài liệu H.

## 4. Soát trước khi nộp

1. Đường nào cũng nói được: từ ai, tới ai, mang gì.
2. Không còn đường hai đầu.
3. Hình thoi nào cũng là câu hỏi, đủ nhánh, nhãn không trùng.
4. Thanh đen chỉ dùng cho việc song song.
5. Ô hành động bắt đầu bằng động từ; ô vật và người là danh từ.
6. Đã đọc lại chính tả.

`ve-so-do.py` chỉ cảnh báo một phần (động từ, danh từ, câu hỏi); đường và chính tả phải tự soát.
