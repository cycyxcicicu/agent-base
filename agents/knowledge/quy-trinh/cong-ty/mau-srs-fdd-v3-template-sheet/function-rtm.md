---
id: Design:cong-ty-mau-srs-fdd-v3-function-rtm
kind: Design
title: Sheet Function_RTM trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet Function_RTM srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet Function_RTM của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet Function_RTM

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Function_RTM phần 1/1
- Quy tắc thiết lập ma trận truy vết yêu cầu (Function RTM - Requirements Traceability Matrix): Ma trận truy vết yêu cầu chức năng là tài liệu bắt buộc dùng để thiết lập mối quan hệ ràng buộc và kiểm soát tính đầy đủ hai chiều xuyên suốt 4 giai đoạn vòng đời phần mềm: Phân tích yêu cầu & Thiết kế -> Lập trình (Coding) -> Kiểm thử (Testing) — (sheet Function_RTM, ô A1:R6).
- Tiêu chuẩn định danh và trách nhiệm quản lý RTM: Mỗi bảng RTM phải gắn liền với một mã yêu cầu quản lý (`Mã yêu cầu: P-06-002`) và xác định rõ vai trò người chịu trách nhiệm (`Người thực hiện / EPIC Leader: XYZ`) — (sheet Function_RTM, ô A2, A3).
- Tiêu chuẩn phân rã cấu trúc WBS 5 cấp độ (5-Level WBS Architecture): Cột A đến E quy định cấu trúc phân rã công việc chuẩn hóa:
  + Cấp 1.0 (Cột A): Tầng kiến trúc / Lớp hệ thống lớn (`Front - End`, `Backend - API`, `Tools `, `Services/ Function/ Batchjob `) — (sheet Function_RTM, ô A7, A21, A29, A37).
  + Cấp 2.0 (Cột B): Phân hệ / Nhóm ứng dụng / Module (`Domeme/ Speed Go`, `FE-Admin`, `FE-Multi Link`, `Create Content`, `Robots`, `Create content`) — (sheet Function_RTM, ô B8, B14, B16, B22, B30, B38).
  + Cấp 3.0 (Cột C): Nhóm tính năng nghiệp vụ (`Authentication (SSO)...`, `Product list...`, `Create content `, `Upload to SNS`, `History (created contents)`, `Basic`, `Advance`, `test Too many connection`, `Create Content Robot`, `Collect & preprocess data`, `OCR - Image Process (GPU - Internal)`, `OCR - Vision`, `Optimize product information`, `Create Blog`, `Create Content`, `Create Image`, `Post Conent to SNS`) — (sheet Function_RTM, ô C9:C13, C23, C26, C31, C32, C39:C44, C48, C52).
  + Cấp 4.0 (Cột D): Chức năng chi tiết / Tác vụ kỹ thuật (`Create Batch ID and Start Content Creation Progress`, `Check Content Creation Progress Status`, `Coupang Crawl`, `Ali Express, Domeggook`, `Create content for SNS...`, `Voice Choice Google/ TypeCast`, `Create Video`, `Create content for SNS (image)`, `Define main-string, color for Image`, `Create Images `) — (sheet Function_RTM, ô D24, D25, D33, D34, D45:D47, D49:D51, D52).
  + Cấp 5.0 (Cột E): Cấp phân rã mở rộng dự phòng cho các nghiệp vụ phức tạp — (sheet Function_RTM, ô E6).
- Tiêu chuẩn 4 chặng truy vết xuyên suốt vòng đời phát triển phần mềm:
  1. `Layer` (Cột A–H): Xác định cấu trúc WBS phân tầng, số thứ tự `No.`, tên `Yêu cầu` và đường dẫn kho dự án / mô tả (`Description/ GitLab Project's link`) — (sheet Function_RTM, ô A5:H6).
  2. `Requirement and Design Documents` (Cột I–L): Truy vết hồ sơ yêu cầu nghiệp vụ (`BRD Reference`), hồ sơ đặc tả yêu cầu/link Google Sheet (`SRS Reference/ Sheet URL`), hồ sơ thiết kế màn hình (`UI Reference`), hồ sơ đặc tả hệ thống (`SS Reference` - System Specification) — (sheet Function_RTM, ô I5:L6).
  3. `Coding` (Cột M–N): Truy vết tài liệu thiết kế cấu trúc chương trình (`PS Reference` - Program Structure Specification) và vị trí mã nguồn (`Code Reference`) — (sheet Function_RTM, ô M5:N6).
  4. `Testing` (Cột O–R): Truy vết đầy đủ 4 cấp độ kiểm thử chuẩn hóa: Kiểm thử đơn vị (`Unit Test Reference`), Kiểm thử tích hợp (`Integration Test Reference`), Kiểm thử hệ thống (`System Test Reference`), Kiểm thử chấp nhận người dùng (`User Acceptance Test Reference`) — (sheet Function_RTM, ô O5:R6).
- Quy chuẩn đặt tên tệp thiết kế chương trình PS (Program Structure Specification Naming Convention): Khi điền mã tham chiếu tại cột M (`PS Reference`), bắt buộc phải chứa cụm từ `"-Program Structure Specification"` trong tên tệp — (sheet Function_RTM, ô H62).
- Quy tắc tích hợp đường dẫn hệ thống thực tế và kho mã: Cột H cho phép gắn link trực tiếp đến sản phẩm web đang chạy (`Link: https://domeme.toktak.ai`) hoặc kho mã nguồn dự án trên GitLab để đội ngũ phát triển truy cập nhanh — (sheet Function_RTM, ô H6, H8).

## Biểu mẫu, cột, trường, ID

### sheet Function_RTM phần 1/1
| Tên trường / Cột | Tọa độ ô / Vị trí cột | Kiểu ô / Loại dữ liệu | Ràng buộc / Validation | Ví dụ giá trị thực tế | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Tiêu đề tài liệu | A1 | Văn bản (Text) | Không có | `MA TRẬN TRUY VẾT YÊU CẦU - RTM ( REQUIREMENTS TRACEABILITY MATRIX FOR DESINGED FUNCTION)` | Tiêu đề chính của biểu mẫu ma trận |
| Mã yêu cầu | A2 | Văn bản (Text) | Không có | `Mã yêu cầu: P-06-002` | Mã định danh của đợt yêu cầu phát triển / EPIC |
| Người thực hiện | A3 | Văn bản (Text) | Không có | `Người thực hiện / EPIC Leader: XYZ` | Người chủ trì EPIC hoặc quản lý yêu cầu |
| WBS Cấp 1 | Cột A (A6, A7...) | Số thập phân (Decimal / Number) | Không có | `1.0` | Đánh dấu phân tầng kiến trúc hệ thống |
| WBS Cấp 2 | Cột B (B6, B8...) | Số thập phân (Decimal / Number) | Không có | `2.0` | Đánh dấu phân hệ / module chức năng |
| WBS Cấp 3 | Cột C (C6, C9...) | Số thập phân (Decimal / Number) | Không có | `3.0` | Đánh dấu nhóm chức năng |
| WBS Cấp 4 | Cột D (D6, D24...) | Số thập phân (Decimal / Number) | Không có | `4.0` | Đánh dấu chức năng / tác vụ chi tiết |
| WBS Cấp 5 | Cột E (E6...) | Số thập phân (Decimal / Number) | Không có | *(trống)* | Dự phòng cấp phân rã sâu hơn |
| Số thứ tự chức năng (No.) | Cột F (F6, F9...) | Số / Chuỗi số thứ tự | Không có | `1.0`, `2.0`, `3.0`, `4.0`, `5.0`... | Số thứ tự định danh cho chức năng trong từng nhóm |
| Tên Yêu cầu | Cột G (G6, G7...) | Văn bản (Text) | Không có | `Front - End `, `Authentication (SSO) using SessionID and verfirySessionID` | Tên gọi của tầng, module hoặc chức năng |
| Mô tả / Link dự án GitLab | Cột H (H6, H8...) | Văn bản / Hyperlink | Chứa URL web/GitLab | `Link: https://domeme.toktak.ai` | Mô tả sơ bộ hoặc liên kết repository GitLab |
| Tham chiếu BRD | Cột I (I6...) | Văn bản (Mã ID tài liệu BRD) | Không có | *(chưa điền trong dữ liệu mẫu)* | Mã trỏ đến Business Requirement Document |
| Tham chiếu SRS / Sheet URL | Cột J (J6...) | Văn bản / URL | Không có | *(chưa điền trong dữ liệu mẫu)* | Mã trỏ đến Software Requirement Specification / Google Sheet |
| Tham chiếu UI | Cột K (K6...) | Văn bản (Mã màn hình / link) | Không có | *(chưa điền trong dữ liệu mẫu)* | Mã màn hình mockup / prototype Figma |
| Tham chiếu SS | Cột L (L6...) | Văn bản (Mã tài liệu SS) | Không có | *(chưa điền trong dữ liệu mẫu)* | Mã trỏ đến System Specification |
| Tham chiếu PS | Cột M (M6...) | Văn bản (Tên file PS) | Bắt buộc chứa `"-Program Structure Specification"` | *(chưa điền trong dữ liệu mẫu)* | Tên file Program Structure Specification |
| Tham chiếu Code | Cột N (N6...) | Văn bản (Mã commit / Branch / Path) | Không có | *(chưa điền trong dữ liệu mẫu)* | Tham chiếu vị trí mã nguồn trong repo |
| Tham chiếu Unit Test | Cột O (O6...) | Văn bản (Mã Test Case UT) | Không có | *(chưa điền trong dữ liệu mẫu)* | Tham chiếu kịch bản / tệp Unit Test |
| Tham chiếu Integration Test | Cột P (P6...) | Văn bản (Mã Test Case IT) | Không có | *(chưa điền trong dữ liệu mẫu)* | Tham chiếu kịch bản Integration Test |
| Tham chiếu System Test | Cột Q (Q6...) | Văn bản (Mã Test Case ST) | Không có | *(chưa điền trong dữ liệu mẫu)* | Tham chiếu kịch bản System Test |
| Tham chiếu UAT | Cột R (R6...) | Văn bản (Mã Test Case UAT) | Không có | *(chưa điền trong dữ liệu mẫu)* | Tham chiếu kịch bản UAT với khách hàng / PO |

- **Loại ô nhập và Công thức**:
  + Cột A–R đều là ô nhập trực tiếp (Direct input cells), không có công thức tính toán Excel tự động.
  + Không có dropdown validation trong sheet.
- **Quy tắc định danh ID**:
  + `Mã yêu cầu`: Sử dụng format mã `P-XX-YYY` (ví dụ `P-06-002`).
  + Các cột tham chiếu (I đến R) dùng để lưu mã ID của các tài liệu khác trong dự án (BRD-xxx, SRS-xxx, UI-xxx, SS-xxx, PS-xxx, UT-xxx, IT-xxx, ST-xxx, UAT-xxx).

## Liên kết

### sheet Function_RTM phần 1/1
- **Liên kết với tài liệu nghiệp vụ (BRD)**: Cột I (`BRD Reference`) liên kết trực tiếp đến các điều khoản và mã yêu cầu nghiệp vụ trong Business Requirement Document.
- **Liên kết với tài liệu đặc tả chức năng (SRS / FDD)**: Cột J (`SRS Reference/ Sheet URL`) trỏ đến các sheet đặc tả ca sử dụng Use Case, User Story hoặc bảng mô tả dịch vụ trong cùng file `SRS_FDD_Template-v3.0.xlsx` (như sheet `Functions_Services_Detail_Desig`) hoặc link đến Google Sheet trực tuyến tương ứng.
- **Liên kết với thiết kế giao diện (UI Design / Mockup)**: Cột K (`UI Reference`) liên kết với các mã màn hình giao diện (UI ID) trong tài liệu thiết kế hoặc đường dẫn khung vẽ Figma / prototype.
- **Liên kết với tài liệu thiết kế hệ thống và chương trình (SS & PS)**: Cột L (`SS Reference`) trỏ đến tài liệu System Specification; Cột M (`PS Reference`) trỏ đến tệp tài liệu Program Structure Specification (tuân thủ quy ước đặt tên bắt buộc chứa `-Program Structure Specification`).
- **Liên kết với kho mã nguồn (GitLab)**: Cột H (`Description/ GitLab Project's link`) và Cột N (`Code Reference`) liên kết trực tiếp tới repository, branch, file path hoặc commit hash trên GitLab của dự án.
- **Liên kết với hệ thống quản lý kiểm thử (Test Management)**: Cột O, P, Q, R trỏ sang các ma trận kiểm thử hoặc test suite trong công cụ quản lý test (như TestRail, Jira Xray, hoặc các sheet kiểm thử nội bộ) ở đầy đủ 4 tầng kiểm thử: UT, IT, ST, UAT.

## Chỗ chưa rõ

### sheet Function_RTM phần 1/1
- **Chỗ không xem được hình**:
  + Sheet không có hình ảnh đính kèm (`ảnh 0`).
- **Chỗ chưa kiểm chứng**:
  + **Lỗi chính tả tiếng Anh trong tiêu đề chính (ô A1)**: Tiêu đề viết là `REQUIREMENTS TRACEABILITY MATRIX FOR DESINGED FUNCTION` (viết sai từ `DESIGNED`). Chưa kiểm chứng đây là lỗi đánh máy vô ý của người soạn template hay giữ nguyên theo bản mẫu cũ.
  + **Lỗi chuyển đổi kiểu dữ liệu thành ngày tháng (Excel Date Auto-conversion Issue)**:
    - Tại ô F44: giá trị là `2025-07-06 00:00:00`. Đây có thể là do người nhập gõ `6.0` hoặc `6/7` (nhằm biểu thị mục số 6) và bị Excel nhận diện nhầm thành kiểu ngày tháng `2025-07-06`.
    - Tại ô F50: giá trị là `2025-01-09 00:00:00`. Khả năng gốc là số thứ tự nhánh con `1/9` hoặc `9.1` bị chuyển thành ngày tháng.
    - Tại ô F51: giá trị là `2025-02-09 00:00:00`. Khả năng gốc là số thứ tự nhánh con `2/9` hoặc `9.2` bị chuyển thành ngày tháng.
  + **Lỗi chính tả tiếng Anh trong nội dung yêu cầu**:
    - Ô G9: `verfirySessionID` (sai chính tả của `verifySessionID`).
    - Ô G10: `Curent User` (sai chính tả của `Current User`).
    - Ô G52: `Post Conent to SNS` (sai chính tả của `Post Content to SNS`).
    - Ô G31: `test Too many connection` (chữ "test" viết thường không đồng bộ, "connection" thiếu số nhiều).
  + **Khoảng trắng thừa cuối chuỗi văn bản**:
    - Rất nhiều ô kết thúc bằng dấu cách thừa như: G7 (`Front - End `), G11 (`Create content `), G29 (`Tools `), G37 (`Services/ Function/ Batchjob `), G51 (`Create Images `).
  + **Dữ liệu các cột tham chiếu bị trống toàn bộ trong bảng mẫu**:
    - Toàn bộ các cột từ I đến R (BRD Reference, SRS Reference, UI Reference, SS Reference, PS Reference, Code Reference, Unit Test, Integration Test, System Test, UAT Reference) ở các hàng 7–52 đều để trống, chưa có dữ liệu tham chiếu cụ thể nào được điền làm mẫu.
  + **Phạm vi vùng bảng tính**:
    - Metadata sheet ghi nhận phạm vi lên đến `A1:AF1021`, nhưng dữ liệu thực tế chỉ dừng ở hàng 62 và cột R; các hàng và cột còn lại để trống làm không gian mở rộng.
