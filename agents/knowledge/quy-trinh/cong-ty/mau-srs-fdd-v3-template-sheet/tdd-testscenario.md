---
id: Design:cong-ty-mau-srs-fdd-v3-tdd-testscenario
kind: Design
title: Sheet TDD-TestScenario trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet TDD-TestScenario srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet TDD-TestScenario của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet TDD-TestScenario

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet TDD-TestScenario phần 1/1
- Quy tắc điều hướng theo Geo-IP (i18n Redirection): Hệ thống tự động xác định khu vực truy cập qua địa chỉ IP:
  + Người dùng truy cập từ IP trong Hàn Quốc thì điều hướng vào `toktak.ai/K`.
  + Người dùng truy cập từ bên ngoài Hàn Quốc thì hệ thống tự động chuyển hướng đến `toktak.ai/g`.
  + Nếu người dùng tự ý sửa URL/chuyển đổi giữa link `K` và `G`, hệ thống bắt buộc phải tự động điều hướng trở về đúng khu vực truy cập thực tế theo IP của họ — (sheet TDD-TestScenario, ô B5:B6).
- Quy tắc phân tách giữa giao diện ngôn ngữ và chính sách thanh toán (Payment Isolation):
  + Người dùng không tự ý đổi được URL giữa `K` và `G`, nhưng vẫn được phép tùy ý thay đổi ngôn ngữ hiển thị trên giao diện website.
  + Chính sách thanh toán phân biệt tuyệt đối theo khu vực: Bản `K` bắt buộc thanh toán theo chính sách và cổng thanh toán nội địa Hàn Quốc (Toss); bản `G` bắt buộc thanh toán theo chính sách và cổng thanh toán quốc tế (Paypal) — (sheet TDD-TestScenario, ô B7, B79).
- Tiêu chuẩn phạm vi ngôn ngữ kiểm thử:
  + Hệ thống hỗ trợ tổng cộng 11 ngôn ngữ khác nhau — (sheet TDD-TestScenario, ô A1).
  + Kiểm thử giao diện (UI) không vỡ hoặc hiển thị xấu: bắt buộc kiểm tra đủ trên 8 ngôn ngữ — (sheet TDD-TestScenario, ô C88).
  + Kiểm thử thành phẩm nội dung tạo ra (image, video, blog): bắt buộc tạo thử mỗi ngôn ngữ một sản phẩm (tổng cộng tạo 08 sản phẩm cho 8 ngôn ngữ để kiểm tra title, text mô tả, transcription, voice trong video, chữ hiển thị trên ảnh) — (sheet TDD-TestScenario, ô C86).
- Quy trình kiểm thử luồng thanh toán (Payment flow):
  + Phải kiểm tra trên đủ 03 màn hình: màn hình danh sách gói, màn hình thanh toán, màn hình lịch sử thanh toán (history) — (sheet TDD-TestScenario, ô C78).
  + Mỗi bản (K và G) chỉ cần mua thử một gói thanh toán.
  + Thông báo gửi về sau thanh toán và Email xác nhận thanh toán phải hiển thị theo hai ngôn ngữ: Korean và English — (sheet TDD-TestScenario, ô C80).
- Tiêu chuẩn quản lý và clone dữ liệu cấu hình trên Admin Site:
  + Toàn bộ cấu hình hệ thống trên trang Admin (template media, caption, message/notif, prompt samples cho AI Generator, voice, tone, intro/outro, background music, caption style) phải được sao chép (clone) đầy đủ từ bản tiếng Hàn (Ko) sang các ngôn ngữ khác — (sheet TDD-TestScenario, ô B82, C82).
  + Quy trình clone: Hiện tại trang Admin chưa có tính năng clone giao diện cho ngôn ngữ mới; bắt buộc phải chạy script DB (Script của Bảo) để nhân bản cấu hình và kiểm tra trực tiếp trong DB bằng SQL query (Hương phụ trách) — (sheet TDD-TestScenario, ô F82).
  + Phân biệt dữ liệu: Dữ liệu tự động clone qua script DB vs. Dữ liệu bắt buộc phải nhập/tạo thủ công trên trang Admin — (sheet TDD-TestScenario, ô F82).
  + Quy định logic flow: Phải vẽ Logic Flow chỉ định rõ cấu hình nào trên Admin thì tác động trực tiếp đến thành phần nào trong các chức năng tạo content của AI Image, Video, Blog — (sheet TDD-TestScenario, ô F82).
- Tiêu chuẩn kiểm thử tính năng sinh nội dung AI (AI Generator):
  + Kiểm tra cơ chế prompt ẩn của hệ thống kết hợp lồng ghép placeholder nhập liệu của người dùng — (sheet TDD-TestScenario, ô C83).
  + Kiểm tra các prompt mẫu (prompting samples) đã được biên dịch theo đúng các ngôn ngữ mục tiêu — (sheet TDD-TestScenario, ô C83).
  + Kiểm tra xử lý lỗi khi cào dữ liệu từ Shopee (link lỗi crawl), lỗi sinh dữ liệu từ server (tạo false), và popup hiển thị thông báo thành công — (sheet TDD-TestScenario, ô F92).
- Tiêu chuẩn kiểm thử bao phủ toàn bộ Sitemap:
  + Bắt buộc duyệt qua tất cả các trang trên ứng dụng và bảo đảm text hiển thị đúng ngôn ngữ đang chọn — (sheet TDD-TestScenario, ô B28).
  + Các trang không cần test hoặc bỏ qua: Trang chọn ngôn ngữ làm việc (là precondition, estimate 0.0); Follow Us (đang hiển thị tiếng Anh mặc định, estimate 0.0); Service Guide Book (estimate 0.0); Customer Service (trùng với phần 9 nên bỏ, estimate 0.0); Danh sách thông báo Notification (bỏ qua list, không cần dịch, chỉ kiểm tra giao diện estimate 0.5) — (sheet TDD-TestScenario, ô C75, B104, B105, C107, C108).
- Công thức tính toán dự toán công sức kiểm thử (Estimating formulas):
  + Công thức tổng estimate UI các màn con tại D87: `=sum(D88:D116)`.
  + Công thức tính công sức quy đổi tại F87: `=8*D87/6.4 / 8` — (sheet TDD-TestScenario, ô D87, F87).

### hình của sheet TDD-TestScenario (1-3)
- Quy tắc kiểm thử phân vùng IP và tài khoản: Sử dụng VPN (NodeVPN/NordVPN) chuyển đổi giữa IP Hàn Quốc (K) và Quốc tế (G) trước khi login để xác thực hành vi hệ thống — `Sử dụng NodeVPN để đổi IP cho K và G / Đổi IP và login` — (sheet TDD-TestScenario, Hình 1).
- Quy tắc định tuyến base path theo IP và theo Country của tài khoản: IP hoặc tài khoản Korea định tuyến vào `/k`, IP hoặc tài khoản Global định tuyến vào `/g` — `Korea IP: /k`, `Global Ip: /g` — (sheet TDD-TestScenario, Hình 2).
- Quy trình định tuyến 2 lớp: Lớp 1 kiểm tra IP ở trang `Publish Page` để load locale ban đầu; Lớp 2 sau khi đăng nhập SSO (Google/Facebook) kiểm tra `country của tài khoản đã đăng ký` để gán lại basePath và `Load Localizing` tương ứng — (sheet TDD-TestScenario, Hình 2).
- Quy tắc tích hợp cổng thanh toán theo khu vực địa lý: Khách hàng khu vực Hàn Quốc (K) sử dụng Toss (`K --> toss`), khách hàng Quốc tế (G) sử dụng Paypal (`G --> Paypal`) — (sheet TDD-TestScenario, Hình 1).
- Tiêu chuẩn kiểm thử đa ngôn ngữ (i18n): Kiểm tra tối thiểu 8 ngôn ngữ đã dịch hết chưa qua file Excel và form quản lý ngôn ngữ; đảm bảo Tiếng Anh và Tiếng Việt dịch đủ tất cả thành phần — `Kiểm tra 8 ngôn ngữ đã dịch hết chưa (sử dụng excel, module quản lý ngôn ngữ )`, `Tiếng Anh và Việt đã đảm bảo dịch đủ hết các thành phần?` — (sheet TDD-TestScenario, Hình 1).
- Tiêu chuẩn xử lý tràn giao diện (UI text length): Khi bản dịch dài vượt kích thước cố định (`fixed size`), không giữ nguyên bản dịch dài mà dùng AI/ChatGPT để dịch rút gọn theo nghĩa ngắn hơn — `Tìm text theo chiều dài (nếu quá fixed size )`, `Dùng AI/ ChatGPT để dịch theo nghĩa ngắn hơn` — (sheet TDD-TestScenario, Hình 1).
- Tiêu chuẩn nghiệm thu giao diện ngôn ngữ tự động bằng AI: Chụp ảnh màn hình Home của từng ngôn ngữ gửi ChatGPT kiểm tra độ hoàn thiện giao diện, nghiệm thu hoàn tất cho 11 ngôn ngữ — `Mỗi ngôn ngữ làm với màn Home, chụp màn hình rồi gửi ChatGPT để kiểm tra -----> done cho 11 ngôn ngữ` — (sheet TDD-TestScenario, Hình 1).
- Quy trình vòng đời tài liệu / sản phẩm (Scenario Lifecycle): Trải qua 4 giai đoạn tuần tự từ thanh toán -> khởi tạo: Payment (Package -> Collaborate -> Draft first version -> Submit) -> Phase 3: Deliver (Deliver -> Print / email -> Publish) -> Phase 4: Store / Archive (Active or inactive -> Retention / Removal) — (sheet TDD-TestScenario, Hình 2).
- Tiêu chuẩn cấu trúc Site Map hệ thống: Phân chia làm 11 phân hệ rõ rệt, đánh số phân cấp từ `0. Home Page` đến `10. Upload SNS`, mỗi màn hình có mã số phân cấp dạng `X.Y` — (sheet TDD-TestScenario, Hình 3).

---

## Biểu mẫu, cột, trường, ID

### sheet TDD-TestScenario phần 1/1
- Bảng "Test planing and Assignment" (A73:F116):
  + Cột `No` (cột A): Mã định danh ID phân cấp (1.0, 2.0, A, 6.0, 6.1, 6.2, 6.3, B, 3.0, 4.0, 5.0, 5.1, 5.2, C, 7.0, a, b, 1.0, 1.1, 1.2, 0-1, 2.0, 2.1, 2.2, 2.3, 3.0, 3.1, 3.2, 3.3, 3.4, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 9.1, 9.2, 9.3, 10.0, 10.1, 10.2, 10.3).
  + Cột `Module` (cột B): Tên phân hệ hoặc màn hình kiểm thử.
  + Cột `Note` (cột C): Hướng dẫn, điều kiện tiên quyết (preconditional), hoặc lưu ý kỹ thuật.
  + Cột `Estimate` (cột D): Công sức dự toán (man-day / giờ):
    * Các ô nhập giá trị số thực: `0.0`, `0.25`, `0.5`, `1.0`, `2.0`, `6.4`.
    * Ô chứa công thức: Ô D87 chứa `=sum(D88:D116)`.
  + Cột `Assign` (cột E): Phân công nhân sự kiểm thử: `All`, `Thu Hà`, `Mr. Mo`, `Thu`, `Thuw ?????`, danh sách nhóm `Phong, Thư - Thu - Hương, Thu Hà, Hiền, Việt, Sơn, Minh, Đông`.
  + Cột `Note` (cột F): Ghi chú phân công chi tiết, phân rã công việc hoặc công thức tính toán:
    * Ô chứa công thức: Ô F87 chứa `=8*D87/6.4 / 8`.
    * Các ô nhập văn bản: F82, F92, F93, F104, F106.
  + Dropdown/Validation: Không có validation trong sheet.

### hình của sheet TDD-TestScenario (1-3)
### 1. Bảng danh mục màn hình và mã ID trong Site Map (Hình 3)
| Nhóm màn hình / Phân hệ | Mã ID màn hình | Tên màn hình / Chức năng | Ghi chú cấu trúc |
| :--- | :--- | :--- | :--- |
| `0. Home Page` | `0.0` | `Home Page` | Màn hình trang chủ chính |
| `0. Home Page` | `0.2` | `Sign In/Sign Up` | Màn hình đăng nhập / đăng ký (liên kết 2 chiều với 0.0) |
| `1. Create Content` | `1.0` | `Custom Content (PopUp)` | Cửa sổ popup tạo nội dung tùy biến |
| `1. Create Content` | `1.1` | `Choose Template` | Bước chọn mẫu thiết kế |
| `1. Create Content` | `1.1` | `AI Face & Scripts` | Bước chọn khuôn mặt AI và kịch bản |
| `1. Create Content` | `1.1` | `Choose Video Option` | Bước cấu hình tùy chọn video |
| `1. Create Content` | `1.2` | `Creating Content` | Màn hình tiến trình đang tạo nội dung |
| `1. Create Content` | `1.3` | `Content Created` | Màn hình thông báo đã tạo xong nội dung |
| `1. Create Content` | `1.4` | `Upload Content` | Màn hình tải/xuất bản nội dung |
| `0-1. Generative AI` | `0.1` | `Explore Tab` | Tab khám phá tính năng AI |
| `0-1. Generative AI` | `0.1` | `AI Created Tab` | Tab các tác phẩm do AI tạo ra |
| `2. My Content` | `2.1` | `My Content_Posted` | Danh sách nội dung đã đăng |
| `2. My Content` | `2.2` | `My Content_Temporary Storage` | Danh sách nội dung lưu tạm |
| `2. My Content` | `2.3` | `My Content_AI Created` | Danh sách nội dung AI tạo |
| `3. Multilink` | `3.1` | `Multilink` | Màn hình tổng quan liên kết đa kênh |
| `3.1 Multilink` (con) | `3.2` | `Multilink_Edit Content` | Chỉnh sửa nội dung multilink |
| `3.1 Multilink` (con) | `3.3` | `Multilink_Edit Style` | Chỉnh sửa giao diện/style multilink |
| `3.1 Multilink` (con) | `3.4` | `Multilink_Edit Product` | Chỉnh sửa sản phẩm liên kết multilink |
| `4. Follow Us` | `4.1` | `Follow Us` | Màn hình kênh theo dõi mạng xã hội (card màu tím) |
| `5. Service Guidebook` | `5.1` | `Service Guidebook` | Sổ tay hướng dẫn sử dụng dịch vụ |
| `6. Payment` | `6.1` | `Pricing_Personal` | Gói giá thanh toán cá nhân |
| `6. Payment` | `6.2` | `Pricing_Business` | Gói giá thanh toán doanh nghiệp |
| `7. Customer Service` | `7.1` | `Customer Service` | Màn hình chăm sóc khách hàng (card màu tím) |
| `8. Notification` | `8.1` | `Notification` | Màn hình danh sách thông báo hệ thống |
| `9. My Page` | `9.1` | `My Page_My Information` | Quản lý thông tin cá nhân |
| `9. My Page` | `9.2` | `My Page_Data Plan` | Quản lý gói cước dữ liệu |
| `9. My Page` | `9.3` | `My Page_Social Channel Management` | Quản lý kết nối các kênh mạng xã hội |
| `10. Upload SNS` | `10.1` | `Upload SNS_Upload Media` | Tải lên tệp đa phương tiện lên SNS |
| `10. Upload SNS` | `10.2` | `Upload SNS_Upload Media` | Xác nhận / cấu hình đăng tải SNS |
| `10. Upload SNS` | `9.3` | `My Page_Social Channel Management` | Khối liên kết chuyển tiếp tới cấu hình mạng xã hội |

### 2. Các tham số, cấu hình router và cổng tích hợp (Hình 1, Hình 2)
| Tham số / Giá trị | Phân loại | Giá trị cụ thể | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- |
| `basePath Korea` | Router URL | `/k` | Đường dẫn gốc định tuyến cho người dùng khu vực Hàn Quốc |
| `basePath Global` | Router URL | `/g` | Đường dẫn gốc định tuyến cho người dùng khu vực Quốc tế |
| `Cổng thanh toán K` | Payment Gateway | `toss` | Cổng thanh toán nội địa Hàn Quốc Toss Payments |
| `Cổng thanh toán G` | Payment Gateway | `Paypal` | Cổng thanh toán quốc tế PayPal |
| `Phương thức SSO` | Xác thực (Auth) | `Google`, `Facebook` | Đăng nhập một lần qua Google hoặc Facebook |
| `Số ngôn ngữ kiểm tra` | Chỉ số i18n | `8 ngôn ngữ` (gốc) -> `11 ngôn ngữ` (hoàn tất) | Số lượng bộ ngôn ngữ hỗ trợ trên giao diện |

---

## Liên kết

### sheet TDD-TestScenario phần 1/1
- Liên kết ngoại:
  + URL `http://toktak.ai/K` tại ô B5 để test khu vực Hàn Quốc.
  + URL Google Drive `https://drive.google.com/file/d/1f17gXl47dN3au4cKgyYewWNwMy6KwwTL/view?usp=sharing` tại ô B27 trỏ tới tài liệu quy trình "i18n-UserJourney - Test Scenario.pdf".
- Liên kết nội bộ với template SRS/FDD:
  + Sheet này là kịch bản kiểm thử (Test Scenario) thuộc quy trình thiết kế hướng kiểm thử (TDD) kiểm chứng cho toàn bộ các chức năng và kiến trúc kỹ thuật đã được thiết kế tại sheet `Functions_Services_Detail_Desig` (phần c038 và c039).
  + Các đối tượng kỹ thuật tại c039 (FastAPI, Python, WebSocket, Redis, RabbitMQ, Elasticsearch) khớp với các chức năng tạo content bằng AI, xử lý background job, notification và crawler nêu trong sheet này.

### hình của sheet TDD-TestScenario (1-3)
- **Sheet `TDD-TestScenario`**:
  - Hình 1, 2, 3 là bộ tài liệu đặc tả kịch bản kiểm thử (Test Scenario) trực quan, liên kết với các bảng ca kiểm thử (Test Cases), kịch bản UAT và danh mục kịch bản tích hợp của sheet `TDD-TestScenario`.
- **Sheet `Functions_Services_Detail_Desig`**:
  - Module `1. Create Content` (màn hình 1.0 đến 1.4 trên Site Map ở Hình 3) liên kết trực tiếp với tiến trình tạo nội dung 8 bước ở Hình 7 của sheet `Functions_Services_Detail_Desig` (`Execute 8 steps to create content`).
  - Phân hệ `Payment` (Hình 1, 2 và màn 6.1, 6.2 trên Site Map) liên kết với cấu trúc tài khoản người dùng (`customer`, `admin`) và dịch vụ tài khoản ở Hình 9 của sheet `Functions_Services_Detail_Desig`.
- **Liên kết giữa các hình**:
  - Mũi tên trục dọc đi ra từ đáy khối `Login` ở Hình 2 liên kết trực tiếp tới mũi tên đầu vào có nhãn `Site Map` tại Hình 3.
  - Phân vùng địa lý K (Korea) và G (Global) tại Hình 1 liên kết đồng bộ với việc chia router `/k` và `/g` ở Hình 2.

---

## Chỗ chưa rõ

### sheet TDD-TestScenario phần 1/1
- Không xem được 3 hình vẽ trong sheet gốc:
  + Metadata sheet ghi nhận có 3 ảnh nhúng, bao gồm sơ đồ luồng kiểm tra được dẫn chiếu tại ô B4: `- Tham khảo sơ đồ bên, đi từ trên xuống:` nhưng bộ tài liệu trích xuất dạng văn bản không có các file hình ảnh này, không thể xem chi tiết hình ảnh sơ đồ.
- Tài liệu PDF bên ngoài: File `i18n-UserJourney - Test Scenario.pdf` gắn link Google Drive tại B27 chưa được tải về cục bộ, nội dung sitemap chi tiết bên trong file này chưa kiểm chứng trực tiếp.
- Các vấn đề còn để ngỏ/chưa chốt trong dự án (nợ kỹ thuật & nhân sự):
  + Phân công tại E82 ghi `Thuw ?????` (chưa chốt giao cho ai).
  + Ô F82 ghi nhận: Chưa có chức năng Clone data cho ngôn ngữ mới trên trang Admin UI, phải chạy script SQL thủ công; nếu chưa làm kịp thì coi là nợ kỹ thuật và xử lý sau (đánh dấu `??`).
  + Logic Flow giữa cấu hình Admin và chức năng tạo content (Hương + Hà phụ trách vẽ) chưa có sẵn trong tài liệu.
  + Nhãn module và tiêu đề còn nhiều lỗi chính tả tiếng Anh/Việt nguyên văn: `Đa ngỗn ngữ`, `NGười dùng`, `Test planing`, `AI Genertor`, `Captioon style`, `conlien` (clone), `cầ thông. báo`, `paỉh execute`, `mngoon ngữ`, `Ănt heo`, `descriptioin`, `My Iinformation`, `U pload S N S _U pload M edia`.

### hình của sheet TDD-TestScenario (1-3)
- **Chỗ không xem được hình**: Không có. Toàn bộ 3 hình (`TDD_TestScenario_01.png`, `TDD_TestScenario_02.png`, `TDD_TestScenario_03.png`) đều đã được mở và trích xuất chi tiết.
- **Chỗ chưa kiểm chứng / Lỗi chính tả và đặc điểm dị thường trong tài liệu**:
  - Tại Hình 1: Tên VPN ghi là `NodeVPN` (chưa kiểm chứng đây là tool nội bộ NodeVPN hay viết nhầm từ thương hiệu NordVPN; giữ nguyên nguyên văn `NodeVPN`).
  - Tại Hình 1: Từ "prompt" bị viết thiếu chữ 'p' thành `promt` (`xác nhận xem có promt nào ngoài setting`), và "placeholder" viết cách thành `place holder`. Tương tự chữ `generate` bị viết thừa chữ 'e' thành `genereate` (`genereate bằng excel và AI`).
  - Tại Hình 1: Số lượng ngôn ngữ kiểm tra ban đầu ghi là `8 ngôn ngữ` (`Kiểm tra 8 ngôn ngữ đã dịch hết chưa`), nhưng ở bước kết thúc nghiệm thu lại ghi là `done cho 11 ngôn ngữ` (chưa kiểm chứng danh sách tên cụ thể của 8 hoặc 11 ngôn ngữ này vì tài liệu hình ảnh không liệt kê danh sách mã locale ISO cụ thể).
  - Tại Hình 1: Nhánh `Dịch đúng tiếng bản xứ` có mũi tên trỏ sang `---> Cancel` và đường nối tới Admin message bị đánh dấu X gạch chéo, thể hiện quyết định nghiệp vụ hủy/bỏ qua việc dịch chuẩn ngữ nghĩa bản xứ tuyệt đối mà ưu tiên việc chỉnh sửa độ dài bản dịch cho vừa vặn khung UI (`Sửa bản dịch cho đẹp UI`).
  - Tại Hình 2: Viết hoa không đồng nhất giữa `Korea IP: /k` (chữ "IP" viết hoa) và `Global Ip: /g` (chữ "Ip" viết hoa chữ I thường chữ p).
  - Tại Hình 3: Một số màn hình trong nhóm `1. Create Content` có mã ID trùng nhau: có 3 màn hình cùng mang mã `1.1` (`1.1 Choose Template`, `1.1 AI Face & Scripts`, `1.1 Choose Video Option`); trong nhóm `10. Upload SNS` có 2 màn hình cùng mang mã `10.1` và `10.2` đều mang cùng tiêu đề `Upload SNS_Upload Media`. Giữ nguyên đúng nguyên văn trên sơ đồ.
