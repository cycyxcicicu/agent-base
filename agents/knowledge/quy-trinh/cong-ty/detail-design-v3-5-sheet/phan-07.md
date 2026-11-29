---
id: Design:cong-ty-detail-design-v35-phan-07
kind: Design
title: Phần phan-07 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-07 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-07 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-07

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 109-114
- Quy tắc phân tầng kỹ thuật: Mọi tài liệu thiết kế chi tiết phải phân định rõ ràng các tầng (Load balancer, WebApps, Brokers, WAS) cùng công nghệ, framework, thiết bị tương ứng — "Technical for each layers" — (tr.109).
- Quy tắc thiết kế Load Balancer: Căn cứ vào phạm vi truy cập (Internet Facing vs Internal) và phạm vi địa lý (Global vs Regional) để chọn giải pháp LB phần cứng/phần mềm hoặc dịch vụ đám mây tương ứng (F5, Proxy server, Route 53, ALB/NLB, Front Door, GCLB) — "Cloud Load Balancer CheatSheet" — (tr.109, tr.110).
- Quy tắc định tuyến Kubernetes: Lựa chọn đúng loại Service (ClusterIP cho nội bộ, NodePort cho cổng node cố định, LoadBalancer cho tích hợp LB ngoài, Ingress cho định tuyến L7 phức tạp) — "Traffic Routing In Kubernetes" — (tr.110).
- Tiêu chuẩn phương thức HTTP: Phải dùng đúng ngữ nghĩa của 9 HTTP methods: GET lấy dữ liệu, POST tạo mới, PUT cập nhật toàn phần, PATCH cập nhật từng phần, DELETE xóa (idempotent), HEAD lấy header không kèm body, OPTIONS lấy khả năng giao tiếp, TRACE chẩn đoán loop-back (200 OK), CONNECT tạo tunnel 2 chiều — "HTTP Methods" — (tr.111).
- Tiêu chuẩn phong cách API: Chọn đúng phong cách API theo nhu cầu giao tiếp (REST cho phi trạng thái chuẩn HTTP; GraphQL cho truy vấn linh hoạt do client định nghĩa; WebSocket cho 2 chiều thời gian thực; gRPC cho giao tiếp RPC hiệu năng cao qua HTTP/2 & Protobuf; MQTT cho IoT Publish/Subscribe nhẹ; Serverless cho mở rộng linh hoạt theo sự kiện) — "6 API Architecture Styles" — (tr.112).
- Quy tắc lựa chọn mẫu Cache: Phải xác định rõ cơ chế đọc/ghi đệm (Cache-Aside: app tự đọc và cập nhật đệm khi miss; Read-Through: cache tự đọc DB khi miss; Write-Around: ghi thẳng DB, đọc qua cache; Write-Back/Behind: ghi cache trước rồi ghi bất đồng bộ vào DB sau; Write-Through: ghi đồng thời đồng bộ vào cả cache và DB) — "Cache - Aside, Read Through, Write Around, Write Back/Behind, Write Through" — (tr.113).
- Tiêu chuẩn lựa chọn REST so với GraphQL: Sử dụng GraphQL khi cần gom nhiều truy vấn microservices vào một request duy nhất để tránh nhiều vòng roundtrip và tránh over-fetching/under-fetching; sử dụng REST cho các API đơn giản, dễ cache chuẩn HTTP — "REST vs. GraphQL" — (tr.114).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 115-120
- Tiêu chuẩn thiết kế xác thực & phân quyền: Bắt buộc dùng OAuth 2 cho đăng nhập, phân quyền và xác minh token JWT; sử dụng cặp khóa công khai/bí mật (Public/Private key) để sinh và xác thực Token; bắt buộc trộn muối mật khẩu (Salt password with spring security) — "Authen and Security" — (tr.116).
- Tiêu chuẩn ghi vết (Logging): Phân tách rõ việc ghi log sự kiện/hành động qua AOP và Log4j, thu thập log từ Web/WAS/Batch server qua FTP/Elasticsearch, và lưu trữ log vào CSDL (Oracle, MySQL) — "Logging" — (tr.116).
- Quy trình phân tích log & cảnh báo: Sử dụng Elasticsearch để tìm kiếm và phân tích dữ liệu log nhằm phát hiện rủi ro an ninh (tấn công, cào dữ liệu, lỗi hệ thống, dữ liệu bất thường) theo yêu cầu quản trị viên — "Log Analize" — (tr.117).
- Tiêu chuẩn hàng đợi thông điệp (Message Queue): Áp dụng RabbitMQ khi có dữ liệu/sự kiện mới cần báo cho người dùng (bài viết mới, bình luận mới cần kiểm duyệt trước khi phát thông báo) nhằm chuyển việc nặng cho Jobs server xử lý bất đồng bộ — "Message Queue" — (tr.117).
- Tiêu chuẩn thiết kế Batch Job: Xây dựng các tác vụ theo lịch hoặc hướng sự kiện chạy trên hệ điều hành sử dụng Java Core, ShellScript, Control-M hoặc Spring Batch để xử lý dữ liệu trước khi lưu kho hoặc phát tán — "Jobs" — (tr.117).
- Quy chuẩn lưu trữ dữ liệu chuyên biệt: Phải lựa chọn đúng loại CSDL theo mục đích nghiệp vụ: Data warehouse (Oracle) cho dữ liệu tổng hợp, Document DB (MongoDB) cho dữ liệu bán cấu trúc, In-memory (Redis) cho bộ nhớ đệm, Hệ sinh thái BigData (HDFS, Hbase, Hive, Spark) cho phân tích dữ liệu lớn — "Hot Articles" — (tr.117).
- Quy chuẩn giám sát (Monitoring): Phải thiết lập công cụ giám sát trạng thái máy chủ, dịch vụ, batch job tập trung qua Spring Boot Admin, SNMP, Control-M, SSH — "Discovery and monitoring" — (tr.117).
- Tiêu chuẩn hiệu năng Streaming: Sử dụng kiến trúc Kafka với cơ chế Zero-Copy (sử dụng DMA / sendfile bỏ qua copy qua Application Context) khi cần thông lượng cao cho Log Analysis, Event Streaming, CDC, System Monitoring và System Migration — "Top 5 Kafka Use Cases", "Why is Kafka Fast?" — (tr.118, tr.119).
- Tiêu chuẩn lựa chọn kiến trúc API (GraphQL vs REST): Ưu tiên GraphQL khi hệ thống có cấu trúc dữ liệu lồng nhau phức tạp, cần gom nhiều microservice gọi trong 1 request duy nhất, loại bỏ tình trạng Over/Under-fetching, và không cần versioning — "What is GraphQL?", "REST vs GraphQL" — (tr.115).
- Ma trận lựa chọn CSDL: Phải đối chiếu đúng 12 kiểu CSDL (SQL, Columnar, NewSQL, Spatial, Graph, Object-Oriented, Document, Key-Value, Time-Series, Vector, In-Memory, Blockchain) phù hợp với bản chất dữ liệu cần thiết kế — "Types of Databases" — (tr.120).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 121-126
- Quy tắc phân loại cấu trúc lưu trữ dữ liệu — Data Warehouse là kho dữ liệu tập trung tích hợp; Data Mart là tập con chuyên biệt cho dòng nghiệp vụ; Data Lake là vùng lưu trữ dữ liệu thô phi cấu trúc; Data Pipeline là quy trình trích xuất, biến đổi và nạp dữ liệu (ETL/ELT); Data Quality đo lường độ chính xác, hợp lệ, đầy đủ, nhất quán; Data Mining là khai phá mẫu ẩn và bất thường — (tr.121).
- Tiêu chuẩn xác định các yếu tố đầu vào của System Sizing — Sizing phải căn cứ vào 6 nhóm yếu tố: User Characterization, Data Composition, Extensions, Reporting usage patterns, 3rd Party Solutions, Transaction Characterization cùng 4 trụ cột kiến trúc: Nhu cầu sao lưu phục hồi, Mô hình triển khai, Quy trình nghiệp vụ phát sinh dữ liệu, Cơ chế trao đổi dữ liệu liên thông — (tr.122).
- Bộ câu hỏi thẩm định quy mô hệ thống — Phải trả lời đầy đủ yêu cầu vận hành lúc cao điểm tối đa, lúc thấp điểm tối thiểu, tốc độ tăng trưởng dữ liệu/giao dịch theo năm, chu kỳ mở rộng hệ thống, kế hoạch đầu tư 3-5 năm, dự trù ngân sách vận hành — (tr.123).
- Danh mục tài nguyên bắt buộc phải định cỡ — Thiết kế Sizing bắt buộc phải tính toán và đề xuất: Máy chủ CSDL và ứng dụng, Dung lượng SAN CSDL, Dải IP máy chủ, Ma trận mở cổng (Port), Tên miền và chứng thư số (Certificate) — (tr.123).
- Tiêu chuẩn phân kỳ cấp phát tài nguyên hạ tầng — Hệ thống phải chia làm 02 giai đoạn cấp phát: Giai đoạn 01 (thí điểm, đào tạo) cấp 1/2 cấu hình đề xuất; Giai đoạn 02 (triển khai chính thức) cấp 100% cấu hình; mục tiêu đảm bảo vận hành ổn định trong 05 năm — (tr.123).
- Cấu trúc chuẩn của hồ sơ thiết kế System Sizing — Bắt buộc phải có đủ 3 phần: 1. Phạm vi triển khai (Đơn vị, Tài khoản cấp, CCU); 2. Nguyên tắc đề xuất (Nguyên tắc tính máy chủ, Nguyên tắc tính SAN); 3. Cấu hình đề xuất (Máy chủ, SAN, IP, DNS, Tên miền/Chứng thư số, Port, Backup) — (tr.124).
- Nguyên lý năng lực xử lý của CPU Core — 01 CPU Core chỉ có thể xử lý 01 tác vụ tại một thời điểm xác định — (tr.125).
- Công thức chuẩn tính số CPU Core cho máy chủ — `[Số Core] = [Thời gian xử lý 01 tác vụ (giây)] * [Số truy cập đồng thời (CCU)] / [Tần suất thực hiện tác vụ (giây)]` — (tr.125).
- Cơ chế xác định CCU — Số truy cập đồng thời được tính dựa theo tổng số tài khoản được cấp nhân với hệ số truy cập đồng thời giả định tại giờ cao điểm — (tr.125).
- Công thức thành phần xác định dung lượng SAN CSDL — Tổng dung lượng SAN lưu trữ CSDL phải là tổng hợp của 6 thành phần: Dữ liệu hiện có + Dữ liệu tạo lập ban đầu + Tăng trưởng dữ liệu theo chu kỳ (tháng/quý/năm) + Dữ liệu sinh ra trong quá trình xử lý (log data) + Dung lượng file kỹ thuật CSDL (redo logs, temp files, control files) + Dung lượng cho hệ thống dự phòng — (tr.126).

---

## Biểu mẫu, cột, trường, ID

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 109-114
Bảng mẫu "Technical for each layers" (tr.109):
- `No`: Số thứ tự tầng kiến trúc (1, 2, 3, 4).
- `Layer`: Tên tầng kiến trúc (`Load balancer`, `WebApps`, `Brokers`, `WAS`).
- `Description`: Mô tả nhiệm vụ của tầng (ví dụ: `Get request from user and distribute requests to servers/ service/ web api`, `Build web application`, `Publish message to client/ web page ...`, `Web As Service. Using Micro service to process requests`).
- `Technical/ Framework/ Device`: Công nghệ, framework hoặc thiết bị sử dụng (ví dụ: `F5`, `Proxy server`, `Spring boot proxy and routing`, `NodeJS`, `ReactJS/ VueJS/ Angular`, `Jquery`, `JS MQTT`, `SocketJS, JavaScript Websockets client`, `MQTT`, `Spring, Spring boot`, `AOP`, `Log4j`, `Solr`, `Lucense Search`, `OAuth 2, JWT`).
- `Explain`: Giải thích chi tiết về công nghệ sử dụng.
- `Description`: Cột mô tả bổ sung (để trống trong tài liệu mẫu).
- `Best practice`: Khuyến nghị thực hành tốt nhất (để trống trong tài liệu mẫu).

Các ID định danh thành phần trong sơ đồ kiến trúc tổng thể (tr.109):
- `[1]`: Load balancer (F5, Proxy Gateway Routing)
- `[2]`: WebApps
- `[3]`: Brokers
- `[4]`: WAS
- `[5]`: Authent
- `[6]`: Account management
- `[7]`: Logging
- `[8]`: Action log analysis
- `[9]`: Message queue
- `[10]`: Job
- `[11]`: Hot articles
- `[12]`: Discovery & Monitoring

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 115-120
Bảng mẫu "Technical for each layers" (tr.116, tr.117):
- `No`: Số thứ tự tầng (5, 6, 7, 8, 9, 10, 11, 12).
- `Layer`: Tên tầng (`Authen and Security`, `Account Manager`, `Logging`, `Log Analize`, `Message Queue`, `Jobs`, `Hot Articles`, `Discovery and monitoring`).
- `Description`: Mô tả nghiệp vụ tầng.
- `Technical/ Framework/ Device`: Công nghệ, thư viện, thiết bị (`Spring Security`, `Spring Oauth 2`, `Spring, Spring boot, spring security`, `AD`, `Account management systems`, `Log4j`, `AOP`, `FTP server`, `Elastic search`, `DataBases: Oracle, MySQL`, `Rabbit MQ`, `Java Core`, `ShellScript`, `ESB/ ETL`, `Control-M`, `Spring batch`, `Oracle`, `MongoDB`, `Redis`, `BigData (HDFS, Hbase, Hive, Spark)`, `Spring Boot Admin`, `SNMP`, `Java`, `SchellScript`, `SSH`).
- `Explain`: Giải thích chi tiết cơ chế hoạt động.
- `Description`: Cột bổ sung (`Using public and private key to generate and verify Tokent`).
- `Best practice`: Khuyến nghị thực hành chuẩn (`Salt password with spring security`).

Các ID thành phần trong sơ đồ kiến trúc tổng thể (tr.116, tr.117):
- `[5]`: Authent
- `[6]`: Account management
- `[7]`: Logging
- `[8]`: Action log analysis
- `[9]`: Message queue
- `[10]`: Job
- `[11]`: Hot articles
- `[12]`: Discovery & Monitoring
- `VerifyToken`: Dịch vụ xác thực token người dùng

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 121-126
### 1. Khung cấu trúc mục lục thiết kế System Sizing (Mẫu mục lục chuẩn) (tr.124)
- **Phần 1: Phạm vi triển khai**
  - Số lượng đơn vị tham gia dự kiến
  - Số lượng tài khoản cần cấp
  - Số lượng tài khoản sử dụng đồng thời (CCU)
- **Phần 2: Nguyên tắc đề xuất**
  - Nguyên tắc tính cấu hình máy chủ
  - Nguyên tắc tính dung lượng lưu trữ cho CSDL (SAN)
- **Phần 3: Cấu hình đề xuất**
  - Cấu hình máy chủ
  - SAN của CSDL
  - IP máy chủ
  - DNS
  - Tên miền và chứng thư số
  - Port kết nối
  - Backup dữ liệu

### 2. Các tham số tính toán cấu hình năng lực xử lý (CPU) (tr.125)
- `Số Core`: Số nhân CPU máy chủ cần trang bị (Giá trị tính toán đầu ra).
- `Thời gian xử lý 01 tác vụ (giây)`: Thời gian đo kiểm trung bình của ứng dụng và CSDL trên môi trường test (Đầu vào thực nghiệm).
- `Số truy cập đồng thời (CCU)`: Số người dùng đồng thời cao điểm (Đầu vào tính toán từ Tổng tài khoản × Hệ số cao điểm).
- `Tần suất thực hiện tác vụ (giây)`: Khoảng cách thời gian trung bình giữa 2 lần thao tác của 1 người dùng (Đầu vào ước lượng hành vi).

### 3. Bảng các thành phần cấu thành dung lượng SAN CSDL (tr.126)
| STT | Thành phần dung lượng SAN | Mô tả thành phần |
|:---:|---|---|
| 1 | Dữ liệu hiện có | Dung lượng dữ liệu lịch sử đã có từ hệ thống cũ/hiện tại |
| 2 | Dữ liệu cần tạo lập | Dữ liệu danh mục, cấu hình và khởi tạo ban đầu cho hệ thống mới |
| 3 | Tăng trưởng dữ liệu | Mức phát sinh dữ liệu nghiệp vụ định kỳ (theo tháng / quý / năm) |
| 4 | Dữ liệu sinh ra khi xử lý | Log Data, dữ liệu kiểm toán hệ thống (Audit log, Transaction log) |
| 5 | Tệp tin điều hành CSDL | Redo logs, temp files, undo files, control files |
| 6 | Hệ thống dự phòng | Dung lượng nhân bản/dự phòng (Local Mirroring, Standby, HA) |
| **Tổng** | **Tổng dung lượng lưu trữ (SAN)** | **Tổng tích lũy của các thành phần trên phục vụ tối thiểu 05 năm** |

---

## Liên kết

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 109-114
- Liên kết với mục kiến trúc hệ thống tổng thể và các tầng kiến trúc (Layers) đã mô tả ở các trang trước của tài liệu thiết kế chi tiết (S04-c018, S04-c017).
- Liên kết trực tiếp giữa tầng WAS [4] với thiết kế API (REST / GraphQL / gRPC), xác thực bảo mật (OAuth 2, JWT) và cơ chế Caching.
- Liên kết tầng Brokers [3] với cơ chế đẩy tin thời gian thực qua MQTT và WebSocket tới WebApps [2].
- Liên kết tầng Load balancer [1] với hạ tầng Kubernetes Ingress/Service và các dịch vụ đám mây (AWS, Azure, GCP).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 115-120
- Liên kết chặt chẽ với tầng 1, 2, 3, 4 ở phần trước (S04-c019) tạo thành bộ tài liệu hoàn chỉnh về toàn bộ 12 tầng kiến trúc kỹ thuật (`Technical for each layers`).
- Tầng 5 (`Authen and Security`) và tầng 6 (`Account Manager`) cung cấp cơ chế bảo mật và phân quyền cho tầng WAS [4] và WebApps [2].
- Tầng 7 (`Logging`) và tầng 8 (`Log Analize`) cung cấp khả năng quan sát (Observability) cho tất cả các tầng (WAS, Jobs, WebApps, Database).
- Tầng 9 (`Message Queue`) kết nối bất đồng bộ giữa WAS [4] và Jobs [10] cũng như phân phối thông báo cho tầng Brokers [3].
- Tầng 11 (`Hot Articles`) và các mô hình Database Types liên kết trực tiếp với thiết kế tầng dữ liệu (Data Layer / Database Design).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 121-126
- **Liên kết nội bộ tài liệu S04**:
  - `Database Types` (tr.121) kết nối trực tiếp với sơ đồ kiến trúc phân lớp `WAS` và `Hot articles DB` ở phần trước (tr.120).
  - Khung cấu trúc `System sizing` (tr.124) làm mục lục định hướng cho các trang tiếp theo:
    - Mục `Nguyên tắc tính cấu hình máy chủ` được chi tiết hóa tại tr.125.
    - Mục `Nguyên tắc tính dung lượng lưu trữ cho CSDL (SAN)` được chi tiết hóa tại tr.126.
    - Mục `Cấu hình đề xuất` (Máy chủ SSO/AAS, SAN CSDL ASM Disk Group) được chi tiết hóa tại tr.127 (phần c022).
    - Mục `Backup dữ liệu` (Level 0, Level 1) được chi tiết hóa tại tr.128 (phần c022).
- **Liên kết nghiệp vụ và kiến trúc**:
  - Khối nghiệp vụ "Quy trình xét danh hiệu thi đua, khen thưởng" trích từ phân tích quy trình nghiệp vụ tổng thể của ngành Tài chính.
  - Khối tích hợp "Trao đổi dữ liệu với hệ thống khác" liên kết với mô hình Trục tích hợp chia sẻ dữ liệu (LGSP / NGSP) của cơ quan nhà nước.

---

## Chỗ chưa rõ

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 109-114
- Đã mở xem đầy đủ và rõ nét toàn bộ 6 ảnh: `tr109.jpg`, `tr110.jpg`, `tr111.jpg`, `tr112.jpg`, `tr113.jpg`, `tr114.jpg`. Không có hình nào không xem được.
- Tại tr.109: Cột `Description` thứ hai và cột `Best practice` trong bảng của slide để trống hoàn toàn, không có nội dung văn bản.
- Tại tr.109: Dòng công nghệ tìm kiếm ghi là `Lucense Search` (lỗi chính tả của tài liệu gốc cho `Lucene Search`).
- Tại tr.111: Tiêu đề banner đỏ trên ảnh cheatsheet HTTP methods bị che khuất một phần bởi hộp chữ nhật màu đỏ, nhưng toàn bộ 9 khối phương thức HTTP bên dưới đều đọc rõ nguyên văn.
- Tại tr.114: Tiêu đề slide ghi `Rest or GrapthQL` (lỗi chính tả trong tài liệu gốc cho `GraphQL`).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 115-120
- Đã mở xem đầy đủ và rõ nét toàn bộ 6 ảnh: `tr115.jpg`, `tr116.jpg`, `tr117.jpg`, `tr118.jpg`, `tr119.jpg`, `tr120.jpg`. Không có hình nào không xem được.
- Tại tr.116: Lỗi chính tả nguyên bản trong tài liệu gốc: `Oath 2` (OAuth 2), `permsion` (permission), `Tokent` (Token).
- Tại tr.117: Lỗi chính tả nguyên bản trong tài liệu gốc: `Analize` (Analyze), `attach` (attack), `listerning` (listening), `Manaage` (Manage), `SchellScript` (ShellScript), `Store and analy data` (analyze).
- Tại tr.116, tr.117: Các ô trống trong bảng mẫu (như cột Description và Best practice của các tầng 6, 7, 8, 9, 10, 11, 12) là để trống nguyên gốc trong slide tài liệu.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 121-126
- **Lỗi chính tả và thiếu sót dữ liệu trong tài liệu gốc**:
  - Trang 125: Dòng văn bản "Dựa theo môi trường test, ta có thời gian xử lý 01 tác vụ như sau: " bị dừng lửng, không có bảng hoặc số liệu cụ thể đi kèm trên slide này (chưa kiểm chứng số liệu thực nghiệm của môi trường test).
  - Trang 125: "tổng số tài khoản được cập" (nguyên văn viết nhầm chữ "cập" thay vì "cấp").
  - Trang 126: "Ước tính dữ lieu cần tạo lập" (nguyên văn thiếu dấu nặng ở chữ "dữ liệu").
  - Trang 126: Liệt kê các thành phần cộng dồn dung lượng SAN nhưng slide không đưa ra công thức số học có trọng số hoặc hệ số an toàn cụ thể (chưa kiểm chứng tỷ lệ dự phòng RAID / nhân bản SAN).
- **Kiểm chứng hình ảnh**: Đã mở và phân tích toàn bộ 6 ảnh (`tr121.jpg` đến `tr126.jpg`), tất cả các sơ đồ, chữ trong infographic và khung mục lục đều hiển thị rõ ràng, không có hình nào không xem được.
