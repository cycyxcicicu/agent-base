---
id: Design:cong-ty-mau-srs-fdd-copilot-component-detail-design
kind: Design
title: Sheet Component_Detail_Design trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet Component_Detail_Design srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet Component_Detail_Design của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet Component_Detail_Design

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Component_Detail_Design phần 1/1
- Tiêu chuẩn hồ sơ kỹ thuật bắt buộc cho phát triển hệ thống — Khi thiết kế hệ thống, các tài liệu kỹ thuật bắt buộc phải lập gồm: Screen Design (Home page, Detail article page), ERD, Sequence diagram (cho các chức năng trọng yếu như Like/Unlike), giải pháp bảo mật cao, System Architecture document và Technology Stack document (nêu rõ What và Why) — (sheet Component_Detail_Design, ô B40:B53).
- Tiêu chuẩn hiệu năng chịu tải cao và tính sẵn sàng — Hệ thống phải được thiết kế đáp ứng mức tải 1000 requests/giây, đồng thời bảo đảm tính sẵn sàng cao (high availability), khả năng mở rộng (scalable) và chịu lỗi (failover) — (sheet Component_Detail_Design, ô B9, B48).
- Chuẩn mực an toàn thông tin và xác thực người dùng — Bắt buộc phải xác thực và phân quyền trên nội dung và tài nguyên qua OAuth2/JWT; sử dụng cặp khóa công khai/bí mật (public/private key) để sinh và kiểm tra Token; bắt buộc thực hiện salt mật khẩu — "Using public and private key to generate and verify Tokent; Salt password" — (sheet Component_Detail_Design, ô B10, D309, I309, K309).
- Chuẩn phân chia tầng kiến trúc hệ thống (Tier Architecture) — Hệ thống được phân rã thành 12 tầng công nghệ độc lập:
  1. Tầng cân bằng tải (Load balancer): F5 phần cứng.
  2. Tầng ứng dụng Web (WebApps): NodeJS, ReactJS/VueJS/Angular, Socket client.
  3. Tầng thông điệp thời gian thực (Brokers): MQTT.
  4. Tầng dịch vụ ứng dụng (WAS/Microservices): Python, FastAPI/Flask qua REST API, JSON, SSL, HTTPS.
  5. Tầng xác thực và an toàn (Authen and Security): OAuth2, JWT, Flash/FastAPI Security.
  6. Tầng quản trị tài khoản (Account Manager): Quản lý account và quyền.
  7. Tầng ghi log (Logging): Logger, FTP server thu thập log tập trung từ web/was/jobs, DB/Elasticsearch.
  8. Tầng phân tích log (Log Analize): Elasticsearch để tìm kiếm và phát hiện nguy cơ (tấn công, crawling, lỗi).
  9. Tầng hàng đợi thông điệp (Message Queue): Rabbit MQ trung gian đẩy việc cho Jobs server và thông báo người dùng.
  10. Tầng xử lý lô (Jobs): ShellScript, Spring batch xử lý dữ liệu theo lịch hoặc sự kiện.
  11. Tầng lưu trữ bài viết nóng (Hot Articles): Oracle (Data warehouse), MongoDB (document), Redis (caching), BigData (HDFS/Hbase/Hive/Spark).
  12. Tầng giám sát và khám phá dịch vụ (Discovery and monitoring): ArgoCD (AgoCD), CloudWatch, ShellScript, SSH.
  — (sheet Component_Detail_Design, ô B295:K327).
- Quy chuẩn về ngăn chặn tấn công qua phân tích log — Log phải được phân tích nhằm phát hiện nguy cơ tấn công, cào dữ liệu trái phép hoặc lỗi hệ thống — "Analyse log data to detect risk (attach, crawling data, errors, unclear data…)" — (sheet Component_Detail_Design, ô D316).
- Tình trạng áp dụng trong dự án hiện tại — Toàn bộ sheet này là đề bài mẫu (template) 'News System' của mẫu tài liệu gốc, không phản ánh kiến trúc Embeddable Chat Widget và đã được thống nhất không áp dụng trực tiếp theo GATE file-based ngày 18/08/2026 — (đối chiếu sheet DauMucTaiLieuCanLam ô K4, L4 và sheet NhatKyThayDoi ô E3).

### hình của sheet Component_Detail_Design (1-5)
- Quy tắc điều phối ReAct (Reason & Act): Tác tử tách biệt rõ ràng giữa khâu phân tích lập kế hoạch (`Planner (Phân tích yêu cầu)`) và khâu kích hoạt công cụ (`Tools Use`) — (hình Component_Detail_Design_03.png)
- Tiêu chuẩn quản lý trạng thái hội thoại: Sử dụng framework LangChain / LangGraph trong component `WorkFlow State` thuộc gói `Stateful Chat` để quản lý đồ thị trạng thái tương tác — (hình Component_Detail_Design_03.png)
- Tiêu chuẩn cơ sở dữ liệu Vector & Cache cho Agent:
  - Cache ngắn hạn: Dùng Redis (`redis_adapter`, `Redis sesion store`) — (hình Component_Detail_Design_03.png, Component_Detail_Design_04.jpg)
  - Vector DB cho RAG & Chat History: Dùng kết hợp Qdrant (`qdrant_adapter`) và ChromaDB (`chroma_remote_adapter`) — (hình Component_Detail_Design_03.png, Component_Detail_Design_04.jpg)
  - Lịch sử chat đầy đủ: Dùng MongoDB (`mongodb_adapter`) — (hình Component_Detail_Design_04.jpg)
- Tiêu chuẩn khả năng quan sát (Observability): Thêm LangSmith hoặc Helicone để theo dõi chi phí token và chất lượng câu trả lời của Agent theo thời gian thực — (hình Component_Detail_Design_04.jpg, mục 1)
- Quy tắc học tùy biến người dùng (User Preference Learning): Bắt buộc xây dựng module `Profile Extractor` tự động cập nhật `brand_guidelines` hoặc `preferred_tone` vào MySQL dựa trên hành vi người dùng, không chỉ dừng lại ở tóm tắt hội thoại — (hình Component_Detail_Design_04.jpg, mục 2)
- Cơ chế tiết kiệm chi phí LLM (Cache Prompt): Bắt buộc dùng Redis cache lại các kết quả xử lý ảnh/kịch bản tương tự giữa các người dùng khác nhau — (hình Component_Detail_Design_04.jpg, mục 3)
- Tiêu chuẩn chịu lỗi & Thử lại (Error & Retry): Cài đặt thư viện `tenacity` cho các lệnh gọi DB/LLM với quy tắc thử lại 3 lần nếu xảy ra timeout — (hình Component_Detail_Design_04.jpg, mục 4)
- Tiêu chuẩn tính toàn vẹn giao dịch bộ nhớ (Transaction): Áp dụng mẫu hình giao dịch phân tán Saga (`saga pattern`) khi lưu bộ nhớ đồng thời qua 3 hệ thống (Redis + Mongo + Qdrant) — (hình Component_Detail_Design_04.jpg, mục 5)
- Tiêu chuẩn đánh chỉ mục MongoDB (Index & Optimize): Tạo chỉ mục phức hợp (`Compound index`) trên 3 trường `user_id + session_id + timestamp` để tăng tốc tìm kiếm và tải dữ liệu — (hình Component_Detail_Design_04.jpg, mục 6)
- Tiêu chuẩn cá nhân hóa RAG (Personalize): Sử dụng dữ liệu phản hồi (feedback rating) của người dùng để cập nhật (upsert kèm rating) vào Qdrant nhằm huấn luyện/tối ưu hệ thống RAG — (hình Component_Detail_Design_04.jpg, mục 7)
- Tiêu chuẩn giám sát hạ tầng (Monitoring): Triển khai Prometheus và Grafana để theo dõi số lượng lệnh gọi LLM và các kết nối cơ sở dữ liệu — (hình Component_Detail_Design_04.jpg, mục 8)
- Tiêu chuẩn an toàn bảo mật (Security): Mã hóa cấu hình YAML bằng HashiCorp Vault, xác thực API bằng JWT, và áp dụng giới hạn tần suất gọi (rate limit) đối với người dùng — (hình Component_Detail_Design_04.jpg, mục 9)
- Tiêu chuẩn tìm kiếm kết hợp (Hybrid Search): Triển khai API tìm kiếm Hybrid Search kết hợp giữa Vector Search và Full-Text Search trên MongoDB đối với dữ liệu dài hạn (`long-ter`) — (hình Component_Detail_Design_04.jpg, mục API 1)
- Quy trình phối hợp đa đội ngũ (Cross-functional Data-to-Agent Loop): `Data Team` cào dữ liệu qua AI/Agent API -> `ML Team` phân loại và huấn luyện -> `Prompting Engineer` tối ưu prompt từ nhật ký người dùng -> `Content Pilot Team` (Designer) kiểm thử thực tế trên web app — (hình Component_Detail_Design_05.jpg)

---

## Biểu mẫu, cột, trường, ID

### sheet Component_Detail_Design phần 1/1
- Bảng 5.a: Công nghệ sử dụng trên mỗi layers:
  - Cột B: `No` (Số thứ tự: `1.0` đến `12.0`). Ô nhập.
  - Cột C: `Layer` (Tên tầng kiến trúc: `Load balancer`, `WebApps`, `Brokers`, `WAS`, `Authen and Security`, `Account Manager`, `Logging`, `Log Analize`, `Message Queue`, `Jobs`, `Hot Articles`, `Discovery and monitoring`). Ô nhập.
  - Cột D: `Description` (Mô tả chức năng của tầng). Ô nhập.
  - Cột E: `Technical/ Framework/ Device` (Danh sách công nghệ, thiết bị, framework). Ô nhập.
  - Cột G: `Explain` (Giải thích chi tiết công nghệ hoặc cơ chế giao tiếp). Ô nhập.
  - Cột I: `Description` (Mô tả kỹ thuật bổ sung, ví dụ cơ chế khóa token). Ô nhập.
  - Cột K: `Best practice` (Thực hành tốt nhất, ví dụ: Salt password). Ô nhập.
- Bảng 5.b: Các gói cần cài đặt:
  - Cột B: `No` (`1.0` đến `6.0`). Ô nhập.
  - Cột C: `Service/ Function - No` (Tên chức năng/dịch vụ: `Logger`). Ô nhập.
  - Cột D: `Gói gần cài đặt` (Tên gói/công cụ: `ELK`, `Socket`, `S3 Connection`, `Logstash`, `Kibana`, `Logger`). Ô nhập.
  - Cột E: `Mô tả/ Hướng dẫn/ File cài đặt`. Ô nhập (đang để trống).
- Không có công thức tính toán và không có dropdown validation trong cấu hình sheet.

### hình của sheet Component_Detail_Design (1-5)
- **Biểu mẫu tương tác trên giao diện (`Input/ Confirm Forms`)**:
  - `Input/ Confirm Forms`: Form nhập bổ sung thông tin khi Agent phát hiện thiếu dữ liệu (`respond_missing_info`).
- **Các trường trạng thái trong package `Agents/states`**:
  - `UserProfile`: Chứa thông tin hồ sơ người dùng, sở thích, brand guidelines.
  - `AgentState`: Trạng thái thực thi hiện tại của Agent trong đồ thị workflow.
  - `AggregatedContext`: Ngữ cảnh hội thoại tích lũy qua các vòng lặp.
- **Các trường đánh chỉ mục trong MongoDB**:
  - Chỉ mục phức hợp: `user_id` + `session_id` + `timestamp`.
- **Trường dữ liệu trong MySQL**:
  - `brand_guidelines`: Bộ hướng dẫn thương hiệu trích xuất tự động.
  - `preferred_tone`: Giọng điệu ưa thích của người dùng.
- **Trường dữ liệu trong Qdrant**:
  - Vector nhúng kèm trường thuộc tính `rating` (feedback đánh giá từ người dùng).
- **Các trường tham số API phân trang / tải lười (Lazy Load)**:
  - `offset`: Tham số tải lười cho API `load_full_chat`.
- **Các file cấu hình hệ thống**:
  - `config/logging.yaml`
  - `config/setting.yaml`

---

## Liên kết

### sheet Component_Detail_Design phần 1/1
- Sheet `DauMucTaiLieuCanLam`: STT 1.0 (sheet Component_Detail_Design) — nơi Claude Code đã ghi lý do đề xuất không sử dụng sheet này tại ô K4 và người dùng đã xác nhận "yes" tại ô L4 ngày 18/08/2026.
- Sheet `NhatKyThayDoi`:
  - Dòng #2 (STT 2.0 ngày 18/08/2026): Thống nhất việc sheet Component_Detail_Design là template mẫu News System không liên quan đến Embed Chat Widget, tạm dùng `ARCHITECTURE.md` as-built thay thế.
- Tài liệu liên quan: `ARCHITECTURE.md` (tài liệu kiến trúc thực tế được áp dụng thay thế cho nội dung template của sheet này).

### hình của sheet Component_Detail_Design (1-5)
- **Liên kết nội bộ template `_SRS_FDD_AI-Agent-Copilot.xlsx`**:
  - `Component_Detail_Design_01.png` trùng khớp với hình nhúng tại sheet `DauMucTaiLieuCanLam` (`DauMucTaiLieuCanLam_01.png`).
  - Hình 2, 3, 4, 5 làm rõ chi tiết kiến trúc của các khối tổng quát trong sheet `DauMucTaiLieuCanLam`.
  - Liên kết với các sheet chức năng chi tiết trong file Excel:
    - Sheet `Prompt_Management` / `Prompt_Template`: liên kết với kho `Prompt templates`, module `Prompts`, và `Configuration - Prompts`.
    - Sheet `User_Management` / `Admin`: liên kết với luồng `SSO`, `UserProfile`, `Session Cache`, và quyền quản trị `Admin`.
    - Sheet `Agent_Configuration`: liên kết trực tiếp với các định nghĩa `orchestrators`, `nodes`, `states`, `tools`, `adapters`.

---

## Chỗ chưa rõ

### sheet Component_Detail_Design phần 1/1
- Sheet có 5 hình nhúng, file ảnh nằm ở thư mục ảnh của nguồn (`Component_Detail_Design_01.png` đến `05.jpg`) và đã được mở xem, phân tích ở mục hình.
- Toàn bộ các mục lớn 1.b (Luồng nghiệp vụ / Business Flow Diagram), 3.c (User-Story Map / Use-Case Diagram), 3.c.(i) (Component Diagram), 4.a (Component Diagram), 4.b (System/ Deployment Diagram), 4.c (System Architect Design), 4.d.(i) (Tổng quan thiết kế phần mềm), 4.d.(ii) (Architect Detail Design for a layer) đều không có nội dung chữ chi tiết (các ô text đều để trống, có thể nội dung gốc nằm trong 5 ảnh không xem được).
- Trong tài liệu gốc có nhiều lỗi chính tả tiếng Anh kỹ thuật: "Flash" (thay cho Flask), "Sorl" (thay cho Solr), "Lucense" (thay cho Lucene), "Tokent" (thay cho Token), "attach" (thay cho attack), "AgoCD" (thay cho ArgoCD), "SchellScript" (thay cho ShellScript), tiêu đề cột "Gói gần cài đặt" (thay cho "Gói cần cài đặt") — tất cả đều được giữ nguyên văn theo đúng tài liệu.

### hình của sheet Component_Detail_Design (1-5)
- Đã mở và kiểm tra trực tiếp toàn bộ 5 hình ảnh:
  - `Component_Detail_Design_01.png` (Xem thành công)
  - `Component_Detail_Design_02.png` (Xem thành công)
  - `Component_Detail_Design_03.png` (Xem thành công)
  - `Component_Detail_Design_04.jpg` (Xem thành công)
  - `Component_Detail_Design_05.jpg` (Xem thành công)
  Không có hình nào không xem được.
- Các lỗi chính tả và điểm chưa hoàn chỉnh nguyên văn trong tài liệu gốc:
  - Hình 1: `Requet` (thay vì Request), `Sort-term` (thay vì Short-term), `Prompts Managerment` (thay vì Management).
  - Hình 2: `AI Content Gent` (thay vì Gen hoặc Generators), `Wa rning` (bị tách khoảng trắng giữa chữ Wa và rning).
  - Hình 3: `output Handler` (chữ o viết thường), `Scaper` (thay vì Scraper), `sesion store` (thiếu chữ s trong session).
  - Hình 4: Mục API số 1 ghi `long-ter` (bị cắt cụt từ long-term); Mục API số 2 chỉ có số `2.` nhưng nội dung bị bỏ trống hoàn toàn.
  - Hình 5: Ghi `promting` (thay vì prompting), `Recomendation Models` (thiếu chữ m trong Recommendation).
- Chưa kiểm chứng: Nội dung API số 2 tại Hình 4 không có văn bản đi kèm trong tài liệu gốc, hiện trạng để trống hoàn toàn.
