---
id: Design:cong-ty-testing-cop
kind: Design
title: Bi-weekly Testing CoP: ghi chú theo dõi (ảnh chụp)
owner_role: qa
keywords: testing cop top-down bottom-up need want nhu cầu cốt lõi microservices
summary: Ghi chú buổi sinh hoạt chuyên môn kiểm thử: tiếp cận Top-Down và Bottom-Up song song, phân biệt Need và Want, phân tách thành phần công nghệ nền tảng.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
---

# Bi-weekly Testing CoP: ghi chú theo dõi (ảnh chụp)

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/S06/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: Bi-weekly Testing CoP follow-up 2024-01-31 03_36 PM_Page 1-[1706692233807].png

## 1. Quy tắc, quy trình, tiêu chuẩn

### Bi-weekly Testing CoP follow-up
- Quy tắc tiếp cận hai chiều: Áp dụng song song hai phương pháp Top-Down (từ trên xuống) và Bottom-Up (từ dưới lên) trong việc tiếp nhận và phân tích yêu cầu kỹ thuật — `+ T-D`, `+ B-U` — (tr001.png).
- Quy tắc chuyển hóa nhu cầu người dùng: Phân biệt rõ giữa Nhu cầu cốt lõi (Need - có dấu chấm than) và Mong muốn (Want), làm đầu vào bắt buộc để xây dựng đặc tả yêu cầu SRS và mã nguồn khung thực thi — `Need !`, `Want` -> `SRS` -> `EF Code` — (tr001.png).
- Quy tắc phân định công nghệ nền tảng: Mã nguồn khung thực thi phân tách thành các thành phần chuyên biệt gồm microservices/Entity Framework và driver hệ thống — `EF Code` -> `MS EF`, `DVEF Driver` — (tr001.png).
- Quy tắc vai trò hội đồng kỹ thuật/điều hành: Ban điều hành/kỹ thuật (EB) tham gia trực tiếp định hướng đồng thời vào 3 trụ cột: yêu cầu (SRS), kế hoạch thực hiện (Plan) và kiến trúc thiết kế (SA/TA/Structure/Design) — `Stakeholder` -> `EB` -> `SRS`, `Plan`, `SA/TA/Structure/Design` — (tr001.png).
- Quy tắc phân chia trách nhiệm kỹ thuật và đảm bảo chất lượng:
  - Kiến trúc sư hệ thống (SA) chịu trách nhiệm về kiến trúc hệ thống, kiến trúc kỹ thuật, cấu trúc và thiết kế tổng thể — `SA` -> `- SA`, `- TA`, `- Structure`, `- Design` — (tr001.png).
  - Trưởng nhóm kỹ thuật (TL) chịu trách nhiệm về mã nguồn và tài liệu/hướng dẫn cách sử dụng code — `TL` -> `Code`, `OKM: How to use code` — (tr001.png).
  - Đội ngũ kiểm thử (QA) chịu trách nhiệm giám sát mã nguồn gắn liền với bảng kịch bản kiểm thử — `QA` -> `Code`, `Test table + Code` — (tr001.png).
- Quy trình lập kế hoạch tiến độ dự án: Cấu trúc phân rã công việc (WBS) được chi tiết hóa thành các đầu việc (Tasks), tổng hợp thành kế hoạch tổng thể (Plan) và theo dõi trực quan bằng biểu đồ Gantt trên công cụ Aha — `WBS Tasks` -> `Plan` -> `gantt chart` (`Aha`) — (tr001.png).
- Tiêu chuẩn phân tầng quản trị hệ thống: Hệ thống quản lý toàn diện được thiết kế gồm 7 đến 10 tầng, phân định rõ thành 3 tầng cấp chiến lược/danh mục (Portfolio -> Program) và 4 đến 5 tầng cấp dự án thực thi — `7 - 10 tầng`, `portfolio` -> `program` `(3)`, `project` `(4 - 5)` — (tr001.png).
- Quy trình phân rã yêu cầu theo chuẩn Agile 4 cấp độ: Yêu cầu sau khi qua User Story Mapping phải được phân rã đúng 4 cấp độ thứ bậc được quản lý trên Jira: Phiên bản (Version) -> Sử thi (Epic) -> Câu chuyện người dùng (US) -> Nhiệm vụ chi tiết (Subtask) — `US. Map` -> `Version` -> `Epic` -> `US` -> `Subtask` `(4)`, công cụ `Jira` — (tr001.png).
- Quy trình chuyển hóa giải pháp từ Stakeholder: Mọi yêu cầu từ Stakeholder phải trải qua chuỗi 3 bước chuẩn hóa: Xác định đúng nhu cầu (Need) -> Thiết kế giải pháp (Solution) -> Quy đổi thành User Story hoặc Epic (US / Epic) — `Stakeholder` -> `Need` -> `Solution` -> `US / Epic` — (tr001.png).
- Quy trình phân tích nghiệp vụ: Chuyên viên phân tích nghiệp vụ (BA) chịu trách nhiệm dẫn dắt quá trình chuyển đổi từ nhu cầu người dùng sang quy trình nghiệp vụ và đặc tả thành các chức năng phần mềm — `User` -> `Business` -> `process` -> `Function`, `BA (Business)` — (tr001.png).
- Quy tắc đánh giá hạ tầng kỹ thuật: Việc thiết kế kiến trúc hệ thống (SA & Design) bắt buộc phải khảo sát hạ tầng ở cả hai trạng thái: hiện trạng hạ tầng sẵn có và hạ tầng cần chuẩn bị mới để triển khai — `Infra` (`Đang có`, `Cần để triển khai`) -> `SA & Design` kết hợp với `Function` — (tr001.png).
- Quy tắc phân tách yêu cầu SRS: Chức năng phần mềm từ WBS phải được phân rã thành hai nhóm yêu cầu riêng biệt trong tài liệu SRS: Yêu cầu chức năng và Yêu cầu phi chức năng — `Function` -> `WBS` -> `SRS` (`- Functional`, `- Non-functional`) — (tr001.png).
- Tiêu chuẩn cấu trúc tài liệu thiết kế kỹ thuật (SRS): Tài liệu SRS do bộ ba SA, TL, IT phụ trách bắt buộc phải bao gồm đầy đủ 7 thành phần cấu thành chuẩn: Business, Infra, SA & TA, Structure, Code, UI, UML — `SA`, `TL`, `IT` -> `- Business`, `- Infra`, `- SA, TA`, `- Structure`, `- Code`, `- UI`, `- UML` — (tr001.png).
- Tiêu chuẩn định dạng và độ sâu tài liệu: Tài liệu thiết kế chuẩn hóa theo khổ giấy A4; giới hạn phân cấp mục lục hoặc độ dài tóm lược không vượt quá cấp độ 4 — `A4`, `index: <= 4` — (tr001.png).
- Tiêu chuẩn kiểm thử kết hợp Người và Máy: Kiểm thử trong quy trình Agile US áp dụng cơ chế giám sát chéo đa tầng ("3 tay 9 mắt") và kết hợp đồng thời giữa kiểm thử thủ công bởi con người (Người) và kiểm thử tự động hóa bởi hệ thống (Máy) — `Agile US` -> `3 tay 9 mắt`, `Ng - Máy` — (tr001.png).

## 2. Biểu mẫu, cột, trường, ID

### Bi-weekly Testing CoP follow-up
Tài liệu là sơ đồ phác thảo kiến trúc và quy trình, không phải bảng tính Excel có sẵn số ô. Tuy nhiên sơ đồ quy định các trường thông tin và cấu trúc phân cấp dữ liệu chuẩn hóa như sau:

### 1. Cấu trúc trường trong tài liệu đặc tả SRS (SRS Document Structure)
Bao gồm 7 mục thông tin bắt buộc:
- `Business`: Quy trình và nghiệp vụ người dùng.
- `Infra`: Thông số và trạng thái hạ tầng (gồm 2 trường con: `Đang có` - hiện trạng, `Cần để triển khai` - yêu cầu mới).
- `SA, TA`: Kiến trúc hệ thống (System Architecture) và kiến trúc công nghệ (Technical Architecture).
- `Structure`: Cấu trúc phân rã mô đun, package và dịch vụ.
- `Code`: Tiêu chuẩn coding, framework, hướng dẫn lập trình.
- `UI`: Thiết kế màn hình, luồng giao diện người dùng, wireframe/mockup.
- `UML`: Các sơ đồ mô hình hóa phần mềm chuẩn UML (Use Case, Sequence, Class, Component diagrams...).

### 2. Cấu trúc phân cấp dữ liệu thực thi Agile (Agile Hierarchy Levels)
Hệ thống quản lý trên Jira tuân thủ cấu trúc phân cấp 4 tầng:
- Cấp 1 (Level 1): `Version` (Mã phiên bản phát hành).
- Cấp 2 (Level 2): `Epic` (Mã sử thi / Nhóm tính năng lớn).
- Cấp 3 (Level 3): `US` (User Story - Câu chuyện người dùng chi tiết).
- Cấp 4 (Level 4): `Subtask` (Nhiệm vụ kỹ thuật con trực thuộc US).

### 3. Cấu trúc phân tầng quản trị danh mục và dự án (Management Hierarchy Levels)
Tổng số tầng quản lý: `7 - 10 tầng`, gồm:
- Nhóm cấp chiến lược & điều phối (3 tầng): `Portfolio` (Danh mục đầu tư), `Program` (Chương trình), và tầng trung gian cấp cao.
- Nhóm cấp dự án & vận hành (4 - 5 tầng): `Project` (Dự án) và các phân tầng cấp dưới dự án / giai đoạn triển khai.

### 4. Các trường phân loại và chỉ số kiểm soát
- Phân loại yêu cầu: `Functional` (Chức năng), `Non-functional` (Phi chức năng).
- Hướng tiếp cận: `T-D` (Top-Down), `B-U` (Bottom-Up).
- Phương thức kiểm thử: `Ng` (Người / Manual Testing), `Máy` (Máy / Automated Testing).
- Chỉ số kiểm soát tài liệu: `index: <= 4` (Độ sâu chỉ mục tài liệu tối đa 4 cấp hoặc tóm lược kỹ thuật tối đa 4 trang A4).

## 3. Liên kết với phần, sheet, mục khác

### Bi-weekly Testing CoP follow-up
- Liên kết trong sơ đồ:
  - Liên kết giữa Khách hàng và Thực thi: Khối `Stakeholder` liên kết trực tiếp với chuỗi `Need -> Solution -> US / Epic`, đồng thời kết nối vào bộ ba kỹ thuật `SA`, `TL`, `QA`.
  - Liên kết giữa Nghiệp vụ và Kỹ thuật: Nhánh `User -> Business -> process -> Function` (do `BA` chủ trì) liên kết với `Infra` và `SA & Design`, sau đó đổ vào `WBS -> SRS`.
  - Liên kết giữa Kế hoạch và Agile: Nhánh `WBS -> WBS Tasks -> Plan -> gantt chart` (Aha) chạy song song và đối ứng với chuỗi `7 - 10 tầng (Portfolio -> Program -> Project) -> US. Map -> Jira (Version -> Epic -> US -> Subtask)`.
  - Liên kết giữa Yêu cầu và Kiểm thử: Khối `SRS (Functional / Non-functional)` chuyển giao trực tiếp sang `Agile US`, áp dụng nguyên lý kiểm định `3 tay 9 mắt` và `Ng - Máy`.
- Liên kết với công cụ quản trị ngoài:
  - `Aha`: Quản lý lộ trình sản phẩm (Product Roadmap) và biểu đồ Gantt cấp chiến lược.
  - `Jira`: Quản lý thực thi chi tiết theo Sprint, Backlog, Epic, User Story và Subtask.
  - Môi trường phát triển: Nền tảng `.NET`, `Entity Framework` (`MS EF`, `DVEF Driver`).
- Liên kết trong hệ thống Governance / Standards:
  - Thuộc bộ tài liệu tiêu chuẩn `06-bi-weekly-testing-cop` (Bi-weekly Testing Community of Practice).
  - Kết nối với các chuẩn mực về phân rã yêu cầu phần mềm, quy chuẩn viết tài liệu kiến trúc (SA/TA spec theo khổ A4 với index <= 4) và chính sách kiểm thử phối hợp Người - Máy trong toàn tổ chức.

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- Giữ nguyên toàn bộ thuật ngữ tiếng Anh, tiếng Việt viết tắt đúng như trên sơ đồ:
- Các vai trò: `Stakeholder`, `End user`, `.Net dev`, `EB` (hoặc `ED`), `SA` (System Architect), `TA` (Technical Architect), `TL` (Team Leader), `QA` (Quality Assurance), `BA (Business)`, `IT`, `User`.
- Yêu cầu và phân tích: `Need !`, `Want`, `SRS` (Software Requirements Specification), `Functional`, `Non-functional`, `process`, `Function`, `Business`, `Solution`.
- Kiến trúc và mã nguồn: `EF Code`, `MS EF`, `DVEF Driver`, `Structure`, `Design`, `Code`, `OKM: How to use code` (hoặc `ORM`), `UI`, `UML`, `SA & Design`.
- Kế hoạch và quản lý dự án: `Plan`, `WBS` (Work Breakdown Structure), `Tasks`, `WBS Tasks`, `gantt chart`, `Aha`, `Portfolio`, `Program`, `Project`, `7 - 10 tầng`.
- Mô hình Agile: `US. Map` (User Story Mapping), `Version`, `Epic`, `US` (User Story), `Subtask`, `Jira`, `Agile US`.
- Quy chuẩn và kiểm thử: `A4`, `index: <= 4`, `Test table + Code`, `3 tay 9 mắt`, `Ng - Máy` (Người - Máy), `+ T-D` (Top-Down), `+ B-U` (Bottom-Up).
- Trạng thái hạ tầng: `Infra`, `Đang có`, `Cần để triển khai`.

## 5. Chỗ chưa rõ, chưa kiểm chứng

### Bi-weekly Testing CoP follow-up
- Tình trạng xem ảnh: Đã xem đầy đủ và chi tiết ảnh `/Users/ducnvh/Documents/gdt-workspace/doc/governance/phan-tich-agentbase/nguon/S06/anh/tr001.png`.
- Các điểm chữ viết tay phác thảo cần lưu ý và chưa kiểm chứng thực tế:
  1. Ký hiệu vòng tròn dưới `Stakeholder`: Chữ viết tay gồm chữ `E` và nét cong giống `B` hoặc `D` (`EB` hoặc `ED`). Khả năng cao là `EB` (Engineering Board / Executive Board), tuy nhiên chưa được kiểm chứng qua biên bản họp (chưa kiểm chứng).
  2. Ký hiệu công nghệ dưới `SRS`: Hộp `EF Code` phân nhánh thành `MS EF` và `DVEF Driver` (hoặc `DUEF Driver` / `Dev EF Driver`). Đây là chữ viết tắt công nghệ nội bộ hoặc Entity Framework của Microsoft (chưa kiểm chứng).
  3. Hộp hướng dẫn dưới vai trò `TL`: Cụm chữ `OKM: How to use code` (hoặc `ORM: How to use code` / `Q&M: How to use code`). Nét chữ đầu có thể là O hoặc Q, nét giữa có thể là K hoặc &, mang nghĩa tài liệu quản lý tri thức / cách sử dụng mã nguồn (chưa kiểm chứng).
  4. Hộp dưới vai trò `QA`: Cụm chữ `Test table + Code` (hoặc `Test tab + Code` / `Test job + Code`). Nét viết tay dạng phác thảo nhanh, hiểu là bảng kiểm thử / kịch bản kiểm thử gắn với code (chưa kiểm chứng).
  5. Cụm chữ `3 tay 9 mắt`: Nét chữ tiếng Việt viết `3 tay` ở dòng trên và `9 mắt` ở dòng dưới. Đây là thuật ngữ mang tính ẩn dụ về việc kiểm soát chéo qua nhiều người/nhiều khâu kiểm tra (thường gặp trong các buổi sinh hoạt chuyên môn Testing CoP), đi cùng với phân định `Ng - Máy` (Người kiểm thử thủ công - Máy kiểm thử tự động). Cần kiểm chứng lại ngữ cảnh phát biểu tại cuộc họp ngày 31/01/2024 (chưa kiểm chứng).
  6. Khối phân tầng `7 - 10 tầng`: Sơ đồ vẽ 5 bậc thang, dưới có ghi `portfolio` -> `program` kèm chú thích số `(3)`, tiếp theo là `project` và 2 ô trống kèm chú thích `4 - 5`. Tên cụ thể của 2 ô trống sau `project` (ví dụ: Phase, Workstream, Module...) chưa được ghi chữ trong bản vẽ gốc (chưa kiểm chứng).
  7. Hộp quy chuẩn `index: <= 4` cạnh vòng tròn `A4`: Chưa có văn bản giải thích đi kèm để khẳng định chắc chắn đây là quy định về số cấp đề mục tối đa của tài liệu (Heading depth level <= 4) hay số trang tóm lược kiến trúc tối đa (Summary document length <= 4 trang A4) (chưa kiểm chứng).
