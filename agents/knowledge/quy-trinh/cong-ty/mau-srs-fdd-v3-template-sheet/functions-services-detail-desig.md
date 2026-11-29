---
id: Design:cong-ty-mau-srs-fdd-v3-functions-services-detail-desig
kind: Design
title: Sheet Functions_Services_Detail_Desig trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet Functions_Services_Detail_Desig srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet Functions_Services_Detail_Desig của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet Functions_Services_Detail_Desig

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Functions_Services_Detail_Desig phần 1/2
- Quy tắc 2 lựa chọn đặc tả chức năng (Dual Functional Specification Approach): Người phân tích nghiệp vụ (BA) được lựa chọn một trong hai phương thức đặc tả tùy theo mô hình dự án:
  + Lựa chọn 1: Đặc tả bằng bảng Use-Case truyền thống — (sheet Functions_Services_Detail_Desig, ô A3, B3).
  + Lựa chọn 2: Đặc tả bằng User-Story theo mô hình Agile/Scrum — (sheet Functions_Services_Detail_Desig, ô A12, B12).
- Tiêu chuẩn tính độ phức tạp Use-Case tự động bằng công thức (UC Complexity Automation Standard): Mức độ phức tạp của một ca sử dụng tại cột M (`Mức độ của UC`) được tự động tính toán dựa trên số lượng bước thao tác thông qua công thức Excel:
  + Dưới hoặc bằng 3 bước: `"Đơn giản"` (`P6<=3`).
  + Từ 4 đến 7 bước: `"Trung bình"` (`AND(P6>3,P6<=7)`).
  + Trên 7 bước: `"Phức tạp"`.
  + Công thức đầy đủ tại M6: `=IF(P6<=3,"Đơn giản",IF(AND(P6>3,P6<=7),"Trung bình","Phức tạp"))` kết hợp với ô đếm bước P6: `=IF(O6="",COUNTIF(O7:O125,B6),"")` và cột phụ O gom mã UC: `=IF(B7<>"","",IF(O6<>"",O6,B6))` — (sheet Functions_Services_Detail_Desig, ô M6, P6, O7:O10).
- Tiêu chuẩn viết User Story và Tiêu chí chấp nhận (A/C Specification Standard):
  + Cú pháp User Story bắt buộc: `As a [role], I want to [goal] so that [benefits].` — (sheet Functions_Services_Detail_Desig, ô C13).
  + Tiêu chí chấp nhận (Acceptance Criteria - A/C): Phải nêu rõ các điều kiện thỏa mãn (`Conditions of Satisfaction`), đánh số thứ tự từng tiêu chí cụ thể, bao gồm thông báo cảnh báo trước quyết định và phạm vi giới hạn quyền của người dùng sau khi thao tác — (sheet Functions_Services_Detail_Desig, ô C14:C22).
- Tiêu chuẩn quy tắc nghiệp vụ giao diện danh sách (UI Business Rules for Grid/List Views):
  + Quy tắc tìm kiếm: Hỗ trợ tìm kiếm nhanh bằng từ khóa và form tìm kiếm nâng cao với cơ chế chuyển đổi qua lại giữa hai form; phải kiểm soát ràng buộc dữ liệu đa cấp (ví dụ: Tỉnh/Thành phố -> Quận/Huyện -> Xã/Phường) — (sheet Functions_Services_Detail_Desig, ô H28, H43, H51, H52).
  + Quy tắc phân trang (Pagination): Cung cấp đầy đủ 6 thao tác phân trang: chọn số dòng hiển thị mỗi trang, nhảy sang trang thứ n, về trang trước, về trang đầu, sang trang tiếp theo, tới trang cuối cùng — (sheet Functions_Services_Detail_Desig, ô H31:H37).
  + Thao tác dữ liệu: Thêm mới (`Add New`), Xóa (`Delete` với hai chế độ bắt buộc: xóa một dòng và xóa nhiều dòng), Hiệu chỉnh thông tin (`Chỉnh sửa thông tin`) — (sheet Functions_Services_Detail_Desig, ô H38:H42).
  + Tính năng xuất dữ liệu: Cung cấp tính năng Download tải dữ liệu và In — (sheet Functions_Services_Detail_Desig, ô H29, H30).
- Tiêu chuẩn đặc tả Service / API:
  + Cấu trúc hồ sơ service bắt buộc gồm: `PATHNAME` (URI), `Method` (POST/GET...), bảng `REQUEST PARAM`, `REQUEST SAMPLE`, `RESPONSE FIELD`, `FORMAT` (JSON), và `RESPONSE SAMPLE` — (sheet Functions_Services_Detail_Desig, ô B90:D124).
  + Thuộc tính kiểm soát tham số: Bắt buộc mô tả rõ `Param`/`Item New`, kiểu dữ liệu `Type`, tính trùng lặp `Duplicate`, tính bắt buộc `Mandatory` (đánh dấu chữ `O` nếu bắt buộc), giá trị mẫu thực tế `Sample value`, ý nghĩa `Description` và ghi chú `Remark` — (sheet Functions_Services_Detail_Desig, ô B93:J93, B111:J111).
- Tiêu chuẩn tích hợp sơ đồ kỹ thuật (Technical Diagrams):
  + Phải cung cấp sơ đồ hành vi: `Sequence Diagram` và `Activities Diagram` (chú thích rõ: có thể bỏ qua Sequence Diagram nếu luồng chi tiết đã được mô tả đầy đủ trong bảng Use-Case) — (sheet Functions_Services_Detail_Desig, ô B127, C128, H128).
  + Phải cung cấp sơ đồ cấu trúc dữ liệu: `ERD/ Biểu đồ lớp ` — (sheet Functions_Services_Detail_Desig, ô B167).
- Tiêu chuẩn quản lý 7 nhóm yêu cầu phi chức năng (NFR Baseline): Hồ sơ thiết kế bắt buộc rà soát và thiết lập giải pháp kỹ thuật cho 7 nhóm yêu cầu phi chức năng:
  1. `Hiệu năng (Performance)` (chuẩn: thời gian tải trang < 2s, xử lý 1000 login/phút) — (sheet Functions_Services_Detail_Desig, ô B192, D192).
  2. `Bảo mật (Security)` (chuẩn: mật khẩu mã hóa, chống SQL Injection, Brute-force) — (sheet Functions_Services_Detail_Desig, ô B193, D193).
  3. `Khả năng sử dụng (Usability)` (giao diện trực quan, thông báo lỗi rõ ràng) — (sheet Functions_Services_Detail_Desig, ô B194, D194).
  4. `Mã hoá dữ liệu ` — (sheet Functions_Services_Detail_Desig, ô B195).
  5. `Xác thực giao dịch ` — (sheet Functions_Services_Detail_Desig, ô B196).
  6. `Ngăn chặn đánh lừa giao dịch ` — (sheet Functions_Services_Detail_Desig, ô B197).
  7. `Lưu nhật ký hệ thống ` — (sheet Functions_Services_Detail_Desig, ô B198).
- Quy trình đánh giá tác động mã nguồn (Code Impact Assessment Procedure): Đội ngũ lập trình viên (Dev) bắt buộc rà soát toàn bộ source code cả Front-End (FE) và Back-End (BE) theo input yêu cầu; lập danh mục toàn bộ các cấu phần kích hoạt code và đánh dấu rõ cấu phần nào thay đổi do yêu cầu phát triển mới — (sheet Functions_Services_Detail_Desig, ô C202:E210).

### sheet Functions_Services_Detail_Desig phần 2/2
- Quy tắc phân loại cấu phần thay đổi: Phải rà soát và đánh giá mức độ rủi ro dựa trên 5 loại cấu phần: Source code (có thay đổi do yêu cầu phát triển), Library (có thay đổi do yêu cầu phát triển), Config/Environments (không thay đổi), Assets (không thay đổi), Infrastructure (không thay đổi) — (sheet Functions_Services_Detail_Desig, ô B216:D222).
- Tiêu chuẩn kiến trúc phân tầng hệ thống (Architecture Layers): Thiết kế hệ thống phải được chuẩn hóa thành 12 tầng chức năng kỹ thuật rõ ràng:
  1. Load balancer: Tiếp nhận request từ người dùng và phân phối tải tới server/service/web API bằng thiết bị phần cứng chuyên dụng (F5) — (sheet Functions_Services_Detail_Desig, ô B227:G227).
  2. WebApps: Xây dựng ứng dụng web bằng NodeJS, ReactJS/VueJS/Angular, Jquery, JS MQTT, SocketJS, JavaScript Websockets client — (sheet Functions_Services_Detail_Desig, ô B228:E232).
  3. Brokers: Đẩy message thời gian thực về client/web page bằng MQTT — (sheet Functions_Services_Detail_Desig, ô B233:E233).
  4. WAS (Web As Service): Sử dụng Microservice để xử lý request qua Rest API, JSON, SSL, HTTPS (bằng Python, Flash [Flask], FastAPI), tích hợp WebSocket để gửi message tới client — (sheet Functions_Services_Detail_Desig, ô B234:G239).
  5. Authen and Security: Dùng OAuth2 để đăng nhập, kiểm tra quyền truy cập tài nguyên (check permission) và xác thực JWT token; dùng cặp khóa public và private key để sinh và verify token; bắt buộc salt mật khẩu (Salt password) — (sheet Functions_Services_Detail_Desig, ô B240:K241).
  6. Account Manager: Quản lý tài khoản người dùng và phân quyền tập trung bằng hệ thống quản lý tài khoản riêng biệt — (sheet Functions_Services_Detail_Desig, ô B242:G242).
  7. Logging: Ghi vết toàn bộ event, action và request từ người dùng vào file hoặc database; sử dụng FTP server thu thập log tập trung từ Web server, WAS server, Batch jobs server; lưu trữ và lập chỉ mục trong Elasticsearch và database — (sheet Functions_Services_Detail_Desig, ô B243:G246).
  8. Log Analize [Analyze]: Phân tích dữ liệu log để phát hiện rủi ro an ninh và hệ thống (tấn công/attack, cào dữ liệu/crawling, lỗi, dữ liệu bất thường); cho phép tìm kiếm dữ liệu log theo yêu cầu quản trị viên trên Elasticsearch — (sheet Functions_Services_Detail_Desig, ô B247:G247).
  9. Message Queue: Lưu trữ message tạm thời trong hàng đợi (RabbitMQ) và điều phối tới Jobs server để xử lý các sự kiện cần gửi thông báo hoặc xác minh trước khi gửi người dùng (ví dụ: bài viết mới, comment mới) — (sheet Functions_Services_Detail_Desig, ô B248:G248).
  10. Jobs: Máy chủ xử lý dữ liệu theo lô (Batch Job server) bằng ShellScript chạy trên hệ điều hành theo lịch (schedule) hoặc real-time qua lắng nghe sự kiện (event listening), hoặc bằng Spring batch trước khi lưu trữ hoặc phát hành tới người dùng cuối — (sheet Functions_Services_Detail_Desig, ô B249:G250).
  11. Hot Articles (Lưu trữ và phân tích dữ liệu đa dạng): Áp dụng mô hình lưu trữ hỗn hợp (Polyglot Persistence): Oracle làm data warehouse, MongoDB lưu trữ document bán cấu trúc (semi-structured), Redis làm bộ nhớ đệm cache, cụm BigData (HDFS, HBase, Hive, Spark) để lưu và phân tích dữ liệu lớn — (sheet Functions_Services_Detail_Desig, ô B251:G254).
  12. Discovery and monitoring: Quản lý alias dịch vụ, giám sát trạng thái kết nối của server, service và job thông qua ArgoCD (AgoCD), CloudWatch, ShellScript, SSH — (sheet Functions_Services_Detail_Desig, ô B255:E258).
- Danh mục gói phụ trợ bắt buộc cài đặt: Cần chuẩn bị cài đặt các thành phần gồm ELK stack (Logstash, Kibana), Logger, Socket, S3 Connection — (sheet Functions_Services_Detail_Desig, ô B260:D267).

### hình của sheet Functions_Services_Detail_Desig (1-6)
- Quy tắc thiết kế CSDL tin bài và tương tác: Bắt buộc tách biệt các thực thể tương tác (`LikeArticle`, `LikeComment`, `Comment`) khỏi thực thể nội dung chính (`Article`) và thực thể người dùng (`User`) để tối ưu hiệu năng và khả năng mở rộng — (sheet Functions_Services_Detail_Desig, Hình 1).
- Cơ chế bình luận lồng nhau (Nested/Hierarchical Comments): Cấu trúc bình luận phải sử dụng quan hệ tự quy chiếu (Self-relationship) `1 - n` trên chính thực thể `Comment` để hỗ trợ đa tầng phản hồi — (sheet Functions_Services_Detail_Desig, Hình 1).
- Tiêu chuẩn ma trận phân quyền tập trung (`Authorization`): Mọi đối tượng tài nguyên cần bảo vệ (`Category`, `Article`, `Source`) và mọi chủ thể truy cập (`User`, `UserGroup`) đều phải liên kết tập trung qua thực thể `Authorization` để quản trị quyền hạn đa cấp — (sheet Functions_Services_Detail_Desig, Hình 1).
- Tiêu chuẩn thiết kế màn hình tra cứu danh sách chuẩn: Phải cung cấp đồng thời chế độ Tìm kiếm nhanh (1 ô nhập duy nhất cho các từ khóa phổ biến) và chế độ Tìm kiếm nâng cao (bộ lọc chi tiết đa tiêu chí), có nút chuyển đổi linh hoạt giữa hai chế độ — (sheet Functions_Services_Detail_Desig, Hình 2, 3).
- Tiêu chuẩn thanh công cụ tác vụ danh sách (Data Table Toolbar): Phải tích hợp đủ 3 công cụ tiêu chuẩn gồm Xuất file (Export/Download), In ấn (Print), và Cấu hình ẩn/hiện cột dữ liệu — (sheet Functions_Services_Detail_Desig, Hình 2).
- Tiêu chuẩn điều khiển phân trang (Pagination): Phải cung cấp đủ 5 nút điều hướng (`|<<`, `<`, ô hiển thị `Trang hiện tại / Tổng trang`, `>`, `>>|`) kết hợp ô cấu hình số bản ghi hiển thị trên mỗi trang (`Số dòng/ trang`) — (sheet Functions_Services_Detail_Desig, Hình 2).
- Tiêu chuẩn trường ngày tháng trên giao diện: Các ô nhập ngày tháng (`Ngày Sinh`) bắt buộc phải tích hợp Popup Datepicker trực quan cho phép người dùng lật tháng, năm và chọn ngày thay vì bắt buộc gõ tay — (sheet Functions_Services_Detail_Desig, Hình 3).
- Tiêu chuẩn phân rã địa giới hành chính: Bộ lọc địa chỉ phải chuẩn hóa phân cấp theo 4 cấp bậc: `Tỉnh/ Thành phố` (Dropdown), `Quận/ Huyện` (Dropdown), `Xã/ Phường` (Dropdown), và `Địa chỉ` chi tiết (Text) — (sheet Functions_Services_Detail_Desig, Hình 3).
- Quy tắc mô hình hóa CSDL đào tạo: Phải phân tách rõ giữa kế hoạch dự kiến và thực tế triển khai thông qua các cặp trường song song: `NgayBatDauDuKien` / `NgayKetThucDuKien` so với `NgayBatDauThucTe` / `NgayKetThucThucTe` — (sheet Functions_Services_Detail_Desig, Hình 4).
- Quy tắc thiết kế thực thể người dùng đa vai trò: Bảng `NguoiDung` chỉ lưu thông tin định danh và tài khoản cơ bản; các vai trò chuyên biệt (Học viên, Giáo viên, Trợ giảng, Nhân viên tư vấn) phải được tách thành các bảng quan hệ liên kết độc lập (`LopHocHocVien`, `LophocGiaoVien`, `LophocTrogiang`, `TuVanKhachHang`) — (sheet Functions_Services_Detail_Desig, Hình 4).
- Quy trình xử lý Batch phân tán bắt buộc phải định danh bằng `BatchID`: Mọi tác vụ trong một lô xử lý hàng loạt bắt buộc phải kế thừa cùng một mã `BatchID` để phục vụ xâu chuỗi log phân tán — `Xâu chuỗi log theo product: BatchID` — (sheet Functions_Services_Detail_Desig, Hình 5).
- Nguyên tắc ghi log theo từng bước: Mỗi bước nghiệp vụ độc lập trong luồng xử lý Batch (từ bước 1 đến 9) phải sinh ra bản ghi log riêng biệt (`Log 1` đến `Log 7`, `Log 9`) kèm thông tin ngữ cảnh của bước đó — (sheet Functions_Services_Detail_Desig, Hình 5).
- Chuẩn ký hiệu ERD Peter Chen:
  - Thuộc tính khóa chính bắt buộc gạch chân dưới tên thuộc tính (`Employee_ID`) — (sheet Functions_Services_Detail_Desig, Hình 6).
  - Thuộc tính đơn trị biểu diễn bằng hình oval viền nét đơn — (sheet Functions_Services_Detail_Desig, Hình 6).
  - Thuộc tính đa trị bắt buộc biểu diễn bằng hình oval viền đôi (`Skill`) — (sheet Functions_Services_Detail_Desig, Hình 6).
  - Thuộc tính dẫn xuất bắt buộc biểu diễn bằng hình oval viền nét đứt (`Years_Employed`) và phải có thuộc tính gốc chứa dữ liệu (`Date_Employed`) để tính toán — (sheet Functions_Services_Detail_Desig, Hình 6).

---

### hình của sheet Functions_Services_Detail_Desig (7-10)
- Quy trình tạo content tự động phải cấp phát `BatchID` trước khi đẩy URL vào hàng đợi xử lý — `Send URL, register a BachID` -> `Create BachID` -> `Batch ID` — (sheet Functions_Services_Detail_Desig, Hình 7).
- Tiến trình tạo content thực thi tuần tự 8 bước chi tiết — `Execute 8 steps to create content` — (sheet Functions_Services_Detail_Desig, Hình 7).
- Cập nhật tiến độ xử lý content qua hai kênh song song: đẩy trạng thái vào `Redis Cache` để WebSocket gửi cho Client, và ghi vết vào `LogFiles` cho từng bước — `Update Progress`, `Update Progress's log (for each steps)` — (sheet Functions_Services_Detail_Desig, Hình 7).
- Quy trình xử lý lỗi tạo content: khi tạo thất bại (`Content Creation falses`), Client gọi `LogAnalysis Service` để phân tích log theo `BatchID`, chuẩn bị nội dung và tự động gửi cảnh báo vào kênh Slack — `Analize Logs based on BatchID`, `Send message to Slack channel` — (sheet Functions_Services_Detail_Desig, Hình 7).
- Quy trình tìm kiếm học viên chuẩn hóa phân tách rõ trách nhiệm Người dùng - Hệ thống: Người dùng chọn chức năng -> Hệ thống trả form -> Người dùng nhập form -> Hệ thống kiểm tra tính hợp lệ và truy vấn — (sheet Functions_Services_Detail_Desig, Hình 8).
- Rẽ nhánh kiểm tra dữ liệu tìm kiếm: nếu thông tin không hợp lệ thì chuyển ngay về `Kết thúc tìm kiếm`; nếu hợp lệ mới thực hiện truy vấn và trả dữ liệu kết quả — (sheet Functions_Services_Detail_Desig, Hình 8).
- Tiêu chuẩn hiển thị danh sách kết quả phải hỗ trợ cả hai thao tác điều hướng: `Điều chỉnh số bản thông tin học viên hiển thị` (page size) và `Thao tác chuyển đổi trang hiển thị` (pagination) — (sheet Functions_Services_Detail_Desig, Hình 8).
- Giao diện quản lý tài khoản của ECMS Web Server phải tách biệt thành các dịch vụ REST chuyên biệt kết nối tới AD Server — `Service Đăng ký tài khoản`, `Service Cập nhật thông tin tài khoản`, `Service Đổi mật khẩu tài khoản`, `Service Xoá tài khoản`, `Service tìm kiếm tài khoản (tìm kiếm nhanh)`, `Service tìm kiếm tài khoản theo các thông tin chi tiết` — (sheet Functions_Services_Detail_Desig, Hình 9).
- Tiêu chuẩn endpoint REST đăng ký tài khoản: sử dụng giao thức bảo mật HTTPS cổng 443, phương thức POST, định dạng dữ liệu REST & JSON — `HTTPS: domain/rest/accounts/register`, `Port: 443`, `Method: Post`, `Rest & JSON` — (sheet Functions_Services_Detail_Desig, Hình 9).
- Mật khẩu người dùng trong cấu trúc dữ liệu JSON lưu trữ dưới dạng chuỗi băm bảo mật SHA-256 (độ dài 64 ký tự hex) thay vì bản rõ — `password_hash: "<sha256-hex-64-chars>"` — (sheet Functions_Services_Detail_Desig, Hình 9).
- Phân quyền tài khoản trong payload JSON được quản lý bằng các cờ boolean độc lập: `customer`, `admin`, `manager` — (sheet Functions_Services_Detail_Desig, Hình 9).
- Quy trình thiết kế CSDL bắt buộc trải qua 4 chặng tuần tự: Bài toán thực tế -> Mô hình thực thể ER -> Mô hình CSDL Quan hệ -> Database — (sheet Functions_Services_Detail_Desig, Hình 10).

---

## Biểu mẫu, cột, trường, ID

### sheet Functions_Services_Detail_Desig phần 1/2
| Tên trường / Cột | Vị trí ô / Cột | Kiểu ô / Loại dữ liệu | Ràng buộc / Validation | Ví dụ giá trị thực tế | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bảng 1.0.a: Use-Case** | | | | | |
| TT | Cột B (B4, B6) | Ô nhập văn bản / Mã ID | Không có | `B.1` | Mã định danh ca sử dụng |
| Tên Use-Case | Cột C (C4, C6) | Ô nhập văn bản | Không có | `Xem danh sách học viên ` | Tên gọi ca sử dụng |
| Mô tả | Cột D (D4, D6) | Văn bản nhiều dòng | Không có | `Người dùng có thể xem danh sách học viên...` | Tóm tắt mục tiêu ca sử dụng |
| Tên tác nhân chính | Cột E (E4, E6) | Văn bản nhiều dòng | Không có | `1. Nhân viên phòng Đào tạo, 2. Nhân viên Chăm sóc khách hàng...` | Danh sách tác nhân chính kích hoạt |
| Tên tác nhân phụ | Cột F (F4) | Văn bản | Không có | *(trống)* | Tác nhân phụ hỗ trợ |
| Tiền điều kiện | Cột G (G4, G6) | Văn bản nhiều dòng | Không có | `- CBQLTV, BĐ đăng nhập...` | Điều kiện tiên quyết trước khi thực hiện |
| Luồng chính (hoặc Sequence Diagram) | Cột H (H5, H6:H10) | Văn bản nhiều dòng | Tách theo từng bước hành động và phản hồi | `Vào trang chủ, người dùng chọn mục quản lý học viên...` | Mô tả chi tiết từng bước tương tác người dùng - hệ thống |
| Luồng thay thế | Cột I (I5) | Văn bản | Không có | *(trống)* | Luồng rẽ nhánh chức năng |
| Luồng ngoại lệ (`Luồng ngoai lệ`) | Cột J (J5) | Văn bản | Không có | *(trống)* | Luồng xử lý sự cố / lỗi |
| Điều kiện sau khi hoàn thành | Cột K (K4) | Văn bản | Không có | *(trống)* | Trạng thái hệ thống sau khi hoàn tất |
| Mức độ cần thiết | Cột L (L4, L6) | Văn bản (Ký tự xếp hạng) | Không có | `B` | Mức độ ưu tiên của Use Case |
| Mức độ của UC | Cột M (M4, M6) | **CÔNG THỨC Excel** | Tự động tính theo P6 | `=IF(P6<=3,"Đơn giản",IF(AND(P6>3,P6<=7),"Trung bình","Phức tạp"))` | Độ phức tạp ca sử dụng |
| Phân loại | Cột N (N4, N7:N10) | Văn bản | Không có | `Dữ liệu đầu ra` | Phân loại dữ liệu từng bước |
| Cột phụ gom nhóm UC | Cột O (O7:O10) | **CÔNG THỨC Excel** | Kế thừa mã UC từ B | `=IF(B7<>"","",IF(O6<>"",O6,B6))` | Cột trung gian gom mã UC cho các bước con |
| Cột phụ đếm bước UC | Cột P (P6) | **CÔNG THỨC Excel** | Đếm dòng trong O | `=IF(O6="",COUNTIF(O7:O125,B6),"")` | Đếm tổng số bước thao tác để phân loại độ phức tạp |
| **Bảng 2.0.b.(ii): Request Param** | | | | | |
| PATHNAME | B91, D91 | Ô nhập văn bản (URI Path) | Bắt đầu bằng `/` | `/quanlyhocvien/themmoihocvien` | Đường dẫn endpoint API |
| Method | B92, D92 | Ô nhập văn bản (HTTP Method) | POST/GET/PUT/DELETE | `POST` | Phương thức giao thức HTTP |
| No | Cột B (B93, B94:B100) | Số thập phân | Không có | `1.0`, `2.0`... | Số thứ tự tham số request |
| Param | Cột C (C93, C94:C100) | Chuỗi văn bản (Tên biến) | Không khoảng trắng | `tenhocvien`, `gioitinh`, `ngaysinh`, `diachi`, `email`, `sodienthoai`, `khoahoc` | Tên tham số truyền vào API |
| Type | Cột E (E93, E94:E100) | Chuỗi văn bản (Data Type) | Không có | `string`, `date`, `number` | Kiểu dữ liệu của tham số |
| Duplicate | Cột F (F93) | Ký hiệu cờ | Không có | *(trống)* | Cho phép lặp / mảng hay không |
| Mandatory | Cột G (G93, G94:G100) | Ký tự đánh dấu | Ký tự `O` | `O` | Đánh dấu trường bắt buộc |
| Sample value | Cột H (H93, H94:H100) | Văn bản (Giá trị thật) | Không có | `"Nguyễn Văn An"`, `"2022/4/5"`, `annv@gmail.com` | Giá trị mẫu để test và dev |
| Description | Cột I (I93) | Văn bản | Không có | *(trống)* | Mô tả nghiệp vụ của tham số |
| Remark | Cột J (J93) | Văn bản | Không có | *(trống)* | Ghi chú kỹ thuật |
| **Bảng 2.0.b.(ii): Response Field** | | | | | |
| FORMAT | B110, D110 | Văn bản | JSON/XML | `JSON` | Định dạng cấu trúc trả về |
| No | Cột B (B111, B112:B121) | Số thập phân | Không có | `1.0` đến `10.0` | Số thứ tự trường trả về |
| Item New | Cột C (C111, C112:C118) | Chuỗi văn bản (Field Name) | Không khoảng trắng | `tenhocvien`, `gioitinh`, `ngaysinh`, `diachi`, `email`, `sodienthoai`, `khoahoc` | Tên trường trong dữ liệu JSON trả về |
| **Bảng 4.0: Yêu cầu phi chức năng** | | | | | |
| TT | Cột B (B190, B192:B198) | Số thập phân | Không có | `1.0` đến `7.0` | Số thứ tự yêu cầu NFR |
| Yêu cầu | Cột C (C190, C192:C198) | Văn bản | Không có | `Hiệu năng (Performance)`, `Bảo mật (Security)`... | Tên nhóm tiêu chuẩn chất lượng |
| Mô tả | Cột D (D190, D192:D194) | Văn bản định lượng SLA | Không có | `Thời gian tải trang dưới 2 giây; hệ thống xử lý 1000 yêu cầu đăng nhập/phút.` | Tiêu chí định lượng cần đạt |
| Giải pháp | Cột E (E190) | Văn bản | Không có | *(trống trong bảng mẫu)* | Giải pháp kiến trúc / hạ tầng đáp ứng |
| **Bảng 5.0.a: Đánh giá tác động code** | | | | | |
| STT | Cột B (B210, B211) | Số thập phân | Không có | `1.0` | Số thứ tự cấu phần |
| Các cấu phần kích hoạt code | Cột C (C210) | Văn bản | Không có | *(dòng tiêu đề)* | Tên class, file, module, API |
| Mô tả | Cột D (D210) | Văn bản | Không có | *(dòng tiêu đề)* | Mô tả chức năng của cấu phần bị tác động |
| Cấu phần thay đổi do yêu cầu phát triển? | Cột E (E210) | Văn bản / Check | Có/Không | *(dòng tiêu đề)* | Phân định cấu phần mới phát sinh hay sửa đổi |

- **Dropdown / Validation**: Không có dropdown cấu hình sẵn trên sheet.
- **Công thức tính toán**:
  + Ô M6: Tính độ phức tạp của ca sử dụng dựa vào ô P6.
  + Ô P6: Đếm số bước của Use Case bằng hàm `COUNTIF` trên cột O.
  + Cột O (O7:O125): Kế thừa mã Use Case từ cột B để phân nhóm các bước con.

### sheet Functions_Services_Detail_Desig phần 2/2
- Bảng "Xác định các loại cấu phần thay đổi" (ô B217:H222):
  + Cột: `STT` (cột B), `Phạm vi` (cột C), `Thay đổi` (cột D), `Mô tả` (cột E), `Ghi chú/ ` (cột H).
  + Bản chất: Ô nhập liệu văn bản tĩnh (không có công thức, không có dropdown validation).
  + ID: Đánh số thứ tự từ `1.0` đến `5.0`.
- Bảng "Công nghệ sử dụng" (ô B226:K258):
  + Cột: `No` (cột B), `Layer` (cột C), `Description` (cột D), `Technical/ Framework/ Device` (cột E), `Explain` (cột G), `Description` (cột I), `Best practice` (cột K).
  + Bản chất: Bảng định nghĩa kiến trúc kỹ thuật bằng văn bản nhập tay.
  + ID: Đánh số thứ tự layer từ `1.0` đến `12.0`.
- Bảng "Các gói cần cài đặt" (ô B261:E267):
  + Cột: `No` (cột B), `Service/ Function - No` (cột C), `Gói gần cài đặt` [sic] (cột D), `Mô tả/ Hướng dẫn/ File cài đặt ` (cột E).
  + Bản chất: Bảng liệt kê gói phần mềm cài đặt nhập tay.
  + ID: Đánh số từ `1.0` đến `6.0`.

### hình của sheet Functions_Services_Detail_Desig (1-6)
### 1. Cấu trúc trường trên Màn hình Danh sách & Tìm kiếm Học viên (Hình 2 & 3)
| Tên trường / Nhãn giao diện | Loại điều khiển (Control) | Giá trị mẫu / Tùy chọn thực tế | Vị trí / Mục đích |
| :--- | :--- | :--- | :--- |
| `Nhập từ khóa tìm kiếm...` | Text Input | Chuỗi tìm kiếm tự do | Khối Tìm kiếm nhanh |
| `Mã học viên :` | Text Input | Chuỗi mã học viên | Form Tìm kiếm nâng cao |
| `Họ và tên :` | Text Input | Chuỗi họ tên học viên | Form Tìm kiếm nâng cao |
| `Ngày Sinh :` | Datepicker Input | `11/04/1998` (chọn từ popup lịch Tháng 11/2015) | Form Tìm kiếm nâng cao |
| `Tỉnh/ Thành phố :` | Dropdown Select | Dropdown gồm 3 giá trị: `TP Hà Nội`, `TP Hồ Chí Minh`, `Đà Nẵng` | Form Tìm kiếm nâng cao |
| `Quận/ Huyện:` | Dropdown Select | Danh sách quận/huyện theo Tỉnh | Form Tìm kiếm nâng cao |
| `Xã/ Phường:` | Dropdown Select | Danh sách phường/xã theo Quận | Form Tìm kiếm nâng cao |
| `Địa chỉ:` | Text Input | Chuỗi địa chỉ chi tiết (số nhà, đường) | Form Tìm kiếm nâng cao |
| `Phone:` | Text Input | Số điện thoại liên hệ | Form Tìm kiếm nâng cao |
| `ID` (Cột bảng) | Hyperlink Text | `311642`, `846568`, `235462`, `216546`, `546546` | Mã định danh học viên trên bảng dữ liệu |
| `Họ và Tên` (Cột bảng) | Text | `Nguyễn Văn A`, `Lê Thành`, `Trần Tiến`, `Nguyễn B`, `Đỗ Đức` | Họ tên học viên |
| `Ngày Sinh` (Cột bảng) | Date Text | `12/6/2005`, `31/8/2007`, `22/7/2003`, `01/01/2000`, `01/02/2001` | Ngày sinh học viên |
| `Địa chỉ` (Cột bảng) | Text | `Gò Vấp`, `Bình Thạnh`, `Quận 1`, `Quận 7`, `Quận 3` | Khu vực cư trú của học viên |
| `Số điện thoại` (Cột bảng) | Phone Text | `034567879`, `089464646`, `045454454`, `098989895`, `023232323` | Số điện thoại học viên |
| `Số dòng/ trang:` | Select / Input | `05` | Số lượng bản ghi hiển thị trên một trang |
| `01 / 10` | Pagination Label | Trang 1 trên tổng số 10 trang | Trạng thái phân trang hiện tại |

### 2. Danh mục các bảng CSDL và thuộc tính trong Sơ đồ Quản lý Đào tạo (Hình 4)
| Tên bảng / Thực thể | Khóa chính (PK) | Khóa ngoại (FK) | Các trường dữ liệu khác |
| :--- | :--- | :--- | :--- |
| `NguoiDung` | `MaNguoiDung int` | `FK1 Email string` | `TenDangNhap string`, `MatKhauDangNhap string`, `HoTen string`, `NgaySinh date`, `DiaChi string`, `DienThoai int`, `NgayVaoTrungtam date` |
| `ChamCong` | `ID int` | `FK1 NguoiDungID int`, `FK2 LichHocID int` | `DiemDanh string` |
| `DanhGiaTrongBuoiHoc` | `ID int` | `FK1 ChamCongID int` | `NguoiDuocDanhGia int`, `NoiDungDanhGia string` |
| `LopHocHocVien` | `Id int` | `FK1 MaHocVien string`, `FK2 MaLopHoc string` | `NgayBatDau date`, `NgayKetThuc date`, `TinhTrang string`, `MoTa string` |
| `TinhTrangHocVienLopHoc` | `Id int` | `FK1 TinhTrang string`, `FK2 MoTa string` | *(không có)* |
| `Lophoc` | `MaLopHoc int` | `FK1 TenLopHoc string`, `FK MoTa string`, `FK3 NgayBatDauDuKien date` | `NgayKetThucDuKien date`, `NgayBatDauThucTe date`, `NgayKetThucThucTe date`, `MaKhoaHoc int` |
| `Lichdayhoc` | `MaLichdayhoc int` | `FK2 MaLopHoc int`, `FK2 MaPhongHoc int` | `NgayHoc dateTime` |
| `LophocTrogiang` | `Id int` | `FK1 MaTroGiang string`, `FK2 MaLopHoc string` | `NgayBatDau date`, `NgayKetThuc date` |
| `LophocGiaoVien` | `Code int` | `FK1 MaGiaoVien string`, `FK2 MaLopHoc string`, `FK3 NgayBatDauDay date` | `NgayKetThucDay date` |
| `DanhSachUngVien` | `ID int` | `FK1 MaDKTest int` | `HoTen string`, `NgaySinh date`, `SDT string` |
| `XepLop` | `MaDKTest int` | `FK1 MaNguoiDung int` | `NgayDKTest Date`, `DanhGia string`, `MaXeplop int` |
| `TuVanKhachHang` | `MaDKTest int` | `FK1 MaNguoiDung int` | `NgayDKTest Date`, `DanhGia string`, `MaXeplop int` |
| `DangKyTest` (`0..mgKyTest`) | `MaDKTest int` | `FK1 MaNguoiDung int` | `NgayDKTest Date`, `DanhGia string`, `MaXeplop int` |
| `BaiKiemTraDauVao` | `PK MaDKTest int` | `FK1 MaNguoiDung int` | `NgayDKTest Date`, `DanhGia string`, `MaXeplop int` |
| `DeKiemTraDauVao` | `PK MaDKTest int` | `FK1 MaNguoiDung int` | `NgayDKTest Date`, `DanhGia string`, `MaXeplop int` |
| `KhoaHoc` | `MaKhoaHoc int` | `FK1 TenLopHoc string` | `MoTa string` |
| `Chuongtrinhhoc` | `MaChuongtrinhhoc int` | `FK1 TenChuongTrinhHoc string` | `MoTa string`, `MaLopHoc int`, `MaNoiDung/Tailieu int` |
| `ChuongTrinhHocSach` | `ID int` | `FK1 ChuongTrinhHocCode`, `FK2 SachCode` | *(không có)* |
| `NoiDung/TailieuLophocChuongtrinhhoc` | `MaNoiDung/Tailieu int` | `FK1 TenNoiDung/Tailieu string` | `Mota string` |

### 3. Phân loại thuộc tính thực thể EMPLOYEE (Hình 6)
| Tên thuộc tính | Phân loại thuộc tính (Ký hiệu Chen) | Hình dạng biểu diễn | Ý nghĩa / Ghi chú |
| :--- | :--- | :--- | :--- |
| `Employee_ID` | Thuộc tính khóa (Key Attribute) | Hình oval viền nét đơn, chữ gạch chân | Khóa chính định danh duy nhất nhân viên |
| `Employee_Name` | Thuộc tính đơn trị (Single-valued Attribute) | Hình oval viền nét đơn | Tên nhân viên (mỗi người 1 tên duy nhất) |
| `Address` | Thuộc tính thông thường (Simple/Composite) | Hình oval viền nét đơn | Địa chỉ cư trú của nhân viên |
| `Skill` | Thuộc tính đa trị (Multi-valued Attribute) | Hình oval viền nét đôi (double ellipse) | Kỹ năng chuyên môn (1 nhân viên có nhiều kỹ năng) |
| `Date_Employed` | Thuộc tính chứa (Base / Stored Attribute) | Hình oval viền nét đơn | Ngày bắt đầu làm việc (lưu trữ trực tiếp) |
| `Years_Employed` | Thuộc tính dẫn xuất (Derived Attribute) | Hình oval viền nét đứt (dashed ellipse) | Thâm niên làm việc (tính từ `Date_Employed`) |

---

### hình của sheet Functions_Services_Detail_Desig (7-10)
### 1. Cấu trúc trường dữ liệu JSON Tài khoản (Hình 9)
| Tên trường | Kiểu dữ liệu | Ví dụ giá trị thật | Ý nghĩa / Ghi chú |
| :--- | :--- | :--- | :--- |
| `customerId` | Number (Integer) | `1` | Mã định danh khách hàng / tài khoản (Primary Key) |
| `fullName` | String | `"Admin"` | Họ và tên đầy đủ |
| `address` | String | `"HÃ Ná»™i"` | Địa chỉ cư trú (chuỗi gốc hiển thị lỗi font của "Hà Nội") |
| `phone` | String | `"1233454665"` | Số điện thoại liên hệ |
| `image` | Null / String | `null` | Đường dẫn ảnh đại diện (avatar) |
| `userName` | String | `"admin"` | Tên đăng nhập hệ thống |
| `password` | String | `"ef797c8118f02dfb649607dd5d3f8c7623048c9c063d532cc95c5ed7a898a64f"` | Chuỗi mã băm mật khẩu (SHA-256) |
| `customer` | Boolean | `true` | Cờ xác định vai trò khách hàng |
| `admin` | Boolean | `true` | Cờ xác định vai trò quản trị viên |
| `manager` | Boolean | `false` | Cờ xác định vai trò quản lý |

### 2. Các trường, tham số và mã định danh trên sơ đồ (Hình 7, 8, 9)
| Tên trường / Tham số / Mã ID | Vị trí xuất hiện | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- |
| `BatchID` (hoặc `BachID`) | Hình 7 (Sequence Diagram) | Mã định danh lô xử lý tạo nội dung cho 3 link URL |
| `Demoggook URL` | Hình 7 (Sequence Diagram) | Đường dẫn lấy ngẫu nhiên từ cơ sở dữ liệu MySQL |
| `AliExpress URL` | Hình 7 (Sequence Diagram) | Đường dẫn lấy ngẫu nhiên từ cơ sở dữ liệu MySQL |
| `Coupang URL` (`New CoupangURL`) | Hình 7 (Sequence Diagram) | Đường dẫn lấy từ nguồn file Excel chứa các Coupang URL chưa dùng |
| `domain/rest/accounts/register` | Hình 9 (REST Services Diagram) | Đường dẫn tài nguyên (URI path) đăng ký tài khoản qua HTTPS |
| `Port: 443` | Hình 9 (REST Services Diagram) | Cổng kết nối HTTPS tiêu chuẩn |
| `Method: Post` | Hình 9 (REST Services Diagram) | Phương thức HTTP POST cho đăng ký tài khoản |

---

## Liên kết

### sheet Functions_Services_Detail_Desig phần 1/2
- **Liên kết với sheet Actors_Peronas**: Danh sách tác nhân chính trong Use-Case (`Nhân viên phòng Đào tạo`, `Nhân viên Chăm sóc khách hàng`, `Nhân viên Hỗ trợ đào tạo`) và User Story (`admin`) tham chiếu trực tiếp đến danh mục Actor/Persona định nghĩa tại sheet `Actors_Peronas`.
- **Liên kết với sheet Function_RTM**: Mỗi mã Use-Case (như `B.1 - Xem danh sách học viên`) hoặc Service API (`/quanlyhocvien/themmoihocvien`) tương ứng với một chức năng trong cấu trúc WBS và được tham chiếu chéo tại cột J (`SRS Reference/ Sheet URL`), cột K (`UI Reference`), cột L (`SS Reference`), và cột M (`PS Reference`) của sheet `Function_RTM`.
- **Liên kết tài liệu bên ngoài (Google Docs)**: Các siêu liên kết tại H38, H39, H42 kết nối trực tiếp đến tài liệu chi tiết trên Google Docs: `https://docs.google.com/document/d/1UhUr3qFQHhhCGgbIHR1LXnahggKxWf_y/edit`.
- **Liên kết giữa các phân hệ nghiệp vụ**: Trường tiền điều kiện G6 có nhắc đến phân hệ `Quản lý gia hạn mượn tài liệu` cùng các tác nhân `CBQLTV, BĐ` (Cán bộ quản lý thư viện, Bạn đọc), cho thấy sự liên kết hoặc kế thừa dữ liệu mẫu từ phân hệ thư viện.
- **Liên kết với phần 2/2 của sheet Functions_Services_Detail_Desig (c039)**: File c038 trích xuất phần 1/2 (từ hàng 1 đến hàng 235: từ mục 1.0 đến đầu mục 5.0.a). Phần tiếp theo của sheet này sẽ được tiếp tục tại phần 2/2 (tài liệu c039) với chi tiết bảng đánh giá tác động và các thiết kế tiếp theo.

### sheet Functions_Services_Detail_Desig phần 2/2
- Tiếp nối phần 1/2 của sheet `Functions_Services_Detail_Desig` (phần T03-c038, chứa đặc tả chi tiết các dịch vụ, API, hàm và luồng xử lý trước dòng 211).
- Trong sheet gốc có 3 hyperlink (tại H38, H39, H42) trỏ tới tài liệu Google Docs: `https://docs.google.com/document/d/1UhUr3qFQHhhCGgbIHR1LXnahggKxWf_y/edit`.
- Liên kết với sheet `TDD-TestScenario` (T03-c040): Các thành phần công nghệ được định nghĩa ở đây (FastAPI/Python, WebSocket, RabbitMQ, Redis, Elasticsearch, Batch Job) chính là hạ tầng chạy các module kiểm thử đa ngôn ngữ, tạo content bằng AI, và cổng thanh toán quốc tế/nội địa.

### hình của sheet Functions_Services_Detail_Desig (1-6)
- **Sheet `Functions_Services_Detail_Desig`**:
  - Hình 1-6 là phần đầu của chuỗi 10 hình nhúng trong sheet `Functions_Services_Detail_Desig`, liên kết trực tiếp với Hình 7-10 (được trích xuất tại `T03-h009`):
    - Hình 1 (ERD tin bài & phân quyền) làm tiền đề dữ liệu cho các REST Services tại Hình 9.
    - Hình 2 & 3 (UI Mockup tìm kiếm nhanh và nâng cao) liên kết trực tiếp với Sơ đồ luồng hoạt động tìm kiếm học viên (Activity Diagram) tại Hình 8 (`Functions_Services_Detail_Desig_08.png`).
    - Hình 5 (Xâu chuỗi log theo BatchID) là nguyên lý kiến trúc nền tảng cho Sơ đồ tuần tự xử lý nội dung đa nguồn theo `BatchID` và phân tích log tại Hình 7 (`Functions_Services_Detail_Desig_07.png`).
    - Hình 6 (Phân loại thuộc tính Chen ERD) và Hình 4 (Sơ đồ CSDL Quản lý Đào tạo) là các bước cụ thể hóa quy trình thiết kế cơ sở dữ liệu từ mô hình ER đến CSDL quan hệ tại Hình 10 (`Functions_Services_Detail_Desig_10.png`).
- **Sheet `Actors_Peronas`**:
  - Các thực thể `User`, `NguoiDung`, `HocVien`, `GiaoVien`, `TroGiang`, `TuVanVien` trên các sơ đồ CSDL tương ứng với các Actor và chân dung Persona đã được định nghĩa tại sheet `Actors_Peronas` (T03-h007).
- **Sheet `UseCases_UserStories`**:
  - Màn hình tìm kiếm và quản lý học viên tại Hình 2 & 3 hiện thực hóa các User Stories và Use Cases liên quan đến tra cứu thông tin học viên, xem chi tiết, thêm mới và xóa học viên.
- **Sheet `TDD-TestScenario`**:
  - Các cấu trúc dữ liệu bảng và quy tắc ràng buộc quan hệ tại Hình 1 và Hình 4 làm cơ sở định nghĩa dữ liệu kiểm thử (Test Data) và kiểm thử tính toàn vẹn dữ liệu (Data Integrity Tests) tại sheet `TDD-TestScenario`.

---

### hình của sheet Functions_Services_Detail_Desig (7-10)
- **Sheet `Functions_Services_Detail_Desig`**:
  - Hình 7-10 là phần tiếp nối minh họa chi tiết của các hình 1-6 trong cùng sheet `Functions_Services_Detail_Desig` (đặc tả kiến trúc chi tiết dịch vụ và hàm).
  - Hình 7 liên kết trực tiếp với kịch bản tạo nội dung đa nguồn (Demoggook, AliExpress, Coupang) và cơ chế báo cáo lỗi tự động tới Slack.
  - Hình 8 liên kết với thiết kế màn hình chức năng và luồng tương tác của module Quản lý Học viên.
  - Hình 9 liên kết với các bảng đặc tả API tài khoản, tích hợp máy chủ ứng dụng `ECMS Web Server` với hệ thống thư mục trung tâm `AD Server` (Active Directory).
  - Hình 10 liên kết với tài liệu thiết kế cơ sở dữ liệu vật lý (Data Model, Data Dictionary) và các sheet thiết kế ERD/CSDL của dự án.
- **Sheet `TDD-TestScenario`**:
  - Luồng tạo nội dung tự động ở Hình 7 (`Execute 8 steps to create content`) và cấu trúc REST API ở Hình 9 liên kết chặt chẽ với các kịch bản kiểm thử tích hợp (Integration Test Scenarios) và kiểm thử chấp nhận (UAT) tại sheet `TDD-TestScenario`.

---

## Chỗ chưa rõ

### sheet Functions_Services_Detail_Desig phần 1/2
- **Chỗ không xem được hình**:
  + Metadata của sheet ghi nhận có `ảnh 10`, tuy nhiên trong file trích xuất `c038.md` không có file hình ảnh đính kèm (`(không có ảnh)`). Do đó không xem được hình ảnh trực quan tại các vị trí:
    - Ảnh chụp màn hình / mockup giao diện tại ô C27 (`Giao diện `).
    - Biểu đồ trình tự tại ô C128 (`Sequence Diagram`).
    - Biểu đồ hoạt động tại ô H128 (`Activities Diagram`).
    - Biểu đồ thực thể liên kết hoặc biểu đồ lớp tại ô B167 (`ERD/ Biểu đồ lớp `).
    - Các hình ảnh biểu tượng nút bấm (icon nút tìm kiếm, icon phân trang, icon nút chuyển đổi form tìm kiếm) tại các ô H28, H32, H33, H34, H35, H36, H37, H43, H52.
- **Chỗ chưa kiểm chứng**:
  + **Lỗi chính tả tên sheet**: Tên sheet được đặt là `Functions_Services_Detail_Desig` (bị cắt ngắn/thiếu chữ `n` so với từ chuẩn `Design`). Chưa kiểm chứng đây là do giới hạn độ dài tên sheet trong Excel (tối đa 31 ký tự) hay lỗi đánh máy của người tạo file.
  + **Lỗi chính tả và thiếu từ trong tiêu đề**:
    - Ô B26 viết `Mô Giao diện người dùng` (thiếu chữ `tả`).
    - Ô J5 viết `Luồng ngoai lệ` (thiếu dấu nặng ở từ `ngoại`).
    - Ô H85 viết `qua Sưe Quản lý trung tâm anh văn.` (chưa kiểm chứng từ `Sưe` là viết tắt hay gõ sai của `Server` hoặc `Sự kiện`).
    - Ô D193 viết `Brute-forc` (thiếu ký tự `e` so với từ chuẩn `Brute-force`).
  + **Lỗi cú pháp JSON trong các khối dữ liệu mẫu**:
    - Tại ô B107 (`REQUEST SAMPLE`): Có lỗi cú pháp hai dấu ngoặc kép liên tiếp (`""Nguyễn Văn An"`) và hai dấu hai chấm (`"gioitinh::"nam"`).
    - Tại ô B124 (`RESPONSE SAMPLE`): Lặp lại lỗi cú pháp `""Nguyễn Văn An"`, `"gioitinh::"nam"`. Ngoài ra, đối tượng `khoahoc` bị khuyết dấu hai chấm trước dấu ngoặc nhọn mở (`khoahoc { ... }`), thiếu dấu phẩy phân cách giữa các thuộc tính, và thiếu dấu phẩy ngăn cách giữa `"trangthai": "Đang học"` với `"khoahoc":"TOEICadvasnce"`. Chưa kiểm chứng đây là lỗi sơ suất khi soạn văn bản mẫu hay cố ý để nguyên trạng.
  + **Xung đột nghiệp vụ giữa Tác nhân và Tiền điều kiện (Domain Mismatch)**:
    - Tại ô E6, danh sách tác nhân chính là: `Nhân viên phòng Đào tạo`, `Nhân viên Chăm sóc khách hàng`, `Nhân viên Hỗ trợ đào tạo` (thuộc nghiệp vụ trung tâm đào tạo / anh văn).
    - Tuy nhiên, tại ô G6 (Tiền điều kiện), nội dung lại ghi: `- CBQLTV, BĐ đăng nhập vào tài khoản thành công và truy cập vào hệ thống. - CBQLTV, BĐ vào phân hệ Quản lý gia hạn mượn tài liệu` (thuộc nghiệp vụ Quản lý thư viện: Cán bộ quản lý thư viện, Bạn đọc). Đây là sự không nhất quán nghiệp vụ do sao chép mẫu từ các dự án khác nhau.
  + **Không nhất quán giữa tên Service và đường dẫn API**:
    - Tiêu đề mục B89 ghi: `Service 1 - Thông tin chi tiết tài khoản` (lấy chi tiết tài khoản).
    - Nhưng giá trị PATHNAME tại D91 lại ghi: `/quanlyhocvien/themmoihocvien` kèm phương thức `POST` (thêm mới học viên). Hai nội dung này không khớp nhau về bản chất nghiệp vụ API.
  + **Câu văn bị khuyết nhãn nút do thiếu icon**:
    - Các ô H28, H32, H33, H34, H35, H36, H37, H43, H52 đều xuất hiện những khoảng trống lửng lơ trước từ "để" hoặc "sau đó" (ví dụ: `sau đó nhấn nút`, `nhập số trong phần , danh sách`, `nhấp chuột vào nút , hệ thống sẽ`). Khả năng cao trong file Excel gốc có chèn ảnh icon nút vào các vị trí này nhưng không trích xuất được sang file text.

### sheet Functions_Services_Detail_Desig phần 2/2
- Không xem được hình: Sheet gốc có 10 ảnh nhúng theo metadata (ảnh sơ đồ/kiến trúc), nhưng thư mục trích xuất không kèm các file ảnh này.
- Các lỗi chính tả kỹ thuật nguyên văn từ tài liệu nguồn (chưa kiểm chứng xem do sơ suất soạn thảo hay quy ước riêng của dự án):
  + `Flash` viết thay cho `Flask` (Flash Framework - Security, Flash/ Fast API).
  + `Sorl` viết thay cho `Solr`.
  + `Lucense Search` viết thay cho `Lucene Search`.
  + `Tokent` viết thay cho `Token`.
  + `AgoCD` viết thay cho `ArgoCD`.
  + `SchellScript` viết thay cho `ShellScript`.
  + `attach` trong ngữ cảnh phát hiện rủi ro viết thay cho `attack`.
  + `Log Analize` viết thay cho `Log Analyze`.
  + `Gói gần cài đặt` viết thay cho `Gói cần cài đặt`.
- Các ô trống chưa điền dữ liệu trong file Excel gốc:
  + Cột E (Mô tả) và H (Ghi chú) của bảng Đánh giá mức độ rủi ro (dòng 218-222).
  + Cột C (Service/Function - No) từ dòng 263 đến 267 và cột E (Mô tả/Hướng dẫn/File cài đặt) từ dòng 262 đến 267 của bảng Các gói cần cài đặt.
  + Các dòng B212 (3.0), B213 (4.0) chỉ có số thứ tự mà không có văn bản nội dung đi kèm.

### hình của sheet Functions_Services_Detail_Desig (1-6)
- **Chỗ không xem được hình**: Không có. Toàn bộ 6 hình (`Functions_Services_Detail_Desig_01.png` đến `Functions_Services_Detail_Desig_06.png`) đều đã được mở và trích xuất chi tiết.
- **Chỗ chưa kiểm chứng / Lỗi ký tự và nét vẽ trong tài liệu gốc**:
  - Tại Hình 4: Bảng đăng ký thi đầu vào bị nhòe/mất ký tự đầu, ghi là `0..mgKyTest` (chưa kiểm chứng trong file Excel gốc chữ này là `DangKyTest` hay `BangKyTest`, ngữ cảnh cho thấy là `DangKyTest`).
  - Tại Hình 4: Bảng `LopHocHocVien` ở trường `MaHocVien` có vệt chữ `|0..ng` đè lên kiểu dữ liệu `string` (chưa kiểm chứng chữ gốc là gì).
  - Tại Hình 4: Bảng `ChuongTrinhHocSach` có 2 trường `ChuongTrinhHocCode` và `SachCode` bị để trống cột kiểu dữ liệu (chưa kiểm chứng kiểu dữ liệu cụ thể trong CSDL vật lý).
  - Tại Hình 4: Bảng `LophocTrogiang` trường `Id` không có tiền tố `PK` như các bảng khác, nhưng theo vị trí và ngữ cảnh thì đây là khóa chính.
  - Tại Hình 5: Nút xử lý số `8` nằm tách rời ở góc trên bên phải, không có mũi tên kết nối vào/ra với các bước khác (chưa kiểm chứng bước 8 có phải là bước độc lập hay bản phác thảo vẽ thiếu đường nối).
  - Tại Hình 5: Nét chữ viết tay của khối log bước 5 trông giống `LS` (chưa kiểm chứng là `Log 5` viết tắt hay ký hiệu `LS` cho Log Step/Log Service); khối log bước 9 viết tắt là `L 9` hoặc `Lg`.
  - Tại Hình 6: Chú thích `Thuộc tính chứa` cho `Date_Employed` là cách dịch tiếng Việt của Base Attribute / Stored Attribute (thuộc tính gốc/lưu trữ dùng để tính ra thuộc tính dẫn xuất `Years_Employed`).

### hình của sheet Functions_Services_Detail_Desig (7-10)
- **Chỗ không xem được hình**: Không có. Toàn bộ 4 hình (`Functions_Services_Detail_Desig_07.png`, `Functions_Services_Detail_Desig_08.png`, `Functions_Services_Detail_Desig_09.png`, `Functions_Services_Detail_Desig_10.png`) đều đã được mở và trích xuất chi tiết.
- **Chỗ chưa kiểm chứng / Lỗi chính tả và encoding gốc trong tài liệu**:
  - Tại Hình 7: Nhãn thông điệp ghi là `Send URL, register a BachID` và `Create BachID` (chữ `BachID` viết sai chính tả của `BatchID`), sau đó phản hồi lại ghi đúng là `Batch ID`. Tương tự, tên khung lỗi ghi là `Content Creation falses` (thay vì `Content Creation fails/failed`), và nhãn `Analize Logs based on BatchID` ghi `Analize` thay vì `Analyze`. Giữ nguyên đúng nguyên văn tài liệu.
  - Tại Hình 7: Chi tiết cụ thể của "8 bước" trong `Execute 8 steps to create content` không được bóc tách trong hình này (cần đối chiếu thêm với tài liệu chi tiết phần tạo nội dung, chưa kiểm chứng trong phạm vi hình 7).
  - Tại Hình 8: Chữ trong nút điều kiện hình thoi bị đè nhẹ chữ: `Kiểm tra thông tin [hợp lệ, truy vấn dữ liệu]`, nhánh rẽ sang trái ghi rõ `Không hợp lệ`, nhánh sang phải ngầm định là `Hợp lệ` (chưa kiểm chứng chữ nhãn nhánh hợp lệ có bị ẩn dưới đường kẻ hay không).
  - Tại Hình 9: Giá trị trường `address` trong JSON hiển thị là `"HÃ Ná»™i"` do lỗi mã hóa ký tự UTF-8 của chữ "Hà Nội". Giữ nguyên đúng nguyên văn.
  - Tại Hình 9: Thông số `HTTPS: domain/rest/accounts/register`, `Port: 443`, `Method: Post` chỉ được ghi chú tường minh cho đường nối của `Service Đăng ký tài khoản`; các endpoint chi tiết của 5 service còn lại không được ghi nhãn trên hình (chưa kiểm chứng endpoint URL của các service khác từ hình này).
