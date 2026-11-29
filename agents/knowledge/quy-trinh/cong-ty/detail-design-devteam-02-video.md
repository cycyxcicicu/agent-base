---
id: Design:cong-ty-video-detail-design-devteam-02
kind: Design
title: Thiết kế chi tiết cho DevTeam và thực chiến kiến trúc (buổi 02, video đào tạo)
owner_role: lead
keywords: detail design, thiết kế chi tiết, sizing hệ thống, solid, cap theorem, hdfs, spark, reactive, spring boot, api security
summary: Buổi 02 đào tạo Detail Design cho DevTeam: quy trình thiết kế chi tiết, sizing hệ thống, định lý CAP, HDFS/Spark, SOLID, thực chiến và reactive.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Thiết kế chi tiết cho DevTeam và thực chiến kiến trúc (buổi 02, video đào tạo)

> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

## 1. Chủ đề và đối tượng
- **Chủ đề:** Thiết kế chi tiết (Detail Design); định cỡ hệ thống (System Sizing); chọn công nghệ (API, DB, Queue, IAM); kiến trúc nền tảng (CAP, SOLID, KISS, ACID); Big Data (HDFS, Spark); lập trình phản ứng (Reactive/WebFlux) và phỏng vấn `[0:02]–[2:52]`, `[26:17]–[27:44]`, `[35:03]–[37:36]`, `[54:21]–[1:23:26]`.
- **Đối tượng:** Developer, SA, BA, Tech Lead tham gia thiết kế và triển khai `[0:02]`, `[21:42]`.
- **Phạm vi:** Buổi 02 chuỗi đào tạo Detail Design; tiếp nối buổi 01 (thiết kế sơ bộ), tập trung kỹ thuật sau trúng thầu `[0:02]`, `[26:17]`.

## 2. Các phần của video kèm mốc thời gian bắt đầu
1. `[0:02]` Ôn tập: SDLC, chuyển đổi mô hình vật lý/logic hiện tại sang mới, chi phí (Dev 8%, thiết kế 17%).
2. `[2:52]` Phân tích: Context -> Stakeholder -> Nhu cầu -> Solution; pháp lý, quy chuẩn, hạ tầng, sao lưu, tải, DAR.
3. `[13:07]` Trục tích hợp & logic: ESB, ETL, ELT, Reverse ETL; Staging; Microservice, Monitoring/Log, SSO, OCR/ML.
4. `[20:06]` Phân rã Use Case đến Sequence/ERD: Use Case Points; phi chức năng (ACID, bảo mật 4 lớp); SLA.
5. `[26:17]` Client & API: MVC/MVP/MVVM/VIPER; K8s routing; HTTP methods; REST vs GraphQL vs WebSocket; Cache.
6. `[31:09]` Chọn công nghệ: IAM/SSO (AD, LDAP, OAM); Message Queue (RabbitMQ vs Kafka); phân loại DB; Data Lake.
7. `[35:03]` System Sizing & Thiết kế vật lý: Tham số sizing; phản biện auto-scaling; dự toán 3–5 năm; Core CPU; IP/Port.
8. `[42:08]` Cấu trúc code & SOLID: Phân tầng Spring Boot; tối ưu API; 5 nguyên lý SOLID; Mockup -> Activity -> ERD.
9. `[47:35]` Thực tế: Hot Article 10.000 CCU (Tipco); ví điện tử thẻ từ 5 chức năng nhà máy Nhật 3.000 người.
10. `[54:21]` Cloud & CAP: Giá AWS; Định lý CAP, giới hạn tốc độ ánh sáng và đánh đổi CA/CP/AP.
11. `[58:56]` HDFS & Spark: Replication = 3 (chi phí x3 đĩa/mạng), partition; HDFS MapReduce vs Spark; KISS.
12. `[1:04:23]` SOLID & Bàn cờ vua: 5 nguyên lý; vi phạm LSP (chim cánh cụt); cờ vua 8x8 dùng Interface `IChessMan`.
13. `[1:16:10]` Spring & Reactive: Spring bề nổi; Reactive (non-blocking, Pub/Sub, WebFlux); code trade-off.

## 3. Quy tắc, quy trình và bước làm theo thứ tự trình bày
1. **Chu kỳ SDLC & mô hình `[0:27]–[2:23]`, `[4:08]–[5:19]`:** Vòng đời: Vấn đề -> Mục đích, tài nguyên -> Giải pháp & chi phí -> Phân tích -> Mô hình -> Thiết kế chung/chi tiết -> Đặc tả script/data -> Code -> Test -> Vận hành `[0:27]–[1:22]`. Chuyển dịch: Vật lý hiện tại -> Logic hiện tại -> Mục tiêu -> Logic mới -> Vật lý mới `[4:08]–[5:04]`. Thiết kế logic giả định tài nguyên vô hạn rồi nắn theo ràng buộc thực tế `[5:04]–[5:19]`.
2. **Khung phân tích nghiệp vụ đến thiết kế `[2:52]–[4:04]`, `[11:02]–[11:33]`:** `Context` -> `Stakeholders` -> `Nhu cầu` -> `Solution` -> Phân rã WBS 7–10 mức `[2:52]–[3:47]`. Quy trình tin học hóa: thao tác tự động vẽ nét liền; thao tác thủ công ngoài đời rồi nhập liệu vẽ nét đứt `[11:02]–[11:33]`.
3. **Phân tầng kiến trúc logic `[13:07]–[20:06]`:** Dòng dữ liệu: Nguồn ngoài -> Trục tích hợp (ESB, ETL, ELT, Reverse ETL) -> Vùng đệm (Staging) -> Job làm sạch -> Kho dữ liệu/DB -> App `[13:07]–[14:24]`. Bóc lớp: Microservice -> Staging -> Tích hợp ngoài -> Giám sát (Monitoring, log) -> SSO/IAM -> Số hóa OCR/ML `[14:49]–[20:06]`.
4. **Phân rã Use Case đến triển khai `[20:06]–[22:05]`:** Use Case -> Package -> Sub-package -> Use Case chi tiết -> Bảng đặc tả (Tên, Actor chính/phụ, Flow giao dịch / Transactions) `[20:06]–[21:17]`. Số transaction quy định độ phức tạp -> Tính Use Case Points (UCP) -> Quy đổi chi phí/thời gian `[21:17]`. Suy ra Mockup, Sequence, Activity và ERD `[21:33]`.
5. **Định cỡ hệ thống (System Sizing) & thiết kế vật lý `[35:03]–[42:08]`:**
   - Tải: Tài khoản, concurrent users cao điểm, dữ liệu lưu chuyển/lưu trữ, giao dịch và kết nối bên thứ 3 `[35:03]`.
   - **Công thức Core CPU:**
     $$\text{Core CPU} = \frac{\text{Thời gian xử lý 1 tác vụ (s)} \times \text{Truy cập đồng thời}}{\text{Tần suất sử dụng}}$$
     `[40:11]`.
   - Dung lượng & sao lưu: Tổng = Dữ liệu có sẵn + Tạo lập + Tăng trưởng (10%/năm) + Log + Temp + HA/DR `[40:24]`. Sao lưu: ngày (incremental), tuần (full), tháng; lưu 1 tháng hoặc 3–5 năm `[40:48]`.
   - Cấu hình & dự toán: Gán IP tĩnh từng server, hostname, domain, mạng, port; dự toán 3–5 năm (thí điểm/chính thức) `[36:35]`.
6. **Thiết kế code theo SOLID `[44:57]–[46:35]`, `[1:06:53]–[1:12:00]`:** Viết code chạy thông suốt trước, sau đó refactor tối ưu `[1:06:53]`. Trừu tượng hóa qua interface/abstract class cho hành vi chung (DIP, ISP) `[1:08:10]`. Lớp con chỉ override logic đặc thù, không sửa lớp cha và không phá vỡ logic thay thế (OCP, LSP) `[1:04:46]`.

## 4. Thuật ngữ và định nghĩa người giảng dùng
- **System Sizing:** Tính toán phần cứng (CPU, RAM, đĩa, mạng, IP tĩnh) theo tải thực tế để dự toán đầu tư và vận hành chu kỳ 3–5 năm `[25:34]`, `[35:03]`.
- **Staging Area:** Vùng lưu trữ tạm trong Data Warehouse để tiếp nhận và làm sạch dữ liệu trước khi nạp kho chính `[15:48]`, `[34:34]`.
- **ETL, ELT, Reverse ETL:** ETL (Extract-Transform-Load), ELT (nạp thô rồi biến đổi), Reverse ETL (đẩy dữ liệu từ kho về app tác nghiệp) `[13:34]–[14:24]`.
- **Định lý CAP:** Hệ thống phân tán chỉ đạt tối đa 2 trong 3 tính chất: Consistency (nhất quán), Availability (sẵn sàng), Partition Tolerance (chịu lỗi mạng). Đánh đổi CA, CP hoặc AP `[56:13]–[58:10]`.
- **Replication Factor (HDFS):** Hệ số bản sao khối dữ liệu trên Hadoop; mặc định là 3 (1 TB upload chiếm 3 TB lưu trữ cluster) `[59:45]`.
- **KISS:** Giữ mọi thứ càng đơn giản càng tốt trong code, kiến trúc, UI và chức năng `[44:57]`, `[1:03:30]`.
- **Reactive Programming:** Mô hình bất đồng bộ, phi khóa (non-blocking) theo luồng sự kiện, giải phóng thread khi chờ I/O `[1:18:53]–[1:21:28]`.
- **Token-based Authentication:** Xác thực cấp token độc lập (JWT) chứa định danh và chữ ký; server không lưu session `[43:42]`.

## 5. Ví dụ và con số cụ thể
- **Phân bổ chi phí SDLC:** Phân tích thiết kế 17%, lập trình (coding) 8%, kiểm thử/bảo trì chiếm phần lớn còn lại `[2:23]–[2:40]`.
- **Phân rã WBS & Vòng đời:** Phân rã thiết kế 7–10 mức `[3:31]`; hệ thống vận hành ổn định trong 3–5 năm `[27:51]`, `[38:08]`.
- **Tốc độ tăng trưởng:** Nhân sự và nghiệp vụ tăng 10%/năm, kéo theo dữ liệu tăng nhanh `[37:44]`.
- **Hot Article (Tipco):** Thu thập, phân loại tin theo chuyên mục, tải 10.000 concurrent users `[48:06]–[49:33]`.
- **Thẻ từ nhà máy Nhật:** 3.000 người, 1 thẻ cho 5 việc: gửi xe, cửa vào, máy in, căng tin (tiền, nợ, nghỉ việc), chấm công `[49:33]–[51:11]`.
- **Tốc độ ánh sáng:** Tín hiệu cáp quang giới hạn khoảng 2/3 vận tốc ánh sáng ($~200.000\text{ km/s}$), tạo trễ mạng tất yếu `[58:02]`.
- **Hadoop HDFS & Spark:** HDFS chạy tới 10.000 nodes, replication = 3 (1 TB upload tốn 3 TB đĩa/mạng) `[59:45]`; Spark trên RAM nhanh gấp 100 lần MapReduce ghi đĩa `[1:00:58]`.
- **Bàn cờ vua 8x8:** 64 ô, Console hiển thị tọa độ đảo ngược (hàng 1 ở đáy), đặt quân `O`, ô đi được `X` `[1:06:27]`, `[1:12:19]`.

## 6. Công cụ nhắc tới và cách dùng
- **Kubernetes (K8s):** Quản lý container, traffic qua ClusterIP, NodePort, Ingress, LoadBalancer `[28:48]`.
- **RabbitMQ & Kafka:** RabbitMQ làm hàng đợi AMQP; Kafka làm event streaming phân vùng (Uber) `[32:33]–[33:04]`.
- **AD / LDAP / OAM:** Quản lý tài khoản và xác thực người dùng tập trung (IAM) `[31:25]`.
- **GraphQL & WebSocket:** GraphQL truy vấn trường linh hoạt; WebSocket kết nối 2 chiều real-time `[29:44]–[30:01]`.
- **Hadoop & Spark:** Hadoop lưu trữ phân tán, xử lý lô; Spark in-memory trên RAM với MLlib/ALS `[58:56]–[1:02:15]`.
- **Spring Boot & WebFlux:** Spring Boot chia tầng backend; WebFlux hỗ trợ lập trình reactive phi khóa `[43:00]`, `[1:18:43]`.
- **AWS:** S3, EC2 auto-scaling, bảng tính chi phí và best practice sizing cloud `[36:27]`, `[54:32]`.
- **MQTT / ZeroMQ / gRPC:** Giao thức truyền thông điệp Pub/Sub và RPC hiệu năng cao `[1:20:41]–[1:22:59]`.

## 7. Lưu ý và lỗi thường gặp
- **Ngộ nhận Auto-scaling:** Ỷ lại auto-scaling làm chi phí biến động, không lập được dự toán cố định cho 3–5 năm nếu thiếu tính sizing cao/thấp điểm `[36:27]`.
- **Quên chi phí phụ trợ:** Bỏ qua chi phí IP tĩnh (mỗi IP thêm đều mất tiền), subnet, DNS tên miền và chứng chỉ SSL `[38:30]`.
- **Nhầm Xác thực và Phân quyền:** Server AD/LDAP chỉ giải quyết xác thực; phân quyền theo chức năng do ứng dụng tự quản lý `[31:37]`.
- **Đánh đổi của Reactive:** Hiệu năng cao nhưng code phân mảnh, khó đọc, khó debug hơn tuần tự `[1:21:06]`.
- **Vi phạm Liskov (LSP):** Lớp con không thực hiện được hành vi lớp cha (chim cánh cụt kế thừa `Bird` có `fly()`); cần thêm tầng trung gian hoặc tách interface `[1:13:40]`.
- **Học Spring Boot bề nổi:** Chỉ học gắn annotation mà không hiểu cơ chế sâu (IoC, AOP, Filter, Exception, Log, Load Balancing), bế tắc khi gặp lỗi phức tạp `[1:16:10]`.
- **Nghẽn I/O đĩa trong MapReduce:** MapReduce ghi đĩa trung gian từng bước làm chậm tác vụ lặp (cần chuyển sang Spark trên RAM) `[1:01:42]`.

## 8. Chỗ video nói khác slide (`Design:cong-ty-detail-design-v35`)
- **Trọng tâm:** Slide v3.5 tập trung khung biểu mẫu (10 thành phần A–J, 12 khối, BPMN/UML, Use Case Description, Sequence, ERD, Deployment, RACI/RTM). Video đi thẳng vào quyết định kỹ thuật thực chiến và hệ thống phân tán.
- **System Sizing & Dự toán:** Slide chỉ nêu yêu cầu chung; video đưa công thức Core CPU, tính dung lượng backup, chi phí IP tĩnh/subnet/SSL và phản biện sizing AWS trong 3–5 năm `[35:03]`, `[54:21]`.
- **Hệ thống phân tán & Big Data:** Slide không có CAP, giới hạn tốc độ ánh sáng, replication = 3 của HDFS, HDFS vs Spark; video phân tích sâu bản chất toán học và vật lý của các hệ thống này `[55:41]–[1:04:23]`.
- **SOLID & Minh họa thực tế:** Slide không có mục riêng về SOLID; video phân tích 5 nguyên lý qua code cờ vua 8x8 với interface `IChessMan`, vi phạm LSP (chim cánh cụt) và nguyên tắc KISS `[44:57]`, `[1:04:23]`.
- **Lập trình phản ứng (Reactive):** Slide chỉ nêu REST/JSON; video đào sâu WebFlux, Observable, Pub/Sub, Promise và đánh đổi hiệu năng vs độ phức tạp code `[1:18:43]`.
- **Tình huống ngoài slide:** Video bổ sung case study thực tế: phỏng vấn Tipco (Hot Article 10.000 CCU), tích hợp thẻ từ nhà máy Nhật (1 thẻ 5 chức năng), ví điện tử Tân Hoàng Minh `[47:35]–[54:21]`.

## 9. Chỗ nghe không rõ hoặc đoán theo ngữ cảnh
- `[0:02]` "Quin nhá": "Quỳnh"/"Quyên"; `[3:31]` "7–10 mức": WBS; `[15:13]` "cúc microsmit"/"Springbot": Microservice & Spring Boot.
- `[15:48]` "stating area": Staging; `[21:17]` "giao dịch transaction": transaction Use Case; `[21:26]` "điểm uscate": UCP.
- `[22:49]` "mức ba": an toàn thông tin; `[28:40]` "cet": K8s; `[31:37]` "Apple OAM": OAM; `[32:46]` "CK": Apache Kafka.
- `[34:08]` "đọc thủ đô": ĐH Thủ đô Hà Nội; `[39:42]` "san": SAN; `[40:11]` "số co": Core CPU; `[43:25]` "web on": WAF.
- `[45:38]` "listof"/`[1:05:53]` "L scope": LSP; `[48:06]` "tipco": Tipco/TIBCO; `[53:18]` "FC/Hoàng Minh": FLC & Tân Hoàng Minh.
- `[56:13]` "cáp": CAP; `[58:02]` "2/3 tốc độ ánh sáng": trễ cáp ($~200.000\text{ km/s}$); `[59:45]` "rquit=3": replication=3.
- `[1:02:08]` "MLS/ALS": ALS Spark; `[1:09:23]` "chestman step": `ChessManStep`; `[1:14:27]` "ít sự phết tực": `isRepeated`.
- `[1:18:53]` "flux/Flash": WebFlux; `[1:21:40]` "Partive": Imperative programming (đối lập Reactive).
