---
id: Design:cong-ty-detail-design-v35-phan-06
kind: Design
title: Phần phan-06 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-06 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-06 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-06

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### VII.1.2 Các thông số chủ yếu (trang 91-96)
1. **Quy tắc xác thực và quản lý phiên tập trung qua SSO**: Mọi ứng dụng thành phần nghiệp vụ không được tự quản lý kho tài khoản đăng nhập độc lập mà bắt buộc phải tích hợp qua máy chủ SSO chung theo quy trình 8 bước đăng nhập và 5 bước đăng xuất — (tr.91).
2. **Quy tắc Single Sign-On đa hệ thống**: Nếu người dùng đã đăng nhập vào một trong hai hệ thống (Phần mềm Quản lý tài sản tại các cơ quan/tổ chức/đơn vị hoặc CSDLQGTSC) thì khi truy cập hệ thống còn lại, hệ thống SSO sẽ tự động xác thực và cho phép đăng nhập thẳng vào trang ứng dụng mà không bắt nhập lại mật khẩu — (tr.96).
3. **Quy tắc giải mã phiên và phân quyền cục bộ tại ứng dụng**: Sau khi SSO xác thực thành công và trả phiên về, ứng dụng CSDLQGTSC chịu trách nhiệm tiếp nhận, giải mã dữ liệu phiên, bóc tách thông tin người dùng và tự kiểm tra quyền thao tác theo phân quyền thiết lập trên phần mềm CSDLQGTSC trước khi khởi tạo giao diện trang chủ — (tr.96).
4. **Quy tắc truy vết thiết kế đầu-cuối (End-to-End Traceability)**: Khi viết tài liệu thiết kế chi tiết (Detail Design Document), mỗi chức năng nghiệp vụ phải thể hiện được chuỗi liên kết logic chặt chẽ: `Quy trình nghiệp vụ` → `Kiến trúc hệ thống tổng thể` → `Layer kiến trúc` → `Gói chức năng/Use case` → `Mẫu giao diện (Mockup)` → `Biểu đồ tuần tự (Sequence Diagram)` → `Bảng đặc tả Use Case chi tiết` — (tr.96).
5. **Quy tắc phân tách quản lý tài sản theo ngưỡng giá trị 500 triệu đồng**: Hệ thống quản lý tài sản chia tách thành 2 mô hình quy trình độc lập: Phân hệ tài sản có giá trị từ 500 triệu đồng trở lên (yêu cầu quản lý đăng ký tăng mới, biến động nguyên giá/hiện trạng, công cụ kiểm tra logic chặt chẽ) và Phân hệ tài sản dưới 500 triệu đồng (quản lý theo dõi tại đơn vị, tăng giảm hàng năm và quản lý CCDC) — (tr.94).
6. **Quy tắc phân tầng xử lý số hóa hồ sơ (Scan & OCR)**: Quy trình chuyển đổi dữ liệu hồ sơ quét (Layer I) bắt buộc phải phân tách thành 4 bước độc lập: Nhận diện vùng văn bản bằng OpenCV → Bóc tách nội dung ký tự bằng OCR kết hợp tập huấn luyện → Rà soát, làm sạch và cập nhật dữ liệu lỗi thủ công/bán tự động → Chuyển đổi và nạp vào Data Warehouse — (tr.93).
7. **Quy tắc cấu trúc 6 mục chuẩn cho phần thiết kế thông số chủ yếu**: Mục VII.1.2 bắt buộc phải triển khai đủ 6 nội dung: (1) Quy trình nghiệp vụ cần tin học hoá, (2) Sơ đồ quy trình tin học hoá, (3) Danh sách yêu cầu chức năng, (4) Bảng sắp xếp thứ tự ưu tiên của các chức năng, (5) Chuyển đổi yêu cầu chức năng sang trường hợp sử dụng, (6) Biểu đồ tổng quát các trường hợp sử dụng — (tr.95).
8. **Quy tắc phụ thuộc danh mục phân cấp**: Các danh mục dùng chung phải tuân thủ phân cấp kế thừa dữ liệu; ví dụ `Danh mục Địa bàn` liên kết sang `Danh mục đơn vị`, và `Danh mục đơn vị` liên kết sang `Danh mục Phân loại đơn vị` — (tr.95).

---

### Yêu cầu phi chức năng, năng lực cán bộ, môi trường phát triển, độ phức tạp kỹ thuật và đào tạo chuyển giao
- Quy tắc xác định danh mục yêu cầu phi chức năng — Phải bao gồm tối thiểu 6 nhóm: yêu cầu về CSDL; yêu cầu bảo mật; yêu cầu mỹ thuật, kỹ thuật giao diện; yêu cầu ràng buộc logic nhập liệu trên giao diện; yêu cầu cài đặt, hạ tầng, đường truyền, an toàn vận hành, khai thác sử dụng; và các yêu cầu phi chức năng khác — (tr.97)
- Quy tắc phân tầng giải pháp an toàn bảo mật — Giải pháp an toàn bảo mật bắt buộc phân tách thành 4 lớp độc lập: Lớp 1: bảo mật hệ thống, Lớp 2: bảo mật đường truyền, Lớp 3: bảo mật ứng dụng, Lớp 4: bảo mật dữ liệu — (tr.98)
- Tiêu chuẩn bảo đảm an toàn máy chủ — Bắt buộc phải có xác thực và kiểm soát truy cập máy chủ; thực hiện cứng hoá máy chủ (vá lỗi hệ thống, kiểm soát nguồn gốc phần mềm cài đặt, vượt qua kiểm thử của các công cụ quét bảo mật); đáp ứng tiêu chuẩn bảo mật theo các cấp 1 - 2 - 3 — (tr.98)
- Tiêu chuẩn bảo đảm an toàn ứng dụng — Bắt buộc thực hiện cơ chế xác thực và kiểm soát quyền truy cập ứng dụng, đồng thời có giải pháp kỹ thuật đảm bảo tính toàn vẹn và an toàn dữ liệu — (tr.98)
- Tiêu chuẩn lập hồ sơ năng lực nhân sự dự án — Bắt buộc lập bảng yêu cầu năng lực chi tiết cho từng chức danh tham gia dự án: Giám đốc dự án, Quản trị dự án, Đội/Nhóm BA, Đội/Nhóm SA, Đội/Nhóm lập trình, Đội/Nhóm kiểm thử, Đội/Nhóm hỗ trợ — (tr.99)
- Tiêu chuẩn đánh giá môi trường phát triển và bảo trì — Phải xác định rõ quy trình phát triển phần mềm (theo mô hình RUP và mức độ hiểu biết RUP), phân tích ứng dụng tương tự, kiến trúc hướng đối tượng, đánh giá mức độ ổn định của yêu cầu và mức độ phức tạp của ngôn ngữ lập trình — (tr.100)
- Tiêu chuẩn đánh giá độ phức tạp kỹ thuật công nghệ — Bắt buộc làm rõ: mô hình kiến trúc tập trung hay phân tán; số lượng và vai trò các tầng trong mô hình đa tầng; giải pháp cân bằng tải ứng dụng (load balancing) và phân cụm dữ liệu (clustering); yêu cầu đáp ứng tức thời và thông lượng dữ liệu; hiệu quả trực tuyến; độ phức tạp xử lý nội bộ; khả năng tái sử dụng mã nguồn; tính dễ cài đặt; tính dễ sử dụng; khả năng chuyển đổi; khả năng xử lý đồng thời (Concurrent); các tính năng bảo mật đặc biệt; khả năng kết nối trực tiếp với hệ thống liên quan; và nhu cầu đào tạo đặc biệt — (tr.101)
- Quy trình triển khai và chuyển giao công nghệ — Quy trình triển khai phải gồm các bước: lập kế hoạch và ban hành quy trình triển khai -> triển khai thí điểm -> triển khai diện rộng và hỗ trợ sau triển khai — (tr.102)
- Tiêu chuẩn xây dựng công tác đào tạo — Kế hoạch đào tạo phải xác định đầy đủ 5 thành tố: Đối tượng đào tạo, Quy trình đào tạo, Cán bộ đào tạo, Nội dung/chương trình đào tạo, và Điều kiện phòng học/trang thiết bị đào tạo — (tr.102)
- Tiêu chuẩn bàn giao tài liệu đào tạo — Bắt buộc phải lập danh mục các loại tài liệu đào tạo cần xây dựng và bàn giao đầy đủ trước khi nghiệm thu chuyển giao — (tr.102)

---

### Tạo lập chuyển đổi CSDL, hỗ trợ sau triển khai, tổng mức đầu tư và giải pháp kiến trúc kỹ thuật chi tiết
- Quy tắc quản lý chuyển đổi và tạo lập CSDL — Bắt buộc phải lập danh sách chi tiết CSDL cần chuyển đổi và danh sách chi tiết dữ liệu cần tạo lập, kèm theo bản mô tả nghiệp vụ cụ thể cho từng hạng mục — (tr.103)
- Tiêu chuẩn thiết kế giao dịch CSDL tuân thủ thuộc tính ACID — Mọi giao dịch nghiệp vụ trong hệ thống phải đáp ứng đầy đủ 4 tiêu chí cốt lõi: Tính nguyên tử (Atomicity - trọn vẹn hoặc không thay đổi gì khi có sự cố), Tính nhất quán (Consistency - bảo toàn mối liên kết dữ liệu), Tính độc lập/cô lập (Isolation - các giao dịch đồng thời không ảnh hưởng lẫn nhau), và Tính bền vững (Durability - dữ liệu khôi phục nguyên trạng dù hệ thống gặp lỗi) — (tr.103)
- Quy trình tổ chức hỗ trợ sau triển khai — Kế hoạch hỗ trợ vận hành phải xác định rõ: khung thời gian cao điểm trong năm, hình thức hỗ trợ, định biên số lượng cán bộ hỗ trợ, quy trình 3 bước xử lý (vận hành sử dụng -> ghi nhật ký lỗi/yêu cầu -> phân loại yêu cầu), và cam kết thời gian phản hồi (SLA) — (tr.104)
- Quy tắc lập cấu trúc tổng mức đầu tư dự án công nghệ thông tin — Bắt buộc phải phân bổ đủ 6 nhóm chi phí: Chi phí xây lắp; Chi phí thiết bị (gồm xây dựng/nâng cấp phần mềm, hỗ trợ sau triển khai, đào tạo, tạo lập chuẩn hóa chuyển đổi dữ liệu); Chi phí quản lý dự án; Chi phí tư vấn (khảo sát/FS, thiết kế thi công và tổng dự toán, giám sát thi công); Chi phí khác (thẩm tra quyết toán, kiểm toán, lệ phí thẩm định); và Chi phí dự phòng — (tr.105)
- Tiêu chuẩn thiết kế kiến trúc Microservice (Layer A) — Phải thiết kế cổng API Gateway (Zuul) kết hợp dịch vụ chứng thực (Auth Service), cân bằng tải (Load Balancing) và phát hiện đăng ký dịch vụ (Eureka Service Registry) trước khi chuyển tiếp yêu cầu đến các Service nghiệp vụ; tách biệt rõ ràng kho dữ liệu trung gian (Staging Data), kho dữ liệu phân tích (Data Warehouse), kho lưu vết (Log - Data) và hệ thống phân tích nhật ký/giám sát (Log Analysis & System Monitoring) — (tr.106)
- Tiêu chuẩn tối ưu hóa thiết kế hệ thống theo 3 mục tiêu — Phải xác định rõ chỉ số đo lường và kiến trúc tương ứng cho từng mục tiêu:
  + Đối với High Availability: đo lường qua 4 nines (99.99%), 5 nines (99.999%), RTO, RPO; áp dụng kiến trúc Hot-Hot, Hot-Warm, Single Leader hoặc Leaderless nhằm loại bỏ single-point-of-failure — (tr.106)
  + Đối với High Throughput: đo lường qua QPS, TPS; áp dụng giải pháp Caching (CDN, App Cache) và xử lý bất đồng bộ qua Message Queue — (tr.106)
  + Đối với High Scalability: đo lường qua thời gian phản hồi (RT); áp dụng phân rã microservice, phân tách trách nhiệm và cân bằng tải động — (tr.106)
- Tiêu chuẩn thiết kế phân tầng ứng dụng phân tán — Bắt buộc phân tách rõ ràng 12 khối chức năng: (1) Proxy Gateway Routing, (2) Web apps, (3) Brokers, (4) WAS, (5) Authent & Verify Token, (6) Account Management, (7) Logging, (8) Action Log Analize, (9) Message Queue, (10) Jobs xử lý ngầm, (11) Hot Articles DB, (12) Discovery & Monitoring — (tr.107)
- Quy trình 7 bước tích hợp thông báo đẩy (Push Notification) — Quá trình gửi push notification chuẩn bắt buộc đi qua 7 bước tuần tự: 1. Đăng ký thông tin thiết bị lên FCM -> 2. Nhận Registration Token -> 3. Đồng bộ Registration Token về App Server -> 4. Phát lệnh gửi tin nhắn từ Console GUI hoặc App Server qua Firebase SDK/API -> 5. Lưu Message Store nếu thiết bị offline -> 6. Chuyển tiếp tin qua hạ tầng truyền tải theo nền tảng (Android / iOS APNs / Web Push) -> 7. Thiết bị nhận gói tin, hiển thị thông báo và điều hướng ứng dụng khi người dùng chạm vào — (tr.108)
- Tiêu chuẩn lựa chọn mô hình kiến trúc Client App — Tùy theo độ phức tạp nghiệp vụ và yêu cầu bảo trì mã nguồn, áp dụng chuẩn xác một trong các mô hình: MVC (đơn giản, View đọc trực tiếp Model), MVP (tách biệt hoàn toàn View và Model qua Presenter), MVVM (ràng buộc dữ liệu 2 chiều tự động qua View Model), MVVM-C (tách biệt luồng điều hướng màn hình ra Coordinator), hoặc VIPER (tách biệt tối đa giữa View, Interactor, Presenter, Entity và Router cho các dự án quy mô lớn) — (tr.108)

---

## Biểu mẫu, cột, trường, ID

### VII.1.2 Các thông số chủ yếu (trang 91-96)
### 1. Mẫu biểu đặc tả Use Case (tr.96)
- Bảng đặc tả use case chuẩn gồm các trường thông tin bắt buộc:
  - `Mã/ Số Usecase` (Ví dụ: `01`)
  - `Tên UseCase` (Ví dụ: `Đăng nhập vào CSDLQG`)
  - `Độ phức tạp` (Giá trị: `Đơn giản` / Phức tạp)
  - `Mô tả Usecase`
  - `Tác nhân`: `Chính` và `Phụ`
  - `Điều kiện thực hiện`
  - `Kết quả thực hiện`
  - `ĐẶC TẢ CHỨC NĂNG`:
    - Bảng `Luồng sự kiện chính/ Kịch bản chính` (2 cột: `Actor thao tác`, `Hệ thống hoạt động`)
    - Mục `Luồng sự kiện phát sinh/ Kịch bản phát sinh`

### 2. Mẫu form đăng nhập (tr.96)
- Tên Form: `Thông tin đăng nhập`
  - Trường 1: `Tên đăng nhập` (ô nhập text)
  - Trường 2: `Mật khẩu` (ô nhập password)
  - Nút bấm: `Đăng nhập` (button)

### 3. Danh sách các vai trò / Tác nhân (Actor) trong hệ thống (tr.96)
- `QTHT` (Quản trị hệ thống)
- `QTĐV` (Quản trị đơn vị)
- `LĐ-BTC` (Lãnh đạo Bộ Tài chính)
- `CBNV-BTC` (Cán bộ nhân viên Bộ Tài chính)
- `LĐ đơn vị cấp 1`, `LĐ đơn vị cấp 2`, `LĐ đơn vị cấp 3`, `LĐ đơn vị cấp 4` (Lãnh đạo đơn vị các cấp)
- `CBNV đơn vị cấp 1`, `CBNV đơn vị cấp 2`, `CBNV đơn vị cấp 3`, `CBNV đơn vị cấp 4` (Cán bộ nhân viên đơn vị các cấp)
- `HT SSO` (Hệ thống Single Sign-On - tác nhân phụ)

---

### Yêu cầu phi chức năng, năng lực cán bộ, môi trường phát triển, độ phức tạp kỹ thuật và đào tạo chuyển giao
- Bảng danh mục chức danh nhân sự dự án cần lập yêu cầu năng lực chi tiết:
  1. Giám đốc dự án
  2. Quản trị dự án
  3. Đội/ Nhóm BA (Business Analyst)
  4. Đội/ Nhóm SA (System Architect)
  5. Đội/ Nhóm lập trình (Developers)
  6. Đội/ Nhóm kiểm thử (Testers / QA / QC)
  7. Đội/ Nhóm hỗ trợ (Support Team)
- Các tiêu chí trong hồ sơ yêu cầu môi trường phát triển:
  - Quy trình phát triển: RUP (Rational Unified Process)
  - Mức độ am hiểu RUP
  - Ứng dụng tương tự tham chiếu
  - Phương pháp luận: Hướng đối tượng (Object-Oriented)
  - Độ ổn định của yêu cầu nghiệp vụ
  - Mức độ phức tạp của ngôn ngữ lập trình
- Các trường thông số kỹ thuật công nghệ:
  - Kiểu kiến trúc: Tập trung / Phân tán
  - Danh sách các tầng trong mô hình đa tầng (Multi-tier)
  - Cơ chế cân bằng tải ứng dụng: Load balancing
  - Cơ chế phân cụm dữ liệu: Clustering
  - Số lượng người dùng/phiên đồng thời: Concurrent users
  - Thông lượng (Throughput) và thời gian đáp ứng (Response time)
- Các trường quản lý công tác đào tạo và chuyển giao:
  - Kế hoạch và quy trình triển khai
  - Phạm vi và tiêu chí triển khai thí điểm
  - Danh sách đối tượng đào tạo
  - Quy trình đào tạo
  - Danh sách cán bộ đào tạo
  - Chương trình, đề cương nội dung đào tạo
  - Yêu cầu cơ sở vật chất, phòng học, trang thiết bị phục vụ đào tạo
  - Kênh và hình thức hỗ trợ đào tạo
  - Danh sách các loại tài liệu đào tạo cần chuyển giao

---

### Tạo lập chuyển đổi CSDL, hỗ trợ sau triển khai, tổng mức đầu tư và giải pháp kiến trúc kỹ thuật chi tiết
### 1. Bảng cấu trúc chi phí Tổng mức đầu tư (tr.105)
| Cấp 1 (Khoản mục chi phí) | Cấp 2 (Nội dung chi tiết cấu thành) |
| :--- | :--- |
| **1. Chi phí xây lắp** | Xây lắp phụ trợ hạ tầng |
| **2. Chi phí thiết bị** | - Chi phí xây dựng / nâng cấp phần mềm<br>- Hỗ trợ sau triển khai<br>- Đào tạo<br>- Tạo lập, chuẩn hoá, chuyển đổi dữ liệu |
| **3. Chi phí quản lý dự án** | Quản lý dự án theo quy định hiện hành |
| **4. Chi phí tư vấn** | - Khảo sát phục vụ lập dự án, lập báo cáo nghiên cứu khả thi (FS)<br>- Chi phí lập thiết kế thi công và tổng dự toán<br>- Chi phí giám sát thi công |
| **5. Chi phí khác** | - Chi phí thẩm tra phê duyệt, quyết toán dự án hoàn thành<br>- Chi phí kiểm toán<br>- Lệ phí thẩm định dự án đầu tư |
| **6. Chi phí dự phòng** | Dự phòng trượt giá và dự phòng phát sinh khối lượng |

### 2. Danh mục các trường tham số hệ thống Push Notification (tr.108)
- `Sender ID`: Mã số định danh duy nhất của máy chủ ứng dụng (Ví dụ: `<fcm-sender-id>`).
- `API Key`: Khóa bảo mật do FCM cấp để xác thực quyền gửi tin của App Server (Ví dụ: `<fcm-api-key>`).
- `APP ID`: Chuỗi định danh duy nhất của gói ứng dụng Client (Ví dụ: `<firebase-app-id>`).
- `Registration Token` (Instance ID): Mã định danh duy nhất của ứng dụng cài đặt trên một thiết bị cụ thể (Ví dụ: `<fcm-registration-token>`).

### 3. Bảng mã định danh thành phần kiến trúc hệ thống (tr.106, 107)
- **Mã định danh chữ cái trên sơ đồ toàn cảnh hệ thống (tr.106):**
  - `A`: Máy chủ ứng dụng tại các đơn vị
  - `B`: Staging Data (Dữ liệu trung gian)
  - `C`: Máy chủ chuyển đổi số liệu
  - `D`: Micro-services Servers
  - `E`: Log - Data (Dữ liệu nhật ký)
  - `F`: Log Analysis & System Monitoring (Phân tích nhật ký & Giám sát hệ thống)
  - `G`: Cụm máy chủ phần mềm tác nghiệp trên kho
  - `H`: Cụm máy chủ SSO & Quét hồ sơ
  - `I`: DB Servers của các ứng dụng khác
  - `J`: Data Ware-House (Kho dữ liệu tập trung)
- **Mã định danh số tròn đỏ trên sơ đồ kiến trúc ứng dụng (tr.107):**
  - `(1)`: Proxy Gateway Routing
  - `(2)`: Web apps
  - `(3)`: Brokers
  - `(4)`: WAS (Web Application Server)
  - `(5)`: Authent
  - `(6)`: Account management
  - `(7)`: Logging
  - `(8)`: Action log analize
  - `(9)`: Message queue
  - `(10)`: Jobs
  - `(11)`: Hot articles
  - `(12)`: Discovery & Monitoring

---

## Liên kết

### VII.1.2 Các thông số chủ yếu (trang 91-96)
- **Liên kết kế thừa**: Tiếp nối trực tiếp từ S04-c015 (trang 85–90) phân rã từ sơ đồ kiến trúc tổng thể Layer A–J sang các Layer chi tiết G (SSO), H (Tác nghiệp), I (Chuyển đổi dữ liệu/OCR).
- **Liên kết use case và cơ sở dữ liệu**:
  - Gói chức năng tài sản trên 500tr và dưới 500tr liên kết đồng bộ dữ liệu với `Data Ware-House (J)` qua các `Services đồng bộ thông tin TS`, `Services đồng bộ hoạt động khai thác TS`, `Services đồng bộ báo cáo` (tr.92, 94).
  - Gói `Quản lý Danh mục` liên kết cấu trúc thứ bậc danh mục (Địa bàn → Đơn vị → Phân loại đơn vị) đồng thời cấp dịch vụ cho cả hai phân hệ trên 500tr và dưới 500tr (tr.94, 95).
- **Liên kết truy vết phương pháp luận**: Chuỗi hình minh họa tr.96 là ví dụ thực tế hướng dẫn cách thức liên kết truy vết từ khâu khảo sát quy trình nghiệp vụ (Swimlane) đến thiết kế kiến trúc hệ thống, biểu đồ ca sử dụng và bảng đặc tả ca sử dụng chi tiết trong tài liệu Detail Design.

---

### Yêu cầu phi chức năng, năng lực cán bộ, môi trường phát triển, độ phức tạp kỹ thuật và đào tạo chuyển giao
- Liên kết trước: Tiếp nối các mục VII.1.1 (Yêu cầu chức năng) và VII.1.2 trong cấu trúc tài liệu thiết kế chi tiết (S04).
- Liên kết sau: Kết nối trực tiếp với mục VII.3 (Tạo lập, chuyển đổi CSDL), VII.4 (Hỗ trợ sau triển khai), VII.5 (Tổng mức đầu tư) ở phần c018 (trang 103 – 108).
- Liên kết kỹ thuật:
  - Khái niệm Load balancing, CSDL, Datawarehouse, Multi-tier tại trang 98, 101 làm tiền đề cho kiến trúc Microservice, Eureka, Zuul, F5, Load balancer ở trang 106 – 107.

---

### Tạo lập chuyển đổi CSDL, hỗ trợ sau triển khai, tổng mức đầu tư và giải pháp kiến trúc kỹ thuật chi tiết
- Liên kết trước: Kế thừa trực tiếp các yêu cầu phi chức năng, năng lực cán bộ và độ phức tạp kỹ thuật công nghệ từ phần c017 (trang 97 – 102).
- Liên kết nội bộ:
  - Khái niệm CSDL và Datawarehouse ở trang 98 liên kết chặt chẽ với nguyên lý ACID (trang 103), Staging Data, Data Ware-House và Log Data (trang 106).
  - Yêu cầu Load balancing và Clustering ở trang 101 được cụ thể hóa thành kiến trúc Zuul, Eureka, F5, Message Queue và Microservices ở trang 106, 107.
  - Phân vùng Client 1, Client 2 ở trang 98 được mở rộng thành kiến trúc chi tiết Client App (MVC/MVP/MVVM/VIPER) và luồng Push Notification ở trang 108.

---

## Chỗ chưa rõ

### VII.1.2 Các thông số chủ yếu (trang 91-96)
- Toàn bộ 6 hình ảnh từ `tr091.jpg` đến `tr096.jpg` đều mở xem được rõ nét, đọc trọn vẹn văn bản và sơ đồ.
- Chỗ chưa kiểm chứng:
  - Tiêu đề mục ở trang 93 ghi dính chữ nguyên văn: `Layer I – Chuyển đổi dữliệu` (chưa kiểm chứng lý do kỹ thuật nối liền chữ "dữ" và "liệu").
  - Hai hình minh họa SSO ở trang 91 (nguồn `levelupcoding.co` và `blog.bytebytego.com`) được trích dẫn làm tài liệu đối chiếu nguyên lý công nghệ, không phải do nhóm dự án tự thiết kế.
  - Các vai trò viết tắt ở trang 96: `QTHT`, `QTĐV`, `LĐ-BTC`, `CBNV-BTC` được hiểu phổ biến là Quản trị hệ thống, Quản trị đơn vị, Lãnh đạo Bộ Tài chính, Cán bộ nhân viên Bộ Tài chính (chưa kiểm chứng bảng giải thích viết tắt chính thức trong phần thuật ngữ đầu sách).

### Yêu cầu phi chức năng, năng lực cán bộ, môi trường phát triển, độ phức tạp kỹ thuật và đào tạo chuyển giao
- Tình trạng xem hình: Đã mở xem đầy đủ và rõ ràng cả 6 ảnh: `tr097.jpg`, `tr098.jpg`, `tr099.jpg`, `tr100.jpg`, `tr101.jpg`, `tr102.jpg`. Không có hình nào không xem được.
- Lỗi chính tả nguyên văn từ tài liệu gốc cần lưu ý:
  - Trang 98: ghi "Tiểu chuẩn bảo mật (theo các cấp 1 2 – 3)" thay vì "Tiêu chuẩn".
  - Trang 100: ghi "Quy tình phát triển phần mềm" thay vì "Quy trình".
  - Trang 101: ghi lỗi font "đáp ứng tức thời à đảm bảo thông lượng" (chữ "à" thay thế cho dấu mũi tên "->"); ghi "bảo mật đặt biệt" thay vì "đặc biệt".
  - Trang 102: ghi "Quy trình đao tạo" thay vì "đào tạo"; "Xây dung" thay vì "Xây dựng"; và viết dính chữ "vềphòng học, trang thiết bịphục vụđào tạo".
- Chỗ chưa rõ, chưa kiểm chứng về nội dung:
  - Trang 98: Sơ đồ chỉ vẽ khái quát khối Trung tâm dữ liệu (chứa Datawarehouse và Ứng dụng chính) kết nối tới Client 1 và Client 2 mà không chú thích cụ thể giao thức mạng (HTTP/HTTPS, VPN, Leased Line hay Private WAN) hay cơ chế phân tách vùng mạng DMZ/Internal (chưa kiểm chứng).
  - Trang 98: Dòng "Tiểu chuẩn bảo mật (theo các cấp 1 2 – 3)" không định nghĩa rõ áp dụng theo bộ tiêu chuẩn an toàn thông tin nào (ví dụ: cấp độ an toàn thông tin theo Nghị định 85/2016/NĐ-CP của Việt Nam, hay tiêu chuẩn TCVN, ISO 27001) (chưa kiểm chứng).
  - Trang 100: Dòng "Độ ổn định của yêu cầu ?" có dấu hỏi chấm ở cuối, chưa rõ là câu hỏi để đánh giá rủi ro dự án hay là một tiêu chí định lượng (chưa kiểm chứng).
  - Trang 100: Dòng "Dùng ngôn ngữ lập trình loại khó" không liệt kê danh sách cụ thể các ngôn ngữ lập trình thuộc phân loại này (chưa kiểm chứng).

### Tạo lập chuyển đổi CSDL, hỗ trợ sau triển khai, tổng mức đầu tư và giải pháp kiến trúc kỹ thuật chi tiết
- Tình trạng xem hình: Đã mở xem đầy đủ và rõ ràng cả 6 ảnh: `tr103.jpg`, `tr104.jpg`, `tr105.jpg`, `tr106.jpg`, `tr107.jpg`, `tr108.jpg`. Không có hình nào không xem được.
- Lỗi chính tả và thuật ngữ nguyên văn từ tài liệu gốc cần lưu ý:
  - Trang 103: Viết dính chữ trong định nghĩa Atomicity ("thểhiểu", "dữliệu", "sẽkhông", "sựthay", "vềdữliệu", "sựcốtiến").
  - Trang 106: Tên cổng API Gateway ghi là `GateWay Zuui` (chữ "l" bị in nhầm thành "i" của Spring Cloud Netflix Zuul).
  - Trang 107: Ghi `Verify tokent` (thừa chữ "t" ở cuối từ token); ghi `Action log analize` (viết sai chính tả chữ analyze); ghi `Config Hotest Article` (viết thiếu một chữ "t" trong hottest).
  - Trang 108: Trong bảng thông số, cột định nghĩa của Sender ID ghi ngữ pháp tiếng Anh nguyên văn: `It is a unique numerical value that used to identify the app server.` (thiếu động từ "is" trước used).
- Chỗ chưa rõ, chưa kiểm chứng về nội dung:
  - Trang 105: Cơ cấu chi phí Tổng mức đầu tư tham chiếu theo quy định định mức chi phí dự án CNTT sử dụng nguồn vốn ngân sách nhà nước tại Việt Nam (theo Nghị định 73/2019/NĐ-CP hoặc các văn bản hướng dẫn của Bộ Thông tin & Truyền thông), tuy nhiên tài liệu không trích dẫn số hiệu văn bản pháp lý cụ thể (chưa kiểm chứng).
  - Trang 106 & 107: Sơ đồ toàn cảnh hệ thống có các nút đánh chữ cái `A` đến `J`, trong đó một số nhãn như `Layer A – Microservice` được phóng to chi tiết, nhưng các Layer hoặc thành phần tương ứng với các chữ cái khác (C, D, G, H, I) không có slide phóng to chi tiết đi kèm trong phạm vi trang này (chưa kiểm chứng).
  - Trang 107: Cơ chế phân tải giữa thiết bị phần cứng `F5` và phần mềm `Proxy Gateway Routing` chưa ghi rõ là chạy song song theo tầng hay F5 chỉ đóng vai trò phân tải tầng mạng L4 còn Proxy Gateway Routing làm reverse proxy L7 (chưa kiểm chứng).
