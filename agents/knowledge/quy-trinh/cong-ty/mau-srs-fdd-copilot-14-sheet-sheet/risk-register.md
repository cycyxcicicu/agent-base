---
id: Design:cong-ty-mau-srs-fdd-copilot-risk-register
kind: Design
title: Sheet Risk_Register trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet Risk_Register srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet Risk_Register của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet Risk_Register

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Risk_Register phần 1/1
- Quy tắc quản lý rủi ro theo chuẩn PMP: Mọi rủi ro trong dự án phải được lập danh mục theo dõi tập trung với cấu trúc chuẩn: mã định danh rủi ro, liên kết công việc (WBS), liên kết yêu cầu (UC), mô tả nguyên nhân, định lượng ảnh hưởng, định lượng xác suất, kế hoạch giảm thiểu (mitigation), đánh giá rủi ro thứ cấp, trạng thái, người chịu trách nhiệm và ngày cập nhật — `(sheet Risk_Register, ô A1:L2)`.
- Quy tắc "1 task 1 thời điểm" (Single-task focus) và giới hạn phạm vi sửa lỗi: Khi phát hiện lỗi phát sinh từ module của Task đã hoàn thành trước đó (Task 4) trong quá trình UAT Task hiện tại (Task 5), tuyệt đối không được tự ý sửa code của Task đã hoàn thành vì nằm ngoài phạm vi Task hiện tại — `Không tự sửa code Task 4 (ngoài phạm vi Task 5, task đó đã "Hoàn thành" — theo quy tắc "1 task 1 thời điểm")` — `(sheet Risk_Register, ô H4)`.
- Quy trình phối hợp xử lý lỗi dịch vụ Backend (HTTP 500 ngẫu nhiên):
  - Phía Frontend: Lập trình phòng thủ, tự động retry tối đa 3 lần, phát sự kiện lỗi `app:error` qua EventBus, không ném exception làm vỡ ứng dụng — `(sheet Risk_Register, ô E4)`.
  - Phía Giao diện (UI): Dùng Toast component che chắn lỗi bằng thông báo chung kèm nút "Thử lại" để bảo toàn trải nghiệm người dùng — `(sheet Risk_Register, ô H4)`.
  - Phía Phối hợp liên nhóm: Trích xuất `message_id` cụ thể kèm log lỗi gửi đội Backend để xác minh và sửa chữa nguyên nhân gốc từ phía server — `(sheet Risk_Register, ô H4)`.
- Quy tắc xử lý rủi ro bất đồng bộ phiên bản giao tiếp (API contract mismatch):
  - Bắt buộc phải thống nhất và chốt phiên bản cấu trúc dữ liệu mới với Backend trước khi tiến hành viết code client (`Chốt version mới với BE trước khi code FormClient`) — `(sheet Risk_Register, ô H3)`.
  - Áp dụng mẫu thiết kế Adapter (`lớp adapter chuyển đổi 2 format tạm thời`) để đảm bảo tính tương thích ngược trong giai đoạn chuyển đổi — `(sheet Risk_Register, ô H3)`.
- Tiêu chuẩn phân tích rủi ro thứ cấp (Secondary Risk Analysis): Mọi phương án xử lý rủi ro đều phải được nhận diện và đánh giá rủi ro phái sinh đi kèm (ví dụ: lớp adapter tạm thời có thể che giấu lỗi thật nếu backend tiếp tục thay đổi không báo trước; hoặc thông báo Toast có thể hiển thị nhầm ngữ cảnh nếu 2 lỗi xảy ra đồng thời) — `(sheet Risk_Register, ô I2, I3, I4)`.
- Tiêu chuẩn cô lập trạng thái (State Isolation): Hệ thống xử lý trung tâm (ChatEngine) phải tách riêng biệt trạng thái hoạt động theo từng luồng để việc hiển thị thông báo lỗi của luồng này không can thiệp hay làm gián đoạn logic thử lại (retry) của luồng khác — `(sheet Risk_Register, ô I4)`.

## Biểu mẫu, cột, trường, ID

### sheet Risk_Register phần 1/1
Bảng mẫu Quản lý rủi ro (Risk Register) gồm 12 cột chuẩn:
1. `STT` (Cột A): Ô nhập số thứ tự bản ghi. Ví dụ: `1.0`, `2.0`.
2. `Risk ID` (Cột B): Ô nhập mã định danh duy nhất của rủi ro. Cú pháp: `RISK-XX`. Ví dụ: `RISK-01`, `RISK-02`.
3. `Liên kết WBS Task (STT)` (Cột C): Ô nhập số thứ tự tham chiếu sang WBS Task. Ví dụ: `4.0`.
4. `Liên kết Use-Case/User-Story (ID)` (Cột D): Ô nhập mã tham chiếu Use-Case hoặc User-Story. Ví dụ: `UC-07-GuiTinNhan`, `UC-01-PlaywrightCreateor (Service 4)`.
5. `Mô tả rủi ro` (Cột E): Ô nhập mô tả chi tiết hoàn cảnh phát sinh, hiện tượng và tác động tiềm ẩn của rủi ro.
6. `Mức độ ảnh hưởng ⏎ (Cao/TB/Thấp)` (Cột F): Ô nhập mức độ tác động. Các giá trị quy ước: `Cao`, `TB`, `Thấp`. Ví dụ: `Cao`, `TB`.
7. `Xác suất xảy ra ⏎ (Cao/TB/Thấp)` (Cột G): Ô nhập khả năng xảy ra rủi ro. Các giá trị quy ước: `Cao`, `TB`, `Thấp`. Ví dụ: `TB`.
8. `Hướng xử lý (Mitigation)` (Cột H): Ô nhập kế hoạch hành động nhằm giảm thiểu hoặc phòng ngừa rủi ro.
9. `Rủi ro đi kèm hướng xử lý ⏎ (rủi ro thứ cấp)` (Cột I): Ô nhập đánh giá các hệ quả hoặc rủi ro mới sinh ra từ chính biện pháp mitigation.
10. `Trạng thái ⏎ (Đang theo dõi/Đã xử lý/Đóng)` (Cột J): Ô nhập trạng thái kiểm soát rủi ro. Các giá trị quy ước: `Đang theo dõi`, `Đã xử lý`, `Đóng`. Ví dụ: `Đang theo dõi`.
11. `Người phụ trách` (Cột K): Ô nhập tên cá nhân hoặc agent chịu trách nhiệm theo dõi/xử lý. Ví dụ: `Ha Mai`, `Claude Code`.
12. `Ngày cập nhật` (Cột L): Ô nhập ngày cập nhật thông tin rủi ro gần nhất. Ví dụ: `2026-08-11 00:00:00`, `21/08/2026`.

*(Ghi chú: Sheet không có cột công thức, toàn bộ 12 cột đều là các trường dữ liệu nhập).*

## Liên kết

### sheet Risk_Register phần 1/1
- Liên kết với WBS Tasks:
  - Cột C trỏ tới `WBS Task (STT)`: `4.0` (WBS Task 4).
  - Nội dung cột E và H trỏ tới các Task trong WBS: `WBS Task 4` (lịch sử tin nhắn / context), `Task 5` (UAT Playwright, Toast error/retry).
- Liên kết với Use Case / User Story:
  - Trỏ tới Use Case `UC-07-GuiTinNhan` (Dòng 3, cột D).
  - Trỏ tới Use Case `UC-01-PlaywrightCreateor (Service 4)` (Dòng 4, cột D).
- Liên kết với API Backend:
  - Endpoint `/chat/send` (Dòng 3, cột E).
  - Endpoint `GET /chat/interaction/context/{message_id}` thuộc `Service 4` (Dòng 4, cột E).
- Liên kết với Component và Sự kiện Kiến trúc Frontend:
  - `FormClient`: Client xử lý dynamic input form (Dòng 3, cột H).
  - `ChatEngine`: Bộ điều phối lõi chatbot (Dòng 4, cột E, I).
  - `Toast (Task 5)`: Component hiển thị thông báo lỗi và nút "Thử lại" (Dòng 4, cột H, I).
  - EventBus event `app:error`: Sự kiện thông báo lỗi ứng dụng (Dòng 4, cột E).

## Chỗ chưa rõ

### sheet Risk_Register phần 1/1
- Không xem được hình: Không có ảnh đi kèm trong phần này.
- Chưa kiểm chứng: Dù tiêu đề các cột F, G, J có ghi rõ tập giá trị lựa chọn `(Cao/TB/Thấp)` và `(Đang theo dõi/Đã xử lý/Đóng)`, metadata kỹ thuật của sheet ghi nhận `Dropdown/validation: không có`. Các ô này hiện được nhập dưới dạng text tự do chứ không có ràng buộc dữ liệu Data Validation của Excel (chưa kiểm chứng ngoài file nguồn).
- Chưa kiểm chứng: Định dạng ngày ở cột L không thống nhất giữa dòng 3 (`2026-08-11 00:00:00` - kiểu dữ liệu ngày giờ ISO) và dòng 4 (`21/08/2026` - chuỗi văn bản ngày/tháng/năm).
- Chưa kiểm chứng: Vùng dữ liệu của sheet là `A1:L10` với 37 ô có giá trị (vừa đúng tiêu đề A1, dòng tiêu đề A2:L2 và 2 dòng rủi ro A3:L4). Các dòng từ 5 đến 10 là các dòng trống dự phòng (chưa kiểm chứng ngoài file nguồn).
