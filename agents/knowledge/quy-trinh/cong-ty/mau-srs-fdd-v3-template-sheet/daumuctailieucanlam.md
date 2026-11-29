---
id: Design:cong-ty-mau-srs-fdd-v3-daumuctailieucanlam
kind: Design
title: Sheet DauMucTaiLieuCanLam trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet DauMucTaiLieuCanLam srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet DauMucTaiLieuCanLam của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet DauMucTaiLieuCanLam

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet DauMucTaiLieuCanLam phần 1/1
- Quy tắc xác định phạm vi tài liệu thiết kế dự án: Bắt buộc phải thực hiện việc lựa chọn các hạng mục thiết kế cần làm theo cấp độ "EPIC/ USE-CASE/ USER-STORY/ PAGE/ FUNCTION/ SERVICE" ngay tại sheet danh mục đầu việc trước khi tiến hành chi tiết hóa — (sheet DauMucTaiLieuCanLam, ô A1).
- Quy trình trách nhiệm 2 cấp (Two-Level Governance):
  - Cấp đề xuất & cam kết (PM, QAO, EPIC Leader): Xác định từng mục có "Sử dụng (Yes/No)" hay không, có "Hiệu chỉnh so với mẫu (Yes/No)" hay không, và bắt buộc phải giải trình "Lý do thay đổi so với mẫu tài liệu gốc" — (sheet DauMucTaiLieuCanLam, ô D2:F3).
  - Cấp phê duyệt quy trình tổ chức (SEPG Head): Đánh giá tính hợp lý của các thay đổi ("Phê duyệt thay đổi (Yes/No)") và đưa ra các "Ghi chú" ràng buộc thực hiện — (sheet DauMucTaiLieuCanLam, ô G2:H3).
- Tiêu chuẩn điều chỉnh biểu mẫu tài liệu: Mọi đề xuất gộp hoặc sửa đổi mục trong biểu mẫu gốc phải có giải trình rõ ràng về mặt hiệu quả quản lý (ví dụ: "Biểu mẫu chưa hợp lý khi tiếp nhận nhiều yêu cầu của khách hàng. Đề xuất gộp mục 02 và 03 trong tài liệu làm 01 cho tiện theo dõi") và chỉ được áp dụng khi có phê duyệt đồng ý (`Yes`) từ SEPG Head — (sheet DauMucTaiLieuCanLam, ô F5, G5).
- Tiêu chuẩn lựa chọn mô hình phân tích luồng chức năng: Dự án được phép linh hoạt chọn giữa User-Story Map hoặc Use-Case Diagram tùy thuộc vào phương pháp luận Agile hay Waterfall; trong tài liệu mẫu, dự án kích hoạt Lựa chọn 1 (User-Story Map = `Yes`) và tắt Lựa chọn 2 (UseCase Diagram = `No`) — (sheet DauMucTaiLieuCanLam, ô C12:D14).
- Quy tắc tinh giản biểu đồ tương tác: Biểu đồ tuần tự (Sequence Diagram) được phép lược bỏ nếu nội dung tương tác đã được tích hợp đầy đủ bên trong đặc tả Use-Case ("Sequence Diagram (bỏ qua nếu đã đưa vào use-case)") — (sheet DauMucTaiLieuCanLam, ô C30).
- Tiêu chuẩn cấu trúc 3 sheet tài liệu cốt lõi trong bộ hồ sơ SRS/FDD:
  1. Hạng mục 1.0 — `Component_Detail_Design`: Thiết kế thành phần hệ thống gồm 5 phần lớn (1. Yêu cầu nghiệp vụ; 2. Yêu cầu chức năng; 3. Thiết kế tổng quan luồng chức năng; 4. Thiết kế hệ thống/thành phần; 5. Công nghệ sử dụng ở mỗi Layers) — (sheet DauMucTaiLieuCanLam, ô A4:C20).
  2. Hạng mục 2.0 — `Function_RTM`: Ma trận truy vết yêu cầu ("ma trận truy vế yêu cầu") — (sheet DauMucTaiLieuCanLam, ô A21:C21).
  3. Hạng mục 3.0 — `Functions_Services_Detail_Desig`: Thiết kế chi tiết cho một cửa sổ/service/user-story/Use-Case gồm 6 phần lớn (1. Mô Use-Case; 2. Thiết kế giao diện; 3. Diagram; 4. Yêu cầu phi chức năng; 5. Đánh giá tác động; 6. Công nghệ sử dụng và yêu cầu cài đặt) — (sheet DauMucTaiLieuCanLam, ô A22:C36).
- Tiêu chuẩn định hướng mục tiêu hệ thống: Bộ tài liệu thiết kế phải phân định rõ 2 nhóm mục tiêu cốt lõi: Mục II - Mục tiêu thiết kế chức năng hệ thống và Mục III - Mục tiêu thiết kế kiến trúc hệ thống — (sheet DauMucTaiLieuCanLam, ô A38, A61).

### hình của sheet DauMucTaiLieuCanLam (1-5)
- Quy tắc truy vết và đồng bộ thiết kế đa cấp: Thiết kế hệ thống phải có tính liên kết chặt chẽ và truy vết được từ Quy trình nghiệp vụ -> Kiến trúc hạ tầng -> Kiến trúc thành phần -> Thiết kế màn hình, sơ đồ tuần tự -> Đặc tả Use Case chi tiết — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_01.png)
- Tiêu chuẩn phân tách làn trách nhiệm nghiệp vụ: Quy trình nghiệp vụ phải phân tách rõ vai trò của cán bộ cấp dưới, cán bộ cấp trên, cán bộ phê duyệt và CSDL trung tâm — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_01.png)
- Quy tắc xác thực tập trung SSO: Khi NSD truy cập hệ thống nếu chưa đăng nhập thì chuyển hướng sang hệ thống SSO; nếu đã đăng nhập ở một trong các hệ thống thuộc hệ sinh thái thì SSO tự động xác thực và chuyển hướng vào ứng dụng — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_01.png)
- Tiêu chuẩn cấu trúc đặc tả Use Case: Bắt buộc gồm Mã/Số Use Case, Tên Use Case, Độ phức tạp, Mô tả, Tác nhân chính/phụ, Điều kiện thực hiện, Kết quả thực hiện, Kịch bản chính (Actor thao tác vs Hệ thống hoạt động) và Kịch bản phát sinh — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_01.png)
- Tiêu chuẩn hạ tầng mạng phân tầng bảo mật: Tách biệt rõ ràng mạng ngoài/nội bộ qua WAN/Internet, tầng cân bằng tải & Proxy, tầng ứng dụng Staging/ETL, tầng CSDL và mạng lưu trữ SAN — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_02.png)
- Tiêu chuẩn tích hợp qua trục ESB/ETL: Mọi luồng đồng bộ danh mục dùng chung và trao đổi dữ liệu nghiệp vụ giữa Kho CSDL trung tâm và các phần mềm vệ tinh đều phải thông qua Trục tích hợp, không kết nối trực tiếp điểm - điểm — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_03.png)
- Quy tắc phân rã yêu cầu thành giải pháp: Yêu cầu của Stakeholder phải được phân rã thành Context -> Stakeholder -> Need, sau đó từ Need ánh xạ thành Solution -> User Story cụ thể — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_04.png)
- Tiêu chuẩn năng lực kiến trúc sư phần mềm: Phải bao quát 8 nhóm kiến thức gồm Mô hình kiến trúc, Kỹ năng quan trọng, Kiến thức vận hành, Nguyên lý thiết kế & Pattern, Công cụ, API & Tích hợp, Dữ liệu & Phân tích, và Bảo mật — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_04.png)
- Quy tắc phân rã kiến trúc phần mềm từ tổng thể đến chi tiết: Kiến trúc được bóc tách theo các tầng Layer 01 (Package lớn) -> Layer 02 (Subsystem/Package nhỏ) -> Layer 03 (Thành phần luồng chi tiết Client/Backend) -> Application Components -> Lớp mã nguồn và cấu hình Framework — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_05.png)
- Chuẩn thiết kế bảo mật OAuth2/Spring Security: Cần định nghĩa đủ 3 cấu hình cốt lõi gồm WebSecurityConfig, AuthorizationServerConfiguration và ResourceServerConfiguration, kết hợp AppUserDetailService và SimpleCORSFilter — (sheet DauMucTaiLieuCanLam, hình DauMucTaiLieuCanLam_05.png)

## Biểu mẫu, cột, trường, ID

### sheet DauMucTaiLieuCanLam phần 1/1
Bảng phân tích thuộc tính các cột trong biểu mẫu `DauMucTaiLieuCanLam`:

| Tên cột | Tiêu đề cột / Nhóm | Kiểu ô (Nhập/Công thức) | Ràng buộc / Giá trị cho phép | Ví dụ giá trị thực tế | Ý nghĩa & Quy định nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Cột A | `STT` | Ô nhập số/mã phân cấp | Không có validation | `1.0`, `2.0`, `3.0` | Số thứ tự định danh cho các sheet tài liệu chính |
| Cột B | `Tên Sheet` | Ô nhập tên kỹ thuật (Text) | Không có dropdown | `Component_Detail_Design`, `Function_RTM`, `Functions_Services_Detail_Desig` | Tên chính xác của Sheet tương ứng trong file Excel |
| Cột C | `Nội dung cần Phân tích` | Ô nhập đề mục phân tích (Text) | Không có validation | `1. Yêu cầu nghiệp vụ`, `a. Wire Frame`, `ma trận truy vế yêu cầu` | Tên các chương mục, tiểu mục phân tích kỹ thuật |
| Cột D | `PM, QAO, EPIC Leader` / `Sử dụng (Yes/No)` | Ô nhập cờ chọn (Text) | `Yes` / `No` (nhập tay) | `Yes`, `No` | Quyết định có triển khai hạng mục thiết kế này hay không |
| Cột E | `PM, QAO, EPIC Leader` / `Hiệu chỉnh so với mẫu (Yes/No)` | Ô nhập cờ sửa mẫu (Text) | `Yes` / `No` (nhập tay) | `No` | Xác định hạng mục có thay đổi cấu trúc so với template gốc không |
| Cột F | `PM, QAO, EPIC Leader` / `Lý do thay đổi so với mẫu tài liệu gốc` | Ô nhập diễn giải (Text) | Nhập tự do | Giải trình gộp mục 02 và 03 cho tiện theo dõi | Thuyết minh lý do kỹ thuật/nghiệp vụ khi có hiệu chỉnh mẫu |
| Cột G | `SEPG Head` / `Phê duyệt thay đổi (Yes/No)` | Ô nhập cờ duyệt (Text) | `Yes` / `No` (nhập tay) | `Yes` | Thẩm quyền của Trưởng bộ phận SEPG phê duyệt cho phép thay đổi |
| Cột H | `SEPG Head` / `Ghi chú` | Ô nhập chỉ đạo (Text) | Nhập tự do | *(ô trống)* | Ý kiến chỉ đạo, yêu cầu bổ sung của SEPG |
| Cột I | `Chú thích` | Ô ghi chú chung (Text) | Nhập tự do | *(ô trống)* | Chú thích bổ sung cho các bên liên quan |

- **ID**: Mã định danh số thứ tự `1.0`, `2.0`, `3.0` ở Cột A tương ứng với 3 sheet tài liệu lớn trong workbook.
- **Dropdown / Validation**: Trong file Excel gốc không cài đặt Data Validation cho các cột `Yes/No`; các giá trị được nhập dạng Text thuần túy.

### hình của sheet DauMucTaiLieuCanLam (1-5)
- **Biểu mẫu đặc tả Use Case chi tiết (Use Case Specification Template)**:
  - Cột/trường header: `Mã/ Số Usecase`, `Tên UseCase`, `Độ phức tạp`, `Mô tả Usecase`, `Tác nhân` (`Chính`, `Phụ`), `Điều kiện thực hiện`, `Kết quả thực hiện`.
  - Bảng kịch bản: `Actor thao tác`, `Hệ thống hoạt động`.
  - Phân vùng: `Luồng sự kiện chính/ Kịch bản chính`, `Luồng sự kiện phát sinh/ Kịch bản phát sinh`.
  - Ví dụ giá trị thực tế: `Mã: 01`, `Tên: Đăng nhập vào CSDLQG`, `Độ phức tạp: Đơn giản`.
- **Biểu mẫu giao diện đăng nhập**:
  - Các trường: `Tên đăng nhập`, `Mật khẩu`, nút lệnh `Đăng nhập`.
- **Mã định danh (ID) và nhãn thành phần trong các sơ đồ**:
  - Mã Use Case: `01`
  - Các nhãn nút kiến trúc hạ tầng: `A` (Micro-services Servers), `B` (Data Ware-House), `C` (Job/Task Làm sạch số liệu), `D` (Quét hồ sơ), `E` (Log Data), `F` (Log Analysis System Monitoring), `G` (DB Servers Của các ứng dụng khác), `H` (Phần mềm tác nghiệp trên kho).
  - Luồng tích hợp trục ESB: Luồng `01` (Danh mục dùng chung), Luồng `02` (Nghiệp vụ 01, Nghiệp vụ N), Luồng `03` (Nghiệp vụ N).
  - Thứ tự bước cấu hình Spring Security: Các bước đánh số từ `(1)` đến `(15)`.

## Liên kết

### sheet DauMucTaiLieuCanLam phần 1/1
- **Liên kết trực tiếp tới các sheet trong cùng workbook `SRS_FDD_Template-v3.0.xlsx`**:
  - Hạng mục 1.0 (ô B4): Liên kết trực tiếp tới sheet `Component_Detail_Design` (toàn bộ cấu trúc mục từ 1 đến 5 tại C5:C20 tương ứng chính xác với các đề mục lớn trong sheet `Component_Detail_Design`).
  - Hạng mục 2.0 (ô B21): Liên kết trực tiếp tới sheet `Function_RTM` (sheet ma trận truy vết yêu cầu chức năng).
  - Hạng mục 3.0 (ô B22): Liên kết trực tiếp tới sheet `Functions_Services_Detail_Desig` (sheet đặc tả chi tiết giao diện, service, use case và biểu đồ lớp).
- **Liên kết vai trò quản trị (Governance Workflow)**:
  - Kết nối trách nhiệm giữa đội ngũ dự án (`PM, QAO, EPIC Leader`) và ban quy trình tổ chức (`SEPG Head`).
- **Liên kết tới các hình ảnh nhúng (phần phân tích h001)**:
  - Vùng dữ liệu từ sau dòng 38 đến dòng 102 chứa 5 ảnh nhúng (sơ đồ, mockup minh họa cho Mục II và Mục III về mục tiêu thiết kế chức năng và kiến trúc hệ thống), được bóc tách và phân tích độc lập tại file `h001.md`.

### hình của sheet DauMucTaiLieuCanLam (1-5)
- Liên kết giữa quy trình nghiệp vụ tổng thể và kiến trúc thành phần: Quy trình xét duyệt thi đua khen thưởng trỏ trực tiếp đến `Layer H - Phần mềm tác nghiệp`.
- Liên kết giữa Use Case và Class Diagram: Use Case `Xóa phân loại đơn vị` trong sơ đồ Use Case trỏ trực tiếp tới `Danh mục Phân loại đơn vị` trong Class diagram của phân hệ `Quản lý Danh mục`.
- Liên kết giữa Mockup giao diện, Sequence Diagram và Bảng đặc tả Use Case: Form đăng nhập được mô hình hóa hành vi qua Sequence Diagram (`Form_dang nhap`, `Controller_dang nhap`, `Hệ thống_SSO`) và mô tả kịch bản chi tiết trong Bảng đặc tả Use Case `01 - Đăng nhập vào CSDLQG`.
- Liên kết tích hợp: Dữ liệu danh mục và nghiệp vụ được đồng bộ 2 chiều giữa Kho CSDLQG và các phần mềm vệ tinh thông qua Trục tích hợp ESB/ETL.

## Chỗ chưa rõ

### sheet DauMucTaiLieuCanLam phần 1/1
- **Chỗ không xem được hình**: Trong phần c003.md không có ảnh đi kèm; sheet có 5 hình nhúng nằm tại vùng A38:I102 nhưng các hình này được giao nhiệm vụ phân tích riêng tại file `h001.md`.
- **Chỗ chưa kiểm chứng**:
  - Tại dòng 5, ô F5 ghi rõ lý do: *"Biểu mẫu chưa hợp lý khi tiếp nhận nhiều yêu cầu của khách hàng.Đề xuất gộp mục 02 và 03 trong tài liệu làm 01 cho tiện theo dõi."*, tuy nhiên tại ô E5 trường `Hiệu chỉnh so với mẫu (Yes/No)` lại ghi là `No`. Chưa kiểm chứng được đây là sơ suất nhập liệu của người lập biểu mẫu hay do quy ước gộp nội dung nhưng không sửa đổi cấu trúc cột nên vẫn tích là `No`.
  - Tại ô C21, từ ngữ nguyên văn ghi là *"ma trận truy vế yêu cầu"*: Đây là lỗi chính tả gõ thiếu dấu sắc của từ "truy vết", tài liệu giữ nguyên văn.
  - Tại các ô C23 (`1. Mô Use-Case`) và C27 (`a. Mô Giao diện người dùng`): Bị thiếu chữ "tả" ("Mô tả"), tài liệu giữ nguyên văn.
  - Các dòng từ 37 đến 102 chỉ có 2 ô có nội dung chữ là A38 và A61, toàn bộ các ô còn lại để trống làm không gian đặt 5 hình vẽ nhúng; chưa kiểm chứng được nếu không có hình thì có văn bản hướng dẫn chi tiết nào khác đi kèm cho Mục II và Mục III hay không.
  - Các ô cột D, E, G có giá trị `Yes`/`No` nhưng không cài đặt công cụ ràng buộc danh sách (Excel Data Validation), dẫn đến việc nhập liệu phụ thuộc hoàn toàn vào tính cẩn thận của người dùng.

### hình của sheet DauMucTaiLieuCanLam (1-5)
- Đã xem và đọc được toàn bộ 5/5 ảnh (`DauMucTaiLieuCanLam_01.png` đến `DauMucTaiLieuCanLam_05.png`), không có hình nào không xem được.
- Tại hình `DauMucTaiLieuCanLam_02.png`: Một số nhãn máy chủ ở góc trên bên phải (`Máy chủ PM [ ... ]`) và trong khung `Các phần mềm nghiệp vụ khác` có ô màu trắng che chữ, không đọc được tên cụ thể của các phần mềm nghiệp vụ này (chưa kiểm chứng).
- Tại hình `DauMucTaiLieuCanLam_04.png`: Từ khóa ghi `Spark Handoop Hive` - giữ nguyên nguyên văn lỗi chính tả `Handoop` theo tài liệu gốc (chưa kiểm chứng xem tài liệu gốc có cố ý hay viết nhầm của Hadoop).
