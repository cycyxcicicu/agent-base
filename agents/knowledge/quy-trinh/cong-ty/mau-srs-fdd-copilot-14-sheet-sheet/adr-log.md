---
id: Design:cong-ty-mau-srs-fdd-copilot-adr-log
kind: Design
title: Sheet ADR_Log trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet ADR_Log srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet ADR_Log của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet ADR_Log

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet ADR_Log phần 1/1
- Quy tắc ghi nhận quyết định kiến trúc chuẩn CMMI DAR: Mọi quyết định kiến trúc kỹ thuật cốt lõi phải được ghi lại có hệ thống trong Architecture Decision Record tương đương quy trình phân tích và quyết định DAR (Decision Analysis and Resolution) của CMMI — `ADR LOG — ARCHITECTURE DECISION RECORD (tương đương CMMI DAR)` — `(sheet ADR_Log, ô A1)`.
- Quy trình SDLC tuân thủ ghi nhận ADR (SDLC Step 1): Dù quyết định kiến trúc đã được đồng thuận hoặc chốt sẵn từ trước trong tài liệu phân rã công việc WBS (ví dụ WBS Task 5 đã đồng ý dùng 2 thư viện qua CDN), kỹ sư vẫn bắt buộc phải ghi lại quyết định vào `ADR_Log` theo đúng quy trình SDLC bước 1 trước khi bắt tay vào triển khai — `ghi lại quyết định vào ADR_Log theo đúng quy trình (SDLC_WORKFLOW.md bước 1) dù đã được chốt sẵn trong mô tả WBS` — `(sheet ADR_Log, ô E4)`.
- Quy tắc "ÁN TẠI HỒ SƠ" và phê duyệt con người (Human Gatekeeper): Mọi quyết định kiến trúc phải có sự xác nhận chính thức từ con người bằng văn bản với trạng thái Yes/No rõ ràng. Nếu chưa được xác nhận thì ghi nhận `No — chờ [tên người] xác nhận trong file`; khi đã được duyệt phải ghi rõ ai duyệt, vào ngày nào và căn cứ phê duyệt — `Xác nhận của con người ⏎ ("ÁN TẠI HỒ SƠ" — Yes/No)` — `(sheet ADR_Log, ô P2, P3, P4, Q4)`.
- Tiêu chuẩn so sánh và chấm điểm đa tiêu chí (Trade-off & Scoring Matrix):
  - Phải đưa ra tối thiểu 3 phương án khả dĩ (Lựa chọn A, Lựa chọn B, Lựa chọn C) kèm điểm số định lượng tương ứng (Điểm A, Điểm B, Điểm C) — `(sheet ADR_Log, ô F2:K2)`.
  - Phải xác định rõ ràng danh sách các tiêu chí đánh giá kèm trọng số nhân cụ thể (ví dụ: `(1) không cần build step x2, (2) tốc độ triển khai x1.5, (3) chất lượng render x1.5`) — `(sheet ADR_Log, ô L2, L3, L4)`.
  - Giải pháp được chọn phải là giải pháp có điểm số cao nhất và giải trình rõ ràng lý do lựa chọn (`Lý do chọn (Rationale)`) — `(sheet ADR_Log, ô M2:N4)`.
  - Bắt buộc phải phân tích kỹ lưỡng các hệ quả tiêu cực và sự đánh đổi (Trade-offs / Consequences) khi áp dụng giải pháp — `(sheet ADR_Log, ô O2:O4)`.
- Tiêu chuẩn kiến trúc Frontend Chat Widget:
  - Triết lý No-Build / Native ES Modules: Ưu tiên sử dụng ES Modules gốc của trình duyệt, không cần build step/bundler, khớp tài liệu kiến trúc dự án — `khớp ARCHITECTURE.md §5 (ES Module gốc, dev không cần bundler)` — `(sheet ADR_Log, ô L4, N4, F3)`.
  - Quản lý ngân sách kích thước nhúng: Chat widget nhúng phải tuân thủ ngân sách dung lượng `<100KB gzip` theo `WIDGET_EMBED.md mục 5`. Các thư viện bên ngoài nặng (như markdown renderer và mermaid diagram) được tải riêng lẻ qua CDN công cộng (jsdelivr) khi cần thay vì đóng gói trực tiếp vào `chat-widget.min.js` — `(sheet ADR_Log, ô O4)`.
  - Tiêu chuẩn an toàn xử lý dữ liệu và phòng chống tấn công XSS (Security Sanitization): Hàm `renderMarkdown()` bắt buộc phải thực hiện escape mã HTML thô TRƯỚC khi đưa qua thư viện `marked`, do thư viện này mặc định không tự động làm sạch (sanitize); chấp nhận đánh đổi việc cú pháp trích dẫn blockquote `>` không được nhận diện để bảo đảm an ninh hệ thống — `renderMarkdown() phải escape HTML thô TRƯỚC khi đưa cho marked (marked mặc định không tự sanitize) — đánh đổi: cú pháp blockquote > không nhận diện được` — `(sheet ADR_Log, ô O4)`.

## Biểu mẫu, cột, trường, ID

### sheet ADR_Log phần 1/1
Bảng ADR_Log gồm 17 cột dữ liệu:
1. `STT` (Cột A): Ô nhập số thứ tự bản ghi. Ví dụ: `1.0`, `2.0`.
2. `ADR ID` (Cột B): Ô nhập mã định danh duy nhất của quyết định kiến trúc. Cú pháp: `ADR-XX`. Ví dụ: `ADR-01`, `ADR-02`.
3. `Ngày tạo` (Cột C): Ô nhập ngày lập bản ghi quyết định kiến trúc. Ví dụ: `2026-08-11 00:00:00`, `21/08/2026`.
4. `Liên kết ⏎ (Function_RTM No. / Component_Detail_Design)` (Cột D): Ô nhập tham chiếu tới Function_RTM số bao nhiêu, mã nguồn component hoặc WBS Task tương ứng. Ví dụ: `Function_RTM#-- (điền khi có)`, `Function_RTM#24,25 (message-renderer.js); WBS Task 5`.
5. `Bối cảnh (Context)` (Cột E): Ô nhập bối cảnh kỹ thuật, bài toán cần giải quyết và các ràng buộc quy trình liên quan.
6. `Lựa chọn A` (Cột F): Ô nhập phương án kỹ thuật A được khảo sát. Ví dụ: `ES Modules gốc trình duyệt`, `marked + mermaid.js qua CDN (đã chốt trong WBS Task 5)`.
7. `Điểm A` (Cột G): Ô nhập điểm số đánh giá phương án A. Ví dụ: `9.0`.
8. `Lựa chọn B` (Cột H): Ô nhập phương án kỹ thuật B được khảo sát. Ví dụ: `Bundler (Webpack/Vite)`, `Tự viết markdown parser + tự vẽ diagram (canvas/SVG thủ công)`.
9. `Điểm B` (Cột I): Ô nhập điểm số đánh giá phương án B. Ví dụ: `6.0`, `2.0`.
10. `Lựa chọn C` (Cột J): Ô nhập phương án kỹ thuật C được khảo sát. Ví dụ: `IIFE + namespace toàn cục`, `Bundler + import npm package (webpack/vite) rồi build lại chat-widget.min.js`.
11. `Điểm C` (Cột K): Ô nhập điểm số đánh giá phương án C. Ví dụ: `4.0`, `5.0`.
12. `Tiêu chí đánh giá & trọng số` (Cột L): Ô nhập các tiêu chí chấm điểm và hệ số trọng số tương ứng. Ví dụ: `Tiêu chí: (1) đơn giản hoá dev-workflow x2, (2) không cần build step x1.5, (3) tương thích trình duyệt mục tiêu x1`.
13. `Giải pháp được chọn` (Cột M): Ô nhập giải pháp kiến trúc được quyết định áp dụng. Ví dụ: `ES Modules gốc trình duyệt`, `marked + mermaid.js qua CDN`.
14. `Lý do chọn (Rationale)` (Cột N): Ô nhập phân tích căn cứ lựa chọn, ưu điểm vượt trội so với các phương án còn lại.
15. `Hệ quả (Consequences)` (Cột O): Ô nhập các hạn chế kỹ thuật, đánh đổi (trade-offs), tác động tới hiệu năng và bảo mật khi áp dụng.
16. `Xác nhận của con người ⏎ ("ÁN TẠI HỒ SƠ" — Yes/No)` (Cột P): Ô nhập trạng thái phê duyệt từ người có thẩm quyền. Cú pháp: `Yes/No` kèm lý do và tên người xác nhận. Ví dụ: `No — chờ Ha xác nhận trong file`, `Yes — đã chốt sẵn trong mô tả WBS Task 5 (Ha Mai, 18/08/2026)`.
17. `Ngày xác nhận` (Cột Q): Ô nhập ngày người có trách nhiệm phê duyệt quyết định. Ví dụ: để trống khi chưa duyệt, hoặc `18/08/2026`.

*(Ghi chú: Toàn bộ 17 cột đều là ô nhập dữ liệu, không có cột công thức tự động tính tổng điểm hay validation dropdown).*

## Liên kết

### sheet ADR_Log phần 1/1
- Liên kết với sheet Ma trận truy vết yêu cầu (`Function_RTM`):
  - Cột D trỏ sang sheet `Function_RTM`: `Function_RTM#-- (điền khi có)` (Dòng 3); `Function_RTM#24,25` (Dòng 4).
- Liên kết với tài liệu và cấu trúc công việc WBS:
  - `WBS Task 5`: Nhiệm vụ WBS về gửi tin nhắn & hiển thị phản hồi AI (Dòng 4, cột D, E, F, P).
  - `SDLC_WORKFLOW.md bước 1`: Quy trình vòng đời phát triển phần mềm yêu cầu lập ADR trước khi code (Dòng 4, cột E).
  - `ARCHITECTURE.md §5`: Quy định tiêu chuẩn kiến trúc dự án về ES Module gốc, không dùng bundler (Dòng 4, cột L, N).
  - `WIDGET_EMBED.md mục 5`: Quy định chỉ tiêu kỹ thuật kích thước file nhúng `<100KB gzip` (Dòng 4, cột O).
- Liên kết với mã nguồn và thành phần hệ thống:
  - `message-renderer.js`: Module chịu trách nhiệm render nội dung tin nhắn bubble AI (Dòng 4, cột D, O).
- Liên kết vai trò nhân sự:
  - `Ha Mai`: Người thẩm quyền phê duyệt quyết định kiến trúc (Dòng 3 cột P; Dòng 4 cột P).

## Chỗ chưa rõ

### sheet ADR_Log phần 1/1
- Không xem được hình: Không có ảnh đi kèm trong phần này.
- Chưa kiểm chứng: Cột P có tiêu đề quy định `("ÁN TẠI HỒ SƠ" — Yes/No)`, nhưng ô dữ liệu thực tế ghi chuỗi diễn giải dài (`No — chờ Ha xác nhận trong file`, `Yes — đã chốt sẵn trong mô tả WBS Task 5 (Ha Mai, 18/08/2026)`) và sheet không có Data Validation dropdown.
- Chưa kiểm chứng: Cột G, I, K lưu điểm số dạng số thực (`9.0`, `6.0`, `4.0`, `2.0`, `5.0`) được nhập trực tiếp, không sử dụng công thức tính điểm tự động theo trọng số cột L.
- Chưa kiểm chứng: Định dạng ngày ở cột C và Q không đồng bộ (Dòng 3 cột C mang giá trị datetime `2026-08-11 00:00:00`, dòng 4 cột C mang dạng text `21/08/2026`, dòng 4 cột Q mang dạng text `18/08/2026`).
- Chưa kiểm chứng: Sheet có phạm vi vùng chọn A1:Q10 với 51 ô có giá trị, các dòng từ 5 đến 10 là các dòng trống dự phòng (chưa kiểm chứng ngoài file nguồn).
