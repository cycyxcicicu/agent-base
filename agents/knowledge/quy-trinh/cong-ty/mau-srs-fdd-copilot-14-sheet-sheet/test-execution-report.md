---
id: Design:cong-ty-mau-srs-fdd-copilot-test-execution-report
kind: Design
title: Sheet Test_Execution_Report trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet Test_Execution_Report srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet Test_Execution_Report của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet Test_Execution_Report

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Test_Execution_Report phần 1/1
- Quy tắc Đo lường & Phân tích chất lượng kiểm thử theo chuẩn CMMI: Mọi hoạt động thực thi test phải được ghi nhận định lượng tập trung để phân tích kết quả theo quy trình CMMI Measurement & Analysis — `TEST EXECUTION REPORT — ĐO LƯỜNG & PHÂN TÍCH (Measurement & Analysis)` — `(sheet Test_Execution_Report, ô A1)`.
- Quy tắc không tự ý gọi API thật khi đang code (PROJECT.md §5): Khi triển khai mã nguồn hoặc kiểm thử tự động, agent/kỹ sư không được tự ý gọi API backend thật; các bước kiểm thử UAT/Manual với backend thật bắt buộc phải do người dùng tự thao tác hoặc chỉ chạy trong giai đoạn nghiệm thu local trước khi xác nhận Done — `Chưa thực hiện — PROJECT.md §5 (không tự gọi API thật khi đang code)` — `(sheet Test_Execution_Report, ô J29, H29, I29)`.
- Quy trình phân cấp kiểm thử đa tầng (Testing Pyramid & Categories):
  - Unit Test: Kiểm thử cô lập từng module, hàm, component logic hoặc entity; dữ liệu kiểm thử được tổ chức inline trong file test hoặc file JSON mẫu (`test-data/*.json`), chạy bằng lệnh `node --test` hoặc `npm test` — `(sheet Test_Execution_Report, ô C9, C10, C12, C14, C16, C18, C20, C22-C26, C28)`.
  - Integration Test: Kiểm thử tương tác giữa nhiều thành phần (ví dụ ChatEngine phối hợp cùng EventBus thật, hoặc event-bus.integration.test.js) — `(sheet Test_Execution_Report, ô C11, C27)`.
  - UAT/Manual Test: Kiểm thử giao diện và hành vi hệ thống từ góc nhìn người dùng cuối theo kịch bản chuẩn trong `TDD-TestScenario`; chia thành smoke-test tay qua trình duyệt hoặc Playwright smoke-test tự động nối với backend thật tại `localhost:8000` và CDN thật — `(sheet Test_Execution_Report, ô C13, C15, C17, C19, C21, C29)`.
- Quy tắc lưu vết log phục vụ giám sát tập trung (ELK Stack Ready): Mọi kết quả thực thi kiểm thử tự động phải xuất ra file log trong thư mục `logs/` theo định dạng `logs/YYYY-MM-DD_<tên_task/test>.log` hoặc trỏ trực tiếp tới file test `.test.js` để tích hợp đưa lên hệ thống ELK (Elasticsearch - Logstash - Kibana) — `Log file (link, để đưa lên ELK)` — `(sheet Test_Execution_Report, ô H8:H28)`.
- Quy trình truy vết và quản lý lỗi phát hiện qua kiểm thử: Khi phát hiện lỗi trong quá trình chạy kiểm thử UAT/Manual với backend thật, kỹ sư phải lập tức sửa chữa và ghi nhận đầy đủ việc phát hiện + sửa lỗi vào sheet `NhatKyThayDoi` — `đã phát hiện + sửa 1 bug thật, xem NhatKyThayDoi` — `(sheet Test_Execution_Report, ô H17, H21)`.
- Quy tắc điều kiện tiên quyết trước khi nghiệm thu Done (Definition of Done Gate): Kịch bản UAT với backend thật phải được người dùng thực hiện kiểm tra và xác nhận thủ công qua server local trước khi task được chuyển trạng thái hoàn thành (Done) — `cần người dùng tự bấm qua server local trước khi xác nhận Done, xem TDD-TestScenario mục IX` — `(sheet Test_Execution_Report, ô H29, I29)`.

## Biểu mẫu, cột, trường, ID

### sheet Test_Execution_Report phần 1/1
Bảng Test Execution Report gồm 2 phần:

### 1. Khối tổng hợp (Summary Metrics - A2:D6)
Gồm 4 chỉ số thống kê tự động tính toán:
1. `Tổng số test case/scenario đã chạy:` (Ô A3, giá trị ô D3): Tổng số ca kiểm thử đã thực hiện. Giá trị mẫu: `1.0`.
2. `Số lượng Pass:` (Ô A4, giá trị ô D4): Số lượng ca kiểm thử đạt. Giá trị mẫu: `1.0`.
3. `Số lượng Fail:` (Ô A5, giá trị ô D5): Số lượng ca kiểm thử hỏng. Giá trị mẫu: `0.0`.
4. `Tỷ lệ Pass (%):` (Ô A6, giá trị ô D6): Tỷ lệ phần trăm ca kiểm thử đạt. Giá trị mẫu: `100.0`.

### 2. Khối bảng chi tiết thực thi (Detail Execution Log - A8:J29)
Gồm 10 cột dữ liệu:
1. `STT` (Cột A): Ô nhập số thứ tự lần chạy test. Giá trị từ `1.0` đến `21.0`.
2. `Ngày thực thi` (Cột B): Ô nhập ngày tiến hành kiểm thử. Giá trị ngày giờ hoặc ngày/tháng/năm. Ví dụ: `2026-08-11 00:00:00`, `20/08/2026`, `21/08/2026`, `2026-11-09 00:00:00`.
3. `Loại kiểm thử ⏎ (Unit/Integration/System/UAT)` (Cột C): Ô nhập phân loại kiểm thử. Giá trị quy ước: `Unit`, `Integration`, `System`, `UAT`, `UAT/Manual`, `UAT/Manual (backend thật)`, `UAT/Manual (backend + CDN thật)`.
4. `Test Case ID / Scenario ID` (Cột D): Ô nhập mã định danh test case hoặc kịch bản. Cú pháp: `HP_XX` (Happy Path), `UT_XX` (Unit Test), `EC_XX` (Edge Case), tên file test `.test.js`, hoặc tham chiếu mục kịch bản `TDD-TestScenario mục IV-IX`. Ví dụ: `HP_01`, `UT_08..UT_14,EC_07,EC_08`, `TDD-TestScenario mục IV (Bước 1-4)`.
5. `Liên kết (Use-Case/User-Story ID)` (Cột E): Ô nhập liên kết trỏ tới Use Case hoặc WBS Task kèm tên module. Ví dụ: `UC-07-GuiTinNhan`, `WBS Task 1 (BaseComponent + EventBus)`, `WBS Task 8 (resolveFeedback — API_SPEC.md §5)`.
6. `Mock/Sample Data ⏎ (link file JSON)` (Cột F): Ô nhập nguồn dữ liệu dùng để test. Ví dụ: đường dẫn file JSON `test-data/hp01_sample_input.json`, `N/A — test dữ liệu inline trong file test`, `fake EventBus/DOM inline`, `Backend thật tại localhost:8000 (không phải mock)`.
7. `Kết quả ⏎ (Pass/Fail)` (Cột G): Ô nhập kết quả chạy test. Giá trị quy ước: `Pass`, `Fail`, `Pass (smoke-test)`, hoặc để trống khi chưa chạy.
8. `Log file (link, để đưa lên ELK)` (Cột H): Ô nhập đường dẫn file log hoặc lệnh thực thi test. Ví dụ: `logs/2026-08-20_task1_base-component_event-bus.log`, `chat-ui/js/components/message-renderer.test.js (node --test)`, hoặc ghi chú trạng thái log kịch bản UAT.
9. `Người/Hệ thống thực thi` (Cột I): Ô nhập đối tượng chạy test. Ví dụ: `Claude Code (node --test)`, `Claude Code (node --test / npm test)`, `Claude Code + người dùng (smoke-test tay)`, `Claude Code (Playwright smoke-test tay với backend thật)`, `Chờ người dùng`.
10. `Ghi chú lỗi (nếu Fail)` (Cột J): Ô nhập nguyên nhân lỗi khi Fail hoặc lý do chưa thực thi theo quy định dự án. Ví dụ: `Chưa thực hiện — PROJECT.md §5 (không tự gọi API thật khi đang code)`.

## Liên kết

### sheet Test_Execution_Report phần 1/1
- Liên kết với sheet và tài liệu kịch bản kiểm thử:
  - `TDD-TestScenario`: Kịch bản kiểm thử UAT phân theo từng Task (Mục IV: Bước 1-4, Mục V: Bước 1-3, Mục VI: Bước 1-3, Mục VII: Bước 1-3, Mục VIII: Bước 1-3, Mục IX: Bước 1-5) — (Dòng 13, 15, 17, 19, 21, 29).
- Liên kết với Use Case / User Story:
  - Trỏ tới `UC-07-GuiTinNhan` (Dòng 9 cột E).
- Liên kết với cấu trúc phân rã công việc (WBS Tasks):
  - `WBS Task 1`: BaseComponent + EventBus (Dòng 10, 11).
  - `WBS Task 2`: Widget Shell UI khung (Dòng 12, 13).
  - `WBS Task 3`: Tải & hiển thị lịch sử chat (Dòng 14, 15).
  - `WBS Task 4`: Cuộn để tải thêm lịch sử chat — infinite scroll 2 chiều (Dòng 16, 17).
  - `WBS Task 5`: Gửi tin nhắn & hiển thị phản hồi AI (Dòng 18, 19).
  - `WBS Task 6`: CustomForm khi AI yêu cầu thêm thông tin — Case 2 (Dòng 20, 21).
  - `WBS Task 8`: Đánh giá phản hồi và chức năng feedback (Dòng 22 đến 29).
- Liên kết với tài liệu quy định và đặc tả giao diện lập trình:
  - `PROJECT.md §5`: Quy tắc không tự ý gọi API thật khi đang code (Dòng 29 cột J).
  - `API_SPEC.md §2`: Đặc tả MessageEntity.feedback getter (Dòng 25 cột E).
  - `API_SPEC.md §5`: Đặc tả ChatClient.sendFeedback() và resolveFeedback (Dòng 22, 26 cột E).
- Liên kết với sheet theo dõi thay đổi:
  - `NhatKyThayDoi`: Nơi ghi nhận nhật ký phát hiện và sửa bug trong quá trình UAT với backend thật (Dòng 17, 21 cột H).
- Liên kết với tệp mã nguồn và kiểm thử trong repository:
  - `chat-ui/js/components/message-renderer.test.js` (Dòng 22, 23, 24 cột H).
  - `chat-ui/js/core/entities/message-entity.test.js` (Dòng 25 cột H).
  - `chat-ui/js/core/api-client/chat-client.test.js` (Dòng 26 cột H).
  - `chat-ui/js/core/chat-engine.test.js` (Dòng 27 cột H).
  - `chat-ui/js/components/toast.test.js` (Dòng 28 cột H).

## Chỗ chưa rõ

### sheet Test_Execution_Report phần 1/1
- Không xem được hình: Không có ảnh đi kèm trong phần này.
- Chưa kiểm chứng: Tại khối TỔNG HỢP (A2:D6), dù tiêu đề A2 ghi `tự động tính từ bảng chi tiết bên dưới, bắt đầu dòng 9`, nhưng các ô D3:D6 vẫn mang giá trị khởi tạo ban đầu (`Tổng số = 1.0`, `Pass = 1.0`, `Fail = 0.0`, `Tỷ lệ Pass = 100.0%`) mà không phản ánh tổng số 21 bản ghi kiểm thử thực tế ở bên dưới. Đây có thể là công thức bị lỗi tính toán hoặc giá trị tĩnh chưa được refresh lại trong file Excel.
- Chưa kiểm chứng: Dù tiêu đề cột C (`Unit/Integration/System/UAT`) và cột G (`Pass/Fail`) liệt kê tập giá trị chuẩn, sheet không kích hoạt Excel Data Validation dropdown; người nhập tự do điền các giá trị mở rộng như `UAT/Manual (backend thật)`, `UAT/Manual (backend + CDN thật)`, `Pass (smoke-test)`.
- Chưa kiểm chứng: Định dạng ngày ở cột B không đồng bộ giữa các lần chạy: dòng 9 và dòng 22-29 dùng ISO timestamp `YYYY-MM-DD 00:00:00`, trong khi các dòng 10-21 dùng chuỗi text `DD/MM/YYYY`.
