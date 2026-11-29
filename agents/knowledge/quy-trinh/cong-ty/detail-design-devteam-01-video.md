---
id: Design:cong-ty-video-detail-design-devteam-01
kind: Design
title: Thiết kế sơ bộ và thiết kế chi tiết cho DevTeam (buổi 01, video đào tạo)
owner_role: lead
keywords: detail design, thiết kế sơ bộ, thiết kế chi tiết, cmmi level 3, dar, microservice, bảo mật, cân bằng tải, sao lưu
summary: Nội dung buổi 01 đào tạo Detail Design cho DevTeam từ phụ đề tự động, gồm thiết kế sơ bộ, thiết kế chi tiết sơ lược, đối chiếu slide v3.5 và hỏi đáp kỹ thuật.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Thiết kế sơ bộ và thiết kế chi tiết cho DevTeam (buổi 01, video đào tạo)

> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

## 1. Chủ đề và đối tượng
- **Chủ đề:** Lập tài liệu thiết kế ở hai mức — thiết kế sơ bộ (dự toán, đấu thầu) và thiết kế chi tiết (triển khai sau chọn nhà thầu), kèm hỏi đáp kỹ thuật kiến trúc `[0:03]–[2:48]`.
- **Đối tượng:** DevTeam, BA, SA, QA/Tester tham gia thiết kế và triển khai hệ thống `[0:03]`, `[4:05]`, `[55:26]`.
- **Phạm vi:** Chuỗi đào tạo gồm 2 buổi; buổi 01 tập trung thiết kế sơ bộ và đi sơ lược thiết kế chi tiết; buổi 02 đi sâu thiết kế chi tiết `[2:48]`, `[40:13]`.

## 2. Các phần của video kèm mốc thời gian bắt đầu
1. `[0:03]` Bối cảnh đấu thầu, hai mức thiết kế, vai trò tư vấn giám sát.
2. `[3:31]` Phương pháp luận CMMI Level 3, quản lý yêu cầu, phiên bản và Change Request (CR).
3. `[7:28]` Các hạng mục Thiết kế sơ bộ (pháp lý, hiện trạng, hạ tầng, sao lưu, cân bằng tải, tích hợp ngoài, tổng mức đầu tư).
4. `[21:09]` Đặc tả phần mềm nội bộ, chuỗi phân rã thiết kế đến Use Case / Sequence Diagram và mô hình kho dữ liệu.
5. `[30:06]` Thảo luận thực tế về phân vùng mạng và vị trí Load Balancing.
6. `[32:41]` Yêu cầu phi chức năng, năng lực đội ngũ, độ phức tạp công nghệ, đào tạo và hỗ trợ vận hành.
7. `[40:13]` Sơ lược Thiết kế chi tiết: kiến trúc tầng, chọn công nghệ, cấu trúc code, UI đến Sequence/Entity Diagram.
8. `[55:26]` Hỏi đáp / phỏng vấn giả định (framework, component-based, OOP, chọn DB, logging, import dữ liệu lớn, kiểm thử, web vs local app, linked list, SOLID).

## 3. Quy tắc, quy trình và bước làm theo thứ tự trình bày
1. **Phân vai đấu thầu `[0:03]–[2:40]`:** Tư vấn thiết kế lập Thiết kế sơ bộ (dự trù hạ tầng, phần mềm, đào tạo, vận hành 3–5 năm) để mời thầu `[0:37]–[1:54]`; nhà thầu trúng thầu lập Thiết kế chi tiết để triển khai `[2:03]–[2:10]`; tư vấn giám sát đối chiếu cả hai bản `[2:18]–[2:40]`.
2. **CMMI Level 3 và quản lý thay đổi `[3:31]–[7:20]`:**
   - Vùng quy trình: quản lý dự án, yêu cầu, kế hoạch, giám sát, rủi ro, cấu hình, chất lượng, đo lường phân tích, DAR, sản xuất (yêu cầu, thiết kế kỹ thuật, lập trình, tích hợp, kiểm thử, nghiệm thu) `[4:12]–[4:54]`.
   - Quản lý phiên bản áp dụng cho cả phần mềm và tài liệu (`draft`, `release`) `[5:34]–[5:50]`.
   - Quy trình CR: nhận CR -> phân tích tác động -> phê duyệt (không duyệt thì thương lượng lại với khách hàng, sửa tới khi thống nhất hoặc hủy) -> thực hiện -> kiểm tra -> đóng `[5:58]–[6:24]`.
   - Quy trình BA: hiểu `context` -> liệt kê `stakeholder` và nhu cầu -> định nghĩa `solution` -> viết `user story`; SA bổ sung pattern, vận hành, công cụ, tích hợp, dữ liệu, bảo mật `[6:31]–[7:20]`.
3. **Trình tự lập Thiết kế sơ bộ `[7:28]–[21:03]`:**
   - **Bước 1 — Căn cứ pháp lý / quy trình:** Thu thập văn bản (nhà nước) hoặc quy trình doanh nghiệp (tư nhân), biểu mẫu, báo cáo, xác định chủ đầu tư/cơ quan chủ quản `[7:35]–[8:01]`, `[10:14]–[10:38]`.
   - **Bước 2 — Hiện trạng & dự án liên quan:** Khảo sát phần cứng, phần mềm, mạng (Internet, External/WAN, Internal), bảo mật, sao lưu; rà soát dự án liên quan (kể cả chờ API) để xác định kế thừa trước khi mua/xây mới `[8:01]–[8:31]`, `[10:43]–[14:46]`.
   - **Bước 3 — Quy chuẩn 4 cấp:** Chính phủ -> Bộ TT&TT -> đơn vị quản lý/công ty mẹ -> đơn vị chủ quản và cấp dưới; tư nhân không có thì tự định nghĩa `[8:31]–[9:05]`, `[13:57]–[14:04]`.
   - **Bước 4 — Hạ tầng kỹ thuật:** Làm rõ hạ tầng có thuộc dự án không; mô tả cân bằng tải, app/DB server, sao lưu, kết nối ngoài; nêu pattern (MVVM), font, ngôn ngữ, web server, trình duyệt, CSDL `[9:05]–[9:23]`, `[14:56]–[16:41]`.
   - **Bước 5 — Sao lưu & phục hồi:** Hàng ngày sao lưu thay đổi, hàng tuần full backup; lưu 1 tháng; tiêu chí hiệu quả, an toàn, mềm dẻo, mở rộng `[16:49]–[17:45]`.
   - **Bước 6 — Cân bằng tải:** Tính theo tổng tài khoản, `concurrent user` (thường/cao điểm), HA, chia sẻ `session`, chia sẻ file giữa các máy chủ và phân vùng mạng; có phân vùng dự phòng `[17:52]–[19:22]`.
   - **Bước 7 — Kết nối ngoài (DAR):** So sánh ưu/nhược điểm các phương án theo tiêu chí và chứng minh lựa chọn `[19:34]–[20:22]`.
   - **Bước 8 — Tổng mức đầu tư:** Hạ tầng (nếu mua), phần mềm nội bộ, đào tạo, tạo lập danh mục ban đầu hoặc chuyển đổi dữ liệu, vận hành, quản lý dự án, tư vấn giám sát, kiểm toán, quyết toán, thẩm định, dự phòng `[9:47]–[10:03]`, `[20:30]–[21:03]`, `[39:38]–[40:06]`.
4. **Chuỗi phân rã Phần mềm nội bộ `[21:09]–[30:00]`:**
   - Quy trình thủ công -> quy trình tin học hóa (nét liền: tự động; nét đứt: làm tay ngoài hệ thống rồi nhập liệu) -> danh sách chức năng & ưu tiên `[21:09]–[22:25]`.
   - Nghiệp vụ + Triển khai tổng quan -> Triển khai chi tiết (tương tác 2 chiều, có actor máy) -> Component -> Nhóm chức năng -> Use Case -> Đặc tả Use Case -> Giao diện -> Sequence Diagram `[22:30]–[30:00]`.
   - Bổ sung yêu cầu phi chức năng (ACID, bảo mật 4 lớp), năng lực nhân sự, độ phức tạp công nghệ, đào tạo/thí điểm và SLA vận hành `[32:41]–[40:06]`.
5. **Sơ lược Thiết kế chi tiết `[40:13]–[47:42]`:**
   - Chi tiết hóa các tầng (Gateway, Load Balancing, Web App/WAS, Broker, Log Analysis, Auth/SSO, Message Queue, Job, DB) và giải trình công nghệ `[40:13]–[43:38]`.
   - Tính năng -> Kiến trúc tổng thể -> Cấu trúc code (Spring Boot: Entity, DAO, Service, Controller, Config, Validation, Exception, Logging) -> Giao diện -> Sequence Diagram -> Entity Diagram `[43:38]–[47:42]`.

## 4. Thuật ngữ và định nghĩa người giảng dùng
- **Thiết kế sơ bộ vs Thiết kế chi tiết:** Sơ bộ phục vụ dự toán, đấu thầu nhưng đã phân rã tới Use Case và Sequence/Component; chi tiết do nhà thầu lập sau trúng thầu để triển khai và code `[0:12]–[2:10]`, `[2:48]–[3:05]`.
- **DAR (Decision Analysis and Resolution):** Phân tích các phương án, so sánh ưu/nhược điểm theo tiêu chí để ra quyết định lựa chọn `[4:27]`, `[19:42]–[19:57]`, `[53:39]`, `[1:09:43]`.
- **Staging:** Vùng lưu trữ dữ liệu tạm thời và làm sạch trước khi nạp vào kho dữ liệu `[15:37]`, `[25:14]–[25:21]`.
- **Tạo lập vs Chuyển đổi dữ liệu:** Tạo lập là nhập danh mục ban đầu cho phần mềm mới; chuyển đổi là di trú dữ liệu từ hệ thống cũ khi nâng cấp/tích hợp `[20:47]–[21:03]`.
- **Component-based design:** Gom nhóm chức năng cùng thuộc tính thành hộp đen/package rồi bóc tách dần vào chi tiết `[1:04:00]–[1:06:09]`.
- **SSO:** Đăng nhập một lần dùng cho nhiều hệ thống và đăng xuất đồng loạt `[26:57]–[27:14]`.

## 5. Ví dụ và con số cụ thể
- **Vòng đời dự toán:** Chi phí vận hành/bảo trì tính cho 3–5 năm `[1:11]`, `[10:03]`.
- **Sao lưu 1 tháng:** 4 bản full hàng tuần + 30 bản thay đổi hàng ngày `[17:04]–[17:12]`.
- **SLA hỗ trợ:** Phản hồi tiếp nhận lỗi trong 4 giờ; phản hồi hướng xử lý trong 24 giờ; lỗi nghiêm trọng xử lý trong 24 giờ `[39:18]–[39:33]`.
- **Thông lượng:** Tính vài trăm triệu bản ghi hoặc vài trăm MB trong 3–5 giây `[37:43]–[37:58]`.
- **Phạm vi dự án:** 63 tỉnh thành tới cấp quận `[48:56]`; hệ thống quan trắc biên giới (trạm cố định + xe di động) `[48:25]–[48:42]`.
- **Loại bỏ công nghệ:** Không dùng Vue.js do chính sách "no China" (khoảng 2019–2020), chuyển sang DAR giữa React và Angular `[52:25]–[53:46]`.
- **Chọn DB dữ liệu siêu thị:** File giao dịch từ nhiều phần mềm khác nhau tạo dữ liệu bán cấu trúc -> lưu HDFS, Hive map thành bảng, Spark truy vấn, đổ sang DB quan hệ để hiển thị `[1:10:34]–[1:13:07]`.
- **Logging Microservices:** Nhận 70–100 MB (hàng chục triệu bản ghi) qua 3–4 tầng xử lý khiến log phình gấp 3 lần; cần partition DB để xóa log sau 1–2 tháng không phân mảnh `[1:14:32]–[1:19:25]`.
- **Import file 8 GB (`.csv.zip`):** Cách cũ mất 15 ngày; giải pháp mới giải nén, cắt block 20–30 MB (chuẩn HDFS 2.0) theo dấu xuống dòng, đưa vào queue và giới hạn tối đa 3 job đồng thời để tránh xung đột khóa chính `[1:19:46]–[1:24:25]`.

## 6. Công cụ nhắc tới và cách dùng
- **Spring Boot & Spring Security:** Microservice Java (Entity, DAO, Service, Controller, Config, Validation, Exception, Logging); mã hóa/token `[45:50]–[46:38]`, `[58:01]–[1:01:36]`.
- **Hadoop (HDFS), Hive, Spark:** Lưu file lớn, map thành bảng, truy vấn phân tán `[1:12:22]–[1:12:51]`, `[1:21:08]–[1:21:24]`.
- **Elasticsearch / Cassandra:** Lưu và phân tích log tập trung, tra cứu theo định danh `[1:15:40]–[1:16:03]`, `[1:18:53]–[1:19:09]`.
- **FTP / FileZilla:** Truyền file lớn trước khi cắt và xếp queue `[1:23:26]`.
- **MySQL / SQL import:** Đọc thẳng file TXT phân cách Tab (`\t`) vượt giới hạn Excel `[1:26:28]–[1:27:07]`, `[1:28:51]`.
- **Sonar (SonarQube) / Plugin Eclipse:** Quét convention, code smell, mã trùng lặp `[1:31:26]–[1:32:16]`.
- **Unit Test trên IDE:** Chạy test tự động, báo fail, thời gian và coverage `[1:32:27]–[1:32:55]`.
- **Ngôn ngữ R:** Phân tích số liệu chuyên môn với cú pháp ngắn gọn `[1:36:11]–[1:37:25]`.

## 7. Lưu ý và lỗi thường gặp
- **Nghiệp vụ và hạ tầng tác động hai chiều:** Đổi hạ tầng có thể phát sinh actor máy; phải giải trình với bộ phận hạ tầng/IT về phân vùng mạng, IP, vị trí Load Balancing `[23:12]–[23:37]`, `[30:29]–[32:31]`.
- **SSL tự sinh:** Trình duyệt cảnh báo không an toàn nếu thiếu chứng chỉ bên thứ ba `[33:45]–[34:17]`.
- **Công nghệ quá mới/hiếm:** Dễ bị từ chối vì khó tìm đơn vị bảo trì sau bàn giao `[36:59]–[37:28]`.
- **Lệch mã hóa đa nền tảng:** Java và .NET cùng SHA-2 và cùng cặp key vẫn có thể ra chuỗi khác nhau, phải viết lại hàm tương thích `[1:02:48]–[1:03:45]`.
- **Import song song:** Đa luồng vào nhiều bảng có quan hệ gây lỗi khóa; cần queue hoặc giới hạn job `[1:22:11]–[1:24:18]`.
- **Excel chứa công thức:** Cần convert sang giá trị tĩnh trước khi import MySQL `[1:28:51]–[1:30:24]`.
- **Web vs Local App:** Web tiết kiệm bảo trì, nhưng yêu cầu bảo mật cao có thể buộc cài cục bộ `[1:37:26]–[1:39:26]`.

## 8. Chỗ video nói khác slide (`Design:cong-ty-detail-design-v35`)
- **Trọng tâm:** Slide nêu khung lý thuyết chuẩn (BACCM, RACI, Persona, V-Model, biểu mẫu, 10 thành phần A–J, 12 khối ứng dụng, quy tắc UML/ERD). Video buổi 01 đi thẳng từ CMMI Level 3, Thiết kế sơ bộ, Thiết kế chi tiết sơ lược và dành nửa sau (`[55:26]–[1:42:12]`) cho hỏi đáp thực chiến.
- **Kinh nghiệm ngoài slide:** Mẹo đấu thầu (ẩn bớt chi tiết thiết kế khi cần `[54:30]–[54:45]`), tự code thay mua license `[51:27]–[51:51]`, loại Vue.js `[52:25]–[53:46]`, SSL tự sinh `[33:45]–[34:17]`, lệch mã hóa Java/.NET `[1:02:48]–[1:03:45]`, xử lý file 8 GB / TXT Tab / Excel chứa hàm `[1:19:46]–[1:30:24]`.
- **SLA vận hành:** Slide nêu yêu cầu chung; video đưa mốc cụ thể 4 giờ phản hồi và 24 giờ xử lý/phản hồi phương án `[39:18]–[39:33]`.

## 9. Chỗ nghe không rõ hoặc đoán theo ngữ cảnh
- `[0:19]` "US và CCA" -> đoán là **Use Case** và **Sequence/Component Diagram** (theo `[2:56]`, `[29:46]`).
- `[4:27]` "Incision analy and resolution" -> **Decision Analysis and Resolution (DAR)**.
- `[11:46]` "proy / ppn" -> **Proxy / VPN**; `[12:08]` "IBS" -> **IBMS** (theo slide).
- `[26:24]` "heit" -> **heartbeat** (`health-message`).
- `[34:56]` "v pass" -> **pentest** / đánh giá an toàn thông tin cấp 3.
- `[50:19]` "offline" -> **OAuth2** (theo ngữ cảnh `[50:28]`).
- `[52:25]` "năm cher / năm chiner" -> chính sách **no China**.
- `[1:06:51]` "trung tưởng / ảo hóa / đa hữu" -> **trừu tượng** và **đa hình** (OOP).
- `[1:31:26]` "số gì đấy / invention / cingion" -> **SonarQube** và **coding convention**.
- `[1:36:18]` "dùng a" -> ngôn ngữ **R**.
- `[1:41:30]` "overclose / lcope / interface principle" -> **Open-Closed, Liskov Substitution, Interface Segregation** (SOLID).
