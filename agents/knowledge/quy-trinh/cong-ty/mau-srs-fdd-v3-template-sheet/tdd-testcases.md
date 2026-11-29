---
id: Design:cong-ty-mau-srs-fdd-v3-tdd-testcases
kind: Design
title: Sheet TDD_TestCases trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet TDD_TestCases srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet TDD_TestCases của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet TDD_TestCases

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet TDD_TestCases phần 1/1
- Cấu trúc quản lý kịch bản kiểm thử gắn kết với Issue: Kịch bản kiểm thử được phân cấp từ mã vấn đề nghiệp vụ (`ID issues`) sang các kịch bản kiểm thử nghiệm thu chi tiết (`ID testcase`), một issue có thể có nhiều testcase con — "ID issues", "ID testcase", "1.0 / UAT_1", "2.0 / UAT_2.1, UAT_2.2, UAT_2.3" — (sheet TDD_TestCases, ô A1:B5).
- Tiêu chuẩn mô tả các bước thực hiện kịch bản: Mỗi kịch bản kiểm thử bắt buộc phải liệt kê các bước thao tác tuần tự theo số thứ tự (1, 2, 3...) bắt đầu từ điều kiện tiên quyết (truy cập link, đăng nhập thành công) đến thao tác kiểm tra — "1. Truy cập... 2. Đăng nhập... 3. Kiểm tra..." — (sheet TDD_TestCases, ô E2, E3, E4, E5).
- Tiêu chuẩn kết quả kỳ vọng (Expected Results): Kết quả mong muốn phải nêu rõ đối tượng hiển thị, trạng thái giao diện (như hiển thị text, pop-up) và quyền thao tác — "Tại phần avatar tài khoản: Hệ thống chuyển thành pop-up", "Hệ thống hiển thị phần Thông tin tài khoản và danh sách "Đơn vị quản lý" / Chỉ cho phép xem thông tin" — (sheet TDD_TestCases, ô F4, F5).
- Chuẩn hóa trạng thái kiểm thử (Test Status Validation): Trạng thái test được cố định thông qua danh sách dropdown validation gồm đúng 3 giá trị: `Pass`, `Fail`, `Not run` — (sheet TDD_TestCases, dropdown G1:G5).
- Theo dõi trạng thái khắc phục của lập trình viên: Cột `Trạng thái dev xử lý` ghi nhận tiến độ lập trình viên giải quyết issue/testcase (giá trị thực tế: `Đã xong`) — (sheet TDD_TestCases, ô H1:H3).
- Ghi nhận và theo dõi xác nhận thay đổi (Change Confirmation): Khi nghiệp vụ hoặc thiết kế giao diện có sự thống nhất/thay đổi lại (confirm), phải ghi chú rõ nội dung thay đổi tại cột `Ghi chú` và tạo các testcase con tương ứng để kiểm tra sự thay đổi đó — "Đã confirm lại chỗ này, thay đổi thành Thông tin tài khoản, Đổi mật khẩu. Trong thông tin tài khoản thì hiển thị "Đơn vị quản lý"" — (sheet TDD_TestCases, ô I3, B4:F5).
- Tiêu chuẩn bảo mật/phân quyền hiển thị đơn vị quản lý: Khi xem danh sách "Đơn vị quản lý" trong màn hình Thông tin tài khoản, hệ thống chỉ cho phép xem thông tin (chế độ Read-only), không cho phép chỉnh sửa — "Chỉ cho phép xem thông tin" — (sheet TDD_TestCases, ô F5).

## Biểu mẫu, cột, trường, ID

### sheet TDD_TestCases phần 1/1
- **Tên biểu mẫu**: Bảng kiểm thử kịch bản UAT / TDD (`TDD_TestCases`).
- **Phân loại cột và kiểu nhập liệu**:
  + `ID issues` (Cột A): Cột ô nhập (dữ liệu số/text), dùng để nhóm các testcase theo mã Issue. Ví dụ: `1.0`, `2.0`.
  + `ID testcase` (Cột B): Cột ô nhập (dữ liệu text), mã định danh kịch bản kiểm thử cấp UAT. Cú pháp: `UAT_<mã issue>.<thứ tự testcase>`. Ví dụ: `UAT_1`, `UAT_2.1`, `UAT_2.2`, `UAT_2.3`.
  + `Name` (Cột C): Cột ô nhập (dữ liệu text), tên/tiêu đề ngắn gọn mô tả mục tiêu kiểm thử. Ví dụ: "Kiểm tra logo đầu trang web của phần mềm kho", "Kiểm tra phần avatar tài khoản chuyển thành pop-up".
  + `Summary` (Cột D): Cột ô nhập (dữ liệu text), tóm tắt kịch bản. Trong mẫu thực tế đang để trống.
  + `Step` (Cột E): Cột ô nhập (dữ liệu text nhiều dòng có ký tự xuống dòng `\n`), ghi các bước thực hiện kiểm thử theo số thứ tự.
  + `Expected results` (Cột F): Cột ô nhập (dữ liệu text), ghi nhận kết quả hiển thị hoặc hành vi mong đợi của hệ thống.
  + `Trạng thái test` (Cột G): Cột chọn từ danh sách thả xuống (**Dropdown/Validation list**), phạm vi áp dụng `G1:G5`. Danh sách giá trị hợp lệ: `Pass`, `Fail`, `Not run`. Giá trị thực tế trong mẫu: `Pass`, `Fail`.
  + `Trạng thái dev xử lý` (Cột H): Cột ô nhập (dữ liệu text), trạng thái tiến độ xử lý của developer. Giá trị thực tế: `Đã xong`.
  + `Ghi chú` (Cột I): Cột ô nhập (dữ liệu text), ghi lại lưu ý hoặc nội dung xác nhận thay đổi yêu cầu.
- **Cột công thức**: Không có công thức tính toán trong vùng dữ liệu này.
- **Ô gộp**: Có 3 ô gộp trong sheet (nhiều khả năng là ô `A3:A5` gộp chung mã `2.0` cho 3 testcase con UAT_2.1, UAT_2.2, UAT_2.3).

## Liên kết

### sheet TDD_TestCases phần 1/1
- Cột `ID issues` (cột A: `1.0`, `2.0`) là mã định danh nhóm ca kiểm thử trong sheet, liên kết một-nhiều với các kịch bản chi tiết (UAT_1, UAT_2.1, UAT_2.2, UAT_2.3).
- `ID testcase` (cột B: `UAT_1`, `UAT_2.1`, `UAT_2.2`, `UAT_2.3`): Liên kết 1-nhiều với `ID issues`, trỏ tới các ca kiểm thử chấp nhận người dùng (User Acceptance Test).
- Hyperlink nội bộ: Không có hyperlink liên kết sheet nội bộ trong file Excel.

## Chỗ chưa rõ

### sheet TDD_TestCases phần 1/1
- Không có hình ảnh nào đi kèm trong phần này (không có hình cần mở xem).
- Ô `A4`, `A5`, `H4`, `H5`, `I4`, `I5` để trống trong dữ liệu nguồn; tọa độ chính xác của 3 ô gộp không được nêu rõ trong metadata (suy đoán là gộp `A3:A5` cho nhóm Issue 2.0 — chưa kiểm chứng).
- Ô `F2` chứa ký tự giữ chỗ `Hiển thị ...... và chữ "......"`, chưa được cập nhật nội dung thực tế cụ thể của logo và chữ.
- Cột `D` (`Summary`) để trống toàn bộ, chưa rõ định dạng quy chuẩn tóm tắt nếu sử dụng cột này.
