---
id: Design:cong-ty-mau-srs-fdd-copilot-daumuctailieucanlam
kind: Design
title: Sheet DauMucTaiLieuCanLam trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet DauMucTaiLieuCanLam srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet DauMucTaiLieuCanLam của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet DauMucTaiLieuCanLam

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet DauMucTaiLieuCanLam phần 1/1
- Quy trình kiểm soát chất lượng (GATE) đầu mục tài liệu — Bắt buộc phải có sự thống nhất giữa ba nhóm vai trò: Quản lý dự án / QA / EPIC Leader (cột D-F), Ban kiểm soát quy trình SEPG Head (cột G-H) và Xác nhận chính thức của con người (cột L-M) trước khi áp dụng tài liệu thiết kế — (sheet DauMucTaiLieuCanLam, dòng 2-3).
- Hiệu lực của cơ chế GATE File-based — Mọi đề xuất của AI (Claude Code) phải được ghi nhận bằng văn bản trên sheet và có xác nhận của con người với ngày cụ thể mới có hiệu lực chính thức — "Xác nhận của con người (File-based): yes, Ngày xác nhận: 2026-08-18" — (sheet DauMucTaiLieuCanLam, ô L4, M4).
- Tiêu chuẩn xử lý đối với sheet thiết kế mẫu chưa cập nhật (Template Outdated) — Khi tài liệu mẫu là đề bài chung không phù hợp với dự án cụ thể, được phép tạm thời loại trừ khỏi điều kiện DoR (Definition of Ready mục 2) và lấy tài liệu kiến trúc as-built làm cơ sở pháp lý kỹ thuật thay thế — "tạm dùng ARCHITECTURE.md (as-built) làm căn cứ thiết kế chính cho các task sắp tới... không coi đây là điều kiện bắt buộc (DoR mục 2) cho tới khi có thiết kế thật" — (sheet DauMucTaiLieuCanLam, ô K4).
- Quy chuẩn tối ưu biểu mẫu theo nhu cầu khách hàng — Cho phép lược bỏ hoặc gộp các mục trùng lặp/rườm rà trong mẫu tài liệu chuẩn của tổ chức để tăng tính thuận tiện trong theo dõi — "Biểu mẫu chưa hợp lý khi tiếp nhận nhiều yêu cầu của khách hàng.Đề xuất gộp mục 02 và 03 trong tài liệu làm 01 cho tiện theo dõi." — (sheet DauMucTaiLieuCanLam, ô F5).
- Tiêu chuẩn lựa chọn phương pháp mô hình hóa nghiệp vụ — Trong cùng một tài liệu thiết kế, khi có nhiều lựa chọn thay thế (như User-Story Map so với UseCase Diagram), dự án chọn một phương pháp chính thức (User-Story Map: Yes, UseCase Diagram: No) và được SEPG Head phê duyệt — (sheet DauMucTaiLieuCanLam, ô D13, D14, G14).

### hình của sheet DauMucTaiLieuCanLam (1-1)
- Quy tắc phân luồng yêu cầu người dùng: Yêu cầu từ người dùng (`Users`) bắt buộc đi qua `Front-End Server` vào `Back-End Server (web & jobs)` trước khi gửi sang `AI - Agent` bằng thông điệp `Requet` — (hình DauMucTaiLieuCanLam_01.png, bước 1, 2)
- Tiêu chuẩn vai trò trong Prompting Module: Khối kỹ thuật prompt định hình sẵn 4 nhóm vai trò chuẩn gồm `Role (Dev, System, User, Assistant)` kết hợp với `Instruction` — (hình DauMucTaiLieuCanLam_01.png, khối NEW Prompting Engineering Module)
- Quy trình thực thi tác vụ phức hợp: `Prompting Engineering Module` phân rã kế hoạch qua `Planner`, sau đó `Planner` điều phối `PlayWright` thực thi tương tác web rồi trả dữ liệu ngược lại Module Prompting — (hình DauMucTaiLieuCanLam_01.png, bước 6, 7)
- Quy tắc quản lý bộ nhớ hai tầng: AI Agent phải phân tách giữa bộ nhớ tạm thời (`Cache/ memory/ Sort-term` dùng Redis) và dữ liệu cá nhân hóa lâu dài (`Personal Infor`) — (hình DauMucTaiLieuCanLam_01.png, bước 4, 5)
- Quy trình phản hồi kết quả: Kết quả hoàn tất từ backend được trả về người dùng qua cơ chế `Real time notification` độc lập với luồng nhận lệnh ban đầu — (hình DauMucTaiLieuCanLam_01.png, bước 10)
- Quy tắc phân quyền quản trị: `Admin` sở hữu luồng quản trị riêng biệt (`Manage Prompts/ Playwright`) tác động vào `Prompts Managerment` và cấu hình hệ thống, tách biệt hoàn toàn với luồng chat của `Users` — (hình DauMucTaiLieuCanLam_01.png, bước 11, 12)

---

## Biểu mẫu, cột, trường, ID

### sheet DauMucTaiLieuCanLam phần 1/1
- Danh sách trường và cột:
  - Cột A: `STT` (Số thứ tự mức sheet: `1.0`, `2.0`, `3.0`). Ô nhập.
  - Cột B: `Tên Sheet` (Tên sheet tài liệu kỹ thuật: `Component_Detail_Design`, `Function_RTM`, `Functions_Services_Detail_Desig`). Ô nhập.
  - Cột C: `Nội dung cần Phân tích` (Danh mục các đề mục phân tích chi tiết cấp 1, cấp con a, b, c và lựa chọn (i), (ii)). Ô nhập.
  - Cột D: `PM, QAO, EPIC Leader - Sử dụng (Yes/No)` (Lựa chọn giá trị: `Yes`, `No`).
  - Cột E: `PM, QAO, EPIC Leader - Hiệu chỉnh so với mẫu (Yes/No)` (Lựa chọn giá trị: `No`).
  - Cột F: `PM, QAO, EPIC Leader - Lý do thay đổi so với mẫu tài liệu gốc` (Ô nhập diễn giải).
  - Cột G: `SEPG Head - Phê duyệt thay đổi (Yes/No)` (Lựa chọn giá trị: `Yes`).
  - Cột H: `SEPG Head - Ghi chú` (Ô nhập).
  - Cột I: `Chú thích` (Ô nhập).
  - Cột J: `Claude Code - Đề xuất sử dụng (Yes/No)` (Lựa chọn giá trị: `No`).
  - Cột K: `Lý do đề xuất (Claude Code)` (Ô nhập diễn giải lý do kỹ thuật).
  - Cột L: `Xác nhận của con người (File-based) - Xác nhận (Yes/No)` (Giá trị: `yes`).
  - Cột M: `Ngày xác nhận` (Định dạng ngày/datetime: `2026-08-18 00:00:00`).
- Đặc tính bảng tính:
  - Không có công thức tính toán tự động trong vùng dữ liệu.
  - Không có validation dropdown cấu hình cứng trong metadata (nhập dưới dạng chuỗi Yes/No).
  - ID / Tham chiếu:
    - `1.0` -> Sheet `Component_Detail_Design`
    - `2.0` -> Sheet `Function_RTM`
    - `3.0` -> Sheet `Functions_Services_Detail_Desig`
    - Đề mục lớn `II` (A38) và `III` (A61).

### hình của sheet DauMucTaiLieuCanLam (1-1)
- **Các trường vai trò trong Module Prompting**:
  - `Role`: bao gồm 4 giá trị định sẵn: `Dev`, `System`, `User`, `Assistant`.
  - `Instruction`: Chỉ thị hành động kèm theo role.
- **Trường cấu hình trong Database Prompting**:
  - `Configuration - Prompts`: Khối chứa các tham số cấu hình prompt cho từng role và nhiệm vụ.
- **Các nhãn luồng và thao tác**:
  - Nhãn người dùng: `Chat/ Yêu cầu tạo content/ user prompts để tạo content`.
  - Nhãn truyền thông backend: `Requet`, `Real time notification`.
  - Nhãn quản trị: `Manage Prompts/ Playwright`.
  - Nhãn xử lý LLM: `LLM Processing`.

---

## Liên kết

### sheet DauMucTaiLieuCanLam phần 1/1
- Sheet `Component_Detail_Design`: Dòng STT 1.0 (các mục chi tiết từ Dòng 5 đến 20 ánh xạ trực tiếp sang các đề mục tương ứng trong sheet Component_Detail_Design).
- Sheet `Function_RTM`: Dòng STT 2.0 (ma trận truy vết yêu cầu).
- Sheet `Functions_Services_Detail_Desig`: Dòng STT 3.0 (thiết kế chi tiết dịch vụ/màn hình/use-case).
- Sheet `NhatKyThayDoi`:
  - Dòng #2 (STT 2.0 ngày 18/08/2026): Ghi nhận việc thống nhất tạm không dùng sheet `Component_Detail_Design` và căn cứ vào cột J/K của sheet `DauMucTaiLieuCanLam`.
- File tài liệu kiến trúc: `ARCHITECTURE.md` (as-built được dùng làm căn cứ thay thế cho Component_Detail_Design).

### hình của sheet DauMucTaiLieuCanLam (1-1)
- **Liên kết nội bộ template `_SRS_FDD_AI-Agent-Copilot.xlsx`**:
  - Liên kết với sheet `Component_Detail_Design` (hình 1 / `Component_Detail_Design_01.png` trùng khớp hoàn toàn với sơ đồ này; các hình 2, 3, 4, 5 phân rã sâu hơn các khối `AI - Agent`, `Planner`, `PlayWright`, `Workers/ Generators`, `Prompts Managerment`, `Cache/ memory`).
  - Liên kết với các sheet chức năng quản lý Prompt (`Prompt_Management`, `Prompt_Template`) và quản trị người dùng (`Admin`, `User_Management`).

---

## Chỗ chưa rõ

### sheet DauMucTaiLieuCanLam phần 1/1
- Sheet có 1 hình nhúng là sơ đồ kiến trúc tổng thể (`DauMucTaiLieuCanLam_01.png`), đã được mở xem và đối chiếu.
- Các mục phân định tại `A38` ("II. Mục tiêu thiết kế chức năng hệ thống:") và `A61` ("III. Mục tiêu thiết kế kiến trúc hệ thống:") không có nội dung văn bản chi tiết đi kèm phía dưới, các ô tiếp theo đều để trống trong trích xuất.
- Dòng STT 3.0 có tên sheet là `Functions_Services_Detail_Desig` (thiếu chữ 'n' cuối so với `Functions_Services_Detail_Design` theo chuẩn chính tả tiếng Anh thông thường) — giữ nguyên đúng ký tự như trong file Excel gốc.
- Ô C21 ghi nguyên văn lỗi chính tả "ma trận truy vế yêu cầu" (thay vì "truy vết").

### hình của sheet DauMucTaiLieuCanLam (1-1)
- Đã mở và xem trực tiếp toàn bộ hình ảnh `DauMucTaiLieuCanLam_01.png` (không có hình nào không xem được).
- Lỗi chính tả nguyên văn từ tài liệu gốc:
  - Bước (2): Nhãn ghi là `Requet` thay vì `Request`.
  - Khối bộ nhớ cache bước (5): Ghi là `Sort-term` thay vì `Short-term`.
  - Khối quản lý prompt bước (12): Ghi là `Prompts Managerment` thừa chữ `r`.
- Chưa kiểm chứng: Công nghệ cụ thể đằng sau `Workers/ Generators` (BullMQ, Celery hay Kafka) chưa được ghi rõ mã nguồn cụ thể trên sơ đồ kiến trúc này mà chỉ thể hiện dưới dạng khối trừu tượng.
