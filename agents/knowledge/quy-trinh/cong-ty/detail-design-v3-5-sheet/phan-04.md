---
id: Design:cong-ty-detail-design-v35-phan-04
kind: Design
title: Phần phan-04 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-04 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-04 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-04

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 55-60
- Quy tắc thiết kế Table Relationship Diagram (TRD): Phải biểu diễn đầy đủ khóa chính (PK), khóa ngoại (FK), kiểu dữ liệu (int, string, date), tên trường và bản số quan hệ (1, 0..n), ánh xạ trực tiếp từ chức năng Use-Case sang bảng CSDL — (tr.55).
- Tiêu chuẩn tổ chức ERD toàn hệ thống: CSDL toàn hệ thống phải được phân tách thành các khối phân hệ nghiệp vụ rõ ràng (bằng các khung viền nét đứt màu sắc: Tiền lương/Tài sản, Phân quyền, Lớp học/Học viên, Chương trình học, Tuyển sinh/Thi cử, Thư viện sách) xoay quanh thực thể người dùng trung tâm — (tr.56).
- Quy chuẩn Mock Design giao diện:
  - Màn hình tìm kiếm phải có cả 2 chế độ: "Tìm kiếm nhanh" (ô nhập từ khóa gọn gàng) và "Tìm kiếm nâng cao" (popup đầy đủ trường lọc theo ngày tháng, dropdown địa giới hành chính) — (tr.57).
  - Bảng danh sách phải có đầy đủ: checkbox chọn tất cả (All), cột ID dạng liên kết xem chi tiết, các cột thông tin chính, cột thao tác `#` (icon Sửa, Xóa), thanh phân trang (chọn số dòng/trang, chuyển trang), các nút tác vụ (Add new, Delete) và công cụ tiện ích (Export, Print) — (tr.57).
- Tiêu chuẩn mô hình hóa kiến trúc triển khai (Deployment Diagram): Phải phân tách rõ các tầng: Client/User -> Mạng (Internet/LAN/WAN) -> Tường lửa (FireWall) -> Cân bằng tải (Proxy Server Loadbalancing) -> Cụm Web Server -> Các cụm máy chủ dịch vụ nền (AD Server, Cache Server, FTP Server, DB Server có cơ chế cluster/replication) — (tr.58).
- Tiêu chuẩn thiết kế tương tác với hệ thống ngoài (Actor is other system):
  - Phải liệt kê danh sách các Web Service / API giao tiếp — (tr.58).
  - Phải chỉ định rõ giao thức truyền tải, URL, Port (443), Method (POST/GET), định dạng dữ liệu (Rest & JSON) kèm mẫu Request JSON và Response JSON — (tr.58, tr.59).
  - Phải vẽ sơ đồ Sequence Diagram (tương tác giữa Actor ngoài với Boundary, Control, DB) và Activity Diagram phân làn (Swimlane giữa Server gọi và Server nhận) xử lý các trường hợp Hợp lệ / Không hợp lệ — (tr.59).
  - Phải lập bảng đặc tả Interface Specification: bảng `REQUEST PARAM` (No, Param, Type, Duplicate, Mandatory, Sample value, Description, Remark) và bảng `RESPONSE FIELD` (No, Item Name, Type, Duplicate, Mandatory, Sample value, Description, Remark) — (tr.59).
- Tiêu chuẩn ma trận truy vết yêu cầu (Requirements Traceability Matrix - RTM):
  - Mỗi yêu cầu (Requirement No.) phải được truy vết xuyên suốt qua 3 nhóm:
    1. Tài liệu yêu cầu & thiết kế: BRD Reference, SRS Reference, UI Reference, SS Reference (System Structure / Software Specification), PS Reference (Program Specification) — (tr.60).
    2. Mã nguồn: Code Reference trỏ tới từng file mã nguồn cụ thể (.h, .c, .cpp, .rc) — (tr.60).
    3. Tài liệu kiểm thử: Unit Test Reference, Integration Test Reference, System Test Reference, User Acceptance Test Reference — (tr.60).
  - Nếu mục nào chưa có hoặc không áp dụng, phải ghi rõ `N/A` — (tr.60).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 61-66
1. Tài liệu dự án theo hướng tiếp cận Top-Down bắt buộc phải có đầy đủ bộ hồ sơ chuẩn gồm: SRS, WBS (Danh sách và phân loại Use-Case), GUI, Change Request Form/List, Q&A, và RTM (tr.61).
2. Khi tiếp cận Bottom-Up, phân tích và thiết kế bắt buộc phải bám sát cơ sở pháp lý chuyên ngành hiện hành và phân loại nghiệp vụ thực thể dữ liệu gốc (tr.62).
3. Tiêu chuẩn xác định Tài sản cố định (Hữu hình và Vô hình) theo quy định nhà nước: Thời gian sử dụng $\ge 01$ năm và Nguyên giá $\ge 10$ triệu đồng (tr.62).
4. Phân loại tài sản đặc thù và đặc biệt theo TT 162: Tài sản đặc thù có nguyên giá từ 5 triệu đến dưới 10 triệu đồng hoặc trang thiết bị nghiên cứu dễ hỏng vỡ có nguyên giá $\ge 10$ triệu đồng; Tài sản đặc biệt không đánh giá được bằng tiền nhưng phải quản lý chặt chẽ theo giá quy ước (tr.62).
5. Tổ chức quy trình phát triển phần mềm chuẩn CMMI-DEV Level 3 bao gồm 18 Process Areas thuộc 4 nhóm: Quản lý dự án (Project Management), Hỗ trợ dự án và công ty (Project and Organizational Support), Quy trình sản xuất (Engineering Processes), và Quản lý quy trình (Process Management) (tr.63).
6. Quy trình RD (Requirement Development) chỉ được bắt đầu khi: Hợp đồng được ký, lãnh đạo phê duyệt thực hiện dự án; kết thúc khi: Các tài liệu SRS, Use case, Scenario được ký duyệt (tr.64).
7. Nếu bước "3. Xem xét và Phê duyệt RD" không đạt (N), bắt buộc BA phải quay lại bước "1. Làm rõ yêu cầu" để cập nhật lại Q&A Form, Bảng yêu cầu Func&NonFunc, Prototype, Checklist (tr.64).
8. Quy trình quản lý CR bắt buộc phải qua Hội đồng kiểm soát thay đổi (CCB) và PM xem xét, phê duyệt trước khi lập kế hoạch và thực hiện (tr.65).
9. Mọi thay đổi trong CR phải cập nhật vào CI (Configuration Item), RTM (Requirements Traceability Matrix) và Test Report (tr.65).
10. Phiên bản ứng dụng khi bàn giao phải tuân thủ 2 bước: (1) Thông báo và cập nhật thông tin cho đội ngũ kỹ thuật của khách hàng, (2) Cài đặt phiên bản mới tại môi trường triển khai của khách hàng (tr.65).
11. Trong phân tích thiết kế hệ thống thông tin, quy trình chuyển đổi chuẩn phải đi từ Hiện tại Vật lý (I - HOW) $\rightarrow$ Hiện tại Logic (II - WHAT) $\rightarrow$ Hệ thống mới Logic (III - WHAT) $\rightarrow$ Hệ thống mới Vật lý (IV - HOW). Bước nhảy tắt từ II sang IV là "vấn đề khó" dễ gây sai lệch thiết kế (tr.66).
12. Tỷ trọng chi phí trong vòng đời phát triển hệ thống thông tin: Bảo trì chiếm lớn nhất (50%), tiếp theo là Kiểm sửa (25%), Phân tích & thiết kế (17%), trong khi Lập trình chỉ chiếm tỷ lệ nhỏ nhất (8%) (tr.66).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 67-72
1. Cấu trúc tài liệu Thiết kế sơ bộ bắt buộc phải gồm hai phần lớn: Phần A (Thuyết minh giải pháp - gồm 7 mục từ I đến VII) và Phần B (Hệ thống sơ đồ kiến trúc - gồm 5 loại mô hình sơ đồ bắt buộc) (tr.67).
2. Hồ sơ sơ đồ trong Thiết kế sơ bộ bắt buộc phải có đủ 5 mô hình: (1) Mô hình kiến trúc tổng thể, (2) Mô hình triển khai hạ tầng kỹ thuật, (3) Mô hình kết nối sao lưu dữ liệu, (4) Mô hình phân vùng dự phòng (DR site) và phân vùng chính (Main site), (5) Mô hình kết nối trao đổi dữ liệu (tr.67).
3. Phân cấp quản lý nỗ lực và phạm vi kỹ thuật của dự án phải tuân thủ 6 cấp độ từ lớn đến nhỏ: Chương trình $\rightarrow$ Dự án $\rightarrow$ Tác vụ $\rightarrow$ Tiểu tác vụ $\rightarrow$ Gói công việc $\rightarrow$ Mức độ nỗ lực (tr.67).
4. Khi khảo sát căn cứ pháp lý trong mục Tổng quan, phải tập trung khảo sát căn cứ nghiệp vụ (bussiness): các quy trình đã ban hành đang áp dụng, các biểu mẫu đang dùng, báo cáo đang làm và báo cáo cần hiệu chỉnh/xây dựng thêm (tr.68).
5. Phân tích và thiết kế hệ thống theo kỹ thuật có cấu trúc của D. Marco bắt buộc tuân theo 4 bước tuần tự: (1) Phân tích vật lý hoạt động hệ hiện tại (Như thế nào) $\rightarrow$ (2) Phát triển mô hình logic hiện tại (Cái gì) $\rightarrow$ Xác định Vấn đề & Mục tiêu $\rightarrow$ (3) Thiết kế mô hình logic mới $\rightarrow$ (4) Phát triển các mô hình vật lý và chọn mô hình vật lý tốt nhất dựa trên nhân tố tổ chức và bên ngoài (tr.69).
6. Khảo sát hiện trạng hạ tầng kỹ thuật truyền thông bắt buộc phải có số liệu cụ thể, sơ đồ và thông số chi tiết chia tối thiểu 3 phân vùng mạng: Phân vùng Internet (Publics, Proxy, VPN), Phân vùng External (Management, External, Development, Media, Outside) và Phân vùng Internal (Internal, IBMS) (tr.70).
7. Thuyết minh nhiệm vụ thiết kế bắt buộc phải làm rõ: Khả năng kế thừa (tận dụng, thừa hưởng lại hệ thống đang có) và mối liên hệ với quy hoạch các dự án trước đây (tr.71).
8. Nhu cầu xây dựng dự án phải lượng hóa thành 3 yếu tố: Yêu cầu nghiệp vụ cụ thể, Các hạng mục dự kiến đầu tư và Dự kiến hiệu quả đạt được khi hoàn thành dự án (tr.72).

---

## Biểu mẫu, cột, trường, ID

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 55-60
### 1. Biểu mẫu thiết kế bảng CSDL (tr.55)
- Header bảng: `[Tên bảng]`
- Các cột hiển thị:
  - Cột loại khóa: `PK` (Primary Key), `FK1` (Foreign Key)
  - Cột tên trường: Tên thuộc tính CSDL
  - Cột kiểu dữ liệu: `int`, `string`, `date`
- Đường liên kết quan hệ: Kèm bản số `1`, `0..n`, nhãn `Relation`.

### 2. Biểu mẫu màn hình danh sách (Mock Design) (tr.57)
- Ô nhập tìm kiếm nhanh: Placeholder `Nhập từ khóa tìm kiếm...`
- Cột bảng: `All` (checkbox), `ID` (link), `Họ và Tên`, `Ngày Sinh`, `Địa chỉ`, `Số điện thoại`, `#` (Thao tác: Sửa, Xóa).
- Cột phân trang: `Số dòng/ trang:` (ô nhập số dòng), `|<`, `<`, `[Trang hiện tại / Tổng số trang]`, `>`, `>|`.
- Nút bấm: `Add new (+)` (tạo mới), `Delete` (xóa theo checkbox), `Tìm kiếm` (xanh lá), `Tìm kiếm nâng cao` (icon cài đặt), `Export`, `Print`.

### 3. Biểu mẫu Popup Tìm kiếm nâng cao (tr.57)
- Trường nhập:
  - `Mã học viên :` (ô text)
  - `Họ và tên :` (ô text)
  - `Ngày Sinh :` (ô text kèm widget Calendar chọn ngày tháng)
  - `Tỉnh/ Thành phố :` (dropdown: Chọn Tỉnh/ Thành phố, TP Hà Nội, TP Hồ Chí Minh, Đà Nẵng)
  - `Quận/ Huyện :` (dropdown)
  - `Xã/ Phường :` (dropdown)
  - `Địa chỉ :` (ô text)
  - `Phone :` (ô text)
- Nút bấm: `Tìm kiếm` (xanh lá), `Tìm kiếm nhanh`.

### 4. Biểu mẫu đặc tả tham số API (tr.59)
- **Bảng `REQUEST PARAM`**:
  - `PATHNAME`: Địa chỉ endpoint URI
  - `Method`: Phương thức HTTP (GET/POST/PUT/DELETE)
  - Các cột: `No`, `Param`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`
- **Bảng `RESPONSE FIELD`**:
  - `FORMAT`: Định dạng dữ liệu (JSON/XML)
  - Các cột: `No`, `Item Name`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`

### 5. Biểu mẫu Ma trận truy vết yêu cầu (RTM) (tr.60)
- Quản trị cấu hình: `CM Code: [Mã CM]`, `Project Name: [Tên dự án]`
- Các cột:
  - `Requirement No.` (Mã yêu cầu, ví dụ: `Windows Startup - Reqmt.# 1`, `SLC Admin Screen - Reqmt.# 2`)
  - `Description` (Mô tả chi tiết yêu cầu)
  - `BRD Reference` (Mã tham chiếu Business Requirements Document)
  - `SRS Reference` (Mã tham chiếu Software Requirements Specification)
  - `UI Reference` (Mã tham chiếu thiết kế giao diện / Screen Description)
  - `SS Reference` (Mã tham chiếu tài liệu System Structure / Luồng xử lý)
  - `PS Reference` (Mã tham chiếu tài liệu Program Specification / Chi tiết mã chương trình)
  - `Code Reference` (Đường dẫn file mã nguồn thực tế)
  - `Unit Test Reference` (Mã ca kiểm thử đơn vị)
  - `Integration Test Reference` (Mã ca kiểm thử tích hợp)
  - `System Test Reference` (Mã ca kiểm thử hệ thống)
  - `User Acceptance Test Reference` (Mã ca kiểm thử chấp nhận của người dùng)

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 61-66
1. **Biểu mẫu quản lý yêu cầu và tài liệu thiết kế (tr.61, tr.64)**:
   - `SRS` (Software Requirements Specification): định dạng Word/Excel.
   - `WBS` (Work Breakdown Structure): Danh sách Use-Case, Phân loại Use-Case (định dạng Excel).
   - `GUI`: Tài liệu đặc tả giao diện người dùng (định dạng Word).
   - `Change Request Form / List`: Phiếu và danh sách yêu cầu thay đổi (định dạng Word/Excel).
   - `Q&A Form`: Phiếu khảo sát, biên bản khảo sát (BBKS) (định dạng Excel).
   - `Bảng yêu cầu Func & NonFunc`: Yêu cầu chức năng và phi chức năng.
   - `RTM` (Requirements Traceability Matrix): Ma trận truy vết yêu cầu (định dạng Excel).
   - `Checklist review`, `Checklist yêu cầu`.
   - `Biên bản xem xét phê duyệt` (Biên bản nghiệm thu đặc tả yêu cầu).
2. **Biểu mẫu quản lý tài sản (tr.62)**:
   - `Thẻ tài sản`.
   - `Biên bản Thay đổi nguyên giá`.
   - `Phụ lục 01 - TT 162`: Danh mục tài sản đặc thù, tài sản đặc biệt.
3. **Biểu mẫu kiểm soát thay đổi CR (tr.65)**:
   - `CR Form`: Phiếu yêu cầu thay đổi.
   - `Công cụ quản lý CR` (CR Management Tool).
   - `CI` (Configuration Item): Hạng mục cấu hình thay đổi.
   - `Test Report`: Báo cáo kết quả kiểm thử.
   - `UAT Report`: Biên bản kiểm thử chấp nhận người dùng.

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 67-72
1. **Khung cấu trúc đề cương Thiết kế sơ bộ (tr.67)**:
   - Các mục La Mã: `I. Tổng quan`, `II. Yêu cầu của nhiệm vụ thiết kế`, `III. Danh mục quy chuẩn, tiêu chuẩn kỹ thuật áp dụng`, `IV. Yêu cầu về hạ tầng kỹ thuật của dự án`, `V. Cân bằng tải`, `VI. Kết nối với bên ngoài`, `VII. Danh mục đầu tư và các yêu cầu kỹ thuật`.
   - Các sơ đồ kỹ thuật: `Mô hình kiến trúc tổng thể`, `Mô hình triển khai hạ tầng kỹ thuật`, `Mô hình kết nối sao lưu dữ liệu`, `Mô hình DR site và Main site`, `Mô hình kết nối trao đổi dữ liệu`.
2. **Khung biểu mẫu nghiệp vụ cần khảo sát (tr.68)**:
   - Danh mục quy trình đang áp dụng.
   - Danh mục biểu mẫu đang áp dụng.
   - Danh mục báo cáo hiện có và báo cáo cần hiệu chỉnh, xây dựng mới.
   - Thông tin Chủ đầu tư và Cơ quan chủ quản của chủ đầu tư.
3. **Danh mục thông số hiện trạng hạ tầng (tr.70)**:
   - Bảng phân vùng mạng (Internet, External, Internal).
   - Danh mục máy chủ, máy trạm, cấu hình lưu trữ, thiết bị sao lưu, phục hồi.
   - Hiện trạng bảo mật.
   - Quy mô người dùng, quy mô triển khai và nguồn lực dự án.
4. **Hạng mục đầu tư dự án (tr.67, tr.72)**:
   - Phần mềm nội bộ.
   - Đào tạo, chuyển giao hệ thống.
   - Tạo lập & chuyển đổi CSDL.
   - Hỗ trợ vận hành sau triển khai.
   - Tổng mức đầu tư.

---

## Liên kết

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 55-60
- Use-Case 6.1 "Xem danh sách học viên" từ phần S04-c009 (tr.51) được liên kết trực tiếp sang bảng quan hệ Table Relationship Diagram (tr.55) và Mock Design (tr.57) trong phần này.
- Mô hình ER (tr.54 trong c009) là cơ sở thiết kế để xây dựng mô hình cơ sở dữ liệu quan hệ hoàn chỉnh (ERD) toàn hệ thống tại tr.56.
- RTM (tr.60) là bảng ma trận tổng hợp kết nối toàn bộ các tài liệu trong quy trình phát triển phần mềm: từ tài liệu yêu cầu nghiệp vụ (BRD), tài liệu đặc tả yêu cầu phần mềm (SRS), thiết kế giao diện (UI), thiết kế tổng thể (SS), thiết kế chi tiết (PS), mã nguồn thực tế (Code) đến toàn bộ các cấp độ kiểm thử (Unit Test, Integration Test, System Test, UAT).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 61-66
- Liên kết với mục **11. Tham khảo – Top Down** (tr.61) $\rightarrow$ Trỏ tới bộ tài liệu SRS, WBS, GUI, RTM làm chuẩn đầu vào cho Thiết kế chi tiết.
- Liên kết với mục **12. Tham khảo – bottom up** (tr.62) $\rightarrow$ Trỏ tới cơ sở pháp lý và mô hình dữ liệu thực tế của hệ thống Quản lý tài sản công.
- Liên kết giữa **Quy trình Quản lý Xây dựng Đặc tả yêu cầu RD** (tr.64) với vùng quy trình CMMI `RD` (tr.63) và các tài liệu SRS, UseCase, Test Scenario, RTM.
- Liên kết giữa **Quy trình Quản lý yêu cầu thay đổi CR** (tr.65) với vùng quy trình `REQM`, `CM` (tr.63) và các tài liệu `CR Form`, `CI`, `RTM`, `Test Report`.
- Liên kết giữa 4 góc phần tư phân tích thiết kế (tr.66) với cách thức chuyển đổi từ yêu cầu người dùng (Góc I) sang tài liệu phân tích logic (Góc II, III) và bản thiết kế kỹ thuật chi tiết (Góc IV).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 67-72
- Liên kết với phần **A. Thuyết minh giải pháp** và **B. Sơ đồ** (tr.67): Là khung xương chuẩn để xây dựng tài liệu Thiết kế sơ bộ và phân bổ chi tiết vào các chương mục ở giai đoạn sau.
- Liên kết với kỹ thuật D. Marco (tr.69) và mô hình ma trận 4 góc phần tư ở c011 (tr.66): Đều thống nhất nguyên lý tách biệt giữa mức Logic (WHAT) và mức Vật lý (HOW) trong phân tích thiết kế.
- Liên kết giữa mục khảo sát hiện trạng hạ tầng (tr.70) với các sơ đồ B.2, B.3, B.4 (tr.67) để thiết kế mô hình Main site, DR site và cân bằng tải.
- Liên kết giữa phân cấp nỗ lực 6 cấp độ (tr.67) với lập WBS và phân rã use case ở c011 (tr.61).

---

## Chỗ chưa rõ

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 55-60
- Đã xem đầy đủ toàn bộ 6 ảnh đính kèm: `tr055.jpg`, `tr056.jpg`, `tr057.jpg`, `tr058.jpg`, `tr059.jpg`, `tr060.jpg`.
- Chỗ chưa rõ / chưa kiểm chứng tại trang 56 (`tr056.jpg`): Sơ đồ ERD toàn hệ thống có lượng thực thể và thuộc tính rất lớn nhưng kích thước ảnh chụp thu nhỏ trên slide làm một số tên trường nhỏ và kiểu dữ liệu chi tiết của các bảng phụ bị mờ nét; tuy nhiên cấu trúc các phân hệ chính (7 khối màu nét đứt) và các tên bảng cốt lõi đều đọc và định vị chính xác.
- Tại trang 55 (`tr055.jpg`), bảng `ChucNang` cột thứ 4 ghi nguyên văn là `Moduel` (lỗi chính tả của từ `Module`); bảng `PhanQuyenNguoiDung` có trường ghi `MaNhomNguoiDung` nhưng mũi tên liên kết lại nối sang `NguoiDung` (lẽ ra về mặt chuẩn hóa phải là `MaNguoiDung`); trích dẫn giữ nguyên văn như trên sơ đồ.
- Tại trang 59 (`tr059.jpg`), trường `PATHNAME` trong bảng REQUEST PARAM ghi là `/quanlyhocvien/chitietocvien` (thiếu chữ `h` trong từ `hocvien`); trích dẫn giữ nguyên gốc tài liệu.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 61-66
- Toàn bộ 6 hình ảnh (`tr061.jpg` đến `tr066.jpg`) đều hiển thị rõ ràng, đã đối chiếu và trích xuất đầy đủ nội dung.
- Không có hình ảnh nào không xem được.
- Chú thích sửa lỗi font: Trong file text gốc `c011.md` tại trang 64 xuất hiện chuỗi ký tự lỗi font `!"#$%&#'()` và `!"#*+&#&,-.`. Đối chiếu trực tiếp trên ảnh `tr064.jpg` đã giải mã chính xác:
  - `!"#$%&#'()` là `ĐK bắt đầu`.
  - `!"#*+&#&,-.` là `ĐK kết thúc`.
- Ghi chú chưa kiểm chứng: Tại sơ đồ Trang 62 (`tr062.jpg`), dòng tiêu chuẩn của "Tài sản dễ nghiên cứu" ghi `nguyên giá 1 >= 10tr` (số 1 có thể là lỗi chính tả gõ thừa trong slide gốc của tác giả, giữ nguyên văn bản gốc).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 67-72
- Toàn bộ 6 hình ảnh (`tr067.jpg` đến `tr072.jpg`) đều hiển thị rõ, đã mở xem và trích xuất chi tiết từng thành phần.
- Không có hình ảnh nào không xem được.
- Ghi chú đối chiếu từ ngữ:
  - Slide gốc viết sai chính tả tiếng Anh: `bussiness` (tr.68), `Handoop` thay vì Hadoop (tr.67), `Chỉnh phủ` (tr.67) $\rightarrow$ Đã ghi nhận nguyên văn và mở ngoặc chuẩn hóa.
  - Tại sơ đồ D. Marco (tr.69), chữ trong hình oval số 4 ở sơ đồ chi tiết bên phải viết `Phát triển các mô hình vật lý lý tưởng` (chữ mờ có thể là `lý` hoặc `lý tưởng`).
