---
id: Design:cong-ty-mau-srs-fdd-copilot-nhatkythaydoi
kind: Design
title: Sheet NhatKyThayDoi trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet NhatKyThayDoi srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet NhatKyThayDoi của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet NhatKyThayDoi

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet NhatKyThayDoi phần 1/2
- Quy tắc GATE File-based thay thế thảo luận miệng — "xác nhận qua chat không thay thế GATE file-based" — (sheet NhatKyThayDoi, ô E3, F3).
- Quy tắc căn cứ thiết kế khi biểu mẫu gốc là template — "Sheet Component_Detail_Design hiện là template không liên quan... TẠM DÙNG ARCHITECTURE.md (as-built) làm căn cứ thiết kế chính cho các task sắp tới" — (sheet NhatKyThayDoi, ô E3).
- Phân định vai trò và ranh giới hệ thống — "Claude Code đóng vai trò FE Dev (widget) cho Use-Case UC-01-PlaywrightCreateor (Viết kịch bản tạo nội dung), không đụng sang Backend/DB/DevOps" — (sheet NhatKyThayDoi, ô E3).
- Quy trình thực thi WBS tuần tự — "Sau khi duyệt WBS, Claude Code sẽ code đúng 1 task tại 1 thời điểm theo thứ tự STT" — (sheet NhatKyThayDoi, ô F4).
- Tiêu chuẩn Definition of Ready (DoR) cho WBS — "chờ người dùng trả lời các câu hỏi ở cột F trước khi WBS được xem là đủ điều kiện DoR để duyệt (Người duyệt/Ngày duyệt)" — (sheet NhatKyThayDoi, ô E5).
- Quy trình khép kín vòng lặp SDLC và kiểm thử bắt buộc — "theo đúng vòng lặp SDLC_WORKFLOW.md §2.8(c)... 10/10 test pass 100% (`npm test`)... Đã ghi TDD_TestCases... TDD-TestScenario... Test_Execution_Report... Function_RTM... Đã chuyển WBS.Trạng thái Task = 'Chờ xác nhận'" — (sheet NhatKyThayDoi, ô E6).
- Tiêu chuẩn tương thích phiên bản Node.js — "lệnh `node --test js/` trong ARCHITECTURE.md §8.2 không chạy được trên Node v24 hiện tại (lỗi MODULE_NOT_FOUND) — đã đổi package.json sang `node --test \"js/**/*.test.js\"`" — (sheet NhatKyThayDoi, ô E6).
- Quy tắc kỹ thuật nhúng Script SDK qua Shadow DOM / Module — "document.currentScript luôn null với `<script type=\"module\">`, đã đổi sang `document.getElementById('chat-widget-sdk')?.dataset` và cập nhật WIDGET_EMBED.md mục 3 cho khớp" — (sheet NhatKyThayDoi, ô E7).
- Cảnh báo vận hành và bảo toàn dữ liệu file Excel trên macOS — "phát hiện Excel (bản Mac) khi mở+lưu lại RTM.xlsx đã tự xoá toàn bộ nội dung... Đề nghị hạn chế mở+lưu RTM.xlsx bằng Excel khi không cần sửa gì, để tránh mất dữ liệu" — (sheet NhatKyThayDoi, ô E7).
- Quy tắc tải dữ liệu lịch sử theo ngữ cảnh (Context Scroll vs Limit/Offset) — "service HOÀN TOÀN KHÁC service Task 3 (anchor message_id + get_before/get_after/include_current, không phải limit/offset)" — (sheet NhatKyThayDoi, ô E9).
- Cơ chế Infinite Scroll và quản lý Cache — "throttle riêng 30s/chiều, hasMoreOlder dừng hẳn khi hết lịch sử cũ vs hasMoreNewer KHÔNG vĩnh viễn, evict cache >100 tin đối xứng 2 chiều kèm reset cờ hasMore tương ứng" — (sheet NhatKyThayDoi, ô E9).
- Xử lý trạng thái cuộn tự động tránh xung đột Event Listener — "animation tự cuộn xuống lần đầu (Task 3) đi qua vùng \"gần đỉnh\" tạm thời khiến scroll listener (Task 4) hiểu lầm là cuộn lên thật... đã bổ sung set/xoá cờ dataset.autoScrolling đúng lúc" — (sheet NhatKyThayDoi, ô E9).
- Tiêu chuẩn an toàn chống lỗ hổng XSS khi hiển thị Markdown — "ESCAPE HTML THÔ TRƯỚC khi đưa cho marked để chặn XSS vì marked mặc định không tự sanitize" — (sheet NhatKyThayDoi, ô E10).
- Chuẩn hóa Payload truyền dữ liệu lên Backend — "backend LUÔN chỉ nhận message dạng string... ChatEngine JSON.stringify() object trước khi gửi" — (sheet NhatKyThayDoi, ô E11).
- Nguyên tắc giới hạn phạm vi sửa đổi đối với lỗi Backend ngoại vi — "RỦI RO PHÁT HIỆN (ngoài phạm vi Task 5, đã ghi Risk_Register, KHÔNG tự sửa): backend trả lỗi 500 ngẫu nhiên... cần xác nhận với backend, không phải lỗi do code Task 5" — (sheet NhatKyThayDoi, ô E10).
- Quy chuẩn xác định Layer trong Function_RTM — "luôn đánh X ở cột A (Front-End) cho MỌI dòng là ĐÚNG theo RTM_SHEETS_GUIDE.md §10, vì repo này chỉ chứa code Front-End (Backend là service riêng)" — (sheet NhatKyThayDoi, ô E12).
- Quy tắc truy vết chính xác giữa Code và Sheet RTM — "sửa lại No. cho khớp code, GIỮ NGUYÊN giá trị Xác nhận/Ngày đã có... đối chiếu @rtm-ref header thật trong code" — (sheet NhatKyThayDoi, ô E12).

### sheet NhatKyThayDoi phần 2/2
- Quy tắc cấu trúc Layer nghiệp vụ trong Function_RTM — "Tái cấu trúc Function_RTM theo Layer nghiệp vụ mới (Sub-System/Package/Module) đã được định nghĩa lại trong SDLC_WORKFLOW.md muc 0.3 + RTM_SHEETS_GUIDE.md muc 10, thay cho cay thu muc cu (folder-tree) da go bo truoc do" — (sheet NhatKyThayDoi, ô E13).
- Nguyên tắc đánh dấu Layer cẩn trọng (tránh suy diễn) — "Danh X vao cot C (Module/Task, dung layer WBS dang dung cho moi task)... KHONG dung cot A/B... va D/E... vi chua co co so du lieu de phan biet cac nhanh cung cap" — (sheet NhatKyThayDoi, ô E13).
- Tiêu chuẩn tính nhất quán giữa cấu trúc WBS và RTM — "No.6 (server.js) va No.7 (WidgetShell icon/popup) la file cua WBS Task 2 (thuoc Package I.1...)... nhung dang nam duoi Package I.2... Da sua: hoan doi vi tri 3 dong để No.6/No.7 nằm đúng dưới I.1" — (sheet NhatKyThayDoi, ô E14).
- Tiêu chuẩn định danh truy vết mới `<WBS.STT>.<Sub-index>` — "Migrate toan bo No. cua Function_RTM sang dinh dang `<WBS.STT>.<Sub-index>` theo dung quy tac moi trong SDLC_WORKFLOW.md muc 5.4 (nguoi dung tu quyet dinh chon huong 1 - migrate toan bo, khong grandfather)" — (sheet NhatKyThayDoi, ô E15).
- Quy trình cập nhật `@rtm-ref` trong mã nguồn — "Sua toan bo 43 file code thuc te... doi header '@rtm-ref Function_RTM#<so cu>' sang '@rtm-ref Function_RTM#<so moi>' bang script doi chieu 1-1, khong doan; da chay lai test suite... xac nhan chi doi comment, khong doi logic" — (sheet NhatKyThayDoi, ô E15).
- Quy tắc sao lưu dữ liệu dự án (Backup Policy) — "Khong dung backup moi (da co RTM_20260911_0958.xlsx cho ngay hom nay theo quy tac 1 backup/ngay)" — (sheet NhatKyThayDoi, ô E14, E15).
- Ranh giới kiểm soát trạng thái WBS và vai trò con người — "khong tu sua vi chi con nguoi duoc doi Trang thai, da bao lai nguoi dung" — (sheet NhatKyThayDoi, ô E16).
- Quy chuẩn kiểm thử UAT và hạn chế gọi API thực tế khi code — "UAT/Manual qua Playwright backend that CHUA CHAY - can nguoi dung tu test qua server local, PROJECT.md §5 khong tu goi API thuc khi dang code" — (sheet NhatKyThayDoi, ô E16).
- Quy chuẩn hiển thị nút Thử lại (Toast logic) — "nut Thu lai truoc do LUON hien bat ke type, sai COMPONENT_CONTRACT.md muc 3.5 goc - da sua CHI hien voi type=error" — (sheet NhatKyThayDoi, ô E16).

## Biểu mẫu, cột, trường, ID

### sheet NhatKyThayDoi phần 1/2
- Bảng nhật ký thay đổi gồm 8 cột chuẩn:
  1. `No.` (cột A): Số thứ tự dạng số thực (`1.0`, `2.0`, `3.0`, `4.0`, `5.0`, `6.0`, `7.0`, `8.0`, `9.0`, `10.0`, `11.0`, `12.0`). Là ô nhập trực tiếp.
  2. `updated date` (cột B): Ngày ghi nhận (`17/8/26`, `18/08/2026`, `20/08/2026`, `21/08/2026`, `30/08/2026`, `2026-09-11 00:00:00`). Là ô nhập trực tiếp.
  3. `updated by` (cột C): Người/tác nhân cập nhật (`Ha Mai`, `Claude Code`).
  4. `updated part` (cột D): Loại hình thay đổi (`Create new`, `Update`).
  5. `updated info` (cột E): Nội dung chi tiết các cập nhật, phát hiện bug, giải pháp kiến trúc, kết quả chạy test và đối chiếu tài liệu.
  6. `notes` (cột F): Ghi chú bổ sung, điều kiện GATE, nhắc nhở con người xác nhận.
  7. `Liên quan đến (Use-Case/Component ID)` (cột G): Định danh liên kết (`UC-01-PlaywrightCreateor`, `WidgetShell`, `WBS STT 2-13`, `WBS Task 1`, `WBS Task 2`, `WBS Task 3`, `WBS Task 4`, `WBS Task 5; ADR_Log#ADR-02`, `Function_RTM (toàn bộ, No.1-32)`).
  8. `Trạng thái duyệt (Draft/Approved)` (cột H): Trạng thái phê duyệt của mục nhật ký (toàn bộ các dòng đã ghi nhận đều mang giá trị `Approved`).
- Thuộc tính bảng tính:
  - Cột công thức: Không có (tất cả là dữ liệu nhập thô).
  - Dropdown / Data Validation: Không có khai báo validation trong metadata.
  - Hyperlink: Không có.
  - Vùng dữ liệu: A1:H13 (trong tổng thể sheet visible A1:Z220).

### sheet NhatKyThayDoi phần 2/2
- Bảng nhật ký thay đổi (phần 2) gồm các cột:
  1. `No.` (cột A): `12.0`, `13.0`, `14.0`, `15.0`.
  2. `updated date` (cột B): `2026-09-11 00:00:00`.
  3. `updated by` (cột C): `Claude Code`.
  4. `updated part` (cột D): `Update`.
  5. `updated info` (cột E): Chi tiết tái cấu trúc layer, khắc phục lỗi vị trí hàng, migrate toàn bộ ID truy vết sang `<WBS.STT>.<Sub-index>`, triển khai Task 8.
  6. `notes` (cột F): Ghi chú cảnh báo, đề xuất duyệt first-pass, hướng dẫn UAT manual.
  7. `Liên quan đến (Use-Case/Component ID)` (cột G): `UC-01-PlaywrightCreateor`.
  8. `Trạng thái duyệt (Draft/Approved)` (cột H): Toàn bộ đều là `Approved`.
- Quy chuẩn định dạng ID mới được áp dụng tại dòng 15:
  - Cấu trúc: `<WBS.STT>.<Sub-index>`.
  - Ví dụ chuyển đổi: Task 1 -> `1.1`, `1.2`; Task 2 -> `2.1`..`2.5`; Task 3 -> `3.1`..`3.8`; Task 4 -> `4.1`..`4.5`; Task 5 -> `5.1`..`5.8`; Task 6 -> `6.1`..`6.3`; Task 7 -> `7.1`; Task 8 -> dòng cha `8`, dòng con `8.1`..`8.5`.

## Liên kết

### sheet NhatKyThayDoi phần 1/2
- Sheet `WBS`: Liên kết qua các Task từ STT 1 đến 13 (cột G và mô tả tại cột E, F).
- Sheet `DauMucTaiLieuCanLam`: Liên kết tại dòng STT=1 cột J/K (về việc tạm không dùng `Component_Detail_Design`).
- Sheet `Component_Detail_Design`: Được đối chiếu và xác định là template chưa áp dụng cho embed widget.
- Sheet `Function_RTM`: Liên kết dòng #1-2 (Task 1), #3-7 (Task 2), #8-15 (Task 3), #16-20 (Task 4), #21-28 (Task 5), #29-32 (Task 6), và đợt rà soát toàn bộ No.1-32 ngày 30/08/2026.
- Sheet `TDD_TestCases`: Liên kết các test case #20-28 (Task 1), #29-46 (Task 2), #47-55 (Task 3), #56-62 (Task 4), #63-71 (Task 5), #72-79 (Task 6).
- Sheet `TDD-TestScenario`: Mục III, IV, V, VI, VII, VIII.
- Sheet `Test_Execution_Report`: Dòng #2-3, #4-5, #6-7, #8-9, #10-11, #12-13.
- Sheet `ADR_Log`: Liên kết `ADR-02` (marked + mermaid qua CDN).
- Sheet `Risk_Register`: Liên kết `RISK-02` (lỗi 500 ngẫu nhiên của Service 4).
- Sheet `Use-Case01-PlaywrightCreateor`: Row 748-789 (Service 4 context load) và row 531-700 (mục ii.2.1-ii.2.4 Case 2 Hỏi & Đáp Human-in-loop).
- Các file tài liệu trong `docs/`: `ARCHITECTURE.md` (§3.2, §4, §7, §8.2), `API_SPEC.md` (§1, §4, Thông tin chung), `CUSTOM_VIEW_SPEC.md` (§7, 24 input_type), `COMPONENT_CONTRACT.md` (§3.1, §3.2, §3.3, §3.5, §3.8), `CHATBOT_BEHAVIOR.md` (mục 1, mục 8), `WIDGET_EMBED.md` (mục 3), `CLAUDE_ONBOARDING_SUMMARY.md`.

### sheet NhatKyThayDoi phần 2/2
- Sheet `WBS`:
  - Đối chiếu 14 task (Task 1-7 có dữ liệu, Task 8-14 chưa code).
  - Cập nhật cột M `Lien ket Function_RTM (No.)` cho Task 1-7 và Task 8.
  - Cột `Trang thai` của Task 8 chuyển sang "Cho xac nhan".
  - Khoảng trống trạng thái ở Task 7.
- Sheet `Function_RTM`:
  - 32 dòng No.1-32 được gắn đánh dấu 'X' ở cột C (Module/Task).
  - Bổ sung annotation `(WBS Task N)` vào cột Yêu cầu.
  - Hoán đổi vị trí các dòng 14-16 (No.6 server.js và No.7 WidgetShell).
  - Đổi No. sang dạng `<STT>.<subindex>`.
  - Thêm dòng cha No.=8 và 5 dòng con 8.1-8.5.
- Sheet `TDD_TestCases`: Row 80-86 (Task 8).
- Sheet `TDD-TestScenario`: Mục IX (Task 8).
- Sheet `Test_Execution_Report`: Row 22-29 (Task 8).
- Sheet `Use-Case01-PlaywrightCreateor`.
- Các file mã nguồn và test: 43 file code thực tế (20 file .js, 20 file .test.js, `server.js`, `base.css`, `layout.css`).

## Chỗ chưa rõ

### sheet NhatKyThayDoi phần 1/2
- Không có hình ảnh đi kèm (mục "Ảnh cần mở xem" ghi rõ không có ảnh).
- Bản ghi No. 12.0 (dòng 13) bị cắt ngang ở cuối tệp nguồn c001.md (chỉ có A13 đến D13), phần nội dung chính E13:H13 nằm tiếp nối tại tệp c002.md.
- Tại ô E10/F10 ghi nhận lỗi HTTP 500 ngẫu nhiên từ Backend khi gọi endpoint `GET /chat/interaction/context/{message_id}` (Service 4) lúc mở popup — nguyên nhân từ phía backend chưa được kiểm chứng, chỉ được ghi nhận vào `Risk_Register`.
- Tại ô E11: Mâu thuẫn giữa tài liệu đặc tả ban đầu (`API_SPEC.md §1` và `CUSTOM_VIEW_SPEC.md §7` ghi gửi nguyên Object) với thực tế backend trả mã 422 đòi hỏi String (buộc phải xử lý `JSON.stringify()`) — nội dung đã sửa đổi trên tài liệu cần được người dùng tái xác nhận.
- Tại ô E12: Các file markdown `ARCHITECTURE.md`, `API_SPEC.md`, `CUSTOM_VIEW_SPEC.md` bị ai đó sửa đổi về gần bản gốc template — nguyên nhân và nguồn gốc sửa đổi này chưa được làm rõ, Claude Code chỉ đối chiếu trên bản hiện hữu mà không tự khôi phục lại.

### sheet NhatKyThayDoi phần 2/2
- Không có hình ảnh đi kèm (mục "Ảnh cần mở xem" ghi rõ không có ảnh).
- Khoảng trống sổ sách (bookkeeping gap) tại WBS Task 7: WBS có `Trạng thái` đang để trống, nhưng trong sheet `Function_RTM` lại ghi nhận con người đã duyệt "Yes" từ ngày 10/09/2026 — chưa rõ trạng thái chính thức của Task 7 là gì (Claude Code không tự ý sửa vì quy tắc chỉ con người được đổi trạng thái).
- Việc phân bổ cột A/B (Sub-System/Package) và D/E (Form-Page/Task ẩn) của Function_RTM cho các Task còn lại (Task 8-14) mới dừng lại ở mức đề xuất (first-pass), chưa được người dùng chính thức chốt.
- Kiểm thử UAT/Manual thực tế cho Task 8 qua Playwright với backend thật chưa chạy (chỉ mới pass unit/integration tests); việc xác nhận Done vẫn phải chờ người dùng tự kiểm thử trên local server.
