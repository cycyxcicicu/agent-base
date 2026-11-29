---
id: Design:cong-ty-detail-design-v35-phan-05
kind: Design
title: Phần phan-05 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-05 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-05 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-05

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 73-78
1. Phân cấp danh mục quy chuẩn, tiêu chuẩn: Hồ sơ thiết kế chi tiết phải viện dẫn đầy đủ 4 cấp độ quy chuẩn, tiêu chuẩn: (1) Quy định của chính phủ, Bộ TTTT; (2) Đơn vị chủ quản; (3) Đơn vị quản lý dự án; (4) Các đơn vị cấp dưới nếu có — (tr.73).
2. Tách bạch phân vùng kiến trúc tổng thể: Kiến trúc hạ tầng phải phân định ranh giới rõ ràng giữa vùng mạng người dùng nội bộ, mạng WAN/Internet công cộng và vùng Data Center an toàn sau Firewall — (tr.74).
3. Đảm bảo tính dự phòng cho ứng dụng và dữ liệu: Cụm máy chủ ứng dụng (`App Server CSDLQG`) và cụm máy chủ cơ sở dữ liệu (`CSDL QG`) bắt buộc phải thiết kế có cân bằng tải và cấu hình tối thiểu 2 nút máy chủ song song kết nối lưu trữ tập trung — (tr.74, tr.75).
4. Phân định rõ phạm vi hạ tầng dự án: Khi viết thiết kế chi tiết, bắt buộc phải trả lời câu hỏi "Hạ tầng có nằm trong phạm vi dự án?" để xác định trách nhiệm đầu tư, mua sắm hoặc thuê hạ tầng — (tr.75).
5. Chuẩn hóa cấu trúc hạ tầng vật lý: Bắt buộc mô tả chi tiết 5 thành phần hạ tầng: Cân bằng tải, Máy chủ ứng dụng, Máy chủ CSDL, Hệ thống lưu trữ đĩa (SAN), và Kết nối bên ngoài (LAN, WAN, Internet, các hệ thống ngoài) — (tr.75).
6. Áp dụng chuẩn mẫu phân lớp MVVM: Thiết kế tầng ứng dụng phân tách rõ Model (đối tượng dữ liệu), View (giao diện cửa sổ/UserControl), ViewModel (bể chứa dữ liệu gán kết và ủy quyền xử lý sự kiện qua Data Binding và Commands) — (tr.76).
7. Đặc tả đầy đủ tham số môi trường kỹ thuật: Thiết kế phải chỉ định cụ thể Font chữ, Công cụ lập trình, Nền tảng/công nghệ (Java, PHP, Python, .NET core...), Ngôn ngữ lập trình, Web servers, Trình duyệt, Cơ sở dữ liệu và Môi trường hoạt động (Mạng, Máy chủ CSDL, Máy chủ ứng dụng, Máy trạm, Hệ quản trị CSDL) — (tr.77).
8. Chu kỳ và chính sách sao lưu dữ liệu: Áp dụng quy tắc sao lưu định kỳ: Hàng ngày thực hiện "sao lưu thay đổi" (incremental/differential); Hàng tuần thực hiện "sao lưu đầy đủ" (full backup); Quy định rõ thời hạn lưu trữ dữ liệu sao lưu (ví dụ tối thiểu 01 tháng) — (tr.78).
9. Bảy tiêu chuẩn bắt buộc cho cơ chế sao lưu phục hồi: (1) Hiệu quả và an toàn cao; (2) Mềm dẻo và dễ mở rộng; (3) Tự động hóa cao; (4) Bảo mật sao lưu và khôi phục dữ liệu; (5) Quản trị tập trung; (6) Giao diện dễ sử dụng; (7) Đầy đủ công cụ báo cáo sao lưu và phục hồi — (tr.78).
10. Tích hợp quản lý an toàn thông tin: Hạ tầng sao lưu và vận hành bắt buộc phải tích hợp cơ chế thu thập và quản lý nhật ký sự kiện an toàn thông tin SIEM — (tr.78).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 79-84
1. Bảy yêu cầu thiết kế cân bằng tải: Thiết kế cân bằng tải bắt buộc phải làm rõ 7 tham số kỹ thuật: (1) Tổng số tài khoản sẽ cấp; (2) Số concurrent users; (3) Tính sẵn sàng cao (High Availability) cho hệ thống, SSO, ESB/ETL; (4) Cơ chế chia sẻ phiên làm việc (session sharing/clustering); (5) Cơ chế chia sẻ file import/export; (6) Chia sẻ thao tác giữa các máy chủ; (7) Chia sẻ file giữa các phân vùng mạng — (tr.79).
2. Chuẩn kiến trúc dự phòng thảm họa (Disaster Recovery): Đối với các hệ thống CSDL trọng yếu, bắt buộc thiết kế mô hình cụm phân tán 2 điểm (Main Site và DR Site) sử dụng Oracle Extended RAC, đảm bảo đồng bộ dữ liệu liên tục qua Redundant SAN, mạng Private Network dự phòng kép, và bắt buộc có Site thứ 3 độc lập (`Third Site`) làm Voting Disk qua NFS/iSCSI để chống tình trạng Split-Brain — (tr.80).
3. Cấu trúc 3 bước của phương án tích hợp và kết nối ngoài: Thiết kế tích hợp phải trình bày đủ 3 nội dung: (1) Mô tả chi tiết yêu cầu kết nối với hệ thống bên ngoài; (2) Giải pháp và kế hoạch tích hợp (so sánh các phương án khả thi gồm mô tả chi tiết, ưu điểm, nhược điểm và nêu rõ phương án lựa chọn); (3) Mô tả chi tiết kết nối, tích hợp và trao đổi dữ liệu qua trục — (tr.81).
4. Chuẩn 5 cấu phần trong danh mục đầu tư kỹ thuật: Danh mục đầu tư công nghệ phải bóc tách thành 5 hạng mục rõ ràng: (1) Phần mềm nội bộ; (2) Đào tạo, chuyển giao hệ thống; (3) Tạo lập & chuyển đổi CSDL; (4) Hỗ trợ vận hành sau triển khai; (5) Tổng mức đầu tư — (tr.82).
5. Chuẩn cấu trúc hồ sơ đặc tả Phần mềm nội bộ (Mục VII.1): Hồ sơ phần mềm nội bộ phải gồm 6 phần: (1) Tên giải pháp; (2) Các thông số chủ yếu; (3) Yêu cầu phi chức năng; (4) Yêu cầu về năng lực đội triển khai; (5) Yêu cầu về môi trường; (6) Yêu cầu về độ phức tạp kỹ thuật, công nghệ — (tr.83).
6. Quy trình 6 bước xác định thông số chủ yếu của phần mềm: Bắt buộc thực hiện tuần tự: (1) Quy trình nghiệp vụ cần tin học hoá -> (2) Sơ đồ quy trình tin học hoá (dùng sơ đồ làn phân vai - swimlane) -> (3) Danh sách yêu cầu chức năng -> (4) Bảng sắp xếp thứ tự ưu tiên chức năng -> (5) Chuyển đổi yêu cầu chức năng sang Use Case -> (6) Biểu đồ tổng quát các trường hợp sử dụng (Use Case Diagram) — (tr.83, tr.84).
7. Chuẩn hóa sơ đồ quy trình nghiệp vụ: Quy trình tin học hóa phải được mô hình hóa theo dạng Cross-functional Swimlane Flowchart phân tách rõ ràng vai trò của cán bộ cấp dưới, cán bộ cấp trên và người có thẩm quyền phê duyệt, gắn liền với các điểm kiểm tra tính hợp lệ và truy xuất CSDL — (tr.83).
8. Phương pháp luận thiết kế hệ thống có cấu trúc hướng dòng dữ liệu: Thực hiện chuyển đổi qua 4 tầng: Thao tác vật lý hiện tại -> Mô hình logic hiện tại -> Mô hình logic mới -> Mô hình vật lý mới (tách thành Thiết kế thủ tục người dùng dựa trên giao diện và Thiết kế chương trình xử lý dựa trên giới hạn tự động hóa) song song với Thiết kế CSDL — (tr.84).
9. Mô hình tích hợp liên thông ngành qua ESB/ETL: Các ứng dụng chuyên ngành vệ tinh (như QLTSC, Kết cấu hạ tầng, Nước sạch...) phải xác thực qua SSO và tích hợp vào Kho CSDLQG qua Trục ESB/ETL với các dịch vụ Web Service, vùng đệm Staging Data và các Job/Task làm sạch đồng bộ định kỳ — (tr.84).

---

### VII.1.2 Các thông số chủ yếu (trang 85-90)
1. **Quy tắc phân tầng kiến trúc 10 thành phần (A–J)**: Kiến trúc hệ thống Kho CSDLQGTSC phải được chuẩn hóa thành 10 thành phần định danh từ A đến J: A (Micro-services Servers), B (Staging Data), C (Job/Task Làm sạch số liệu), D (ESB Đồng bộ dữ liệu), E (Log - Data), F (Log Analysis & System Monitoring), G (SSO), H (Phần mềm tác nghiệp trên kho), I (Máy chủ Chuyển đổi Số liệu), J (Data Ware-House) — (tr.86).
2. **Quy tắc cô lập dữ liệu thô qua Staging Area**: Dữ liệu từ các Microservices (A) hoặc chuyển đổi từ file quét hồ sơ (I) không nạp trực tiếp vào Data Warehouse mà bắt buộc phải qua phân vùng Staging Data (B) để làm sạch và kiểm tra logic — (tr.85, 86, 88).
3. **Quy tắc phân vùng xử lý song song trên Staging Area**: Vùng Staging phải chia thành các phân vùng độc lập (Staging-01, Staging-02... Staging-n), mỗi phân vùng được phục vụ bởi cụm tác vụ làm sạch riêng (Process 01..03, Process 04..06, Process n1..n3) nhằm đảm bảo tính cô lập và khả năng xử lý song song — (tr.88).
4. **Quy tắc kiến trúc Microservice với API Gateway và Service Registry**: Cụm Microservice (Layer A) bắt buộc phải tiếp nhận yêu cầu qua API Gateway (GateWay Zuul/Zuui), xác thực qua Auth Service, cân bằng tải bằng Load Balancing và quản lý địa chỉ dịch vụ động qua Service Registry (Eureka) — (tr.87).
5. **Quy tắc 3 tầng đồng bộ dữ liệu của trục ESB/ETL**: Trục đồng bộ dữ liệu từ các phần mềm tác nghiệp ngoại vi bắt buộc tuân thủ 3 tầng: Tầng 1 (Tác vụ lắng nghe dữ liệu & truy vấn dữ liệu từ DB nguồn) → Tầng 2 (Thông báo có dữ liệu & Thu thập dữ liệu được cập nhật) → Tầng 3 (Chuyển đổi cấu trúc dữ liệu theo chuẩn kho CSDLQGTSC & Lưu vào kho theo đúng phân loại dữ liệu) — (tr.89).
6. **Quy tắc giám sát 2 kênh độc lập (Health & Logging)**: Mọi dịch vụ, tiến trình nền và trục tích hợp (A, C, D) phải hỗ trợ đồng thời hai kênh: Kênh gửi health-message để giám sát tính sống/chết và trạng thái bận/rỗi; Kênh gửi log giao dịch tập trung qua Logging Service để lưu trữ và phân tích thời gian thực — (tr.90).
7. **Quy tắc điều khiển phản hồi đóng (Closed-loop Control)**: Hệ thống giám sát (Layer F) không chỉ xem biểu đồ mà phải có cơ chế phát lệnh điều khiển hai chiều: cho phép `Kill/ Restart job/ task/ service` và `Restart micro-service` khi phát hiện sự cố — (tr.90).
8. **Quy tắc cảnh báo thời gian thực qua Streaming Data**: Luồng log phục vụ cảnh báo không được chờ ghi xong vào database mà phải đi qua cơ chế streaming data (`Analysis Real-time (Streaming Data)`) để kích hoạt `Warning API/ Socket` ngay khi có lỗi nghiêm trọng — (tr.90).

---

## Biểu mẫu, cột, trường, ID

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 73-78
- Bảng danh mục các tham số môi trường kỹ thuật cần đặc tả trong thiết kế chi tiết:

| Nhóm tham số | Nội dung / Hạng mục kỹ thuật cần xác định | Ví dụ / Giá trị minh họa trong tài liệu |
| :--- | :--- | :--- |
| Font chữ | Bộ mã, font chữ giao diện và báo cáo | Unicode, TCVN3... |
| Công cụ lập trình | IDE, bộ công cụ phát triển phần mềm | Visual Studio, Eclipse, IntelliJ... |
| Nền tảng, công nghệ | Nền tảng khung framework công nghệ chính | Java, PHP, Python, .NET core … |
| Ngôn ngữ lập trình | Ngôn ngữ phát triển mã nguồn | Java, C#, Python, PHP... |
| Web servers | Phần mềm máy chủ web | Nginx, Apache, IIS... |
| Trình duyệt | Trình duyệt mục tiêu hỗ trợ người dùng | Chrome, Firefox, Edge... |
| Cơ sở dữ liệu | Hệ quản trị và loại CSDL | Oracle, PostgreSQL, SQL Server... |
| Môi trường hoạt động | Hạ tầng mạng | LAN, WAN, Internet |
| | Máy chủ CSDL | Server chuyên dụng CSDL |
| | Máy chủ ứng dụng | Application Server |
| | Máy trạm | Cấu hình PC người dùng cuối |
| | Hệ quản trị CSDL | RDBMS phiên bản cụ thể |

- Bảng thông số chính sách sao lưu dữ liệu mẫu:

| Loại hình sao lưu | Tần suất thực hiện | Phạm vi dữ liệu sao lưu | Thời gian lưu trữ dự phòng mẫu |
| :--- | :--- | :--- | :--- |
| Sao lưu thay đổi | Hàng ngày | Các khối/bản ghi thay đổi trong ngày | Lưu trữ xoay vòng theo chính sách |
| Sao lưu đầy đủ | Hàng tuần | Toàn bộ cơ sở dữ liệu và cấu hình hệ thống | Lưu trữ trong 01 tháng (hoặc theo quy định) |

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 79-84
- Bảng tổng hợp các thông số thiết kế hạ tầng Cân bằng tải:

| Tên thông số / Chỉ số kỹ thuật | Ý nghĩa / Yêu cầu đặc tả | Ví dụ / Giá trị cần làm rõ |
| :--- | :--- | :--- |
| Tổng số tài khoản sẽ cấp | Quy mô người dùng định danh tối đa trên hệ thống | Số lượng tài khoản người dùng của toàn ngành |
| Số concurrent users | Số lượng người dùng truy cập đồng thời tại giờ cao điểm | Tải đỉnh cần đáp ứng (ví dụ: 1.000, 5.000 CCU) |
| Tính sẵn sàng cao (High Availability) | Yêu cầu hoạt động liên tục, không gián đoạn | HA cho SSO, Web, App Server, ESB/ETL |
| Cơ chế chia sẻ phiên làm việc | Giải pháp đồng bộ session người dùng giữa các nút máy chủ | Session Replication / Redis Cache / Sticky Session |
| Chia sẻ file import / export | Cơ chế lưu trữ và chia sẻ tệp dữ liệu xử lý giữa các cụm | Shared File System (NFS, SAN, NAS) |
| Chia sẻ thao tác giữa các máy chủ | Cơ chế điều phối tiến trình và đồng bộ trạng thái xử lý | Distributed Locking / Message Queue |
| Chia sẻ file giữa các phân vùng | Phương án truyền tệp an toàn qua biên mạng | Secure FTP, DMZ Gateway, API trung chuyển |

- Bảng so sánh lựa chọn phương án tích hợp hệ thống ngoài (mẫu tài liệu yêu cầu):

| STT | Tên phương án tích hợp | Mô tả chi tiết giải pháp | Ưu điểm | Nhược điểm | Đánh giá / Lựa chọn |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | Phương án A (ví dụ: Trục ESB/Web Service) | Kết nối trao đổi dữ liệu qua API chuẩn REST/SOAP qua ESB | Chuẩn hóa, bảo mật, dễ mở rộng, giám sát tập trung | Cần đầu tư trục, độ phức tạp cấu hình | **Phương án lựa chọn** |
| 2 | Phương án B (ví dụ: Kết nối CSDL trực tiếp / ETL) | Nối trực tiếp database-to-database qua dblink/job | Triển khai nhanh, không cần trung gian | Rủi ro an toàn thông tin, phụ thuộc công nghệ CSDL | Không lựa chọn |

- Bảng mẫu danh mục đầu tư và yêu cầu kỹ thuật:

| STT | Danh mục đầu tư / Cấu phần | Nội dung chi tiết |
| :---: | :--- | :--- |
| 1 | Phần mềm nội bộ | Xây dựng, phát triển các module chức năng nghiệp vụ nội bộ |
| 2 | Đào tạo, chuyển giao hệ thống | Đào tạo quản trị, đào tạo người dùng cuối, chuyển giao tài liệu kỹ thuật |
| 3 | Tạo lập & chuyển đổi CSDL | Thu thập số liệu, làm sạch, chuyển đổi dữ liệu từ hệ thống cũ sang CSDL mới |
| 4 | Hỗ trợ vận hành sau triển khai | Bảo hành, bảo trì, hỗ trợ kỹ thuật on-site và từ xa sau nghiệm thu |
| 5 | Tổng mức đầu tư | Khái toán / dự toán toàn bộ kinh phí đầu tư của dự án |

---

### VII.1.2 Các thông số chủ yếu (trang 85-90)
- Bảng danh mục 10 thành phần kiến trúc hệ thống (tr.86):
  | Mã Layer | Tên thành phần | Mô tả vai trò kiến trúc |
  |---|---|---|
  | A | Micro-services Servers | Cụm máy chủ cung cấp các API/Microservices |
  | B | Staging Data | Phân vùng lưu trữ tạm thời dữ liệu chờ làm sạch |
  | C | Job/ Task Làm sạch số liệu | Cụm tiến trình xử lý, chuẩn hóa dữ liệu từ Staging vào Kho |
  | D | ESB Đồng bộ dữ liệu | Trục tích hợp đồng bộ dữ liệu giữa các DB tác nghiệp và Kho |
  | E | Log - Data | Kho dữ liệu lưu trữ nhật ký tập trung |
  | F | Log Analysis & System Monitoring | Hệ thống giám sát trạng thái, điều khiển tiến trình và phân tích log |
  | G | SSO | Hệ thống đăng nhập một lần tập trung |
  | H | Phần mềm tác nghiệp trên kho | Ứng dụng web tác nghiệp trực tiếp của người dùng trên kho dữ liệu |
  | I | Máy chủ Chuyển đổi Số liệu | Cụm máy chủ xử lý bóc tách, chuyển đổi dữ liệu từ hồ sơ scan |
  | J | Data Ware-House | Kho cơ sở dữ liệu quốc gia về tài sản công |
- Danh mục công nghệ lõi ghi nhận trong Layer A:
  - `GateWay Zuui` (Zuul API Gateway)
  - `Service Registry Eureka`
  - `Auth Service`
  - `Load Balancing`

---

## Liên kết

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 73-78
- **Mục trước**: Liên kết với Mục I (Tổng quan dự án/căn cứ pháp lý) và Mục II (Mục tiêu, phạm vi dự án) trong tài liệu `Document writing - detail design document - Full and for QA and SA- v3.5.pdf`.
- **Mục tiếp theo**:
  - Liên kết trực tiếp sang Mục V. Cân bằng tải (trang 79–80, S04-c014) về số lượng concurrent users, cơ chế chia sẻ phiên, chia sẻ file và mô hình DR site.
  - Liên kết trực tiếp sang Mục VI. Phương án kỹ thuật & công nghệ, kết nối với bên ngoài (trang 81, S04-c014) về giải pháp trục tích hợp ESB/ETL.
  - Liên kết với Mục VII. Danh mục đầu tư và các yêu cầu kỹ thuật (trang 82–84, S04-c014) trong việc xác định phạm vi phần mềm nội bộ và yêu cầu môi trường triển khai.

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 79-84
- **Mục trước**: Liên kết với Mục IV (Yêu cầu về hạ tầng kỹ thuật, mô hình phân lớp MVVM, mô hình sao lưu phục hồi dữ liệu trong S04-c013).
- **Mục tiếp theo**:
  - Liên kết với các phần sau của tài liệu thiết kế chi tiết: Mục VII.1.3 (Yêu cầu phi chức năng), Mục VII.1.4 (Năng lực đội ngũ triển khai), và các mục chi tiết hóa từng ca sử dụng (Use Case Specifications), thiết kế giao diện (UI/UX) và thiết kế lược đồ CSDL chi tiết (Physical Database Schema).
- **Liên kết giữa các sơ đồ nghiệp vụ và hạ tầng**:
  - Quy trình xét duyệt thi đua khen thưởng (trang 83) liên kết trực tiếp tới cấu trúc lưu trữ của `CSDL Thi đua khen thưởng ngành Tài chính`.
  - Mô hình dòng dữ liệu (trang 84) đóng vai trò phương pháp luận cầu nối để chuyển đổi các yêu cầu chức năng sang thiết kế chương trình và thiết kế CSDL.
  - Sơ đồ trục tích hợp dữ liệu (trang 84) liên kết trực tiếp với mô hình kết nối ngoài của Mục VI (trang 81).

---

### VII.1.2 Các thông số chủ yếu (trang 85-90)
- **Liên kết nghiệp vụ**: Liên kết trực tiếp giữa `Quy trình xét danh hiệu thi đua, khen thưởng` (sơ đồ swimlane quy trình) với sơ đồ kiến trúc tổng thể Layer A-J (tr.86).
- **Liên kết tiếp nối**:
  - Layer A, B, C, D, F chi tiết hóa ở S04-c015 (trang 85–90).
  - Layer G (SSO), Layer H (Phần mềm tác nghiệp), Layer I (Chuyển đổi dữ liệu/OCR), chi tiết use case và ma trận chức năng tiếp tục được phân rã chi tiết ở S04-c016 (trang 91–96).
  - Tầng dữ liệu nguồn Layer D liên kết với CSDL của 3 phần mềm chuyên ngành: PM Quản lý TS Kết cấu hạ tầng, PM Quản lý TS Công trình nước sạch nông thôn, Phần mềm QLTSC (tr.85, 89).

---

## Chỗ chưa rõ

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 73-78
- **Chỗ chưa rõ / lỗi chính tả văn bản gốc**:
  - Tại trang 76: Tài liệu viết "Data Biding" (lỗi chính tả của Data Binding).
  - Tại trang 77: Tài liệu viết "Môi trườn hoạt động" (thiếu chữ 'g').
  - Tại trang 78: Tiêu đề slide viết "phục hổi dữ liệu" (lỗi dấu hỏi thay vì ngã "phục hồi").
  - Tại trang 78: Nhiều cụm từ bị dính chữ trong bản in: "tựđộng", "dữlieu", "Quản trịtập trung", "dễsửdung", "hệthống".
  - Tại trang 78: Hình vẽ kiến trúc SAN trên cùng có gắn chú thích "Created by Paint" cho thấy đây là hình vẽ phác thảo minh họa, không phải sơ đồ thiết kế hạ tầng chi tiết của một dự án cụ thể.
- **Tình trạng xem hình ảnh**: Toàn bộ 6 hình (`tr073.jpg` đến `tr078.jpg`) đã được mở xem rõ ràng, đầy đủ chi tiết, không có hình nào bị lỗi hoặc không xem được.
- **Mức độ kiểm chứng**: Toàn bộ nội dung trích xuất khớp 100% với văn bản và hình ảnh trong tài liệu gốc. Không tự thêm thông tin ngoài tài liệu.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 79-84
- **Chỗ chưa rõ / lỗi chính tả văn bản gốc**:
  - Tại trang 83 và trang 84: Cụm từ tiêu đề bị dính chữ trong bản in: "Các thông sốchủyếu" (thông số chủ yếu).
  - Tại sơ đồ trang 80: Đồ hình kỹ thuật Oracle RAC Extended Cluster dùng hoàn toàn thuật ngữ tiếng Anh chuyên sâu của Oracle (OCR, Voting Disk, ASM, NFS/iSCSI, Fibre Channel), tài liệu không giải thích chi tiết cơ chế hoạt động của từng thành phần trong văn bản đi kèm.
- **Tình trạng xem hình ảnh**: Toàn bộ 6 hình (`tr079.jpg` đến `tr084.jpg`) đã được mở xem trực tiếp, hình ảnh sắc nét, đọc được toàn bộ nhãn sơ đồ, luồng rẽ nhánh, ký hiệu kỹ thuật và nội dung các hộp chức năng. Không có hình nào không xem được.
- **Mức độ kiểm chứng**: Toàn bộ nội dung trích xuất và phân tích khớp 100% với tài liệu gốc và hình chụp slide đi kèm. Không tự suy diễn hay bổ sung thông tin ngoài tài liệu.

### VII.1.2 Các thông số chủ yếu (trang 85-90)
- Toàn bộ 6 hình ảnh từ `tr085.jpg` đến `tr090.jpg` đều mở xem rõ ràng, đọc đầy đủ nội dung sơ đồ và văn bản.
- Chỗ chưa kiểm chứng:
  - Tên thành phần gateway ở trang 87 ghi nguyên văn là `GateWay Zuui` (chưa kiểm chứng liệu đây là lỗi chính tả của từ `Zuul` hay tên gọi cấu hình riêng của dự án).
  - Chữ `Stagging` ở trang 88 ghi nguyên văn có 2 chữ `g` ("Ghi nhật ký xử lý dữ liệu từ Stagging"), trong khi các chỗ khác ghi `Staging`.
  - Hình minh họa `ETL vs ELT vs Reverse ETL` (tr.85) và `ETL - ELT - EtLT` (tr.89) là hình ảnh tài liệu tham khảo công nghệ từ nguồn internet bên ngoài (Brij Kishore Pandey, @INSIGHT&DESIGN) được chèn vào slide thiết kế để đối chiếu phương án kỹ thuật, không phải sơ đồ thiết kế chi tiết riêng của dự án CSDLQGTSC.

## Đính chính của người rà soát (28/11/2026)

- Slide gốc tr.87 viết nhầm "GateWay Zuui"; đúng là Netflix Zuul API Gateway.
