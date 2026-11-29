---
id: Design:cong-ty-mau-srs-fdd-v3-nhatkythaydoi
kind: Design
title: Sheet NhatKyThayDoi trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet NhatKyThayDoi srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet NhatKyThayDoi của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet NhatKyThayDoi

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet NhatKyThayDoi phần 1/1
- Quy tắc đánh số thứ tự nhật ký tự động: Cột số thứ tự (`No.`) bắt buộc dùng công thức tự động `=ROW()-1` để luôn duy trì dãy số tự nhiên liên tục khi thêm hoặc bớt dòng nhật ký mà không cần nhập tay — (sheet NhatKyThayDoi, ô A2, A3).
- Tiêu chuẩn cấu trúc bảng nhật ký theo dõi thay đổi tài liệu: Bảng gồm 6 cột thông tin chuẩn hóa: `No.` (Số thứ tự), `updated date` (Ngày cập nhật), `updated by` (Người thực hiện), `updated part` (Phần/Hành động cập nhật), `updated info` (Thông tin chi tiết thay đổi), và `notes` (Ghi chú bổ sung) — (sheet NhatKyThayDoi, ô A1:F1).
- Quy chuẩn định danh hành động cập nhật (`updated part`): Phân loại rõ ràng tính chất của lần ghi nhận phiên bản, bao gồm khởi tạo ban đầu (`Create new`) hoặc sửa đổi, cập nhật bổ sung (`Update`) — (sheet NhatKyThayDoi, ô D2, D3).
- Tiêu chuẩn ghi chép mô tả thay đổi (`updated info`):
  - Khi tạo mới tài liệu: Ghi vắn tắt hành động thiết lập hồ sơ thiết kế (`Create Design file`) — (sheet NhatKyThayDoi, ô E2).
  - Khi cập nhật nội dung nghiệp vụ: Phải liệt kê cụ thể các đầu việc/tính năng mới (dưới dạng danh sách gạch đầu dòng), nêu rõ đối tượng thụ hưởng tính năng và chỉ dẫn cụ thể vị trí tham chiếu đến các sheet kỹ thuật (như phương thức giao tiếp, API) để các bên liên quan biết nơi tra cứu chi tiết — (sheet NhatKyThayDoi, ô E3).
- Trách nhiệm ghi nhận phiên bản: Người sửa đổi tài liệu (`updated by`) phải ký danh cụ thể bằng họ tên (ví dụ: `Ha Mai`) đi kèm mốc thời gian rõ ràng để phục vụ truy vết lịch sử thiết kế — (sheet NhatKyThayDoi, ô B2:C3).

## Biểu mẫu, cột, trường, ID

### sheet NhatKyThayDoi phần 1/1
Cấu trúc chi tiết các cột của biểu mẫu `NhatKyThayDoi`:

| Tên cột | Tên trường | Kiểu ô (Nhập/Công thức) | Giá trị dropdown / Ràng buộc | Ví dụ giá trị thực tế | Ý nghĩa nghiệp vụ & Quy định |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Cột A | `No.` | Công thức (`=ROW()-1`) | Không có | `=ROW()-1` (trả về 1, 2, ...) | Số thứ tự lần thay đổi, tự động tăng theo dòng |
| Cột B | `updated date` | Ô nhập dữ liệu (Date/Datetime) | Không có validation | `2025-08-08 00:00:00`, `26/08/2025` | Ngày tháng thực hiện thay đổi tài liệu |
| Cột C | `updated by` | Ô nhập dữ liệu (Text) | Không có validation | `Ha Mai` | Họ tên người thực hiện chỉnh sửa / cập nhật |
| Cột D | `updated part` | Ô nhập dữ liệu (Text) | Không có dropdown | `Create new`, `Update` | Phân loại loại hình cập nhật (Tạo mới / Cập nhật) |
| Cột E | `updated info` | Ô nhập dữ liệu (Text nhiều dòng) | Không có validation | `Create Design file`, mô tả bổ sung tính năng content Toktak | Nội dung chi tiết các hạng mục được thêm/sửa/xóa |
| Cột F | `notes` | Ô nhập dữ liệu (Text) | Không có validation | *(ô trống)* | Ghi chú khác, lưu ý phát sinh |

- **ID**: Cột `No.` sinh tự động từ hàm tính toán vị trí dòng của Excel (`=ROW()-1`), không phải mã ID nghiệp vụ định danh liên kết khóa ngoại.
- **Dropdown / Validation**: Không có thiết lập Data Validation trên sheet.

## Liên kết

### sheet NhatKyThayDoi phần 1/1
- Văn bản ô E3 ("xem chi tiết phương thức giao tiếp trong 3 sheet tiếp theo để biết các apis cần xây dựng") là dữ liệu mẫu từ một dự án cụ thể (Toktak - Domeggook). Trong workbook mẫu SRS_FDD_Template-v3.0.xlsx, 3 sheet kế tiếp là PJT_Definition, DauMucTaiLieuCanLam và Component_Detail_Design, không có sheet API nào.
- **Liên kết quản trị tài liệu**: Sheet `NhatKyThayDoi` đóng vai trò là trang nhật ký phiên bản (Change Log / Revision History) cho toàn bộ tài liệu thiết kế hệ thống SRS/FDD, theo dõi lịch sử chỉnh sửa của tất cả các sheet thành phần trong workbook.

## Chỗ chưa rõ

### sheet NhatKyThayDoi phần 1/1
- **Chỗ không xem được hình**: Không có ảnh đính kèm trong phần này (sheet thuần dữ liệu dạng bảng tính).
- **Chỗ chưa kiểm chứng**:
  - Không đồng nhất định dạng ngày tháng ở cột B (`updated date`): Hàng 2 sử dụng định dạng ngày giờ chuẩn ISO/Database (`2025-08-08 00:00:00`), trong khi hàng 3 sử dụng định dạng chuỗi ngày tháng dạng ngày/tháng/năm (`26/08/2025`). Chưa kiểm chứng quy định định dạng chuẩn ngày tháng của template.
  - Tên đối tác/hệ thống trong ô E3 được viết dưới 2 dạng khác nhau: `Demoggook` (ở dòng đầu) và `Domeggook` (ở 2 dòng sau). Chưa kiểm chứng đây là lỗi chính tả gõ nhầm hay là 2 khái niệm/hệ thống riêng biệt.
  - Cụm từ "trong 3 sheet tiếp theo" tại ô E3 chưa được kiểm chứng cụ thể tên 3 sheet đó trong ngữ cảnh toàn bộ file Excel nếu không đọc tiếp các phần sau của tài liệu.
  - Vùng dữ liệu mở rộng đến dòng 220 (`A1:Z220`), nhưng chỉ có 3 dòng đầu (16 ô) chứa dữ liệu thực tế, các dòng còn lại để trống làm chỗ nhập liệu phát sinh sau này.
