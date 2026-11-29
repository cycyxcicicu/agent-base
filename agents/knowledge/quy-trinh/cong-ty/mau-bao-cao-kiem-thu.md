---
id: Design:cong-ty-mau-bao-cao-kiem-thu
kind: Design
title: Mẫu báo cáo kiểm thử của công ty (phần đã đọc)
owner_role: qa
keywords: báo cáo kiểm thử test report template kết quả test case
summary: Cấu trúc mẫu báo cáo kiểm thử; chỉ một phần đầu được đọc.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
---

# Mẫu báo cáo kiểm thử của công ty (phần đã đọc)

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/T01/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: Template_TestReport.xlsx

## 1. Quy tắc, quy trình, tiêu chuẩn

### sheet Info phần 1/1
- Quy tắc định danh ký hiệu tình trạng tài liệu — `* A: Tạo mới; M: Sửa đổi; D: Xóa` — (sheet Info, ô A22)
- Quy trình cập nhật phiên bản kiểm thử theo chu kỳ tuần — `Bổ xung thêm Sheet DS Lỗi (<ngày>) và Test-report-<ngày>` — (sheet Info, các ô D12:D20)
- Quy trình kiểm soát chất lượng tài liệu qua hai cấp kiểm tra — `Người thực hiện`, `Người xem xét` — (sheet Info, các ô E10, F10)
- Quy trình phê duyệt ban hành tài liệu qua cấp quản lý — `PHÊ DUYỆT BAN HÀNH`, `Ngày`, `Phiên bản`, `Đã ký`, `Mô tả`, `Người phê duyệt`, `Chức vụ` — (sheet Info, các ô A23, A24:F24)
- Tiêu chuẩn thông tin định danh và quản lý tài liệu (Header metadata) — `GDT TECH`, `Mã template:`, `Phiên bản: <v0.2>`, `Ngày ban hành: </2015>`, `TEST REPORT`, `Dự án: Nâng cấp phần mềm Quản lý Thi đua khen thưởng ngành Tài chính lên phiên bản 2.0`, `Bộ phận: G2` — (sheet Info, các ô A1, F1:F3, A5:A7)

### sheet DS Lỗi (18.08.2015) phần 1/12
- Quy tắc định danh và quản lý danh sách lỗi phần mềm qua 10 trường thông tin chuẩn — `Bug ID`, `Ngày tạo`, `Mô tả lỗi`, `Mô tả chi tiết/ Các bước tái hiện lỗi`, `Mức độ nghiêm trọng`, `Ngày cập nhật`, `Trạng thái`, `Người được giao sửa lỗi`, `Phân loại bug`, `Ghi chú` — (sheet DS Lỗi (18.08.2015), các ô A9:J9)
- Tiêu chuẩn phân cấp mức độ nghiêm trọng của lỗi (Severity) gồm 4 cấp — `Critical,Major,Medium,Minor` — (sheet DS Lỗi (18.08.2015), validation E1:E9, E11:E1000)
- Tiêu chuẩn quy trình vòng đời trạng thái lỗi (Bug Status) gồm 5 trạng thái — `Open,Reslove,Reopen,Inprocess,Close` — (sheet DS Lỗi (18.08.2015), validation G1:G9, G11:G1000)
- Tiêu chuẩn phân loại nhóm lỗi (Bug Category) gồm 4 loại — `Giao diện,Dữ liệu,Chức năng,Nghiệp vụ` — (sheet DS Lỗi (18.08.2015), validation I1:I2, I11:I1000)
- Quy tắc thống kê tổng hợp số lượng lỗi theo trạng thái tại thời điểm báo cáo — `Ngày thống kê`, `Open`, `Reslove`, `Reopen`, `Close`, `Tổng số` — (sheet DS Lỗi (18.08.2015), các ô A4:F4, A5:F5)
- Quy chuẩn định dạng tiêu đề lỗi: Đặt mã định danh chức năng/User Story trong ngoặc vuông ở đầu mô tả lỗi — `[QLCB-44]`, `[QLCB-34a]`, `[QLCB-28]`, `[DHTDTT-20]`, `[QTHT-280]`, `[QLTĐ-223]` — (sheet DS Lỗi (18.08.2015), các ô C11:C35)
- Quy chuẩn mô tả chi tiết lỗi và kết quả mong muốn: Phải nêu rõ hiện tượng lỗi tái hiện và định nghĩa rõ phần phân đoạn `>> Kết quả mong muốn` — (sheet DS Lỗi (18.08.2015), các ô D12, D16, D17, D18, D19, D20, D21, D22, D25, D27, D29, D30, D32, D33, D35)
- Quy tắc kiểm tra tính hợp lệ dữ liệu (Validation Rules) bắt buộc đối với hệ thống:
  - Bắt buộc kiểm tra định dạng số nguyên cho các trường số, cấm nhập ký tự khác — `Chương trình sẽ không cho nhập và chỉ cho phép nhập vào các ký tự là số nguyên` — (sheet DS Lỗi (18.08.2015), ô D33)
  - Bắt buộc kiểm tra định dạng ngày tháng `dd/mm/yyyy` — `Nếu nhập sai định dạng dd/mm/yyyy trên các trường ngày tháng thì khi chọn tab sang trường khác thì trường ngày tháng sẽ tự động cập nhập lại là ngày hiện tại của hệ thống` — (sheet DS Lỗi (18.08.2015), ô D21)
  - Kiểm tra ràng buộc logic quan hệ giữa các trường ngày — `Phải lớn hơn hoạc bằng ngày vào cơ quan` — (sheet DS Lỗi (18.08.2015), ô D17)
  - Kiểm tra ràng buộc phụ thuộc dữ liệu — `Khi có chọn dữ liệu trên trường Hình thức nghỉ mà không nhập Ngày ra cơ quan chương trình vẫn cho lưu và không hiển thị thông báo lỗi >> Kết quả mong muốn >> Chương trình hiển thị thông báo lỗi "Bạn nhập ngày ra cơ quan" và focus về đúng trường đó` — (sheet DS Lỗi (18.08.2015), ô D18)
  - Giới hạn độ dài ký tự tối đa và tự động focus con trỏ vào ô nhập lỗi — `Tên khai sinh, Quyết định nghỉ, Bí danh, Nơi cấp CMT, Chức vụ đoàn nếu nhập quá 50 ký tự... Nơi ở hiện này (Nhập), Hộ khẩu thường trú (Nhập), Nơi sinh (Nhập), Nguyên quán (nhập) Nhập quá 200 ký tự... focus chuột về đúng trường đó` — (sheet DS Lỗi (18.08.2015), ô D22, D23)
- Quy tắc bảo mật và phân quyền truy cập dữ liệu phân cấp:
  - Phân quyền theo cấp đơn vị — `đối với đơn vị viên chỉ được phép thêm mới các đơn vị thuộc cấp dưới nó. Ví dụ đối với quản trị viên của đơn vị thuộc cấp bộ sẽ được tạo các đơn vị thuộc cấp tổng cục, cục, chi cục, trường, doanh nghiệp. Còn đối với quản trị viên của đơn vị thuộc cấp Tổng cục chỉ được phép tạo các đơn vị thuộc cấp Cục, cấp chi cục` — (sheet DS Lỗi (18.08.2015), ô D26)
  - Phạm vi hiển thị dữ liệu cây danh mục đơn vị theo quyền quản lý — `Chỉ cho phép hiển thị danh sách các đơn vị có quyền quản lý (Cả đơn vị con cháu chắt....) Ví dụ đăng nhập vào tài khoản của tổng cục thuế thì chỉ hiển thị danh sách các đơn vị từ tổng cục thuế trở xuống` — (sheet DS Lỗi (18.08.2015), ô D29)
  - Ràng buộc toàn vẹn quan hệ khi xóa dữ liệu — `Khi thực hiện xóa một nhóm đơn vị hay xóa nhiều nhóm đơn vị mà nhóm đơn vị đã được sửa dụng (Đã có đơn vị liên quan)... Chương trình không cho xóa và hiển thị thông báo "Nhóm đơn vị đã được sử dụng bạn không thể xóa"` — (sheet DS Lỗi (18.08.2015), ô D27)

### sheet Test-Report-18.08.2015 phần 1/2
- Quy tắc cấu trúc bảng báo cáo kiểm thử module theo 14 trường thông tin chuẩn — `STT`, `Tên module`, `Ngày release`, `Đạt `, `Không đạt`, `Chưa thực hiện`, `Tổng số TC`, `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC`, `Tỷ lệ TC đạt`, `Người thực hiện code`, `Critical`, `Major`, `Medium`, `Minor` — (sheet Test-Report-18.08.2015, các ô A1:O3)
- Tiêu chuẩn phân cấp nhóm/phân hệ chức năng hệ thống — `Hệ thống` — (sheet Test-Report-18.08.2015, ô A4)
- Công thức tính số lượng Test Case Đạt bằng Tổng số TC trừ đi số TC Không đạt và Chưa thực hiện — `=H6 - (F6+G6)` — (sheet Test-Report-18.08.2015, các ô E6:E19)
- Quy tắc ngoại lệ nhập số cứng đối với số TC Đạt — `44.0` — (sheet Test-Report-18.08.2015, ô E5)
- Công thức tính Tỷ lệ TC hoàn thành trên tổng số TC theo tỷ lệ phần trăm — `=100*(E5+F5)/H5` — (sheet Test-Report-18.08.2015, các ô I5:I18)
- Công thức tính Tỷ lệ TC đạt trên tổng số TC theo tỷ lệ phần trăm — `=100*(E5/H5)` — (sheet Test-Report-18.08.2015, các ô J5:J18)
- Công thức phân rã số TC Không đạt thành các mức độ nghiêm trọng của Bug, trong đó Minor được tính là phần dư còn lại sau khi trừ đi Critical, Major, Medium — `=F5-(L5+M5+N5)` — (sheet Test-Report-18.08.2015, các ô O5:O18)
- Quy chuẩn gắn trách nhiệm lập trình viên (Developer) cụ thể cho từng module kiểm thử — `Nguyễn Hữu Đạt`, `Nguyễn Văn Châu`, `Phạm Nhân Nghĩa`, `Nguyễn Lưu Hùng`, `Vũ Văn Vương` — (sheet Test-Report-18.08.2015, các ô K5:K18)
- Tiêu chuẩn 4 cấp độ nghiêm trọng của lỗi phần mềm trên báo cáo — `Critical`, `Major`, `Medium`, `Minor` — (sheet Test-Report-18.08.2015, các ô L2:O2)
- Tiêu chuẩn 3 trạng thái thực hiện test case — `Đạt `, `Không đạt`, `Chưa thực hiện` — (sheet Test-Report-18.08.2015, các ô E3:G3)

### sheet Test-Report-18.08.2015 phần 2/2
- Quy tắc tính tổng số lượng lỗi và tổng số lỗi theo từng mức độ nghiêm trọng trên toàn bộ các module — `=SUM(F5:F22)`, `=SUM(L5:L22)`, `=SUM(M5:M22)`, `=SUM(N5:N22)`, `=SUM(O5:O22)` — (sheet Test-Report-18.08.2015, các ô F24, L24:O24)
- Tiêu chuẩn tổng hợp số lượng lỗi theo 4 cấp độ nghiêm trọng — `Bảng tổng hợp số bug theo mức độ nghiêm trọng`, `Critical`, `Major`, `Medium`, `Minor` — (sheet Test-Report-18.08.2015, các ô B31, D33:G33)
- Tiêu chuẩn tổng hợp số lượng lỗi theo 4 trạng thái vòng đời — `Bảng tổng hợp số bug theo trạng thái bug`, `Open`, `Reopen`, `Resolve`, `Close` — (sheet Test-Report-18.08.2015, các ô B44, D46:G46)
- Quy tắc quy trách nhiệm theo dõi và khắc phục bug open, reopen theo từng lập trình viên — `Bảng tổng hợp bug open, reopen theo người thực hiện`, `Châu`, `Hùng`, `Nghĩa`, `Vương`, `Tiệp`, `Đạt` — (sheet Test-Report-18.08.2015, các ô B59, C61:H61)
- Quy tắc liên kết động thống kê số lượng lỗi theo phân loại bằng hàm COUNTIF trỏ sang sheet chi tiết danh sách lỗi — `=COUNTIF('DS Lỗi (18.08.2015)'!I:I, 'Test-Report-18.08.2015'!C76)` — (sheet Test-Report-18.08.2015, các ô D76:D79)
- Công thức tính cơ cấu tỷ lệ phần trăm phân loại lỗi trên tổng số lỗi — `=D76*100/D80` — (sheet Test-Report-18.08.2015, các ô E76:E79)
- Quy chuẩn phân tích nguyên nhân gốc rễ (Root Cause) và phương án xử lý chất lượng code:
  - Xác định nguyên nhân lỗi lập trình: Code ẩu, không thực hiện unit test cẩn thận, không đọc kỹ tài liệu yêu cầu (SRS) — `Dev khi tiến hành code còn ẩu`, `Dev khi tiến hành code còn ẩu, không thực hiện unit test cẩn thận, không đọc kĩ srs.`, `Dev khi tiến hành code còn ẩu, không đọc kĩ srs, dẫn đến mắc các lỗi về giao diện` — (sheet Test-Report-18.08.2015, các ô F77, F78, F79)
  - Biện pháp khắc phục và cải tiến quy trình: Nhắc nhở lập trình viên trong cuộc họp, đưa quy trình tích hợp (Integration Process) vào dự án, phân công nhân sự thực hiện kiểm thử khói (smoke test) trước khi bàn giao — `Nhắc nhở dev trong các buổi họp, đưa Intergration Process vào dự án: phân công Châu tiến hành smoke test ` — (sheet Test-Report-18.08.2015, ô J76)
- Quy tắc lập ma trận phân bố chéo giữa trạng thái lỗi và mức độ nghiêm trọng — `Bảng tổng hợp theo trạng thái và mức độ nghiêm trọng` — (sheet Test-Report-18.08.2015, các ô B83, B85:G89)

### sheet Test-report-23.10.2015 phần 1/6
- Quy tắc cấu trúc bảng báo cáo kiểm thử module theo 14 trường thông tin chuẩn — `STT`, `Tên module`, `Ngày release`, `Đạt `, `Không đạt`, `Chưa thực hiện`, `Tổng số TC`, `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC`, `Tỷ lệ TC đạt`, `Người thực hiện code`, `Critical`, `Major`, `Medium`, `Minor` — (sheet Test-report-23.10.2015, các ô A1:O3)
- Quy chuẩn định dạng tiêu đề báo cáo kiểm thử theo ngày — `Test Report-16/10/2015` — (sheet Test-report-23.10.2015, ô D1)
- Công thức tính số lượng Test Case Đạt bằng Tổng số TC trừ đi số TC Không đạt và Chưa thực hiện — `=H4-(F4+G4)`, `=H5 - (F5+G5)` — (sheet Test-report-23.10.2015, các ô E4:E15, E17:E18)
- Biến thể công thức trừ liên tiếp tính số lượng Test Case Đạt — `=H16-G16-F16` — (sheet Test-report-23.10.2015, ô E16)
- Công thức tính Tỷ lệ TC hoàn thành trên tổng số TC theo tỷ lệ phần trăm — `=100*(E4+F4)/H4` — (sheet Test-report-23.10.2015, các ô I4:I17)
- Công thức tính Tỷ lệ TC đạt trên tổng số TC theo tỷ lệ phần trăm — `=100*(E4/H4)` — (sheet Test-report-23.10.2015, các ô J4:J17)
- Công thức phân rã số TC Không đạt thành các mức độ nghiêm trọng của Bug, trong đó Minor được tính là phần dư còn lại sau khi trừ đi Critical, Major, Medium — `=F4-(L4+M4+N4)` — (sheet Test-report-23.10.2015, các ô O4:O17)
- Quy chuẩn gắn trách nhiệm lập trình viên (Developer) cụ thể cho từng module kiểm thử — `Nguyễn Hữu Đạt`, `Nguyễn Văn Châu`, `Phạm Nhân Nghĩa`, `Nguyễn Lưu Hùng`, `Vũ Văn Vương` — (sheet Test-report-23.10.2015, các ô K4:K17)
- Tiêu chuẩn 4 cấp độ nghiêm trọng của lỗi phần mềm trên bảng báo cáo — `Critical`, `Major`, `Medium`, `Minor` — (sheet Test-report-23.10.2015, các ô L2:O2)
- Tiêu chuẩn danh mục mức độ lỗi trong thiết lập validation — `"Critical,Major,Normal,Minor"` — (sheet Test-report-23.10.2015, vùng validation E94, E98:E101, E137, E139:E140, E146:E190)
- Tiêu chuẩn 3 trạng thái thực hiện test case — `Đạt `, `Không đạt`, `Chưa thực hiện` — (sheet Test-report-23.10.2015, các ô E3:G3)
- Tiêu chuẩn danh mục trạng thái vòng đời lỗi trong thiết lập validation — `"Open,Reslove,Reopen,Inprocess,Close"` — (sheet Test-report-23.10.2015, vùng validation G3:G4, G6:G7, G10:G15, v.v.)
- Quy ước ghi nhận ngày phát hành bản build kiểm thử theo định dạng timestamp chuẩn — `2015-10-02 00:00:00` — (sheet Test-report-23.10.2015, các ô D4:D18)

## 2. Biểu mẫu, cột, trường, ID

### sheet Info phần 1/1
### 1. Khối thông tin định danh mẫu biểu
- `Mã template:` (ô F1): Trường nhập mã biểu mẫu (hiện để trống).
- `Phiên bản:` (ô F2): Trường nhập phiên bản biểu mẫu, giá trị: `<v0.2>`.
- `Ngày ban hành:` (ô F3): Trường nhập ngày ban hành biểu mẫu, giá trị: `</2015>`.
- `Dự án:` (ô A6): Trường nhập tên dự án, giá trị: `Nâng cấp phần mềm Quản lý Thi đua khen thưởng ngành Tài chính lên phiên bản 2.0`.
- `Bộ phận:` (ô A7): Trường nhập mã bộ phận phụ trách, giá trị: `G2`.

### 2. Khối bảng "QUÁ TRÌNH THAY ĐỔI" (dòng 10-20)
- `Ngày` (cột A, dòng A10:A20): Cột ô nhập ngày thay đổi. Định dạng thực tế gồm `MM/dd/yyyy` (ví dụ `08/18/2015`) và định dạng datetime `yyyy-MM-dd HH:mm:ss` (ví dụ `2015-10-16 00:00:00`). Không có công thức.
- `Phiên bản` (cột B, dòng B10:B20): Cột ô nhập mã phiên bản tài liệu. Giá trị thực tế từ `V01` đến `V10`. Không có công thức.
- `Tình trạng*` (cột C, dòng C10:C20): Cột ô nhập trạng thái thay đổi theo quy ước: `A` (Tạo mới), `M` (Sửa đổi), `D` (Xóa). Giá trị thực tế: `A` và `M`. Không cài dropdown validation. Không có công thức.
- `Mô tả` (cột D, dòng D10:D20): Cột ô nhập nội dung thay đổi. Giá trị thực tế: `Tạo mới`, `Bổ xung thêm Sheet DS Lỗi (28.08.2015) và Test-report-28.08.2015`, v.v. Không có công thức.
- `Người thực hiện` (cột E, dòng E10:E20): Cột ô nhập tên người soạn/cập nhật tài liệu. Giá trị thực tế: `Đỗ Thị Sim`. Không có công thức.
- `Người xem xét` (cột F, dòng F10:F20): Cột ô nhập tên người rà soát/kiểm tra. Giá trị thực tế: `Mai Văn Hà`. Không có công thức.

### 3. Khối bảng "PHÊ DUYỆT BAN HÀNH" (dòng 24)
- `Ngày` (cột A, ô A24): Cột ô nhập ngày phê duyệt.
- `Phiên bản` (cột B, ô B24): Cột ô nhập phiên bản được phê duyệt.
- `Đã ký` (cột C, ô C24): Cột ô ghi nhận trạng thái ký duyệt.
- `Mô tả` (cột D, ô D24): Cột ô nhập nội dung phê duyệt.
- `Người phê duyệt` (cột E, ô E24): Cột ô nhập họ tên người phê duyệt.
- `Chức vụ` (cột F, ô F24): Cột ô nhập chức vụ người phê duyệt.
- Toàn bộ các dòng bên dưới tiêu đề bảng phê duyệt đều để trống dữ liệu.

### sheet DS Lỗi (18.08.2015) phần 1/12
### 1. Bảng thống kê số lượng lỗi (dòng 4-5)
- `Ngày thống kê` (ô A4): Ô nhập ngày tháng báo cáo, giá trị mẫu: `18/08/2015`. Không có công thức.
- `Open` (ô B4): Ô nhập số lượng lỗi đang mở, giá trị mẫu: `316.0` (giá trị số tĩnh/hardcoded, không phải công thức).
- `Reslove` (ô C4): Ô công thức đếm số lỗi đã xử lý, công thức thực tế: `=COUNTIFS($I$11:$I$1000,$C4)`. (Lưu ý: công thức trỏ nhầm sang cột I thay vì cột G).
- `Reopen` (ô D4): Ô công thức đếm số lỗi mở lại, công thức thực tế: `=COUNTIFS($I$11:$I$1000,$D4)`. (Lưu ý: công thức trỏ nhầm sang cột I thay vì cột G).
- `Close` (ô E4): Ô công thức đếm số lỗi đóng, công thức thực tế: `=COUNTIFS($I$11:$I$1000,$E4)`. (Lưu ý: công thức trỏ nhầm sang cột I thay vì cột G).
- `Tổng số` (ô F4): Ô nhập tổng số lượng lỗi, giá trị mẫu: `316.0` (giá trị số tĩnh/hardcoded, không phải công thức).

### 2. Bảng chi tiết danh sách lỗi (dòng 9 đến dòng 35)
- `Bug ID` (cột A, từ dòng A9): Cột số định danh duy nhất của từng bug (ô nhập số thực tế từ `2279.0` giảm dần đến `2255.0`).
- `Ngày tạo` (cột B, từ dòng B9): Cột ô nhập ngày phát hiện/tạo bug (định dạng timestamp `yyyy-MM-dd HH:mm:ss`, ví dụ `2015-08-18 00:00:00`, `2015-08-10 00:00:00`, `2015-08-08 00:00:00`, `2015-08-07 00:00:00`, `2015-08-06 00:00:00`).
- `Mô tả lỗi` (cột C, từ dòng C9): Cột ô nhập tóm tắt lỗi, thường đi kèm tiền tố mã chức năng `[Mã]`.
- `Mô tả chi tiết/ Các bước tái hiện lỗi` (cột D, từ dòng D9): Cột ô nhập mô tả chi tiết các bước gây lỗi và định nghĩa kết quả mong muốn (`>> Kết quả mong muốn`).
- `Mức độ nghiêm trọng` (cột E, từ dòng E9): Cột ô chọn từ dropdown validation list `"Critical,Major,Medium,Minor"`. Giá trị thực tế xuất hiện: `Minor`, `Critical`, `Medium`, `Major`.
- `Ngày cập nhật` (cột F, từ dòng F9): Cột ô nhập ngày cập nhật thông tin bug (trong phần 1/12 toàn bộ đều để trống).
- `Trạng thái` (cột G, từ dòng G9): Cột ô chọn từ dropdown validation list `"Open,Reslove,Reopen,Inprocess,Close"`. Giá trị thực tế xuất hiện: `Open`.
- `Người được giao sửa lỗi` (cột H, từ dòng H9): Cột ô nhập username của kỹ sư lập trình phụ trách fix bug (giá trị thực tế: `tiepnv`, `vuong`, `thuyvt`, `nguyenvanchau`, `hung`, `phamnhannghia`).
- `Phân loại bug` (cột I, từ dòng I9): Cột ô chọn từ dropdown validation list `"Giao diện,Dữ liệu,Chức năng,Nghiệp vụ"`. Giá trị thực tế xuất hiện: `Chức năng`, `Giao diện`, `Dữ liệu`.
- `Ghi chú` (cột J, từ dòng J9): Cột ô nhập thông tin bổ sung/ghi chú (trong phần 1/12 toàn bộ đều để trống).

### 3. Danh sách các mã ID phân hệ/chức năng xuất hiện trong nội dung
- `QLCB`: Phân hệ Quản lý cán bộ (`QLCB-44`, `QLCB-34a`, `QLCB-28`, `QLCB-24`, `QLCB-22`, `QLCB-21a`, `QLCB-21`, `QLCB-18b`, `QLCB-17`, `QLCB-16`, `QLCB-15`, `QLCB-13`, `QLCB-12`).
- `DHTDTT`: Phân hệ Danh hiệu thi đua tập thể (`DHTDTT-20`, `DHTDTT-16`, `DHTDTT-15`, `DHTDTT-14`, `DHTDTT-12`).
- `QTHT`: Phân hệ Quản trị hệ thống (`QTHT-280`).
- `QLTĐ`: Phân hệ Quản lý thi đua (`QLTĐ-223`, `QLTĐ-212`, `QLTĐ-205`, `QLTĐ-193`).
- Phân hệ `Quản lý đơn vị` (không có mã số dạng ID).

### sheet Test-Report-18.08.2015 phần 1/2
### 1. Khối tiêu đề bảng báo cáo (dòng 1-3)
- `STT` (ô A1): Tiêu đề cột số thứ tự.
- `Tên module` (ô B1): Tiêu đề cột tên phân hệ/chức năng kiểm thử.
- `Test Report-18/08/2015` (ô D1): Tiêu đề báo cáo kiểm thử kèm ngày lập báo cáo (18/08/2015).
- `Ngày release` (ô D2): Tiêu đề cột ngày phát hành bản build kiểm thử.
- `Trạng thái thực hiện` (ô E2): Tiêu đề nhóm trạng thái test case (gộp vùng E2:H2).
  - `Đạt ` (ô E3): Số lượng test case thực hiện thành công.
  - `Không đạt` (ô F3): Số lượng test case thất bại/có lỗi.
  - `Chưa thực hiện` (ô G3): Số lượng test case chưa chạy.
  - `Tổng số TC` (ô H3): Tổng số lượng test case của module.
- `Kết quả` (ô I2): Tiêu đề nhóm kết quả tỷ lệ hoàn thành và đạt (gộp vùng I2:J2).
  - `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC` (ô I3): Tỷ lệ hoàn thành thực hiện kiểm thử (%).
  - `Tỷ lệ TC đạt` (ô J3): Tỷ lệ test case đạt yêu cầu (%).
- `Người thực hiện code` (ô K2): Tiêu đề cột lập trình viên phụ trách module.
- `Critical` (ô L2): Tiêu đề cột số lỗi mức độ nghiêm trọng rất cao (nguy cấp).
- `Major` (ô M2): Tiêu đề cột số lỗi mức độ nghiêm trọng cao.
- `Medium` (ô N2): Tiêu đề cột số lỗi mức độ nghiêm trọng trung bình.
- `Minor` (ô O2): Tiêu đề cột số lỗi mức độ nghiêm trọng thấp.

### 2. Khối dữ liệu chi tiết theo module (dòng 5-19)
- `STT` (cột A, dòng A5:A19): Cột ô nhập số thứ tự module (giá trị thực tế từ `1.0` đến `15.0`).
- `Tên module` (cột B, dòng B5:B19): Cột ô nhập tên module chức năng (ví dụ: `Phát động phong trào thi đua`, `Quản lý sáng kiến cán bộ`, v.v.).
- `Ngày release` (cột D, dòng D5:D19): Cột ô nhập ngày release bản kiểm thử, giá trị cố định tại tất cả các dòng: `14/08/2015`. Không có công thức.
- `Đạt ` (cột E, dòng E5:E19):
  - Dòng 5: Ô nhập số tĩnh `44.0`.
  - Dòng 6 đến 19: Ô công thức `=H[x] - (F[x]+G[x])` (lấy Tổng số TC trừ đi Không đạt và Chưa thực hiện).
- `Không đạt` (cột F, dòng F5:F19): Cột ô nhập số lượng test case không đạt (ví dụ: `20.0`, `22.0`, `40.0`, `12.0`, `14.0`, `10.0`, `13.0`, `16.0`, `22.0`, `50.0`, `10.0`, `8.0`, `21.0`, `6.0`, `14.0`). Không có công thức.
- `Chưa thực hiện` (cột G, dòng G5:G19): Cột ô nhập số lượng test case chưa chạy (ví dụ: `0.0`, `8.0`, `50.0`, `13.0`, `30.0`). Không có công thức.
- `Tổng số TC` (cột H, dòng H5:H18): Cột ô nhập tổng số lượng test case được xây dựng cho module (ví dụ: `64.0`, `55.0`, `115.0`, `97.0`, `20.0`, `28.0`, `31.0`, `28.0`, `56.0`, `149.0`, `105.0`, `20.0`, `36.0`, `17.0`). Riêng dòng H19 trích tiếp tại c015. Không có công thức.
- `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC` (cột I, dòng I5:I18): Cột ô công thức tính tỷ lệ: `=100*(E[x]+F[x])/H[x]`. (Dòng I19 trích tiếp tại c015).
- `Tỷ lệ TC đạt` (cột J, dòng J5:J18): Cột ô công thức tính tỷ lệ: `=100*(E[x]/H[x])`. (Dòng J19 trích tiếp tại c015).
- `Người thực hiện code` (cột K, dòng K5:K18): Cột ô nhập họ tên lập trình viên phụ trách (ví dụ: `Nguyễn Hữu Đạt`, `Nguyễn Văn Châu`, `Phạm Nhân Nghĩa`, `Nguyễn Lưu Hùng`, `Vũ Văn Vương`). Dòng K19 trích tiếp tại c015. Không có dropdown validation.
- `Critical` (cột L, dòng L5:L18): Cột ô nhập số lỗi Critical (giá trị thực tế: `0.0`, riêng dòng 14 là `1.0`). Dòng L19 trích tiếp tại c015.
- `Major` (cột M, dòng M5:M18): Cột ô nhập số lỗi Major (giá trị thực tế: `0.0`, `1.0`, `2.0`). Dòng M19 trích tiếp tại c015.
- `Medium` (cột N, dòng N5:N18): Cột ô nhập số lỗi Medium (giá trị thực tế: `0.0`, `1.0`, `2.0`, `4.0`, `5.0`, `6.0`, `8.0`). Dòng N19 trích tiếp tại c015.
- `Minor` (cột O, dòng O5:O18): Cột ô công thức tính số lỗi Minor: `=F[x]-(L[x]+M[x]+N[x])`. Dòng O19 trích tiếp tại c015.

### sheet Test-Report-18.08.2015 phần 2/2
### 1. Bảng dữ liệu kiểm thử theo module (tiếp nối dòng 19-24)
- `STT` (cột A, dòng A20:A22): Ô nhập số thứ tự module (`16.0`, `17.0`, `18.0`).
- `Tên module` (cột B, dòng B20:B22): Ô nhập tên module (`Danh mục chức danh`, `Quản lý văn bản quy phạm`, `Quản lý hình ảnh nổi bật`). Dòng B24 là nhãn `Tổng số`.
- `Ngày release` (cột D, dòng D20:D22): Ô nhập ngày release, giá trị: `14/08/2015`.
- `Đạt ` (cột E, dòng E20:E22): Ô công thức tính: `=H20 - (F20+G20)`, `=H21 - (F21+G21)`, `=H22 - (F22+G22)`.
- `Không đạt` (cột F, dòng F20:F22, F24): Các ô F20:F22 là ô nhập số lỗi (`15.0`, `13.0`, `10.0`). Ô F24 là ô công thức tổng cộng lỗi các module: `=SUM(F5:F22)`.
- `Chưa thực hiện` (cột G, dòng G20:G22): Cột ô nhập số test case chưa chạy, giá trị: `0.0`.
- `Tổng số TC` (cột H, dòng H19:H22): Cột ô nhập tổng số test case (`30.0`, `40.0`, `40.0`, `26.0`).
- `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC` (cột I, dòng I19:I22): Ô công thức tính tỷ lệ hoàn thành: `=100*(E[x]+F[x])/H[x]`.
- `Tỷ lệ TC đạt` (cột J, dòng J19:J22): Ô công thức tính tỷ lệ đạt: `=100*(E[x]/H[x])`.
- `Người thực hiện code` (cột K, dòng K19:K22): Cột ô nhập tên dev phụ trách (`Nguyễn Văn Tiệp`, `Phạm Nhân Nghĩa`).
- `Critical` (cột L, dòng L19:L22, L24): Các ô L19:L22 nhập số lỗi Critical (`0.0`). Ô L24 là ô công thức tổng: `=SUM(L5:L22)`.
- `Major` (cột M, dòng M19:M22, M24): Các ô M19:M22 nhập số lỗi Major (`0.0`). Ô M24 là ô công thức tổng: `=SUM(M5:M22)`.
- `Medium` (cột N, dòng N19:N22, N24): Các ô N19:N22 nhập số lỗi Medium (`1.0`, `0.0`, `0.0`, `1.0`). Ô N24 là ô công thức tổng: `=SUM(N5:N22)`.
- `Minor` (cột O, dòng O19:O22, O24): Các ô O19:O22 là ô công thức tính phần dư: `=F[x]-(L[x]+M[x]+N[x])`. Ô O24 là ô công thức tổng: `=SUM(O5:O22)`.

### 2. Bảng tổng hợp số bug theo mức độ nghiêm trọng (dòng 31-34)
- `Ngày release` (ô B33, B34): Ô nhập ngày `14/08/2015`.
- `Tổng số` (ô C33, C34): Ô nhập số tĩnh `316.0`.
- `Critical` (ô D33, D34): Ô nhập số tĩnh `1.0`.
- `Major` (ô E33, E34): Ô nhập số tĩnh `5.0`.
- `Medium` (ô F33, F34): Ô nhập số tĩnh `49.0`.
- `Minor` (ô G33, G34): Ô nhập số tĩnh `261.0`.

### 3. Bảng tổng hợp số bug theo trạng thái bug (dòng 44-47)
- `Ngày release` (ô B46, B47): Ô nhập ngày `14/08/2015`.
- `Tổng số` (ô C46, C47): Ô nhập số tĩnh `316.0`.
- `Open` (ô D46, D47): Ô nhập số tĩnh `316.0`.
- `Reopen` (ô E46, E47): Ô nhập số tĩnh `0.0`.
- `Resolve` (ô F46, F47): Ô nhập số tĩnh `0.0`.
- `Close` (ô G46, G47): Ô nhập số tĩnh `0.0`.

### 4. Bảng tổng hợp bug open, reopen theo người thực hiện (dòng 59-62)
- `Ngày release` (ô B61, B62): Ô nhập ngày `14/08/2015`.
- `Châu` (ô C61, C62): Ô nhập số tĩnh `65.0`.
- `Hùng` (ô D61, D62): Ô công thức `=F8`.
- `Nghĩa` (ô E61, E62): Ô công thức `=F7+F10+F11+F12+F15+F18+F22`.
- `Vương` (ô F61, F62): Ô công thức `=F13`.
- `Tiệp` (ô G61, G62): Ô công thức `=F19+F20+F21`.
- `Đạt` (ô H61, H62): Ô công thức `=F5+F14`.

### 5. Bảng tổng hợp theo phân loại bug (dòng 73-80)
- `Ngày release` (ô B75, B76): Ô nhập ngày `14/08/2015`.
- `Phân loại bug` (cột C, dòng C75:C80): Cột ô nhãn loại bug (`Nghiệp vụ`, `Chức năng`, `Dữ liệu`, `Giao diện`, `Tổng số`).
- `Số lượng` (cột D, dòng D75:D80):
  - Dòng 76: Ô công thức `=COUNTIF('DS Lỗi (18.08.2015)'!I:I, 'Test-Report-18.08.2015'!C76)`.
  - Dòng 77: Ô công thức `=COUNTIF('DS Lỗi (18.08.2015)'!I:I, 'Test-Report-18.08.2015'!C77)`.
  - Dòng 78: Ô công thức `=COUNTIF('DS Lỗi (18.08.2015)'!I:I, 'Test-Report-18.08.2015'!C78)`.
  - Dòng 79: Ô công thức `=COUNTIF('DS Lỗi (18.08.2015)'!I:I, 'Test-Report-18.08.2015'!C79)`.
  - Dòng 80: Ô công thức `=SUM(D76:D79)`.
- `Tỷ lệ (%)` (cột E, dòng E75:E80):
  - Dòng 76: Ô công thức `=D76*100/D80`.
  - Dòng 77: Ô công thức `=D77*100/D80`.
  - Dòng 78: Ô công thức `=D78*100/D80`.
  - Dòng 79: Ô công thức `=D79*100/D80`.
  - Dòng 80: Ô công thức `=SUM(E76:E79)`.
- `Nguyên nhân` (cột F, dòng F75:F79): Cột ô nhập văn bản giải trình nguyên nhân sinh lỗi.
- `Phương án khắc phục` (cột J, dòng J75:J76): Cột ô nhập văn bản biện pháp khắc phục.

### 6. Bảng tổng hợp theo trạng thái và mức độ nghiêm trọng (dòng 83-89)
- `Ngày release` (ô B85, B86): Ô nhập ngày `14/08/2015`.
- `Trạng thái` (cột C, dòng C85:C89): Cột ô nhãn trạng thái (`Open`, `Resolve`, `Reopen`, `Close`).
- `Critical` (cột D, dòng D85:D89): Cột ô nhập số lượng lỗi Critical theo trạng thái (Open: `1.0`, Resolve: `0.0`, Reopen: `0.0`, Close: `0.0`).
- `Major` (cột E, dòng E85:E89): Cột ô nhập số lượng lỗi Major theo trạng thái (Open: `5.0`, Resolve: `0.0`, Reopen: `0.0`, Close: `0.0`).
- `Medium` (cột F, dòng F85:F89): Cột ô nhập số lượng lỗi Medium theo trạng thái (Open: `49.0`, Resolve: `0.0`, Reopen: `0.0`, Close: `0.0`).
- `Minor` (cột G, dòng G85:G89): Cột ô nhập số lượng lỗi Minor theo trạng thái (Open: `216.0`, Resolve: `0.0`, Reopen: `0.0`, Close: `0.0`).

### sheet Test-report-23.10.2015 phần 1/6
### 1. Khối tiêu đề bảng báo cáo (dòng 1-3)
- `STT` (ô A1): Tiêu đề cột số thứ tự module.
- `Tên module` (ô B1): Tiêu đề cột tên phân hệ/chức năng kiểm thử.
- `Test Report-16/10/2015` (ô D1): Tiêu đề báo cáo kiểm thử kèm ngày (nguyên văn ghi ngày `16/10/2015`).
- `Ngày release` (ô D2): Tiêu đề cột ngày phát hành bản build kiểm thử.
- `Trạng thái thực hiện` (ô E2): Tiêu đề nhóm trạng thái test case (gộp ô E2:H2).
  - `Đạt ` (ô E3): Số lượng test case thực hiện thành công (có dấu khoảng trắng ở cuối chuỗi).
  - `Không đạt` (ô F3): Số lượng test case thất bại/có lỗi.
  - `Chưa thực hiện` (ô G3): Số lượng test case chưa chạy.
  - `Tổng số TC` (ô H3): Tổng số lượng test case của module.
- `Kết quả` (ô I2): Tiêu đề nhóm kết quả tỷ lệ hoàn thành và đạt (gộp ô I2:J2).
  - `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC` (ô I3): Tỷ lệ hoàn thành thực hiện kiểm thử (%).
  - `Tỷ lệ TC đạt` (ô J3): Tỷ lệ test case đạt yêu cầu (%).
- `Người thực hiện code` (ô K2): Tiêu đề cột lập trình viên phụ trách module.
- `Critical` (ô L2): Tiêu đề cột số lỗi mức độ nghiêm trọng rất cao (nguy cấp).
- `Major` (ô M2): Tiêu đề cột số lỗi mức độ nghiêm trọng cao.
- `Medium` (ô N2): Tiêu đề cột số lỗi mức độ nghiêm trọng trung bình.
- `Minor` (ô O2): Tiêu đề cột số lỗi mức độ nghiêm trọng thấp.

### 2. Khối dữ liệu chi tiết theo module (dòng 4-18)
- `STT` (cột A, dòng A4:A18): Cột ô nhập số thứ tự module, kiểu số thập phân (giá trị thực tế từ `1.0` đến `15.0`).
- `Tên module` (cột B, dòng B4:B18): Cột ô nhập tên module chức năng (ví dụ: `Phát động phong trào thi đua`, `Quản lý sáng kiến cán bộ`, `Tổ chức thực hiện phong trào`, `Xét duyệt thi đua khen thưởng tập thể`, `Xét duyệt thi đua khen thưởng cá nhân`, `Đánh giá tổng kết thi đua theo năm`, `Hình thức khen thưởng khác cá nhân`, `Hình thức khen thưởng khác tập thể`, `Khen thưởng ngoài nghành`, `Cập nhật thông tin khen thưởng cá nhân`, `Cập nhật thông tin khen thưởng tập thể`, `Quản lý người dùng`, `Quản lý cán bộ`, `Danh mục hình thức khen thưởng`, `Danh mục nhóm đơn vị`).
- `Ngày release` (cột D, dòng D4:D18): Cột ô nhập ngày release bản kiểm thử, lưu dưới định dạng timestamp `2015-10-02 00:00:00` tại toàn bộ các dòng từ 4 đến 18. Không có công thức.
- `Đạt ` (cột E, dòng E4:E18):
  - Dòng 4 đến 15, dòng 17, dòng 18: Cột ô công thức tính `=H[x] - (F[x]+G[x])` (hoặc viết liền `=H4-(F4+G4)`).
  - Dòng 16: Ô công thức biến thể tính `=H16-G16-F16`.
- `Không đạt` (cột F, dòng F4:F18): Cột ô nhập số lượng test case không đạt (ví dụ: `40.0`, `30.0`, `19.0`, `69.0`, `27.0`, `33.0`, `23.0`, `20.0`, `15.0`, `28.0`, `20.0`, `22.0`, `62.0`, `70.0`, `11.0`). Không có công thức.
- `Chưa thực hiện` (cột G, dòng G4:G18): Cột ô nhập số lượng test case chưa chạy (tất cả các dòng 4 đến 18 đều có giá trị `0.0`). Không có công thức.
- `Tổng số TC` (cột H, dòng H4:H18): Cột ô nhập tổng số lượng test case được xây dựng cho module (ví dụ: `64.0`, `56.0`, `36.0`, `134.0`, `119.0`, `97.0`, `45.0`, `36.0`, `28.0`, `56.0`, `42.0`, `57.0`, `172.0`, `105.0`, `21.0`). Không có công thức.
- `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC` (cột I, dòng I4:I17): Cột ô công thức tính tỷ lệ phần trăm: `=100*(E[x]+F[x])/H[x]`. (Dòng I18 trích tiếp tại c248).
- `Tỷ lệ TC đạt` (cột J, dòng J4:J17): Cột ô công thức tính tỷ lệ phần trăm: `=100*(E[x]/H[x])`. (Dòng J18 trích tiếp tại c248).
- `Người thực hiện code` (cột K, dòng K4:K17): Cột ô nhập họ tên lập trình viên phụ trách (giá trị thực tế: `Nguyễn Hữu Đạt`, `Nguyễn Văn Châu`, `Phạm Nhân Nghĩa`, `Nguyễn Lưu Hùng`, `Vũ Văn Vương`). Dòng K18 trích tiếp tại c248. Không có dropdown validation trực tiếp ở cột này.
- `Critical` (cột L, dòng L4:L17): Cột ô nhập số lỗi Critical (giá trị thực tế: `0.0`, `1.0`, `2.0`, `3.0`, `5.0`, `7.0`, `9.0`). Dòng L18 trích tiếp tại c248.
- `Major` (cột M, dòng M4:M17): Cột ô nhập số lỗi Major (giá trị thực tế: `0.0`, `1.0`, `2.0`, `3.0`, `4.0`). Dòng M18 trích tiếp tại c248.
- `Medium` (cột N, dòng N4:N17): Cột ô nhập số lỗi Medium (giá trị thực tế: `3.0`, `6.0`, `7.0`, `8.0`, `9.0`, `10.0`, `11.0`, `12.0`, `13.0`, `14.0`). Dòng N18 trích tiếp tại c248.
- `Minor` (cột O, dòng O4:O17): Cột ô công thức tính số lỗi Minor bằng phần dư: `=F[x]-(L[x]+M[x]+N[x])`. Dòng O18 trích tiếp tại c248.

## 3. Liên kết với phần, sheet, mục khác

### sheet Info phần 1/1
- Cột "Mô tả" (cột D) liên kết trực tiếp tới các cặp sheet trong file `Template_TestReport.xlsx`:
  - Phiên bản `V01` (18/08/2015): Liên kết tới sheet `DS Lỗi (18.08.2015)` (được trích tại phần `T01-c002`).
  - Phiên bản `V02` (28/08/2015): Liên kết tới sheet `DS Lỗi (28.08.2015)` và `Test-report-28.08.2015`.
  - Phiên bản `V03` (04/09/2015): Liên kết tới sheet `DS Lỗi (04.09.2015)` và `Test-report-04.09.2015`.
  - Phiên bản `V04` (11/09/2015): Liên kết tới sheet `DS Lỗi (11.09.2015)` và `Test-report-11.09.2015`.
  - Phiên bản `V05` (18/09/2015): Liên kết tới sheet `DS Lỗi (18.09.2015)` và `Test-report-18.09.2015`.
  - Phiên bản `V06` (25/09/2015): Liên kết tới sheet `DS Lỗi (25.09.2015)` và `Test-report-25.09.2015`.
  - Phiên bản `V07` (02/10/2015): Liên kết tới sheet `DS Lỗi (02.10.2015)` và `Test-report-02.10.2015`.
  - Phiên bản `V08` (09/10/2015): Liên kết tới sheet `DS Lỗi (09.10.2015)` và `Test-report-09.10.2015`.
  - Phiên bản `V09` (16/10/2015): Liên kết tới sheet `DS Lỗi (16.10.2015)` và `Test-report-16.10.2015`.
  - Phiên bản `V10` (23/10/2015): Liên kết tới sheet `DS Lỗi (23.10.2015)` và `Test-report-23.10.2015`.

### sheet DS Lỗi (18.08.2015) phần 1/12
- Liên kết với sheet `Info` (phần `T01-c001`): Sheet `DS Lỗi (18.08.2015)` được tạo mới tại mốc phiên bản `V01` ngày `08/18/2015` do `Đỗ Thị Sim` thực hiện và `Mai Văn Hà` xem xét.
- Liên kết tiếp nối nội bộ sheet: Đây là phần 1/12 của sheet `DS Lỗi (18.08.2015)`, chứa các bug từ dòng 11 đến 35 (Bug ID `2279.0` đến `2255.0`). Các bug còn lại trong tổng số 316 lỗi sẽ nằm ở các phần tiếp theo từ phần 2/12 đến phần 12/12.
- Liên kết hệ thống quản lý yêu cầu/Task (Jira/Redmine): Các tiền tố mã issue trong cột Mô tả lỗi liên kết tới danh mục chức năng của hệ thống phần mềm:
  - `QLCB`: Quản lý cán bộ
  - `DHTDTT`: Danh hiệu thi đua tập thể
  - `QTHT`: Quản trị hệ thống
  - `QLTĐ`: Quản lý thi đua
- Liên kết nhân sự phụ trách: Các mã tài khoản phân công tại cột H (`tiepnv`, `vuong`, `thuyvt`, `nguyenvanchau`, `hung`, `phamnhannghia`) là nhân sự thuộc nhóm phát triển dự án thuộc Bộ phận `G2` (nêu tại sheet Info).

### sheet Test-Report-18.08.2015 phần 1/2
- Liên kết nội bộ sheet `Test-Report-18.08.2015`:
  - Dòng 19 (`Danh mục chức vụ`): Các cột từ A đến G nằm ở phần 1/2 (`T01-c014`), các cột từ H đến O nằm ở phần 2/2 (`T01-c015`).
  - Dòng 24 (nằm ở phần `T01-c015`): Các ô tổng cộng `F24`, `L24`, `M24`, `N24`, `O24` dùng hàm `=SUM(...)` tính tổng các dòng từ dòng 5 đến dòng 22 (trong đó dòng 5 đến dòng 18 nằm tại phần c014 này).
  - Dòng 62 ("Bảng tổng hợp bug open, reopen theo người thực hiện" nằm ở phần `T01-c015`): Tham chiếu trực tiếp đến các ô số lượng không đạt (cột F) tại phần c014 này:
    - Ô H62 (Đạt) lấy tổng: `=F5+F14`.
    - Ô D62 (Hùng) lấy: `=F8`.
    - Ô E62 (Nghĩa) lấy tổng: `=F7+F10+F11+F12+F15+F18+F22`.
    - Ô F62 (Vương) lấy: `=F13`.
    - Ô C62 (Châu) chứa giá trị tĩnh `65.0` tương ứng tổng số lỗi các module của Châu (`F6 + F9 + F16 + F17 = 22 + 14 + 8 + 21 = 65.0`).
- Liên kết với sheet `DS Lỗi (18.08.2015)`:
  - Cột `Không đạt` (cột F) và các mức độ nghiêm trọng `Critical`, `Major`, `Medium`, `Minor` (cột L, M, N, O) tổng hợp số lượng lỗi phát hiện trong quá trình kiểm thử các module, tương ứng với các bản ghi lỗi chi tiết trong sheet `DS Lỗi (18.08.2015)` (được phân tích từ `T01-c002` đến `T01-c013`).
- Liên kết với sheet `Info` (`T01-c001`):
  - Tiêu đề báo cáo `Test Report-18/08/2015` tương ứng với phiên bản tài liệu `V01` tạo mới ngày `08/18/2015` trong bảng "QUÁ TRÌNH THAY ĐỔI" của sheet `Info`.

### sheet Test-Report-18.08.2015 phần 2/2
- Liên kết với phần 1/2 (`T01-c014`):
  - Dòng 19 (`Danh mục chức vụ`): Hoàn thiện các ô từ H19 đến O19 cho dòng 19 đã bắt đầu từ A19 đến G19 tại phần `T01-c014`.
  - Dòng 24: Các công thức `=SUM(F5:F22)`, `=SUM(L5:L22)`, `=SUM(M5:M22)`, `=SUM(N5:N22)`, `=SUM(O5:O22)` tính tổng gộp cho cả 18 module từ dòng 5 đến dòng 18 (ở phần `T01-c014`) và dòng 19 đến dòng 22 (ở phần này).
  - Bảng tổng hợp theo người thực hiện (dòng 62):
    - Ô H62 (`Đạt`): `=F5+F14` (tham chiếu ô F5 và F14 ở c014).
    - Ô D62 (`Hùng`): `=F8` (tham chiếu ô F8 ở c014).
    - Ô E62 (`Nghĩa`): `=F7+F10+F11+F12+F15+F18+F22` (tham chiếu F7, F10, F11, F12, F15, F18 ở c014 và F22 ở c015).
    - Ô F62 (`Vương`): `=F13` (tham chiếu ô F13 ở c014).
    - Ô G62 (`Tiệp`): `=F19+F20+F21` (tham chiếu F19, F20, F21 ở c015).
    - Ô C62 (`Châu`): Giá trị tĩnh `65.0` tương ứng tổng số lỗi các module của Châu (`F6 + F9 + F16 + F17 = 22 + 14 + 8 + 21 = 65.0` ở c014).
- Liên kết với sheet `DS Lỗi (18.08.2015)`:
  - Công thức cột D dòng 76 đến 79 (`=COUNTIF('DS Lỗi (18.08.2015)'!I:I, 'Test-Report-18.08.2015'!C[x])`) đếm trực tiếp theo cột I (`Phân loại bug`) của sheet `DS Lỗi (18.08.2015)` (được phân tích từ `T01-c002` đến `T01-c013`).
  - Tổng số 316.0 bug tại các bảng tổng hợp khớp với tổng số lượng bug phát hiện trong sheet `DS Lỗi (18.08.2015)`.
- Liên kết với sheet `Info` (`T01-c001`):
  - Khớp với ngày phát hành phiên bản `V01` (18/08/2015) của dự án.

### sheet Test-report-23.10.2015 phần 1/6
- Liên kết nội bộ sheet `Test-report-23.10.2015`:
  - Dòng 18 (`Danh mục nhóm đơn vị`): Các cột từ A18 đến H18 nằm ở phần 1/6 (`T01-c247`), các cột từ I18 đến O18 nằm ở đầu phần 2/6 (`T01-c248`).
  - Các phần tiếp theo từ phần 2/6 đến phần 6/6 (`T01-c248` đến `T01-c252`): Chứa các module còn lại của hệ thống, dòng tính tổng cộng (`=SUM(...)`), bảng tổng hợp bug theo lập trình viên, và các bảng chi tiết bug/validation list tương ứng.
- Liên kết với sheet `Info` (`T01-c001`):
  - Dòng 20 của sheet `Info` ghi nhận phiên bản `V10` ngày `2015-10-23 00:00:00`: "Bổ xung thêm Sheet DS Lỗi (23.10.2015) và Test-report-23.10.2015", Người thực hiện: Đỗ Thị Sim, Người xem xét: Mai Văn Hà.
- Liên kết với sheet `DS Lỗi (23.10.2015)`:
  - Cặp sheet đồng bộ báo cáo kiểm thử và danh sách lỗi chi tiết trong lần phát hành kiểm thử ngày 23/10/2015.
- Liên kết với các sheet báo cáo kiểm thử tuần trước:
  - Ô D1 ghi `Test Report-16/10/2015` cho thấy bảng báo cáo này kế thừa trực tiếp từ cấu trúc và dữ liệu của sheet `Test-report-16.10.2015`.
  - Cột D `Ngày release` ghi nhận ngày `2015-10-02 00:00:00` liên kết với mốc phát hành kiểm thử bản build ngày 02/10/2015 (phiên bản V07).

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- `GDT TECH`
- `Mã template:`
- `Phiên bản: <v0.2>`
- `Ngày ban hành: </2015>`
- `TEST REPORT`
- `Dự án: Nâng cấp phần mềm Quản lý Thi đua khen thưởng ngành Tài chính lên phiên bản 2.0`
- `Bộ phận: G2`
- `QUÁ TRÌNH THAY ĐỔI`
- `Ngày`
- `Phiên bản`
- `Tình trạng*`
- `Mô tả`
- `Người thực hiện`
- `Người xem xét`
- `Tạo mới` (kèm ký hiệu `A`)
- `Sửa đổi` (kèm ký hiệu `M`)
- `Xóa` (kèm ký hiệu `D`)
- `Bổ xung` (giữ nguyên chính tả tài liệu viết: "Bổ xung thêm Sheet DS Lỗi...")
- `PHÊ DUYỆT BAN HÀNH`
- `Đã ký`
- `Người phê duyệt`
- `Chức vụ`
- `DANH SÁCH LỖI `
- `Ngày thống kê`
- `Open`
- `Reslove` (nguyên văn tài liệu viết sai chính tả từ "Resolve")
- `Reopen`
- `Inprocess` (nguyên văn tài liệu viết liền "Inprocess")
- `Close`
- `Tổng số`
- `Bug ID`
- `Ngày tạo`
- `Mô tả lỗi`
- `Mô tả chi tiết/ Các bước tái hiện lỗi`
- `Mức độ nghiêm trọng`
- `Critical`
- `Major`
- `Medium`
- `Minor`
- `Ngày cập nhật`
- `Trạng thái`
- `Người được giao sửa lỗi`
- `Phân loại bug`
- `Giao diện`
- `Dữ liệu`
- `Chức năng`
- `Nghiệp vụ`
- `Ghi chú`
- `Kết quả mong muốn`
- `Bổ xung` (nguyên văn tài liệu dùng từ "Bổ xung" thay vì "Bổ sung")
- `Auto-complete`
- `cây danh mục đơn vị`
- `dropdownlist`
- `button`
- `STT`
- `Tên module`
- `Test Report-18/08/2015`
- `Ngày release`
- `Trạng thái thực hiện`
- `Kết quả`
- `Người thực hiện code`
- `Đạt `
- `Không đạt`
- `Chưa thực hiện`
- `Tổng số TC`
- `Tỷ lệ TC hoàn thành (Đạt+Không đạt)/Tổng số TC`
- `Tỷ lệ TC đạt`
- `Hệ thống`
- `Phát động phong trào thi đua`
- `Quản lý sáng kiến cán bộ`
- `Xét duyệt thi đua khen thưởng tập thể`
- `Đánh giá tổng kết thi đua theo năm`
- `Hình thức khen thưởng khác cá nhân`
- `Khen thưởng ngoài nghành`
- `Cập nhật thông tin khen thưởng cá nhân`
- `Cập nhật thông tin khen thưởng tập thể`
- `Quản lý người dùng`
- `Quản lý cán bộ`
- `Danh mục hình thức khen thưởng`
- `Danh mục nhóm đơn vị`
- `Danh mục đơn vị`
- `Phân loại sáng kiến`
- `Danh mục chức vụ`
- `Danh mục chức danh`
- `Quản lý văn bản quy phạm`
- `Quản lý hình ảnh nổi bật`
- `Bảng tổng hợp số bug theo mức độ nghiêm trọng`
- `Bảng tổng hợp số bug theo trạng thái bug`
- `Bảng tổng hợp bug open, reopen theo người thực hiện`
- `Bảng tổng hợp theo phân loại bug`
- `Bảng tổng hợp theo trạng thái và mức độ nghiêm trọng`
- `Resolve`
- `Châu`
- `Hùng`
- `Nghĩa`
- `Vương`
- `Tiệp`
- `Đạt`
- `Số lượng`
- `Tỷ lệ (%)`
- `Nguyên nhân`
- `Phương án khắc phục`
- `Intergration Process`
- `smoke test`
- `unit test`
- `srs`
- `dev`
- `Test Report-16/10/2015`
- `Normal` (xuất hiện trong danh sách dropdown validation: `Critical,Major,Normal,Minor`)
- `Open,Reslove,Reopen,Inprocess,Close` (danh sách trạng thái trong dropdown validation)
- `Tổ chức thực hiện phong trào`
- `Xét duyệt thi đua khen thưởng cá nhân`
- `Hình thức khen thưởng khác tập thể`
- `Khen thưởng ngoài nghành` (giữ nguyên lỗi chính tả gốc "nghành")
- `Nguyễn Hữu Đạt`
- `Nguyễn Văn Châu`
- `Phạm Nhân Nghĩa`
- `Nguyễn Lưu Hùng`
- `Vũ Văn Vương`

## 5. Chỗ chưa rõ, chưa kiểm chứng

### sheet Info phần 1/1
- Không xem được hình: Phần này không có ảnh đi kèm (`(không có ảnh)`).
- Ô F1 `Mã template:` để trống, chưa rõ mã quy định chuẩn của template này trong quy trình nội bộ (chưa kiểm chứng).
- Ô F2 `<v0.2>` và F3 `</2015>` có chứa dấu `<...>`, chưa kiểm chứng được đây là quy ước đặt tên phiên bản template hay là text gợi ý định dạng chưa hoàn tất.
- Bảng `PHÊ DUYỆT BAN HÀNH` (dòng 23-24) không có bản ghi nào, chưa rõ tài liệu đã từng được phê duyệt chính thức hay chưa (chưa kiểm chứng).
- Định dạng ngày tháng không đồng nhất giữa các dòng trong bảng Quá trình thay đổi: các dòng từ A11 đến A18 lưu định dạng text `MM/dd/yyyy`, trong khi dòng A19 và A20 lưu định dạng timestamp `yyyy-MM-dd HH:mm:ss` (chưa kiểm chứng nguyên nhân).

### sheet DS Lỗi (18.08.2015) phần 1/12
- Không xem được hình: Phần này không có ảnh đi kèm (`(không có ảnh)`).
- Lỗi logic công thức Excel tại bảng thống kê tổng hợp (các ô C5, D5, E5): Công thức tính `=COUNTIFS($I$11:$I$1000,$C4)` đang quét vùng `$I$11:$I$1000` (cột I là "Phân loại bug": Giao diện, Dữ liệu, Chức năng, Nghiệp vụ) để tìm giá trị `$C4` (`Reslove`), `$D4` (`Reopen`), `$E4` (`Close`). Lẽ ra công thức phải quét cột `$G$11:$G$1000` (cột G là "Trạng thái"). Do đó công thức này trong Excel sẽ luôn trả về 0 (chưa kiểm chứng xem đây là lỗi vô tình khi thiết lập template hay biểu mẫu chưa hoàn thiện).
- Ô B5 (`Open`) và F5 (`Tổng số`) chứa giá trị cố định `316.0` (hardcoded) chứ không phải công thức tự động đếm (chưa kiểm chứng).
- Cột F (`Ngày cập nhật`) và cột J (`Ghi chú`) để trống hoàn toàn trên tất cả 25 dòng bug của phần 1/12 (chưa kiểm chứng).
- Bản ghi cuối cùng của phần 1/12 tại dòng 35 (Bug ID `2255.0`) bị khuyết dữ liệu ở các cột từ F35 đến J35 (không có dữ liệu Trạng thái, Người được giao sửa lỗi, Phân loại bug) (chưa kiểm chứng đây là do lát cắt dữ liệu phần 1/12 hay ô trong Excel để trống).
- Lỗi cú pháp tiêu đề tại ô C29: Viết `[QLTĐ-212 Quản lý sáng kiến cán bộ >>...` thiếu dấu đóng ngoặc vuông `]` sau mã số `212` (nguyên văn tài liệu).

### sheet Test-Report-18.08.2015 phần 1/2
- Không xem được hình: Phần này không có ảnh đi kèm (`(không có ảnh)`).
- Không nhất quán về công thức tại cột E (Đạt): Ô E5 tại dòng 5 (Module 1) nhập số tĩnh `44.0`, trong khi tất cả các dòng còn lại từ dòng 6 đến dòng 19 đều sử dụng công thức trừ `=H[x] - (F[x]+G[x])`. Chưa kiểm chứng được nguyên nhân tại sao dòng 5 không dùng công thức chung.
- Dòng 19 (Module 15 `Danh mục chức vụ`): Dữ liệu bị cắt ngang ở cột G trong phần trích 1/2, các cột H đến O nằm ở phần 2/2 (`T01-c015`).
- Cột C không có dữ liệu riêng trong file trích: Chưa rõ do cột C để trống hay do ô B (Tên module) gộp sang cột C (Merge B:C) trên file Excel gốc (chưa kiểm chứng).
- Lỗi chính tả tiếng Việt: Ô B10 viết là `Khen thưởng ngoài nghành` (viết thừa chữ "h" trong từ "nghành"), ô E3 có khoảng trắng thừa cuối từ `Đạt ` (giữ nguyên chính xác theo nguyên văn tài liệu).

### sheet Test-Report-18.08.2015 phần 2/2
- Không xem được hình: Phần này không có ảnh đi kèm (`(không có ảnh)`).
- Số liệu không nhất quán về số lượng lỗi Minor ở Bảng tổng hợp trạng thái (dòng 86):
  - Ở Bảng 1 (dòng 34 - theo mức độ nghiêm trọng): Minor ghi `261.0`, tổng số là `316.0` (`1 + 5 + 49 + 261 = 316`).
  - Ở Bảng 5 (dòng 86 - theo trạng thái và mức độ nghiêm trọng): Ô G86 ghi Minor là `216.0`, tổng dòng Open là `1 + 5 + 49 + 216 = 271.0`, lệch 45 lỗi so với tổng số 316 lỗi Open ở Bảng 2 (dòng 47). Nhiều khả năng đây là lỗi nhập nhầm số liệu từ 261 thành 216 của người lập báo cáo (chưa kiểm chứng).
- Tính không nhất quán trong cách lập công thức:
  - Tại bảng theo người thực hiện (dòng 62): Riêng cột Châu (C62) điền số tĩnh `65.0`, trong khi tất cả các nhân sự khác đều dùng công thức cộng ô.
  - Các bảng tổng hợp 1, 2, 5 (dòng 34, 47, 86-89) đều điền số tĩnh (hardcoded) thay vì dùng công thức hàm SUM hoặc COUNTIFS tự động từ bảng chi tiết module hoặc sheet danh sách lỗi.
- Lỗi chính tả tiếng Anh: Ô J76 viết sai chính tả từ `Intergration Process` (thừa chữ "r" so với từ chuẩn `Integration Process`), giữ nguyên chính xác theo nguyên văn tài liệu.

### sheet Test-report-23.10.2015 phần 1/6
- Không xem được hình: Phần này không có ảnh đi kèm (`(không có ảnh)`).
- Không nhất quán về tiêu đề báo cáo: Sheet có tên là `Test-report-23.10.2015`, nhưng tiêu đề tại ô D1 lại ghi là `Test Report-16/10/2015`. Nhiều khả năng người lập báo cáo đã sao chép từ sheet tuần trước (16/10/2015) mà quên cập nhật ngày trên ô tiêu đề D1 (chưa kiểm chứng).
- Giá trị ngày release `2015-10-02 00:00:00` cố định tại cột D: Toàn bộ 15 module trong phần này đều ghi ngày release là `2015-10-02 00:00:00`, chưa rõ đây là bản build ngày 02/10/2015 được tiếp tục kiểm thử kéo dài qua các tuần hay người lập báo cáo chưa cập nhật ngày release mới cho các đợt kiểm thử tiếp theo (chưa kiểm chứng).
- Cột C không có dữ liệu: Trong danh sách ô có giá trị không xuất hiện cột C (nhảy từ B1 sang D1, B4 sang D4). Chưa kiểm chứng được cột C là cột trống bị ẩn, cột phụ hay bị gộp vào cột B.
- Lỗi chính tả nguyên văn trong tài liệu:
  - Tên module tại ô B12 ghi là `Khen thưởng ngoài nghành` (sai chính tả: "nghành" thay vì "ngành").
  - Dropdown validation list ghi nhận trong metadata có từ khóa `Reslove` (sai chính tả tiếng Anh: "Reslove" thay vì "Resolve").
- Cấu hình Dropdown validation chồng chéo: Metadata ghi nhận dải ô `G3:G4` có validation list `Open,Reslove,Reopen,Inprocess,Close`, tuy nhiên trên thực tế ô G3 là nhãn tiêu đề `"Chưa thực hiện"` và ô G4 là số lượng test case `0.0`. Chưa kiểm chứng được nguyên nhân thiết lập validation list lên các ô này (nhiều khả năng do áp dụng validation nhầm dải ô trên Excel).
