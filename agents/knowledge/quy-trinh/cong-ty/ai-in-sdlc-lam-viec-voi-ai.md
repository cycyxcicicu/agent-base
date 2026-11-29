---
id: Design:cong-ty-ai-in-sdlc
kind: Design
title: AI trong SDLC và cách làm việc tốt với AI (slide công ty)
owner_role: lead
keywords: ai in sdlc gate 0 gate 1 rtm spec interface few-shot rubber duck debugging aiignore mcp plan critique
summary: Quy tắc làm việc với AI trong chu trình task: viết Spec và Interface trước, ép AI theo kiến trúc, cổng GATE 0 và GATE 1 trên RTM, ba mẹo giảm ảo giác, debug và refactor hàm cũ, .aiignore và Plan and Critique.
version: 1
relations:
  - type: related_to
    target: Requirement:approval
  - type: related_to
    target: Requirement:challenger
  - type: related_to
    target: Design:prompt-as-code-registry
---

# AI trong SDLC và cách làm việc tốt với AI (slide công ty)

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/S02/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: AI in SDLC.pdf

## 1. Quy tắc, quy trình, tiêu chuẩn

### AI in SDLC (trang 1–6)
- **QT-01** — Viết Spec & Interface trước khi yêu cầu AI sinh code — "Định nghĩa ranh giới: Viết Spec & Interface trước." — (tr.6)
- **QT-02** — Ép AI code theo đúng kiến trúc team, không để AI tự quyết pattern — "Sinh mã có quy chuẩn: Ép AI code theo đúng kiến trúc team." — (tr.6)
- **QT-03** — Bắt buộc AI tự viết Unit Test cho code do AI sinh ra — "Kiểm chứng tự động: Bắt buộc AI tự viết Unit Test." — (tr.6)
- **QT-04** — Review kỹ lưỡng trước khi Merge, không chấp nhận "vibe coding" — "Kiểm soát chất lượng: Review kỹ lưỡng trước khi Merge." — (tr.6)
- **QT-05** — Không yêu cầu chung chung; phải có ranh giới rõ ràng khi giao việc cho AI — "Yêu cầu chung chung → Mất 4 tiếng debug đoạn code sinh ra trong 5 giây." — (tr.6)
- **QT-06** — Tốc độ sinh code tăng 5× thì thời gian review tăng 10×; phải tính đủ chi phí review — "Code Review Bottleneck: Tốc độ sinh code tăng 5× → thời gian đọc, hiểu và review code tăng 10×." — (tr.4)
- **QT-07** — AI chỉ tối ưu cục bộ (hàm/file); con người phải giữ Big Picture / kiến trúc tổng thể — "Trôi lệch kiến trúc (Architectural Drift): AI chỉ tối ưu cho một hàm hoặc file cục bộ mà không hiểu 'bức tranh toàn cảnh'." — (tr.4)
- **QT-08** — Không để "vibe coding" (chấp nhận không đọc kỹ); mỗi đoạn code AI sinh phải được đọc và hiểu — (tr.5, từ ảnh)
- **QT-09** — Vấn đề không phải AI, mà là tốc độ tăng nhanh hơn tốc độ kiểm soát/quản trị — "Vấn đề không phải bản thân AI — mà là tốc độ tăng nhanh hơn tốc độ kiểm soát/quản trị đi kèm." — (tr.5, từ ảnh)
- **QT-10** — Chuẩn tham chiếu quy trình: **CMMi** và **PMP** — (tr.1)

---

### AI in SDLC.pdf trang 7-12
- Quy tắc vai trò con người làm "Kiến trúc sư trưởng" — Con người định nghĩa Interface, Types, Schema; không bắt AI tự nghĩ kiến trúc; ép AI tuân thủ interface giúp tỷ lệ code chạy đúng ngay lần đầu tăng từ 30% lên 90% — (tr.7)
- Quy tắc 3 mẹo khắc chế ảo giác AI:
  1. Few-Shot Prompting (dán code mẫu) — (tr.9)
  2. Lập kế hoạch & đánh giá (yêu cầu pseudo-code, phản biện trước khi sinh code thật) — (tr.9)
  3. Khoanh vùng ngữ cảnh (tối đa 3 file liên quan, tránh rác đầu vào rác đầu ra) — (tr.9)
- Tiêu chuẩn Prompt Engineering đầy đủ 5 thành tố — Prompt phải có đủ: Role, Context, Instructions, Examples, Output Format — (tr.9)
- Tiêu chuẩn Gatekeeper trong sản phẩm AI — Không sinh output tự do mà phải qua Custom Form thu thập tham số và bắt người dùng xác nhận kịch bản trước khi tạo nội dung — (tr.10)
- Quy chuẩn thứ tự đọc tài liệu của AI khi nhận task — AI phải đọc tuần tự 7 bước tài liệu từ `PROJECT.md` → `ARCHITECTURE.md` → các quy tắc code → các file spec Markdown → `RTM.xlsx` (WBS) → Guide → mới bắt đầu code — (tr.11)
- Chuẩn hóa Markdown cho tài liệu thiết kế — Bắt buộc Dev phải viết lại SRS/Design thành Markdown (`API_SPEC.md`, `EXAMPLES.md`, `CHATBOT_BEHAVIOR.md`, `CUSTOM_VIEW_SPEC.md`) vì AI không thể hiểu tài liệu tự nhiên của con người — (tr.11, tr.12)
- Quy tắc kiểm thử bắt buộc (TDD 100%) — Viết test trước khi viết code; Unit test và Integration test đều bắt buộc phải PASS 100% — (tr.12)
- Quy tắc giao tiếp qua tài liệu (No-Chat Rule) — Xác nhận công việc và trạng thái task bắt buộc ghi trong `RTM.xlsx`, không trao đổi hay xác nhận qua chat thông thường — (tr.12)
- Quy tắc Gate-0 và Chốt chặn dừng (Dừng ở Bước 11) — AI chỉ làm khi Gate-0 hợp lệ (người dùng đã duyệt RTM); xong task phải chuyển trạng thái WBS thành "Chờ xác nhận", dừng lại chờ con người duyệt, tuyệt đối không tự ý nhảy sang task kế tiếp — (tr.12)

### AI in SDLC.pdf trang 13-18
- Quy tắc GATE 0: Trước mọi việc trong Sprint, kiểm tra trạng thái duyệt yêu cầu. Nếu chưa có Approved trong `RTM.xlsx` thì dừng toàn bộ, cấm bắt đầu làm — (tr.13)
- Quy tắc GATE 1: WBS phải có người duyệt, ngày duyệt và giá trị thật trong `RTM.xlsx`; "OK" qua chat bị cấm tuyệt đối, không được tính là duyệt — (tr.13)
- Quy trình 5 bước thực thi của AI trong chu trình task:
  1. Chọn đúng 1 task kế tiếp trong WBS (không làm tắt) — (tr.13)
  2. Phân tích / ADR & Thiết kế (viết test trước TDD) — (tr.13)
  3. Code đúng task + chạy Unit/Integration Test pass 100% — (tr.13)
  4. Cập nhật RTM (đính kèm bằng chứng logs, report) — (tr.13)
  5. Báo cáo & Triển khai local/staging — (tr.13)
- Chốt chặn dừng của AI: Sau bước 5, chuyển trạng thái WBS sang "Chờ xác nhận" và DỪNG LẠI, cấm tự ý nhận tiếp task khác — (tr.13)
- Quy tắc xử lý lỗi / chỉnh sửa: Khi con người từ chối hoặc phát hiện bug, phải tạo sub-task theo format `<STT>_Bug/ChangeRequest_NN` và thực thi lại đủ 5 bước từ đầu, không được rút gọn — (tr.13)
- Tiêu chuẩn mô hình hóa UML: Sử dụng 14 sơ đồ UML (chia 2 nhánh Structural và Behavioral) để làm ngôn ngữ chung thống nhất giữa người và AI trước khi lập trình — (tr.14)
- Tiêu chuẩn bắt buộc 4 file Markdown đặc tả (Bộ tài liệu `SRS_Documentation/`):
  + `API_SPEC.md`
  + `EXAMPLES.md`
  + `CHATBOT_BEHAVIOR.md`
  + `CUSTOM_VIEW_SPEC.md` — (tr.15)
- Tiêu chuẩn dịch chuyển vai trò AI-Native: AI đảm nhận 90-100% coding và 80-90% testing; Con người giữ 70-80% ở khâu phân tích yêu cầu, kiến trúc và phê duyệt release — (tr.16, tr.17)
- Quy tắc kiểm soát Code Churn và Review Bottleneck: Cảnh giác với hiện tượng code churn tăng 2x và nghẽn review tăng 20-40% khi dùng AI sinh mã hàng loạt thiếu kiểm soát — (tr.18)

### AI in SDLC.pdf trang 19-24
- Quy tắc 3 bước Debug & Refactor hàm cũ không tài liệu:
  1. Rubber Duck Debugging: Cung cấp mã lỗi, môi trường, giả thuyết; hướng dẫn AI suy luận logic — (tr.20)
  2. Bóc tách logic nghiệp vụ: Bắt AI trích xuất luật nghiệp vụ ra danh sách để review trước — (tr.20)
  3. Phá vỡ & tái cấu trúc: Chia nhỏ thành các hàm thuần túy (Pure Functions) sau khi thống nhất luật — (tr.20)
- Tiêu chuẩn kết nối hạ tầng bằng MCP (Model Context Protocol): Xóa bỏ việc đoán mò thông tin bằng cách kết nối trực tiếp AI với Database MCP, Logging/Monitoring MCP và GitHub MCP — (tr.21)
- Quy chuẩn kết nối Local MCP bảo mật: Định tuyến an toàn qua Secure Tunnel (ngrok/Cloudflare) kết hợp Local Node.js MCP Server để đọc/ghi file nội bộ an toàn — (tr.22)
- Quy tắc cấm AI chat tự do (Multi-Agent Pipeline Rule): "Tuyệt đối KHÔNG để các AI chat tự do"; thiết lập dây chuyền sản xuất tài liệu khép kín:
  `Ý tưởng thô` → Product Agent → `PRD` → Architect Agent → `System Design & API Spec` → Coder Agent → `Source code chuẩn Interface` → Review Agent → `Báo cáo lỗi & Đề xuất sửa` — (tr.23)
- Tiêu chuẩn an toàn và bảo mật mã nguồn (3 rào chắn bảo vệ):
  1. Cấu hình file `.aiignore` chặn AI đọc file `.env`, token, mật khẩu — (tr.24)
  2. Không hardcode bí mật, quản lý toàn bộ khóa bằng biến môi trường (Environment Variables) — (tr.24)
  3. Giữ cơ chế Human-In-The-Loop: Luôn review bằng mắt người trước khi Apply hoặc Execute lệnh shell / code — (tr.24)

### AI in SDLC.pdf trang 25-26
- Tự xây dựng Local MCP Server — Tự tay viết một Local MCP Server đọc/ghi file. — (slide 25)
- Thiết lập danh sách loại trừ bảo mật — Thiết lập ngay tệp .aiignore bảo vệ thư mục nhạy cảm. — (slide 25)
- Quy trình lập kế hoạch và phản biện trước khi sinh mã — Áp dụng bước "Plan & Critique" trước khi cho AI sinh code. — (slide 25)
- Thiết kế Interface làm tiêu chuẩn trước khi triển khai — Tuyệt đối viết Interface trước, ép AI implement theo chuẩn. — (slide 25)
- Dành thời gian thảo luận và giải đáp — Q&A – THỜI GIAN THẢO LUẬN — (slide 25)

## 2. Biểu mẫu, cột, trường, ID

### AI in SDLC (trang 1–6)
Không có biểu mẫu, bảng tính hay cấu trúc dữ liệu nào trong 6 trang này. Toàn bộ nội dung là slide trình bày dạng văn bản + sơ đồ minh hoạ.

---

### AI in SDLC.pdf trang 7-12
### 1. Form thu thập thông tin người dùng ("Đạo diễn Ảo" tr.10)
- Trường `Định dạng*`: Dropdown (ví dụ: "Video ngắn")
- Trường `Phong cách*`: Dropdown (ví dụ: "Cổ điển")
- Trường `Đối tượng*`: Ô nhập text (ví dụ: "Người yêu nhạc Trịnh...")
- Trường `Nền tảng*`: Dropdown/Multi-select (ví dụ: "Facebook, Instagram, YouTube")
- Trường `Giọng điệu*`: Dropdown (ví dụ: "Tự tin")
- Nút bấm hành động: `[Gửi yêu cầu]`, `[Chỉnh sửa]`, `[Xác nhận]`

### 2. File quản lý dự án và kiểm soát công việc: `RTM.xlsx`
- **Sheet `WBS`**:
  + Chứa danh sách task do Dev giao.
  + Trạng thái task (Status): "Chờ làm" (trước khi AI làm) → "Đang làm" (AI đang làm) → "Chờ xác nhận" (AI làm xong bước 10-11, chờ Dev duyệt).
- **Sheet `TDD_TestCases`**: Chứa các Unit Test Case do AI viết trước khi code (Bước 2).
- **Sheet `TDD-TestScenario`**: Chứa kịch bản kiểm thử TDD (Bước 3).
- **Sheet `Test_Execution_Report`**: Báo cáo kết quả chạy test Unit và Integration test pass 100% (Bước 7).
- **Sheet `Function_RTM`**: Ma trận truy vết tính năng (Bước 8).
- **Sheet `NhatKyThayDoi`**: Ghi nhật ký thay đổi ở trạng thái Draft (Bước 9).

### 3. Danh mục tài liệu kỹ thuật chuẩn hóa (.md)
- `PROJECT.md`: Scope, Tech Stacks, Tính năng.
- `ARCHITECTURE.md`: Cấu trúc thư mục, namespace, thứ tự load.
- `CODING_RULES.md`, `COMPONENT_CONTRACT.md`, `WIDGET_EMBED.md`.
- `API_SPEC.md`, `EXAMPLES.md`, `CHATBOT_BEHAVIOR.md`, `CUSTOM_VIEW_SPEC.md`.
- `SDLC_WORKFLOW.md`: 11 bước SDLC bắt buộc.
- `RTM_SHEETS_GUIDE.md`, `SRS_INTAKE_GUIDE.md`, `DEFINITION_OF_READY_DONE.md`.

### AI in SDLC.pdf trang 13-18
### 1. Bảng tính quản lý truy vết `RTM.xlsx`
- **Sheet `WBS`**:
  + Cột trạng thái duyệt: Phải chứa giá trị thật `Approved`, tên `Người duyệt`, `Ngày duyệt`.
  + Cột trạng thái thực thi task: `Chờ làm` → `Đang làm` → `Chờ xác nhận` (AI dừng) → `Hoàn thành` (chỉ Dev được đổi).
  + Định dạng mã sub-task khi có bug: `<STT>_Bug/ChangeRequest_NN` (ví dụ: `01_Bug_01`, `02_ChangeRequest_01`).
- **Sheet `SRS Use-case`**:
  + Cột `ID`: Mã định danh yêu cầu (ví dụ: `1.1`, `1.2`, `1.3`).
  + Cột `Requirement`: Tên yêu cầu nghiệp vụ (ví dụ: `Đăng nhập`, `Tạo sự kiện`, `Lấy danh sách`).
  + Cột `Description`: Mô tả chi tiết hành vi.
  + Cột `API`: Đường dẫn endpoint (ví dụ: `/api/login`, `/api/event`, `/api/list`).
  + Cột `Test Case`: Mã định danh test case tương ứng (ví dụ: `TC_001`, `TC_002`, `TC_003`).
- **Sheet `Test Execution, Report`**: Lưu kết quả chạy test và log bằng chứng.
- **Sheet `Function_RTM`**: Ma trận truy vết tính năng.
- **Sheet `NhatKyThayDoi`**: Ghi nhật ký các thay đổi yêu cầu và code.

### 2. Cấu trúc 4 file Markdown đặc tả kỹ thuật
- `API_SPEC.md`: Cấu trúc `# API Specification`, `## <STT>. <Endpoint Name>`, HTTP Method, URI, Request JSON schema, Response JSON schema, status codes.
- `EXAMPLES.md`: Cấu trúc `# API Examples`, lệnh cURL thực tế, payload dữ liệu mẫu, token xác thực.
- `CHATBOT_BEHAVIOR.md`: Cấu trúc `# Chatbot Behavior`, kịch bản luồng hội thoại, streaming response, mockup giao diện.
- `CUSTOM_VIEW_SPEC.md`: Cấu trúc `# Custom View Specification`, định nghĩa tên trường, kiểu dữ liệu, ràng buộc validation, layout hiển thị.

### AI in SDLC.pdf trang 19-24
### 1. Bảng quy đổi Input/Output của Multi-Agent Pipeline (tr.23)
| Tên Agent | Input | Output |
| :--- | :--- | :--- |
| **Product Agent** | Ý tưởng thô | Tài liệu Yêu cầu (PRD) |
| **Architect Agent** | Tài liệu PRD | System Design & API Spec |
| **Coder Agent** | API Spec | Source code tuân thủ Interface |
| **Review Agent** | Source code | Báo cáo lỗi & Đề xuất sửa |

### 2. Danh mục file cấu hình bảo mật
- `.aiignore`: Danh sách các file/thư mục bị chặn không cho AI đọc (file `.env`, file cấu hình mật khẩu, secret). (tr.24)

## 3. Liên kết với phần, sheet, mục khác

### AI in SDLC (trang 1–6)
- Trang 2 (slide 2) liệt kê 7 phần sẽ trình bày (I–VII); các trang 1–6 thuộc **Phần I: Ngữ cảnh**.
- Nội dung tiếp theo (chưa trong phạm vi 6 trang này):
  - Phần II: Bài Toán & Kết quả đạt được
  - Phần III: Quy trình sử dụng AI trong Dự án
  - Phần IV: Con người & AI cộng tác
  - Phần V: Chi phí
  - Phần VI: Cách khác !
  - Phần VII: Trao đổi và chia sẻ kinh nghiệm
- Trang 3 (slide 3) còn 2 tiểu mục chưa được trình bày trong phạm vi 6 trang:
  - 3. Con người làm "kiến trúc sư trưởng"
  - 4. Ảo Giác của AI và con người
  → Nội dung 2 tiểu mục này nằm ở các trang sau trang 6 (ngoài phạm vi tài liệu này).

---

### AI in SDLC.pdf trang 7-12
- Kế thừa từ S02-c001: Giải quyết vấn đề nợ kỹ thuật, trôi lệch kiến trúc nêu ở tr.4-6 bằng việc con người làm "Kiến trúc sư trưởng" (tr.7) và quy trình chuẩn (tr.11, tr.12).
- Trực tiếp liên kết sang S02-c003: Quy trình 7 bước phối hợp DEV-AI (tr.12) và 11 bước SDLC (`SDLC_WORKFLOW.md`) sẽ được mô tả sâu hơn ở các slide của Mục III, IV và V trong c003 và c004.
- Liên kết biểu mẫu: `RTM.xlsx` liên kết trực tiếp giữa các sheet `WBS` ↔ `TDD_TestCases` ↔ `TDD-TestScenario` ↔ `Test_Execution_Report` ↔ `Function_RTM` ↔ `NhatKyThayDoi`.

### AI in SDLC.pdf trang 13-18
- Kế thừa từ S02-c001 và c002: Cụ thể hóa quy trình kiểm soát SDLC và hệ thống tài liệu Markdown đã nêu ở tr.11-12.
- Mở rộng sang S02-c004: Các phương pháp tiếp cận mới (Mục VI. Cách khác ! và VII. Trao đổi và chia sẻ kinh nghiệm) ở trang 19-24 sẽ kế thừa trực tiếp mô hình AI-Native SDLC này.
- Liên kết bảng biểu: `RTM.xlsx` liên kết trực tiếp giữa sheet `WBS` với các sheet kiểm thử, đặc tả và nhật ký thay đổi; URL Google Sheets dẫn trực tiếp tới file RTM trực tuyến (`gid=1869634705`).

### AI in SDLC.pdf trang 19-24
- Kế thừa từ S02-c001, c002, c003: Cung cấp giải pháp kỹ thuật cụ thể (MCP, Local Server, Multi-Agent pipeline, bảo mật) cho các vấn đề nợ kỹ thuật, kiến trúc và cộng tác Dev-AI đã đặt ra ở các trang trước.
- Liên kết kiến trúc Agent-Base: Mô hình Multi-Agent dây chuyền tài liệu (tr.23) và giao thức MCP (tr.21) là nền tảng tri thức cốt lõi cho việc thiết lập hệ thống agent-base trong doanh nghiệp.

### AI in SDLC.pdf trang 25-26
- Tệp `.aiignore`: Liên kết tới cơ chế loại trừ các file/thư mục nhạy cảm khi cấp quyền hoặc nạp ngữ cảnh cho công cụ AI trong dự án SDLC.
- `Local MCP Server`: Liên kết tới kiến trúc Model Context Protocol (MCP) dùng để kết nối LLM với công cụ và tài nguyên cục bộ một cách an toàn.
- `"Plan & Critique"`: Liên kết tới quy trình chia pha prompt kỹ thuật (lập kế hoạch chi tiết, đánh giá phản biện rồi mới bước vào giai đoạn sinh mã).
- `Interface`: Liên kết tới phương pháp phát triển Contract-First / Interface-First nhằm ràng buộc mã nguồn do AI tạo ra tuân thủ đúng chuẩn.
- Tác giả: Mai Văn Hà (diễn giả / tác giả của tài liệu trình chiếu "AI in SDLC.pdf").

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- | Thuật ngữ | Giải thích ngắn trong tài liệu |
- |-----------|-------------------------------|
- | SDLC | Software Development Life Cycle |
- | CMMi | Capability Maturity Model Integration (chuẩn quy trình tham chiếu) |
- | PMP | Project Management Professional (chuẩn quản lý dự án tham chiếu) |
- | Tech Debt | Nợ kỹ thuật |
- | Design Standards | Chuẩn mực thiết kế |
- | Ownership | Tính làm chủ (đối với codebase) |
- | Code Review Bottleneck | Tắc nghẽn review code do tốc độ sinh code tăng quá nhanh |
- | Architectural Drift | Trôi lệch kiến trúc |
- | Big Picture | Bức tranh toàn cảnh (kiến trúc tổng thể hệ thống) |
- | Clean Architecture | Kiến trúc phân lớp sạch |
- | Modular | Kiến trúc dạng module |
- | Spaghetti code | Mớ bòng bong code — không có cấu trúc |
- | Loss of Code Ownership | Mất tính làm chủ code |
- | Hallucination (Ảo giác) | AI tự chế thư viện/hàm không tồn tại |
- | vibe coding | Chấp nhận code mà không đọc kỹ, chỉ cần "chạy được là OK" |
- | Spec & Interface | Đặc tả & giao diện — phải viết trước khi yêu cầu AI sinh code |
- | Unit Test | Kiểm thử đơn vị — bắt buộc AI tự viết |
- | Merge | Tích hợp code vào nhánh chính |
- | Production | Môi trường thực tế (sản xuất) |
- | copy-paste | Hành vi sao chép code mù quáng không hiểu |
- | Kỹ sư cộng tác | Vai trò AI nâng cao — từ "trợ lý" lên "cộng tác viên có quy trình" |
- | kiến trúc sư trưởng | Vai trò con người phải giữ — quyết định kiến trúc tổng thể |
- `Kiến trúc sư trưởng` (tr.7)
- `Types, Schema & Interface` (tr.7)
- `AI-Induced Illusion of Competence (Ảo giác Năng lực do AI)` (tr.8)
- `Hiệu ứng Dunning-Kruger mở rộng nhờ AI` (tr.8)
- `Falling asleep at the wheel (Gật gù lái xe)` (tr.8)
- `The AI Fluency Trap (Cạm bẫy thành thạo AI)` (tr.8)
- `Jagged Technological Frontier (Biên giới công nghệ gập ghềnh)` (tr.8)
- `Đỉnh Ngu Si (Peak of Mount Stupid)` (tr.8)
- `Thung Lũng Hoài Nghi (Valley of Despair)` (tr.8)
- `Cao Nguyên Khiêm Tốn (Plateau of Sustainability)` (tr.8)
- `Few-Shot Prompting` (tr.9)
- `Pseudo-code (mã giả)` (tr.9)
- `Khoanh Vùng Ngữ Cảnh` (tr.9)
- `Prompting Engineering` (tr.9)
- `Đạo diễn Ảo` (tr.10)
- `Custom form` (tr.10, tr.11)
- `SDLC tuân thủ CMMi & PMP` (tr.11, tr.12)
- `SDLC_WORKFLOW.md` (tr.11, tr.12)
- `RTM.xlsx` / `RTM` / `WBS` (tr.11, tr.12)
- `DAR / ADR` (tr.12)
- `TDD, TDD-Test Scenario, TDD_TestCases` (tr.12)
- `Unit Test, Intergration Test` (tr.12)
- `Test - Execution Report` (tr.12)
- `DoR (Definition of Ready) & DoD (Definition of Done)` (tr.11)
- `Gate-0` (tr.12)
- `Xác nhận trong RTM (không chat)` (tr.12)
- `SDLC (Software Development LifeCycle)` (tr.13)
- `GATE 0`, `GATE 1` (tr.13)
- `Approved` (tr.13)
- `RTM.xlsx`, `WBS` (tr.13, tr.15)
- `Chờ xác nhận` (tr.13)
- `Hoàn thành` (tr.13)
- `TDD – Test Cases`, `Unit/Integration Test` (tr.13)
- `Test Execution, Report`, `Function_RTM`, `NhatKyThayDoi` (tr.13)
- `<STT>_Bug/ChangeRequest_NN` (tr.13)
- `UML Diagram Types` (tr.14)
- `Structural Diagrams` (tr.14)
- `Behavioral Diagrams` (tr.14)
- `Composite Structure Diagrams`, `Deployment Diagram`, `Package Diagram`, `Profile Diagram`, `Class Diagram`, `Object Diagram`, `Component Diagram` (tr.14)
- `State Machine Diagram`, `Communication Diagram`, `Use Case Diagram`, `Activity Diagram`, `Sequence Diagram`, `Timing Diagram`, `Interaction Overview Diagram` (tr.14)
- `SRS_Documentation/` (tr.15)
- `API_SPEC.md`, `EXAMPLES.md`, `CHATBOT_BEHAVIOR.md`, `CUSTOM_VIEW_SPEC.md` (tr.15)
- `AI Copilot` vs `Claude-Code` (tr.16)
- `Time-to-Market` (tr.16)
- `AI-Native SDLC` (tr.17)
- `COCOMO II / Harvey Nash` (tr.17)
- `Human – AI Feedback Loop` (tr.17)
- `Directive`, `Feedback Loop`, `Augmentation` (tr.17)
- `Code Churn`, `Code Reuse` (tr.18)
- `Code Review Bottleneck` (tr.18)
- `Debug & Refactor` (tr.19, tr.20)
- `Rubber Duck Debugging` (tr.20)
- `Pure Functions (hàm thuần túy)` (tr.20)
- `Business Logic` (tr.20)
- `MODEL CONTEXT PROTOCOL (MCP)` (tr.21)
- `LSP (Language Server Protocol)` (tr.21)
- `Database MCP` (tr.21)
- `Logging & Monitoring MCP` (tr.21)
- `GitHub MCP` (tr.21)
- `CHATGPT PLUGINS & LOCAL MCP` (tr.22)
- `Custom Plugin` (tr.22)
- `Secure Tunnel (ngrok, Cloudflare)` (tr.22)
- `Local MCP Server` (tr.22)
- `KIẾN TRÚC ĐA TÁC NHÂN (MULTI-AGENT)` (tr.23)
- `Giao Tiếp Dây Chuyền Bằng Tài Liệu` (tr.23)
- `Product Agent`, `Architect Agent`, `Coder Agent`, `Review Agent` (tr.23)
- `PRD (Tài liệu Yêu cầu)` (tr.23)
- `API Spec` (tr.23)
- `System Design` (tr.23)
- `Rò Rỉ Mã Nguồn` (tr.24)
- `Tiêm Nhiễm Lệnh (IPI)` (tr.24)
- `Thực Thi Mù Quáng` (tr.24)
- `.aiignore` (tr.24)
- `Environment Variables` (tr.24)
- `Human-In-The-Loop` (tr.24)
- TỔNG KẾT
- Hành Động Ngay Ngày Mai
- Local MCP Server
- .aiignore
- "Plan & Critique"
- Interface
- implement
- Q&A – THỜI GIAN THẢO LUẬN
- Question and Answer Sites
- Mai Văn Hà

## 5. Chỗ chưa rõ, chưa kiểm chứng

### AI in SDLC (trang 1–6)
- **Tất cả 6 ảnh đã xem được** (tr001.jpg – tr006.jpg). Không có ảnh nào không xem được.
- **Trang 5 (slide 5):** Toàn bộ nội dung sơ đồ vòng xoáy 6 bước chỉ có trong ảnh tr005.jpg, không có trong file chữ c001.md. Nội dung đã được trích từ ảnh — **chưa kiểm chứng** bằng nguồn chữ độc lập.
- **Kết luận trang 5:** Câu "Vấn đề không phải bản thân AI — mà là tốc độ tăng nhanh hơn tốc độ kiểm soát/quản trị đi kèm" chỉ có trong ảnh, không có trong chữ — **chưa kiểm chứng**.
- **Trang 3 (slide 3):** Chữ trong c001.md ghi mục 2 là `Từ "trợ lý" đến "Kỹ sư cộng tác"` (không có ngoặc kép sau "cộng tác"), nhưng ảnh tr003.jpg ghi `Từ "trợ lý" đến "Kỹ sư cộng tác"` — khớp nhau, không phát sinh mâu thuẫn.
- Các trang 7 trở đi (Phần II–VII) không thuộc phạm vi tài liệu này, chưa được đọc.

### AI in SDLC.pdf trang 7-12
- Không có hình nào không xem được (đã mở và kiểm tra chi tiết cả 6 hình: `tr007.jpg` đến `tr012.jpg`).
- Đáng chú ý:
  + Bản text trích xuất gốc `c002.md` ở trang 11 và 12 có các đoạn bị khuyết ngữ cảnh hoặc chỉ liệt kê chữ cái a, b, c, d... Toàn bộ sơ đồ luồng, danh mục skill, tên file spec Markdown, quy trình 7 bước tương tác Dev-AI và 11 bước trong `SDLC_WORKFLOW.md` đều được đọc và đối chiếu trực tiếp từ ảnh gốc `tr011.jpg` và `tr012.jpg`.
  + Từ viết trong tài liệu gốc ở trang 12 là `Intergration Test` (sai chính tả tiếng Anh gốc từ slide), đã trích nguyên văn để đảm bảo tính nguyên bản.

### AI in SDLC.pdf trang 13-18
- Không có hình nào không xem được (đã mở và kiểm tra chi tiết toàn bộ 6 hình `tr013.jpg` đến `tr018.jpg`).
- Đáng chú ý:
  + Trang 13, 14, 15, 17 trong file text gốc (`c003.md`) bị thiếu rất nhiều nội dung chữ hoặc chỉ có vài ký tự vụn vặt; toàn bộ quy trình Gate 0/Gate 1/chu trình 5 bước, 14 biểu đồ UML, cấu trúc 4 file Markdown đặc tả và bảng tỷ lệ phân bổ effort AI-Native đã được đọc, phân tích và trích xuất trực tiếp từ các hình ảnh `tr013.jpg`, `tr014.jpg`, `tr015.jpg`, `tr017.jpg`.
  + Nguồn số liệu NashTech ghi năm 2026 trên slide (tr.17), trích nguyên văn theo tài liệu gốc.

### AI in SDLC.pdf trang 19-24
- Không có hình nào không xem được (đã mở và kiểm tra chi tiết toàn bộ 6 hình `tr019.jpg` đến `tr024.jpg`).
- Đáng chú ý về mặt ngữ nghĩa/chính tả trong tài liệu gốc:
  + Ở slide 19 ghi tiêu đề "VI. Giải pháp !", trong khi ở mục lục slide 2 ghi "VI. Cách khác !".
  + Slide 19 viết chính tả "dây truyền", "phòng trống"; các slide chi tiết 23 và 24 viết chuẩn là "dây chuyền", "phòng chống". Đã ghi chú đầy đủ theo nguyên văn tài liệu.
  + Thuật ngữ `IPI` ở trang 24 viết tắt của Indirect Prompt Injection, tài liệu dịch là "Tiêm Nhiễm Lệnh (IPI)".

### AI in SDLC.pdf trang 25-26
- Không có hình ảnh nào không xem được (đã mở và kiểm tra trực tiếp cả hai hình `tr025.jpg` và `tr026.jpg`).
- Chữ "Question and Answer Sites" trên hình `tr026.jpg` là chữ có sẵn trên hình stock minh họa Q&A, tài liệu không kèm thuyết minh hay danh sách trang web hỏi đáp cụ thể nào (chưa kiểm chứng).
- Tên "Mai Văn Hà" ở cuối trang 26 bị cắt một phần nửa dưới trong ảnh `tr026.jpg` do căn sát mép dưới, nhưng đọc và xác nhận rõ qua text nguồn (chưa kiểm chứng thêm các thông tin liên hệ khác nếu có bị che khuất).
