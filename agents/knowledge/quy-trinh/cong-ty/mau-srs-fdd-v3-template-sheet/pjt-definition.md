---
id: Design:cong-ty-mau-srs-fdd-v3-pjt-definition
kind: Design
title: Sheet PJT_Definition trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet PJT_Definition srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet PJT_Definition của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet PJT_Definition

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet PJT_Definition phần 1/1
- Quy tắc thiết lập tham số dự án dùng chung (`Project Definition`): Sử dụng bảng định nghĩa khóa - giá trị (`Item` - `Value`) tại sheet `PJT_Definition` để tập trung toàn bộ các tham số cấu hình khởi điểm của dự án cho cả workbook SRS/FDD — (sheet PJT_Definition, ô A1:B1).
- Quy tắc đồng bộ biến ngày bắt đầu dự án: Trường `Project Start Date` (ô B2) là ô nhập liệu gốc xác định ngày khởi động dự án; trường `StartDate` (ô B3) bắt buộc sử dụng công thức tham chiếu nội bộ `=B2` để tạo biến đồng bộ chuẩn hóa tên ngắn gọn, tránh việc nhập tay trùng lặp gây sai lệch dữ liệu — (sheet PJT_Definition, ô A2:B3).
- Quy chuẩn định vị mốc tiến độ Sprint bắt đầu (`StartSprint`): Dự án phải định nghĩa rõ số hiệu Sprint khởi điểm (ví dụ: `15.0`) để làm mốc quy chiếu thời gian và phân bổ kế hoạch thực hiện cho các Sprint tiếp theo trong tài liệu thiết kế và kế hoạch phát triển — (sheet PJT_Definition, ô A4:B4).
- Tiêu chuẩn biến cấu hình dự án: Tên tham số tại cột `Item` đóng vai trò là tên biến (Variable / Identifier), giá trị tại cột `Value` đóng vai trò là giá trị khởi tạo hoặc công thức tính toán — (sheet PJT_Definition, ô A1:B4).

## Biểu mẫu, cột, trường, ID

### sheet PJT_Definition phần 1/1
Cấu trúc chi tiết các cột và dòng cấu hình trong sheet `PJT_Definition`:

| Cột / Dòng | Tên trường / Nhãn | Kiểu ô (Nhập/Công thức) | Ràng buộc / Dropdown | Giá trị thực tế / Công thức | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Cột A | `Item` | Ô nhập nhãn (Text) | Không có | `Project Start Date`, `StartDate`, `StartSprint` | Tên của biến hoặc tham số cấu hình dự án |
| Cột B | `Value` | Ô nhập / Công thức | Không có | `2026-01-12 00:00:00`, `=B2`, `15.0` | Giá trị hoặc công thức tính của biến cấu hình tương ứng |
| Hàng 2 | `Project Start Date` | Ô nhập dữ liệu (Datetime) | Không có validation | `2026-01-12 00:00:00` | Ngày giờ chính thức bắt đầu dự án (dữ liệu gốc nhập vào) |
| Hàng 3 | `StartDate` | Ô công thức (`=B2`) | Tự động lấy theo B2 | `=B2` | Tên biến chuẩn hóa cho ngày bắt đầu dự án dùng để liên kết sheet khác |
| Hàng 4 | `StartSprint` | Ô nhập dữ liệu (Numeric/Float) | Không có validation | `15.0` | Số thứ tự Sprint bắt đầu triển khai các hạng mục của tài liệu |

- **ID / Khóa cấu hình**: Các nhãn trong cột `Item` (`Project Start Date`, `StartDate`, `StartSprint`) đóng vai trò là các khóa định danh cấu hình (Config Keys) cho toàn bộ dự án.
- **Dropdown / Validation**: Không có dropdown hay validation trong sheet.

## Liên kết

### sheet PJT_Definition phần 1/1
- **Liên kết nội bộ trong sheet**: Ô B3 (`StartDate`) liên kết trực tiếp bằng công thức Excel tới ô B2 (`Project Start Date`) qua công thức `=B2`.
- Ngày bắt đầu dự án (ô B2, tham chiếu B3) là mốc khởi động cho biểu đồ Gantt trong sheet WBS_Planning: ô N11 của WBS_Planning tham chiếu công thức `=PJT_Definition!B2`. Nguồn không có sheet Schedule, Release Plan hay Sprint Plan.
- **Liên kết tổng thể**: Nằm trong bộ hồ sơ thiết kế SRS/FDD (`SRS_FDD_Template-v3.0.xlsx`), đóng vai trò cung cấp ngữ cảnh thời gian và phạm vi triển khai của dự án cho các tài liệu đặc tả chức năng.

## Chỗ chưa rõ

### sheet PJT_Definition phần 1/1
- **Chỗ không xem được hình**: Không có ảnh đính kèm trong phần này (sheet thuần dữ liệu dạng bảng tính cấu hình).
- **Chỗ chưa kiểm chứng**:
  - Giá trị trường `StartSprint` mang giá trị số thực `15.0`: Chưa kiểm chứng liệu dự án quy ước số sprint có phần thập phân (như sprint 15.1, 15.2) hay chỉ đơn thuần là do format hiển thị số thực mặc định của Excel khi lưu trữ.
  - Vùng dữ liệu của sheet mở rộng tới dòng 1002 (`A1:Z1002`), nhưng chỉ có 4 dòng đầu (8 ô) chứa dữ liệu thực tế. Chưa kiểm chứng template có định nghĩa thêm các tham số dự án khác ở các phiên bản tiếp theo hay không.
  - Chưa kiểm chứng danh sách chính xác các công thức tại các sheet khác trong workbook đang tham chiếu tới các ô `PJT_Definition!B2`, `PJT_Definition!B3`, `PJT_Definition!B4`.
