---
id: Design:cong-ty-mau-srs-fdd-v3-component-detail-design
kind: Design
title: Sheet Component_Detail_Design trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet Component_Detail_Design srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet Component_Detail_Design của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet Component_Detail_Design

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Component_Detail_Design phần 1/1
- Tiêu chuẩn cấu trúc đặc tả thành phần hệ thống (`Component Detail Design`): Một tài liệu thiết kế thành phần hoàn chỉnh bắt buộc phải bao quát 5 nhóm nội dung phân tầng: (1) Yêu cầu nghiệp vụ; (2) Yêu cầu chức năng; (3) Thiết kế tổng quan luồng chức năng; (4) Thiết kế hệ thống/thành phần; (5) Công nghệ sử dụng ở mỗi Layers — (sheet Component_Detail_Design, ô A2, A56, A71, A220, A364).
- Quy tắc thiết kế chuyển giao cho lập trình viên (Developer Handoff Standards): Tài liệu kỹ thuật phải chi tiết đến mức lập trình viên có thể đọc hiểu và bắt tay vào viết mã ngay lập tức ("so that developers can follow and be able to start coding") — (sheet Component_Detail_Design, ô B58).
- Các sản phẩm bàn giao kỹ thuật bắt buộc (Must-Have Deliverables):
  - Thiết kế màn hình (Screen Design): Bắt buộc phải có màn hình Trang chủ (Home page), Trang chi tiết bài viết (Detail article page) và biểu đồ quan hệ thực thể (ERD) — (sheet Component_Detail_Design, ô B59).
  - Biểu đồ tuần tự (Sequence Diagram): Bắt buộc phải có biểu đồ trình tự cho chức năng Thích/Bỏ thích bài viết (Like/ Unlike function) — (sheet Component_Detail_Design, ô B60).
  - Giải pháp bảo mật cao (High Secure System): Bắt buộc phải cung cấp và thuyết minh chi tiết giải pháp bảo mật đáp ứng yêu cầu xác thực, phân quyền và bảo vệ dữ liệu nhạy cảm — (sheet Component_Detail_Design, ô B61, B10).
- Tiêu chuẩn tài liệu kiến trúc hệ thống (System Architecture Document):
  - Thuyết minh công nghệ: Bắt buộc phải giải thích lý do lựa chọn từng công nghệ (Explain the reason for your choices of technical) — (sheet Component_Detail_Design, ô B64).
  - Yêu cầu phi chức năng về hiệu năng và chịu tải: Hệ thống phải được thiết kế có năng lực xử lý tải trọng cao đạt mức 1.000 requests/giây ("1000 requests/ second"), đồng thời đảm bảo độ sẵn sàng cao (High Availability), khả năng co giãn (Scalable) và cơ chế chịu lỗi tự phục hồi (Failover) — (sheet Component_Detail_Design, ô B9, B65).
  - Giải pháp tích hợp hệ thống: Phải có thiết kế kiến trúc hệ thống (System Architect Design) và giải pháp truyền thông/di chuyển dữ liệu với các hệ thống khác (Migration/ Communication Solution with Other systems) — (sheet Component_Detail_Design, ô B271, I271).
- Tiêu chuẩn hồ sơ danh mục công nghệ (Technology Stack Document — Quy tắc What & Why): Tài liệu công nghệ phải trả lời rõ ràng tối thiểu hai câu hỏi "Cái gì và Tại sao" cho 4 khía cạnh:
  1. Thư viện, framework, cơ sở dữ liệu dùng để lập trình ("What library, framework, database uses for coding") — (sheet Component_Detail_Design, ô B67).
  2. Best practices và framework áp dụng cho quy trình phát triển phần mềm ("What best practices, framework uses for software development process") — (sheet Component_Detail_Design, ô B68).
  3. Kỹ thuật/công nghệ sử dụng cho giám sát, bảo mật và kiểm thử ("What technical uses for monitoring, security, testing") — (sheet Component_Detail_Design, ô B69).
  4. Kỹ thuật/công nghệ sử dụng cho quy trình CI/CD ("What technical uses for CI/ CD") — (sheet Component_Detail_Design, ô B70).
- Tiêu chuẩn phân chia 12 tầng công nghệ (Layered Architecture Matrix):
  1. Tầng Load Balancer: Dùng thiết bị phần cứng cân bằng tải F5 để tiếp nhận request từ người dùng và phân phối tới server/service/web api — (sheet Component_Detail_Design, ô B367:G367).
  2. Tầng WebApps: Xây dựng ứng dụng web bằng NodeJS, ReactJS/VueJS/Angular, Jquery, JS MQTT, SocketJS/Websockets client — (sheet Component_Detail_Design, ô B368:E372).
  3. Tầng Brokers: Dùng MQTT để publish message thời gian thực tới client/web page — (sheet Component_Detail_Design, ô B373:E373).
  4. Tầng WAS (Web As Service): Triển khai Microservice xử lý request bằng Python (Flask/FastAPI), dùng REST API, JSON, SSL, HTTPS; tích hợp WebSocket để bắn tin nhắn tới client; hỗ trợ tìm kiếm bằng Sorl/Lucene Search; bảo mật bằng OAuth 2/JWT — (sheet Component_Detail_Design, ô B374:G379).
  5. Tầng Authen and Security: OAuth 2 đăng nhập, phân quyền truy cập tài nguyên; dùng Public/Private key tạo và xác thực Token; thực hành tốt nhất bắt buộc băm mật khẩu kèm muối (Salt password) — (sheet Component_Detail_Design, ô B380:K380).
  6. Tầng Account Manager: Hệ thống quản lý chuyên biệt thông tin tài khoản và ma trận quyền hạn — (sheet Component_Detail_Design, ô B382:G382).
  7. Tầng Logging: Ghi nhật ký sự kiện/hành động người dùng vào file/db; gom file log từ Web/WAS/Batch jobs server bằng FTP server; lưu trữ tập trung vào ElasticSearch và Database — (sheet Component_Detail_Design, ô B383:G386).
  8. Tầng Log Analize: Dùng ElasticSearch phục vụ Admin tìm kiếm và phân tích nguy cơ (tấn công, cào dữ liệu, lỗi, dữ liệu dị thường) — (sheet Component_Detail_Design, ô B387:G387).
  9. Tầng Message Queue: Dùng RabbitMQ lưu trữ hàng đợi và đẩy cho Jobs server xử lý các tác vụ cần thông báo cho end user nhưng cần kiểm duyệt trước (bài viết mới, bình luận mới) — (sheet Component_Detail_Design, ô B388:G388).
  10. Tầng Jobs: Máy chủ chạy Batch Job (ShellScript, Spring Batch) xử lý dữ liệu trước khi lưu trữ hoặc xuất bản ra ngoài; kích hoạt theo lịch trình hệ điều hành hoặc lắng nghe sự kiện thời gian thực — (sheet Component_Detail_Design, ô B389:G390).
  11. Tầng Hot Articles: Kho lưu trữ bài viết đa mô hình gồm Oracle (Data Warehouse), MongoDB (dữ liệu bán cấu trúc dạng tài liệu), Redis (bộ đệm tốc độ cao), và BigData HDFS/HBase/Hive/Spark (lưu trữ và phân tích dữ liệu lớn) — (sheet Component_Detail_Design, ô B391:G394).
  12. Tầng Discovery and monitoring: Quản lý kết nối, giám sát trạng thái server/service/job và alias dịch vụ qua ArgoCD (ghi AgoCD), AWS CloudWatch, ShellScript, SSH — (sheet Component_Detail_Design, ô B395:G398).
- Quy chuẩn danh mục gói cài đặt (Installation Packages): Các gói phần mềm nền tảng cần cài đặt gồm ELK, Socket, S3 Connection, Logstash, Kibana, Logger phục vụ cho hạ tầng dịch vụ ghi log và truyền thông socket — (sheet Component_Detail_Design, ô B401:D407).

### hình của sheet Component_Detail_Design (1-6)
- Quy tắc phân tách trách nhiệm kiến trúc MVVM: View chỉ chứa cửa sổ/thành phần giao diện người dùng và gán dữ liệu qua ViewModel; ViewModel hoạt động như bể chứa đối tượng dữ liệu và thuộc tính ủy quyền xử lý sự kiện; Model chứa đối tượng dữ liệu chuyển thông tin giữa nghiệp vụ và ViewModel — (sheet Component_Detail_Design, hình Component_Detail_Design_01.png)
- Tiêu chuẩn cơ chế liên kết trong MVVM: View giao tiếp với ViewModel qua 2 cơ chế: Binding (từ ViewModel xuống View) và Commands (từ View lên ViewModel); các ViewModel trao đổi với nhau bằng Messages — (sheet Component_Detail_Design, hình Component_Detail_Design_01.png)
- Tiêu chuẩn phân cấp quản lý và phạm vi thiết kế dự án: Bắt buộc tuân theo 6 cấp lồng nhau từ lớn đến nhỏ: Chương trình -> Dự án -> Tác vụ -> Tiểu tác vụ -> Gói công việc -> Mức độ nỗ lực — (sheet Component_Detail_Design, hình Component_Detail_Design_02.png)
- Quy tắc ánh xạ phạm vi kỹ thuật theo cấp phân rã: Tác vụ ánh xạ với mô hình triển khai hệ thống (phần mềm/phân hệ lớn); Tiểu tác vụ ánh xạ với Packages lớn và luồng giữa chúng; Gói công việc ánh xạ với Package nhỏ; Mức độ nỗ lực ánh xạ với Modules — (sheet Component_Detail_Design, hình Component_Detail_Design_02.png)
- Quy trình phân rã yêu cầu phần mềm theo Agile: Đi từ User Need -> phân rã thành các Epic -> phân rã thành các User Story -> chi tiết hóa thành các Tasks và định nghĩa Acceptance Criteria (tiêu chí nghiệm thu rõ ràng "It's done when the user can...") — (sheet Component_Detail_Design, hình Component_Detail_Design_03.png)
- Tiêu chuẩn tích hợp qua trục dữ liệu: Mọi giao tiếp giữa phần mềm nghiệp vụ bên ngoài và Kho CSDL tập trung đều phải đi qua Trục tích hợp với các luồng số hiệu cụ thể (luồng 01 cho danh mục, luồng 02/03 cho nghiệp vụ) — (sheet Component_Detail_Design, hình Component_Detail_Design_04.png)
- Tiêu chuẩn phân rã công việc WBS: Cấu trúc WBS chia làm 2 phần: Work breakdown structure (gồm Project -> Phase or Deliverable -> Work package) và Activities (các hoạt động chi tiết thuộc từng gói công việc) — (sheet Component_Detail_Design, hình Component_Detail_Design_05.png)
- Quy trình phân tích 4 bước chuẩn hóa: Thiết kế phần mềm phải trải qua đầy đủ 4 bước tuần tự gồm Business Analysis -> Logic Analysis -> System Analysis -> UI/UX — (sheet Component_Detail_Design, hình Component_Detail_Design_06.png)

### hình của sheet Component_Detail_Design (7-12)
- Quy tắc phân rã kiến trúc đa tầng (Multi-layer Architecture Decomposition): Thiết kế phần mềm cần phân rã từ tầng tổng thể hạ tầng mạng (Network/WAS/WAF) -> gói chức năng nghiệp vụ cấp cao (Layer 01) -> luồng chức năng chi tiết (Layer 02) -> thành phần cộng tác chi tiết (Layer 03) -> kiến trúc thành phần kỹ thuật ứng dụng (Application Components) — `1. Layer 01 -> 2.3 Layer 02 -> 3.2 Layer 03 -> 4. Application Components` — (Hình 07).
- Quy chuẩn thiết kế luồng thanh toán QR và OTP 2 lớp: Luồng thanh toán yêu cầu tách biệt giữa client (Quét QR, Hóa đơn mua hàng, Nhập OTP, Xác nhận PIN, Thanh toán) và server (Đọc QR, Tạo OTP, Xác nhận OTP, Thanh toán hóa đơn, Giao tiếp ngân hàng) — `Quét QR -> Đọc QR Code; Ví khởi tạo mã OTP -> Nhập OTP -> Xác nhận OTP; Thanh toán hóa đơn mua hàng -> Giao tiếp với ngân hàng` — (Hình 07).
- Tiêu chuẩn cấu hình an ninh Spring Security 5 và OAuth2: Phải tách bạch giữa bộ cấu hình máy chủ cấp quyền `AuthenticationServerConfiguration`, máy chủ tài nguyên `ResourceServerConfiguration` và cấu hình bảo mật web `WebSecurityConfig` qua annotation `@Configuration` — `AuthenticationServerConfiguration`, `ResourceServerConfiguration`, `WebSecurityConfig` — (Hình 08).
- Quy trình nạp Bean xác thực người dùng trong Spring Security: `AppUserDetailService` và `AppPasswordEncoder` phải đăng ký thành bean với Spring trước khi được nạp vào `globalUserDetails()` của `WebSecurityConfig` — `(00) Đăng ký UserDetailService bean, (01) Đăng ký passwordEncoder bean -> (02) globalUserDetails ((02-01), (02-02))` — (Hình 08).
- Tiêu chuẩn lọc CORS và nạp thông tin tài khoản: Mọi yêu cầu đăng nhập đi qua `Spring Security 5` phải đi qua bộ lọc CORS `SimpleCORSFilter.doFilter` trước khi kích hoạt `AppUserDetailService.loadUserByUsername` — `(12) SimpleCORSFilter.doFilter -> (13) AppUserDetailService.loadUserByUsername` — (Hình 08).
- Đường ống xử lý đa phương tiện tự động hóa (Automated Multimedia Pipeline): Quy trình xử lý dữ liệu truyền thông phải qua 4 tầng tuần tự: (1) Thu thập & tiền xử lý -> (2) Trích xuất OCR nội bộ GPU & Google Vision Cloud -> (3) Tối ưu hóa dữ liệu sản phẩm -> (4) Sinh nội dung đa kênh đồng thời gồm Ảnh (SNS Image), Văn bản (Blog Content), Video (kết hợp hình ảnh và giọng đọc tự động Google/TypeCast) -> Đăng tải SNS — `1 Collect -> 2/3 OCR -> 4 Optimize -> 9.0-9.2 Images, 5 Blog, 7.0/6/7 Video -> 8 Post Conent to SNS` — (Hình 09).
- Chuẩn hóa Payload tài khoản người dùng qua REST API: Thông tin người dùng đồng bộ qua REST API bắt buộc mã hóa mật khẩu một chiều (SHA-256) và phân định rõ quyền hạn qua các cờ boolean (`customer`, `admin`, `manager`) — `password: ef797c81..., customer: true, admin: true, manager: false` — (Hình 10).
- Quy chuẩn kết nối tích hợp máy chủ ứng dụng và Active Directory: Tách bạch các dịch vụ REST nghiệp vụ thành từng endpoint độc lập chạy qua giao thức bảo mật HTTPS cổng 443 — `HTTPS: domain/rest/accounts/register, Port: 443, Method: Post, Rest & JSON` — (Hình 10).
- Quy tắc rẽ nhánh quyết định và xử lý lỗi vòng lặp: Khi gặp lỗi hoặc cảnh báo ngoại lệ, tiến trình phải hiển thị cảnh báo tương ứng và kích hoạt đường vòng lặp phản hồi (Loopback) quay trở lại bước khởi tạo để người dùng nhập/xử lý lại — `Decision (Yes/No) -> Cảnh báo lỗi đỏ -> Đường vòng lặp đỏ quay lại bước 2` — (Hình 11).
- Quy trình nghiệp vụ tuyển sinh và phân lớp học: Ứng viên mới phải trải qua kiểm tra đầu vào và cập nhật kết quả thi trước khi xếp lớp; học viên vãng lai được ghi nhận trực tiếp vào Quản lý học viên — `Khách hàng tiềm năng -> Xếp lịch làm bài test -> Cập nhật kết quả thi -> Xếp lớp; Học viên vãng lai -> Quản lý học viên` — (Hình 12).
- Quy trình mượn, trả và xử lý mất mát/bồi thường tài liệu: Khi trả tài liệu, hệ thống bắt buộc kiểm tra điều kiện bồi thường; nếu mất hoặc hỏng thì chuyển sang lập phiếu thanh toán/bồi thường trước khi kết thúc giao dịch trả — `Trả tài liệu -> Có phải bồi thường không? -> Sách có mất không? -> Lập phiếu thanh toán/ bồi thường` — (Hình 12).
- Tiêu chuẩn lưu trữ chứng từ và báo cáo quản lý đào tạo/thư viện: Mọi biến động tài sản/tài liệu phải phát sinh chứng từ tương ứng (Phiếu nhập kho, Phiếu mượn hồ sơ, Biên bản kiểm kê, Phiếu bán sách) và kết xuất đủ 8 loại báo cáo định kỳ — `Phiếu nhập kho, Phiếu mượn, Biên bản kiểm kê, Hóa đơn bán sách; 8 Báo cáo: nhập, xuất, tồn, kiểm kê, tiêu hủy, mượn, trả, quá hạn` — (Hình 12).

---

### hình của sheet Component_Detail_Design (13-18)
- Quy trình phối hợp liên phòng ban trong đào tạo (Cross-functional Training Workflow): Quy trình mở lớp học đòi hỏi sự tham gia đồng bộ của 4 bộ phận theo thứ tự: Marketing (khảo sát nhu cầu) -> Chuyên môn/Đào tạo (xây dựng chương trình) -> Marketing (quảng bá và chăm sóc khách hàng) -> Chuyên môn/Đào tạo (mở lớp và quản lý lớp) đồng thời phối hợp Thư viện (quản lý tài liệu học) và Kế toán (quản lý chi phí) -> Đánh giá cuối khóa — `Khảo sát thị trường -> Xây dựng chương trình -> Marketing quảng bá -> Chăm sóc khách hàng -> Mở lớp học -> Quản lý chi phí & Quản lý lớp học -> Bài kiểm tra cuối khoá` — (Hình 13).
- Tiêu chuẩn phân rã gói kiểm soát truy cập dựa trên vai trò (RBAC Package Standard): Gói phân quyền (`Quản lý phân quyền người dùng/ nhóm người dùng...`) bắt buộc phụ thuộc (`use`) vào 3 gói thành phần cơ sở: gói tài khoản (`Quản lý tài khoản`), gói nhóm (`Quản lý nhóm người dùng`) và gói danh mục chức năng (`Quản lý danh sách chức năng trên hệ thống`) — `Quản lý phân quyền... --use--> Quản lý tài khoản, Quản lý nhóm người dùng, Quản lý danh sách chức năng` — (Hình 14).
- Quy tắc tích hợp trung tâm của phân hệ Lớp học và Học viên: Phân hệ `G. Quản lý lớp học` đóng vai trò hạt nhân kết nối với Quản lý học viên (B), Quản lý giáo viên (C), Quản lý lịch dạy học (H), và Quản lý chi phí tài sản (L); trong khi Phân hệ `B. Quản lý học viên` liên kết trực tiếp với Tuyển sinh (F), Học phí (L.5) và Thư viện tài liệu (K.1) — `G liên kết B, C, H, L; B liên kết F, L.5, K.1` — (Hình 15).
- Tiêu chuẩn kiến trúc triển khai mạng sẵn sàng cao (High Availability Network Architecture): Mọi truy cập người dùng từ Internet/LAN/WAN bắt buộc đi qua tường lửa (FireWall) vào máy chủ cân bằng tải (Proxy/Loadbalancing); hệ thống phân tách độc lập máy chủ đệm (`Cache Server`), máy chủ truyền tệp (`FTP Server`), máy chủ thư mục xác thực (`AD Server`) và cụm Web Server đa nút kết nối cơ sở dữ liệu đồng bộ — `User -> FireWall -> Proxy Server (Loadbalancing) -> Web Server (1, 2, 3) + Cache Server + FTP Server + AD Server -> DB Server (Replication)` — (Hình 16).
- Quy chuẩn thiết kế trung tâm dữ liệu doanh nghiệp đa phân vùng (Multi-tier Enterprise Data Center Standard): Hạ tầng phải chia tách nghiêm ngặt thành 5 tầng bảo mật: (1) Tầng người dùng nội bộ/ngoài nước -> (2) Tầng biên mạng DMZ (Firewall, Cân bằng tải phần cứng, Proxy) -> (3) Tầng máy chủ ứng dụng (Cụm App Server, Staging Server, ETL Server, Phần mềm nghiệp vụ khác) -> (4) Tầng cơ sở dữ liệu (Cụm máy chủ CSDL qua Switch mạng nội bộ) -> (5) Tầng mạng lưu trữ chuyên dụng SAN qua SAN Switch — `User -> DMZ (LB/Proxy) -> App Cluster & ETL -> DB Cluster -> SAN Switches -> SAN Storage` — (Hình 17).
- Tiêu chuẩn phân nhánh luồng giao diện người dùng (UI Screen Flow State Handling): Thiết kế luồng màn hình ứng dụng tương tác bắt buộc phân định rõ 2 nhánh kết quả riêng biệt: luồng xử lý thất bại (`Fail flow` - mũi tên đỏ dẫn tới trang lỗi và log) và luồng xử lý thành công (`Success flow` - mũi tên xanh lá dẫn tới màn hình xuất bản); đồng thời hỗ trợ đầy đủ 3 tỉ lệ hiển thị chuẩn: `1:1`, `16:9`, `9:16` — `Generating State -> Fail flow (mũi tên đỏ) / Success flow (mũi tên xanh lá); Aspect Ratios: 1:1, 16:9, 9:16` — (Hình 18).

---

### hình của sheet Component_Detail_Design (19-21)
- Quy tắc truy vết từ ngữ cảnh đến yêu cầu phần mềm: Yêu cầu chức năng phải được phân rã có nguồn gốc từ Context -> Stakeholder -> Need -> Solution -> User story — `Context -> Stakeholder 1 -> Need 1 -> Solution1 -> User story1` — (Hình 19).
- Tiêu chuẩn năng lực kiến trúc sư phần mềm: Software Architect bao quát 8 miền tri thức trọng tâm: Architectural Pattern, Important Skills, Operational Knowledge, Design Principal, Tools, API and Integration, Data and Analytics, Security — `Software Architect (02-09)` — (Hình 19).
- Quy trình phân rã chức năng nghiệp vụ (Function Tree): Cấu trúc menu/chức năng hệ thống phân cấp từ Hệ thống -> Phân hệ lớn (Quản trị hệ thống) -> Phân nhóm chức năng (Tài khoản, Người dùng, Nhóm) -> Màn hình danh sách/tra cứu -> Các hành động chi tiết (Xem chi tiết, Thêm, Sửa, Xóa) — `Hệ thống .... -> Quản trị hệ thống -> Quản lý ... -> Danh sách ... -> Thêm/Sửa/Xóa` — (Hình 20).
- Quy tắc thiết kế điều hướng màn hình: Từ màn hình danh sách (Search/List) mới điều hướng tới màn hình chi tiết, màn hình sửa, màn hình thêm hoặc hành động xóa — `Danh sách người dùng (tìm kiếm và xem kết quả tìm kiếm) -> Xem chi tiết... / Thêm/sửa... / Xoá...` — (Hình 20).
- Quy tắc kế thừa Actor trong UML Use Case: `Admin` và `CXO` kế thừa vai trò người dùng chung `User` qua quan hệ generalization/extends — `Admin Extends User`, `CXO Extends User` — (Hình 21).
- Quy tắc phân quyền vai trò (Role-based Authorization): `Admin` có toàn quyền CRUD (Tạo, Sửa, Xóa, Xem) đối với Nhóm và Thành viên nhóm; `CXO` chỉ có quyền Tạo, Xóa nhóm, Xem và Thêm thành viên, không được phép Sửa nhóm hoặc Xóa thành viên khỏi nhóm — (Hình 21).
- Tiêu chuẩn quan hệ phụ thuộc Use Case: Các thao tác nghiệp vụ nhóm và thành viên đều sử dụng (Use/Include) Use Case tra cứu danh sách làm điểm bắt đầu, và yêu cầu đăng nhập trước — `Xem danh sách các nhóm... -Use-> L1-QuanLyTaiKhoan : Đăng nhập (Login)` — (Hình 21).

---

## Biểu mẫu, cột, trường, ID

### sheet Component_Detail_Design phần 1/1
Bảng phân tích cấu trúc các trường và cột trong sheet `Component_Detail_Design`:

### 1. Bảng 5.a: Công nghệ sử dụng trên mỗi layers (Dòng 366 đến dòng 398)

| Tên cột | Tiêu đề cột | Kiểu dữ liệu | Dropdown / Ràng buộc | Ví dụ giá trị thực tế | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Cột B | `No` | Số phân cấp (Text/Float) | Không có | `1.0`, `2.0`, ..., `12.0` | Số thứ tự định danh cho 12 tầng kiến trúc công nghệ |
| Cột C | `Layer` | Văn bản (Text) | Không có | `Load balancer`, `WAS`, `Hot Articles` | Tên của tầng kiến trúc kỹ thuật trong hệ thống |
| Cột D | `Description` | Văn bản mô tả (Text) | Không có | `Build web application`, `Oauth2 for login...` | Mô tả chức năng và trách nhiệm kỹ thuật của tầng |
| Cột E | `Technical/ Framework/ Device` | Văn bản danh mục (Text) | Không có | `F5`, `Rabbit MQ`, `Oracle`, `Redis` | Tên công nghệ, framework, thư viện hoặc thiết bị áp dụng |
| Cột G | `Explain` | Văn bản giải thích (Text) | Không có | `Hardware device for load-balancing` | Thuyết minh cách thức triển khai hoặc mục đích kỹ thuật |
| Cột I | `Description` | Văn bản chi tiết (Text) | Không có | `Using public and private key to generate and verify Tokent` | Mô tả chi tiết kỹ thuật bảo mật ở mức sâu |
| Cột K | `Best practice` | Văn bản tiêu chuẩn (Text) | Không có | `Salt password` | Thực hành tiêu chuẩn tốt nhất bắt buộc tuân thủ |

### 2. Bảng 5.b: Các gói cần cài đặt (Dòng 401 đến dòng 407)

| Tên cột | Tiêu đề cột | Kiểu dữ liệu | Dropdown / Ràng buộc | Ví dụ giá trị thực tế | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Cột B | `No` | Số phân cấp (Text/Float) | Không có | `1.0`, `2.0`, ..., `6.0` | Số thứ tự gói phần mềm cần cài đặt |
| Cột C | `Service/ Function - No` | Văn bản (Text) | Không có | `Logger` | Tên chức năng/dịch vụ áp dụng gói cài đặt |
| Cột D | `Gói gần cài đặt` | Văn bản (Text) | Không có | `ELK`, `Socket`, `S3 Connection`, `Logstash` | Tên gói/thư viện/hạ tầng cụ thể cần thiết lập |
| Cột E | `Mô tả/ Hướng dẫn/ File cài đặt` | Văn bản (Text) | Không có | *(ô trống)* | Chỉ dẫn cài đặt, đường dẫn file hướng dẫn hoặc script cài đặt |

- **ID**:
  - Mã định danh tầng công nghệ: từ `1.0` đến `12.0` (Bảng 5.a).
  - Mã định danh gói cài đặt: từ `1.0` đến `6.0` (Bảng 5.b).
- **Dropdown / Validation**: Không có thiết lập Data Validation cứng trong sheet.

### hình của sheet Component_Detail_Design (1-6)
- **Mẫu cấu trúc User Story và Tiêu chuẩn hoàn thành (Acceptance Criteria Template)**:
  - Cấu trúc User Story: `As a <role>, I want <action/feature> so that <benefit/value>`
  - Cấu trúc Acceptance Criteria: `It's done when the user can: 1. ... 2. ... 3. ... etc`
  - Ví dụ giá trị thực:
    - User Story: `As a customer, I want to view their gift wish list so that I can buy items from it`
    - Tasks: `Create wish list page`, `Add 'See wish list' link to home page`
    - Acceptance Criteria: `1. See & click link to wish list from home page`, `2. See, click & add to basket individual wish list items of different family members. 3. .... etc`
- **Mã định danh luồng tích hợp (ID)**:
  - Luồng `01`: Đồng bộ danh mục từ `Danh mục dùng chung` qua `Trục tích hợp` vào `Quản lý danh mục` thuộc `Kho cơ sở dữ liệu`.
  - Luồng `02`: Tích hợp dữ liệu hai chiều giữa `Phần mềm nghiệp vụ 01` và `Kho cơ sở dữ liệu` (Nghiệp vụ 01) qua `Trục tích hợp`.
  - Luồng `03`: Tích hợp dữ liệu hai chiều giữa `Phần mềm nghiệp vụ N` và `Kho cơ sở dữ liệu` (Nghiệp vụ N) qua `Trục tích hợp`.

### hình của sheet Component_Detail_Design (7-12)
- **Cấu trúc trường Payload JSON tài khoản (`User Account Object`)** (Hình 10):
  - `customerId`: Kiểu số nguyên, ID duy nhất của khách hàng/người dùng.
  - `fullName`: Kiểu chuỗi, họ tên đầy đủ.
  - `address`: Kiểu chuỗi, địa chỉ người dùng.
  - `phone`: Kiểu chuỗi, số điện thoại.
  - `image`: Kiểu chuỗi/null, URL ảnh đại diện.
  - `userName`: Kiểu chuỗi, tên đăng nhập tài khoản.
  - `password`: Kiểu chuỗi mã băm SHA-256 (64 ký tự).
  - `customer`: Kiểu boolean (`true`/`false`), quyền khách hàng.
  - `admin`: Kiểu boolean (`true`/`false`), quyền quản trị viên.
  - `manager`: Kiểu boolean (`true`/`false`), quyền cán bộ quản lý.
- **Danh sách Endpoint REST API tích hợp với AD Server** (Hình 10):
  - `domain/rest/accounts/register` (Method: POST, Port: 443, Định dạng: REST & JSON) — Đăng ký tài khoản.
  - Service Cập nhật thông tin tài khoản.
  - Service Đổi mật khẩu tài khoản.
  - Service Xoá tài khoản.
  - Service tìm kiếm tài khoản (tìm kiếm nhanh).
  - Service tìm kiếm tài khoản theo các thông tin chi tiết.
- **Danh mục chứng từ / biểu mẫu nghiệp vụ quản lý đào tạo & thư viện** (Hình 12):
  - `Phiếu nhập kho`
  - `Phiếu mượn hồ sơ/ xuất kho mượn`
  - `Biên bản kiểm kê tài liệu`
  - `Phiếu/ hoá đơn bán sách`
  - `Phiếu thanh toán/ bồi thường`
  - `Lớp dự kiến mở` (hồ sơ thông tin mở lớp)
- **Hệ thống 8 biểu mẫu báo cáo thống kê định kỳ** (Hình 12):
  1. `Báo cáo nhập`
  2. `Báo cáo Xuất`
  3. `Báo cáo Tồn`
  4. `Báo cáo kiểm kê`
  5. `Báo cáo tiêu huỷ/ xử lý sau kiểm kê`
  6. `Báo cáo mượn`
  7. `Báo cáo trả`
  8. `Báo cáo quá hạn trả`
- **Mã nhận diện các bước tiến trình trong sơ đồ kỹ thuật**:
  - Hình 07: `1. Layer 01`, `2.3 Layer 02`, `3.2 Layer 03`, `4. Application Components`.
  - Hình 08: Vòng tròn đánh số bước cấu hình từ `(00)` đến `(13)`.
  - Hình 09: Đánh số bước đường ống xử lý: `1`, `2`, `3`, `4`, `5`, `6`, `7`, `7.0`, `8`, `9.0`, `9.1`, `9.2`.
  - Hình 11: Đánh số nút chức năng: `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`.

---

### hình của sheet Component_Detail_Design (13-18)
- **Danh mục mã nhận diện phân hệ nghiệp vụ đào tạo và thư viện (Phân hệ A đến L)** (Hình 15):
  - Phân hệ `A. Đăng nhập hệ thống` (chức năng `A5. Cập nhật thông tin cá nhân`).
  - Phân hệ `B. Quản lý học viên` (các chức năng: `B.1 QL DS học viên`, `B.2 Bảo lưu học viên`, `B.3 Chuyển đổi trạng thái học viên`, `B.4 Xếp lớp cho học viên`, `B.5 Lịch sử/quá trình học`, `B.6 Xem đánh giá của học viên`).
  - Phân hệ `C. Quản lý giáo viên - trợ giảng` (các chức năng: `C.1 QL DS giáo viên, trợ giảng`, `C.2 Xem trạng thái giáo viên, trợ giảng`, `C.3 Xếp lớp cho giáo viên, trợ giảng`, `C.4 Lịch dạy của giáo viên/ trợ giảng`, `C.5 Đánh giá của giáo viên, trợ giảng`).
  - Phân hệ `D. Quản lý chương trình học` (các chức năng: `D.1 QL Danh sách chương trình học`, `D.2 QL Danh sách các lớp theo chương trình học`, `D.3 QL Danh sách nội dung, tài liệu đào tạo`).
  - Phân hệ `E. Quản lý chương trình marketing/ khuyến mại` (`Danh sách...`, `Thêm mới`, `Sửa`, `Xóa`, `Phiếu/ mã giảm giá theo chương trình marketing`).
  - Phân hệ `F. Đăng ký học` (các chức năng: `F.1 Danh sách đăng ký học/ học viên tiềm năng`, `F.4 Xếp lớp`, `Cập nhật thông tin tư vấn`, `Tổ chức kiểm tra đánh giá`).
  - Phân hệ `G. Quản lý lớp học` (các chức năng: `G. QL danh sách lớp học`, cụm `G.6 Thông tin chi tiết lớp học` gồm `G.6.1` đến `G.6.7`).
  - Phân hệ `H. Quản lý lịch dạy và học` (các chức năng: `H.1 QL lịch dạy cho giáo viên`, `H.2 QL lịch học cho học viên`, `H.3 QL lịch dạy cho trợ giảng`).
  - Phân hệ `I. Quản lý tài liệu, sách tham khảo cho các lớp` (các chức năng: `I.1 QL DS tài liệu, sách tham khảo cho các lớp`, `I.2 Tải tài liệu đào tạo`, `I.3 Gửi tài liệu cho giáo viên, trợ giảng`).
  - Phân hệ `J. Quản lý kho tài liệu, sách tham khảo` (các chức năng: `J.1 Nhập nguồn tài liệu`, `J.2 Xuất kho`, `J.3 Kiểm kê`).
  - Phân hệ `K. Quản lý thư viện tài liệu` (các chức năng: `K.1 Quản lí độc giả`, `K.2 Quản lí kho sách`, `K.3 Tra cứu tài liệu`, `K.4 Đăng kí mượn tài liệu`, `K.5 Trả tài liệu`, `K.6 Đăng kí gia hạn mượn tài liệu`, `K.7 Quản lí thống kê`).
  - Phân hệ `L. Quản lý chi phí` (các chức năng: `L.1. Phân loại tài sản`, `L.2. Quản lý tài sản`, `L.3. Quản lý danh sách phòng học`, `L.4. Quản lý tài sản lớp học`, `L.5. Quản lý học phí thu được`, `L.6. Quản lý chi phí giảng viên`, `L.7. Tính toán chi phí`).
- **Danh mục phòng ban nghiệp vụ tham gia quy trình** (Hình 13):
  - `Phòng Marketing`
  - `Phòng Chuyên môn/ Đào tạo`
  - `Thư viện`
  - `Kế toán`
- **Các thành phần hạ tầng mạng và máy chủ** (Hình 16 & 17):
  - `User`, `Internet/ LAN/ WAN`, `FireWall`, `Proxy Server (Loadbalancing)`, `AD Server`, `Cache Server`, `Web Server 1`, `Web Server 2`, `Web Server 3`, `FTP Server`, `DB Server`.
  - `Thiết bị cân bằng tải`, `Proxy`, `Cụm máy chủ Ứng dụng`, `Staging Servers`, `Máy chủ đồng bộ số liệu / ETL Server`, `Máy chủ CSDL`, `SAN Switch`, `SAN`.
- **Thông số cấu hình tỉ lệ màn hình / khung ảnh** (Hình 18):
  - Tỉ lệ `1:1`
  - Tỉ lệ `16:9`
  - Tỉ lệ `9:16`

---

### hình của sheet Component_Detail_Design (19-21)
- **Mã định danh Use Case cấp liên hệ**:
  - `L1-QuanLyTaiKhoan : Đăng nhập (Login)` (Mã tiền tố L1-QuanLyTaiKhoan)
  - `L1-QuanLyTaiKhoan : Xem danh sách người dùng` (Mã tiền tố L1-QuanLyTaiKhoan)
- **Các nhóm tri thức Software Architect (ID từ 02 đến 09)**:
  - `02. Architectural Pattern and Characteristics`
  - `03. Important Skills`
  - `04. Operational Knowledge`
  - `05. Design Principal and Pattern`
  - `06. Tools`
  - `07. API and Integration`
  - `08. Data and Analytics`
  - `09. Security`
- **Các đối tượng / thực thể nghiệp vụ rút ra từ sơ đồ**:
  - Thực thể `Người dùng` (Tài khoản, Thông tin người dùng, Danh sách người dùng, Nhóm người dùng gán vào).
  - Thực thể `Nhóm người dùng` (Tên nhóm, Danh sách nhóm, Danh sách người dùng thuộc nhóm).
  - Các trường dữ liệu ngụ ý trong thông tin người dùng và nhóm: Tìm kiếm, Tiêu chí tìm kiếm, Tài khoản, Nhóm gán vào.

---

## Liên kết

### sheet Component_Detail_Design phần 1/1
- **Liên kết với sheet `DauMucTaiLieuCanLam` (T03-c003)**:
  - Sheet `Component_Detail_Design` khớp chính xác với Hạng mục 1.0 trong danh mục tài liệu cần làm (`DauMucTaiLieuCanLam!A4:C20`), bao gồm đủ 5 nhóm đề mục được phê duyệt (`Yes`).
- **Liên kết với các hình ảnh sơ đồ kiến trúc và mockup (phần h002 đến h005)**:
  - Sheet có 19 hình nhúng bố trí xen kẽ tại các khoảng trống lớn giữa các khối chữ:
    - Vùng dòng 11 đến 55: Hình ảnh sơ đồ luồng nghiệp vụ (`Business Flow Diagram`) — phân tích tại `h002.md`.
    - Vùng dòng 72 đến 93: Hình ảnh luồng màn hình làm việc của người dùng — phân tích tại `h003.md`.
    - Vùng dòng 94 đến 135: Hình ảnh Wire Frame (giao diện Home page, Detail article page) — phân tích tại `h003.md`.
    - Vùng dòng 136 đến 219: Hình ảnh User-Story Map và Use-Case Diagram — phân tích tại `h004.md`.
    - Vùng dòng 220 đến 363: Hình ảnh Component Diagram, System/Deployment Diagram, System Architect và Software Architect Detail Design — phân tích tại `h004.md` và `h005.md`.
- **Liên kết với các sheet thiết kế chi tiết tiếp theo trong workbook**:
  - Sheet `Function_RTM`: Ma trận truy vết các yêu cầu nghiệp vụ (B4:B10) và yêu cầu chức năng (B57:B70) sang các hàm/chức năng cụ thể.
  - Sheet `Functions_Services_Detail_Desig`: Đi sâu vào đặc tả chi tiết giao diện màn hình Trang chủ, màn hình Chi tiết bài viết và dịch vụ Like/Unlike đã được phác thảo tại các mục B59, B60 của sheet này.

### hình của sheet Component_Detail_Design (1-6)
- Liên kết với sheet `DauMucTaiLieuCanLam`: Hình `Component_Detail_Design_04.png` trùng khớp hoàn toàn về nội dung và cấu trúc với hình `DauMucTaiLieuCanLam_03.png`, thể hiện kiến trúc tích hợp qua Trục tích hợp giữa Kho CSDL trung tâm và các ứng dụng vệ tinh.
- Liên kết giữa quy trình phân tích và thiết kế chi tiết: Quy trình 4 bước (`Business Analysis` -> `Logic Analysis` -> `System Analysis` -> `UI/UX` ở hình 06) liên kết chặt chẽ với việc chuyển hóa yêu cầu người dùng (`User Need` -> `Epic` -> `User Story` ở hình 03) và hiện thực hóa thành kiến trúc component giao diện MVVM ở hình 01.
- Liên kết giữa quản lý phạm vi và phân rã kỹ thuật: Mô hình 6 tầng lồng nhau ở hình 02 gắn kết phân cấp quản lý dự án (Chương trình, Dự án, Gói công việc tương đồng với mô hình WBS ở hình 05) với cấu trúc phân rã phần mềm (Packages lớn, Package nhỏ, Modules).

### hình của sheet Component_Detail_Design (7-12)
- Liên kết với sheet `Component_Detail_Design` trong mẫu `SRS_FDD_Template-v3.0.xlsx`: Cung cấp các mẫu hình minh họa cho các phần kiến trúc phần mềm, bao gồm sơ đồ phân rã đa tầng (Layer Decomposition), sơ đồ lớp bảo mật (Class Diagram Security), đường ống dữ liệu (Data Pipeline), tích hợp REST API và sơ đồ quy trình nghiệp vụ tổng thể (Business Process Flowchart).
- Liên kết với phần thiết kế kiến trúc bảo mật & xác thực: Hình 08 liên kết trực tiếp với các module xác thực tài khoản OAuth2, Spring Security 5, quản lý phân quyền và tích hợp Microservice `userManager`.
- Liên kết với phần thiết kế tích hợp hệ thống ngoại vi: Hình 10 mô tả chi tiết giao thức REST API HTTPS kết nối giữa cổng thông tin điện tử (`ECMS Web Server`) và máy chủ thư mục người dùng tập trung (`AD Server`).
- Liên kết với phần quy trình quản lý trung tâm đào tạo và thư viện: Hình 12 liên kết trực tiếp với các phân hệ nghiệp vụ quản lý học viên, quản lý lớp học, quản lý kho sách, phân hệ kế toán thanh toán/bồi thường và phân hệ báo cáo thống kê.

---

### hình của sheet Component_Detail_Design (13-18)
- Liên kết với sheet `Component_Detail_Design` trong mẫu `SRS_FDD_Template-v3.0.xlsx`: Cung cấp các hình minh họa mẫu chuẩn cho quy trình nghiệp vụ BPMN đa làn bơi (Hình 13), kiến trúc gói phân quyền RBAC (Hình 14), sơ đồ gói chức năng phân hệ đào tạo - thư viện (Hình 15), kiến trúc hạ tầng vật lý Web/DB/Cache/FTP (Hình 16), thiết kế trung tâm dữ liệu doanh nghiệp SAN/ETL (Hình 17) và bản đồ luồng màn hình UI wireframe (Hình 18).
- Liên kết với các phân hệ nghiệp vụ đào tạo và thư viện (Hình 13 & Hình 15): Tương ứng trực tiếp với quy trình tổng thể ở Hình 12 (thuộc phần T03-h003), chi tiết hóa việc phân tách trách nhiệm giữa Marketing, Đào tạo, Kế toán và Thư viện.
- Liên kết với phần quản lý tài khoản và an ninh bảo mật: Hình 14 chi tiết hóa cơ chế phân quyền RBAC liên kết với module quản lý người dùng ở Hình 08, 10 (T03-h003) và Hình 20, 21 (T03-h005).
- Liên kết với phần hạ tầng và trung tâm dữ liệu: Hình 16 và 17 cung cấp hai góc nhìn bổ trợ cho nhau: Hình 16 theo mô hình phân tầng dịch vụ web hiện đại (Loadbalancer, Cache Server, FTP, AD, DB Replication); Hình 17 theo mô hình trung tâm dữ liệu xí nghiệp truyền thống bảo mật cao (phân vùng mạng DMZ, mạng lưu trữ SAN, máy chủ ETL).

---

### hình của sheet Component_Detail_Design (19-21)
- Liên kết với phân hệ quản lý tài khoản: Các Use Case trong Hình 21 trực tiếp liên kết tới phân hệ tài khoản qua mã Use Case `L1-QuanLyTaiKhoan : Đăng nhập (Login)` và `L1-QuanLyTaiKhoan : Xem danh sách người dùng` thuộc sheet/tài liệu đặc tả cấp L1 của tài khoản.
- Liên kết giữa Functional Decomposition Tree (Hình 20) và Use Case Diagram (Hình 21): Các chức năng cấp lá ở Hình 20 (`Thêm nhóm`, `Sửa nhóm`, `Xoá nhóm`, `Xem danh sách nhóm`, `Thêm người dùng vào nhóm`, `Xoá người dùng khỏi nhóm`) ánh xạ 1-1 sang các Use Case tương ứng trong Hình 21.
- Liên kết giữa Context/Stakeholder Need và Architecture/User Story (Hình 19): Thể hiện chuỗi truy vết từ yêu cầu kinh doanh của Stakeholder sang quyết định kiến trúc và User Story trong tài liệu SRS/FDD.

---

## Chỗ chưa rõ

### sheet Component_Detail_Design phần 1/1
- **Chỗ không xem được hình**: Trong file văn bản c004.md không đính kèm ảnh; 19 hình nhúng (sơ đồ kiến trúc, luồng nghiệp vụ, mockup wireframe) được lưu trữ trong thư mục `anh/` và được giao phân tích độc lập tại các file kết quả từ `h002.md` đến `h005.md`.
- **Chỗ chưa kiểm chứng**:
  - Các lỗi chính tả và định dạng kỹ thuật trong tài liệu gốc:
    - Ô D401 ghi *"Gói gần cài đặt"*: Lỗi chính tả của từ "Gói cần cài đặt".
    - Các ô E374, E380, E381 ghi *"Flash and/ or FastAPI"*, *"Flash Framework - Security"*, *"Flash/ Fast API for Oauth 2"*: Nhiều khả năng tác giả viết nhầm framework `Flask` của Python thành `Flash`.
    - Ô E376 ghi *"Sorl"* (thay vì Apache `Solr`), ô E377 ghi *"Lucense Search"* (thay vì Apache `Lucene`).
    - Ô I380 ghi *"Tokent"* (thay vì `Token`).
    - Ô C387 ghi *"Log Analize"* (thay vì `Log Analyze` hoặc `Log Analysis`), ô D387 ghi *"attach"* (thay vì `attack` trong ngữ cảnh phân tích nguy cơ tấn công).
    - Ô E395 ghi *"AgoCD"* (thay vì `ArgoCD` trong ngữ cảnh Discovery và monitoring / GitOps).
    - Ô E397 ghi *"SchellScript"* (thay vì `ShellScript`).
    - Ô B66 ghi *"It must content at least"* (thay vì `contain`).
    - Ô A137 và B137 ghi `(i). Component Diagram` nằm dưới mục `c. User-Story Map / Use-Case Diagram`: Chưa kiểm chứng được đây là sơ suất đánh số mục của template hay dụng ý đặt Component Diagram trước khi lựa chọn User-Story Map / Use-Case Diagram (trong khi mục 4.a ở ô A221 lại xuất hiện thêm một mục `Component Diagram` nữa).
  - Về bảng 5.b (`Các gói cần cài đặt`): Chỉ có dòng 1.0 (ô C402) ghi tên service/function là `Logger`, các dòng từ 2.0 đến 6.0 bỏ trống cột C; chưa kiểm chứng các gói `Socket`, `S3 Connection`, `Logstash`, `Kibana`, `Logger` thuộc về service cụ thể nào hay là các gói dùng chung cho toàn bộ hạ tầng.
  - Vùng dữ liệu trải dài tới cột CO và hàng 407 (`A1:CO407`) với 220 ô gộp (merged cells), chủ yếu là không gian để đặt 19 hình vẽ sơ đồ thiết kế; số lượng ô có chứa giá trị chữ thực tế chỉ có 169 ô.

### hình của sheet Component_Detail_Design (1-6)
- Đã xem và đọc được toàn bộ 6/6 ảnh (`Component_Detail_Design_01.png` đến `Component_Detail_Design_06.png`), không có hình nào không xem được.
- Tại hình `Component_Detail_Design_01.png`: Tài liệu có lỗi chính tả nguyên văn: "cớ chế Data Biding" (thay vì "cơ chế Data Binding") và "chuyền thông tin... gắn kết nên View" (thay vì "truyền thông tin... gắn kết lên View") - giữ nguyên theo tài liệu gốc.
- Tại hình `Component_Detail_Design_03.png`: Nhánh Epic bên trái không ghi chi tiết câu chữ nội dung của Epic và 3 User stories con (chỉ có nhãn khối `Epic`, `User story`, `Tasks`, `Acceptance criteria`).
- Tại hình `Component_Detail_Design_05.png`: Các khối `Activities` ở tầng dưới cùng chỉ là các khối màu be rỗng, không có text chi tiết danh sách hoạt động cụ thể.

### hình của sheet Component_Detail_Design (7-12)
- Đã mở và xem rõ ràng cả 6 file ảnh: `Component_Detail_Design_07.png`, `Component_Detail_Design_08.png`, `Component_Detail_Design_09.png`, `Component_Detail_Design_10.png`, `Component_Detail_Design_11.png`, `Component_Detail_Design_12.png`.
- Các điểm lưu ý về chất lượng ảnh và lỗi chính tả nguyên văn từ tài liệu gốc:
  - **Hình 11 (`Component_Detail_Design_11.png`)**: Ảnh có định dạng toàn cảnh nằm ngang quá rộng nhưng độ phân giải hiển thị thực tế thấp, làm cho toàn bộ văn bản trong các khối bo tròn và nhãn cạnh bị mờ/vỡ hạt, không thể đọc chính xác 100% nội dung chữ (chỉ nhận diện được cấu trúc luồng, màu sắc các khối, các số đánh dấu 1-9, khối hình thoi quyết định màu vàng và đường vòng lặp màu đỏ).
  - **Hình 09 (`Component_Detail_Design_09.png`)**: Từ `Content` trong nhãn bước 8 bị viết sai chính tả nguyên văn thành `Conent` (`Post Conent to SNS`).
  - **Hình 10 (`Component_Detail_Design_10.png`)**: Giá trị trường `address` trong đoạn mã JSON mẫu bị lỗi mã hóa font UTF-8 (mojibake) nguyên văn thành `"HÃ  N\u00e1\u00bb\u2122i"` (nghĩa gốc là "Hà Nội").
  - **Hình 12 (`Component_Detail_Design_12.png`)**: Từ `khảo sát` ở khối trên cùng bên trái bị viết sai chính tả nguyên văn thành `khoá sát` (`Marketing khoá sát thị trường...`).
  - Các hình 07, 08, 09, 10, 11, 12 là các hình ảnh ví dụ mẫu (sample templates) được gom từ nhiều dự án khác nhau vào sheet template, nên ngữ cảnh nghiệp vụ giữa các hình có tính chất độc lập (Hình 07 về thanh toán/mua bán, Hình 08 về Spring Security, Hình 09 về truyền thông SNS, Hình 10 về ECMS/AD Server, Hình 12 về Đào tạo và Thư viện).

### hình của sheet Component_Detail_Design (13-18)
- Đã mở và xem rõ ràng cả 6 file ảnh: `Component_Detail_Design_13.png`, `Component_Detail_Design_14.png`, `Component_Detail_Design_15.png`, `Component_Detail_Design_16.png`, `Component_Detail_Design_17.png`, `Component_Detail_Design_18.png`.
- Các điểm lưu ý về chi tiết ảnh và tính hoàn chỉnh từ bản vẽ gốc:
  - **Hình 17 (`Component_Detail_Design_17.png`)**: Tại hai khối máy chủ ở góc trên bên phải, nhãn văn bản gốc ghi `Máy chủ PM [     ]` và `Máy chủ PM [     ]` có phần tên phần mềm cụ thể để trống/che mờ trong khung chữ nhật.
  - **Hình 18 (`Component_Detail_Design_18.png`)**: Bảng chỉ mục màu vàng ở góc bên trái và các dòng chữ nhỏ chi tiết bên trong các thẻ giao diện màn hình con (UI mockups) có kích thước chữ quá nhỏ (microscopic text) trên ảnh chụp màn hình tổng thể, chỉ đọc rõ các tiêu đề luồng, tên modal chính, các nhãn điều hướng (`Fail flow`, `Success flow`, `Input Prompt`, `Select Draft`, `Exceed Limit!`, `1:1`, `16:9`, `9:16`) và cấu trúc luồng người dùng.
  - **Hình 15 (`Component_Detail_Design_15.png`)**: Tại khối phân hệ `H. Quản lý lịch dạy và học`, có hình mờ logo biểu tượng chìm mang chữ `Microsoft Excel Worksheet` đè lên một phần sơ đồ do xuất bản từ tệp bảng tính gốc.

### hình của sheet Component_Detail_Design (19-21)
- Đã mở và xem rõ ràng toàn bộ 3 ảnh: `Component_Detail_Design_19.png`, `Component_Detail_Design_20.png`, `Component_Detail_Design_21.png`.
- Các điểm lỗi chính tả hoặc thiếu sót nguyên văn từ ảnh gốc:
  - Hình 19: Nhánh 01 không xuất hiện trên sơ đồ (chỉ có từ 02 đến 09); từ `Hadoop` bị viết sai chính tả thành `Handoop` (`Spark Handoop Hive`).
  - Hình 20: Từ `thông tin` bị viết sai chính tả thành `thôgn tin` ở 2 vị trí (`Sửa thôgn tin người dùng`, `Sửa thôgn tin nhóm người dùng`); nhãn `Danh sách nhóm người dùng tìm kiếm và xem kết quả tìm kiếm)` bị thiếu dấu mở ngoặc đơn trước chữ `tìm kiếm`.
  - Hình 21: Mũi tên từ `Admin` và `CXO` tới các Use Case được vẽ bằng mũi tên nhọn một chiều thay vì đường thẳng không mũi tên theo chuẩn UML thông thường, và quan hệ giữa các Use Case dùng nhãn `-Use-` thay vì stereotype chuẩn UML `<<include>>` hoặc `<<extend>>`.
