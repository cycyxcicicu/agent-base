---
id: Design:cong-ty-mau-srs-word
kind: Design
title: Mẫu tài liệu SRS dạng Word của công ty
owner_role: ba
keywords: srs word template đặc tả yêu cầu mục lục
summary: Các mục và nội dung yêu cầu của mẫu SRS Word.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---

# Mẫu tài liệu SRS dạng Word của công ty

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/T02/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: SRS-He thong quan ly.docx

## 1. Quy tắc, quy trình, tiêu chuẩn

### SRS-He thong quan ly.docx phần 1
- Cấu trúc chuẩn của tài liệu SRS hệ thống: Tài liệu tuân thủ chuẩn đặc tả IEEE gồm 5 phần lớn: 1. Introduction, 2. Overall Description, 3. Functional Requirements, 4. Nonfunctional Requirements, 5. Other Requirements — "1. Introduction... 2. Overall Description... 3. Functional Requirements... 4. Nonfunctional Requirements... 5. Other Requirements" — (Mục lục, tr. 1)
- Danh mục 8 nhóm quy trình/chức năng nghiệp vụ cần xây dựng: Hệ thống bao gồm 8 nhóm quy trình/chức năng chính: Khảo sát thị trường, Xây dựng chương trình đào tạo, Quản lý thư viện tài liệu, Marketing quảng bá khóa học, Chăm sóc khách hàng, Mở lớp học, Quản lý lớp học, Quản lý chi phí lớp học — "Các nhóm quy trình/ chức năng cần xây dựng như sau: - Khảo sát thị trường - Xây dựng chương trình đào tạo - Quản lý thư viện tài liệu - Marketing quảng bá khóa học - Chăm sóc khách hàng - Mở lớp học - Quản lý lớp học - Quản lý chi phí lớp học" — (Mục 1.3.1, tr. 1)
- Lịch sử sửa đổi tài liệu (Revision History): Bắt buộc ghi nhận thông tin `Name`, `Date`, `Changes`, `Version` khi tài liệu được cập nhật — (Bảng Revision History, tr. 1)

### SRS-He thong quan ly.docx phần 2
- Quy tắc tích hợp và đồng bộ từ Active Directory (AD): AD có quyền thực hiện 5 hành động đồng bộ sang hệ thống đào tạo gồm: đăng ký tài khoản mới, thay đổi thông tin tài khoản, xóa tài khoản, đổi mật khẩu tài khoản và yêu cầu tìm kiếm thông tin tài khoản chi tiết từ server hệ thống quản lý trung tâm anh văn — "Chức năng cho phép hệ thống AD đăng ký tài khoản mới, thay đổi thông tin tài khoản, xóa tài khoản, đổi mật khẩu tài khoản đồng thời cho phép AD yêu cầu tìm kiếm thông tin tài khoản chi tiết từ server hệ thống quản lý trung tâm anh văn." — (Mục 2.4.2, tr. 3)
- Quy trình Service Đăng ký tài khoản: AD gửi yêu cầu đăng ký tài khoản mới và yêu cầu xác nhận thông tin tài khoản mới trên server hệ thống quản lý trung tâm — "Chức năng cho phép AD đăng ký tài khoản mới và gửi yêu cầu xác nhận thông tin tài khoản mới trên server hệ thống quản lý trung tâm." — (Mục 2.4.2.1, tr. 3)
- Tiêu chuẩn Endpoint API: Pathname `/quanlyhocvien/themmoihocvien`, phương thức POST — "PATHNAME: /quanlyhocvien/themmoihocvien, Method: POST" — (Mục 2.4.2.1, tr. 3)
- Quy tắc tính bắt buộc của trường dữ liệu (Mandatory): Các trường bắt buộc gồm `tenhocvien`, `ngaysinh`, `email`, `sodienthoai`, `khoahoc` (đánh dấu "O"); các trường không bắt buộc gồm `gioitinh`, `diachi` — (Bảng REQUEST PARAM, tr. 3)
- Định dạng dữ liệu: Định dạng dữ liệu phản hồi là JSON — "FORMAT: JSON" — (Bảng RESPONSE FIELD, tr. 3)
- Tiêu chuẩn phản hồi lỗi khi đăng ký trùng: Khi thông tin học viên đã tồn tại và đã đăng ký khóa học, hệ thống trả về kết quả thất bại với `status: fail` và thông báo `"học viên đã tồn tại và đã đăng kí khóa học trên "` — (Mục RESPONSE SAMPLE, tr. 3)

### SRS-He thong quan ly.docx phần 3
- Quy tắc Service Cập nhập thông tin tài khoản: Cho phép AD cập nhập thông tin tài khoản trên Server Hệ thống quản lý và hệ thống quản lý trả lại kết quả tài khoản đã cập nhập tại AD — "Chức năng cho phép AD cập nhập thông tin tài khoản trên Server Hệ thống quản lý và hệ thống quản lý sẽ trả lại kết quả tài khoản đã cập nhập tại AD." — (Mục 2.4.2.2, tr. 9)
- Quy tắc Service Đổi mật khẩu tài khoản: Cho phép người dùng đổi mật khẩu tài khoản đăng nhập trên Server Hệ thống quản lý và hệ thống quản lý trả lại kết quả tài khoản đã cập nhập tại AD — "Chức năng cho phép người dùng đổi mật khẩu tài khoản đăng nhập trên Server Hệ thống quản lý và hệ thống quản lý sẽ trả lại kết quả tài khoản đã cập nhập tại AD." — (Mục 2.4.2.3, tr. 10)
- Quy tắc Service Xóa tài khoản: Cho phép AD xóa tài khoản trên Server Hệ thống quản lý — "Chức năng cho phép AD xóa tài khoản trên Server Hệ thống quản lý" — (Mục 2.4.2.4, tr. 12)
- Tiêu chuẩn Endpoint API Xóa tài khoản: Pathname `/quanlyhocvien/xoahocvien`, phương thức DELETE — "PATHNAME: /quanlyhocvien/xoahocvien, Method: DELETE" — (Mục 2.4.2.4, tr. 12)
- Tiêu chuẩn tham số đầu vào xóa tài khoản: Khóa nhận diện cần xóa là tham số `mahocvien` với giá trị mẫu `"1"` — "1 | mahocvien | ... | '1'" — (Bảng REQUEST PARAM, tr. 12)
- Tiêu chuẩn định dạng dữ liệu phản hồi: Định dạng JSON — "FORMAT: JSON" — (Bảng RESPONSE FIELD, tr. 12)
- Tiêu chuẩn phản hồi khi xóa thành công: Hệ thống phản hồi trạng thái `status: pass` kèm thông điệp `"Xóa thành công"` — "status: pass, Xóa thành công" — (Mục RESPONSE SAMPLE, tr. 12)
- Quy tắc Service Tìm kiếm nhanh tài khoản: Cho phép hệ thống AD tìm kiếm nhanh tài khoản qua Server Hệ thống quản lý trung tâm anh văn — "Chức năng cho phép hệ thống AD tìm kiếm nhanh tài khoản qua Server Hệ thống quản lý trung tâm anh văn" — (Mục 2.4.2.5, tr. 16)

### SRS-He thong quan ly.docx phần 4
- Quy tắc Service tìm kiếm chi tiết từ AD: Cho phép hệ thống AD tìm kiếm tài khoản theo các thông tin chi tiết qua hệ thống quản lý — "Chức năng cho phép hệ thống AD tìm kiếm tài khoản theo các thông tin chi tiết qua Sưe Quản lý trung tâm anh văn." — (Mục 2.4.2.6, tr. 18)
- Quy tắc Service Cập nhật thông tin tài khoản sang AD: Cho phép hệ thống quản lý trung tâm tiếng anh cập nhật thông tin tài khoản qua hệ thống AD — "Chức năng cho phép hệ thống quản lý trung tâm tiếng anh cập nhật thông tin tài khoản qua hệ thống AD" — (Mục 2.4.3.1, tr. 21)
- Quy tắc Service Đổi mật khẩu tài khoản sang AD: Cho phép hệ thống ECMS đổi mật khẩu tài khoản qua hệ thống AD — "Chức năng cho phép hệ thống ECMS đổi mật khẩu tài khoản qua hệ thống AD" — (Mục 2.4.3.2, tr. 24)
- Quy tắc Service Xóa tài khoản sang AD: Cho phép hệ thống quản lý trung tâm anh văn xóa tài khoản qua hệ thống AD — "Chức năng cho phép hệ thống quản lý trung tâm anh văn xóa tài khoản qua hệ thống AD" — (Mục 2.4.3.3, tr. 26)
- Quy tắc Service Tìm kiếm nhanh tài khoản sang AD: Cho phép hệ thống ESMC tìm kiếm nhanh tài khoản qua Server AD — "Chức năng cho phép hệ thống ESMC tìm kiếm nhanh tài khoản qua Server AD" — (Mục 2.4.3.4, tr. 28)
- Quy tắc Service Tìm kiếm chi tiết tài khoản sang AD: Cho phép hệ thống quản lý trung tâm tiếng anh tìm kiếm tài khoản theo thông tin chi tiết qua hệ thống AD — "Chức năng cho phép hệ thống quản lý trung tâm tiếng anh tìm kiếm tài khoản theo thông tin chi tiết qua hệ thống AD" — (Mục 2.4.3.5, tr. 31)
- Quy tắc phân quyền quản lý học viên: Người dùng được phân quyền truy cập quản lý học viên bằng cách xem danh sách, xem chi tiết, chỉnh sửa, xóa, tạo mới và xếp lớp cho học viên — "Người dùng được phần quyền truy cập quản lý học viên bằng cách xem được danh sách học viên, thông tin chi tiết học viên đồng thời có thể chỉnh sửa, xóa thông tin học viên, tạo thông tin mới và xếp lớp cho học viên" — (Mục Quản lý học viên, tr. 1)
- Tiêu chuẩn phạm vi dữ liệu chi tiết học viên: Bao gồm thông tin cá nhân cơ bản; danh sách khóa học, lớp học đã và đang học; trạng thái học tập và bảo lưu; đánh giá hai chiều giữa học viên và giảng viên/trợ giảng đối với các lớp đang học — "Trong chức năng xem thông tin chi tiết học viên, ngoài những thông tin cá nhân cơ bản của học viên, người dùng còn có thể xem được danh sách khóa học, lớp học đã và đang học của học viên, trạng thái học tập và bảo lưu của học viên. Đối với những lớp học đang theo học, người dùng có thể xem được đánh giá của giảng viên/trợ giảng về học viên hoặc đánh giá của học viên về giảng viên/trợ giảng." — (Mục Quản lý học viên, tr. 1)
- Tiêu chuẩn Usecase Xem danh sách học viên (Mã B.1):
  - Tác nhân chính (Main Actor): Nhân viên phòng Đào tạo, Nhân viên Chăm sóc khách hàng, Nhân viên Hỗ trợ đào tạo — "Tác nhân chính (Main Actor): 1. Nhân viên phòng Đào tạo, 2. Nhân viên Chăm sóc khách hàng, 3. Nhân viên Hỗ trợ đào tạo" — (Mục 3.2.1.2, tr. 1)
  - Phân loại: B; Độ phức tạp: TB — "Phân loại: B | Độ phức tạp: TB" — (Mục 3.2.1.2, tr. 1)
- Quy trình tương tác Usecase Xem danh sách học viên:
  1. Truy cập: Người dùng chọn mục quản lý học viên từ trang chủ -> Hệ thống gửi lệnh truy cập và hiển thị danh sách.
  2. Chọn chế độ tìm kiếm: Người dùng chọn tìm kiếm nhanh hoặc tìm kiếm nâng cao -> Hệ thống hiển thị form tương ứng.
  3. Thực thi tìm kiếm: Người dùng nhập thông tin và nhấn "tìm kiếm" -> Hệ thống kiểm tra dữ liệu, truy vấn điều kiện, khởi tạo trang kết quả.
  4. Đổi số bản ghi trên trang: Người dùng đổi số bản ghi hiển thị -> Hệ thống kiểm tra dữ liệu, phân trang lại và hiển thị lại.
  5. Chuyển trang: Người dùng nhấp chuyển trang (đầu, cuối, sau, trước, hoặc chỉ định trang n) -> Hệ thống kiểm tra dữ liệu, phân trang lại và hiển thị lại — (Mục 3.2.1.2, tr. 1–2)
- Quy tắc chuyển đổi giao diện tìm kiếm: Nhấn nút mở tìm kiếm nâng cao (image14) sẽ ẩn form tìm kiếm nhanh và hiển thị form tìm kiếm nâng cao; nhấn nút đóng (image10) sẽ ẩn form tìm kiếm nâng cao và hiển thị lại form tìm kiếm nhanh — "Khi người dùng nhấp chuột vào nút image14, hệ thống sẽ ẩn đi form Tìm kiếm nhanh, thay vào vùng của form tìm kiếm nhanh là form Tìm kiếm nâng cao... Khi người dùng nhấp chuột vào nút image10, sẽ ẩn đi form tìm kiếm nâng cao và hiển thị lại form tìm kiếm nhanh." — (Mục Giao diện minh họa, tr. 4–5)
- Quy tắc chế độ xóa học viên: Hệ thống cho phép xóa ở 2 chế độ: Xoá một dòng và Xoá nhiều dòng — "cụ thể, hệ thống cho phép xoá ở hai chế độ: - Xoá một dòng - Xoá nhiều dòng." — (Mục Giao diện minh họa, tr. 4)
- Quy tắc ràng buộc dữ liệu địa lý: Có ràng buộc dữ liệu phụ thuộc giữa Tỉnh/ Thành phố với Quận/ Huyện và Xã/ Phường — "Ràng buộc dữ liệu giữa các thông tin: Tỉnh/ Thành phố với Quận/ Huyện và Xã/ Phường: …" — (Mục Giao diện minh họa, tr. 5)

### SRS-He thong quan ly.docx phần 5
- Quy trình xem thông tin chi tiết học viên: Từ trang danh sách học viên đã tìm kiếm, người dùng chọn học viên cần thao tác; hệ thống cho phép xem thông tin cá nhân, lịch sử khóa học/lớp học, điểm danh, đánh giá, kết quả kiểm tra, học phí, bảo lưu qua các tab chuyên biệt — "Người dùng đang đứng ở trang danh sách học viên, đã thực hiện tìm kiếm. Người dùng chỉ cẩn chọn học viên muốn thao tác" — (Phần 3, tr. 6–7).
- Quy trình hiển thị các tab chi tiết học viên:
  - Tab khóa học/lớp học đã học: Nhấn vào tab -> Hệ thống hiển thị danh sách các khóa học/lớp học học viên đã học — "Hệ thống hiển thị danh sách các khoá học/ lớp học mà học viên đã học" — (Phần 3, tr. 7).
  - Tab lớp học hiện tại: Nhấn vào tab -> Hệ thống hiển thị thông tin lớp hiện tại đang học, chi tiết từng buổi học, trạng thái điểm danh, đánh giá của giáo viên/trợ giảng về học viên và đánh giá của học viên về giáo viên/trợ giảng trong buổi học — "Hệ thống hiển thị thông tin lớp học hiện tại đang theo học : chi tiết các buổi học , có điểm danh hay không, đánh giá của giáo viên và trợ giảng về học viên trong buổi học đó , đánh giá của học viên về giáo viên/ trợ giảng trong buổi học đó" — (Phần 3, tr. 7).
  - Tab chăm sóc khách hàng và kiểm tra: Nhấn vào tab -> Hệ thống hiển thị danh sách thông tin chăm sóc khách hàng và kết quả làm bài kiểm tra — "Hệ thống hiển thị danh sách thông tin chăm sóc khách hàng, kết quả làm. bài kiểm tra" — (Phần 3, tr. 7).
  - Tab học phí: Nhấn vào tab -> Hệ thống hiển thị danh sách các lần đóng học phí của học viên — "Hệ thống hiển thị danh sách các lần đóng học phí của học viên" — (Phần 3, tr. 7).
- Tiêu chuẩn phân loại và độ phức tạp:
  - Xem thông tin chi tiết học viên (B.1.1): Phân loại B, Độ phức tạp TB (Trung bình) — (Phần 3, tr. 7).
  - Chỉnh sửa thông tin học viên (B.1.2): Phân loại B, Độ phức tạp ĐG (Đơn giản) — (Phần 3, tr. 11).
  - Xem danh sách lớp học (G.1): Phân loại B, Độ phức tạp TB (Trung bình) — (Phần 3, tr. 18).
- Quy trình chỉnh sửa thông tin học viên:
  - Bước 1: Người dùng nhấn nút "sửa" trên bản ghi dữ liệu cần chỉnh sửa — "Người dùng nhấn nút "sửa" trên bản ghi/ dữ liệu cần chỉnh sửa thông tin" — (Phần 3, tr. 11).
  - Bước 2: Hệ thống kiểm tra dữ liệu nhập có hợp lệ hay không — "Hệ thống kiểm tra dữ liệu người dùng nhâp vào có hợp lệ hay không" — (Phần 3, tr. 11).
  - Bước 3: Hệ thống truy vấn CSDL tương ứng dữ liệu nhập và hiển thị trang hiệu chỉnh — "Hệ thống truy vấn thông tin từ CSDL, tương úng với dữ liệu nhập vào... Hệ thống hiển thị trang hiệu chỉnh thông tin" — (Phần 3, tr. 11).
  - Bước 4: Người dùng nhập thông tin thay đổi và bấm lưu — "Người dùng nhập thông tin cần thay đổi, chọn lưu thông tin đã chỉnh sửa" — (Phần 3, tr. 11).
  - Bước 5: Hệ thống yêu cầu xác nhận thao tác lưu — "Hệ thống yêu cầu người dùng xác nhận thao tác lưu" — (Phần 3, tr. 11).
  - Bước 6: Người dùng xác nhận lưu -> Hệ thống cập nhật CSDL, thông báo kết quả và cập nhật lại trang danh sách — "Người dùng xác nhận thao tác lưu... Hệ thống cập nhâp thông tin vào CSDL... Hệ thống thông báo kết quả cập nhật và cập nhật lại trang hiển thị danh sách" — (Phần 3, tr. 11).
- Tiêu chuẩn phân quyền Quản lý lớp học: Người dùng được phân quyền truy cập quản lý lớp học xem được danh sách lớp học, xem chi tiết, chỉnh sửa, xóa, tạo mới và xem đánh giá lớp học — "Người dùng được phần quyền truy cập quản lý lớp học bằng cách xem được danh sách lớp học, thông tin chi tiết lớp học đồng thời có thể chỉnh sửa, xóa thông tin, tạo thông tin mới và xem được đánh giá của lớp học" — (Phần 3, tr. 18).
- Quy trình xem và tìm kiếm danh sách lớp học:
  - Truy cập: Vào trang chủ -> chọn Quản lý lớp học -> Hệ thống gửi lệnh truy cập và trả danh sách — (Phần 3, tr. 18).
  - Chọn chế độ tìm kiếm: Chọn tìm kiếm nhanh hoặc tìm kiếm nâng cao -> Hệ thống hiển thị form tương ứng — (Phần 3, tr. 19).
  - Thực hiện tìm kiếm: Nhập thông tin tìm kiếm -> nhấn "tìm kiếm" -> Hệ thống kiểm tra dữ liệu nhập -> truy vấn CSDL -> khởi tạo trang kết quả — (Phần 3, tr. 19).
  - Đổi số bản ghi trên trang: Người dùng thay đổi số bản ghi/trang -> Hệ thống kiểm tra dữ liệu nhập -> phân trang lại và hiển thị lại trang danh sách — (Phần 3, tr. 19).
  - Chuyển trang: Nhấp chuyển trang (trang đầu tiên, trang cuối cùng, trang sau, trang trước đó hoặc chỉ định trang muốn hiển thị) -> Hệ thống kiểm tra dữ liệu -> phân trang lại và hiển thị lại trang danh sách — (Phần 3, tr. 20).

### SRS-He thong quan ly.docx phần 6
- Quy trình tìm kiếm nhanh danh sách lớp học: Người dùng nhập từ khóa tìm kiếm vào ô tìm kiếm nhanh, sau đó nhấn nút tìm kiếm (`image16.png`) — "Tìm kiếm nhanh: người dùng nhập từ khóa tìm kiếm, sau đó nhấn nút..." — (Phần 3, tr. 23).
- Cơ chế chuyển đổi form tìm kiếm nâng cao: Khi người dùng nhấp chuột vào nút chuyển đổi (`image14.png`), hệ thống sẽ ẩn form Tìm kiếm nhanh và thay vào đó là form Tìm kiếm nâng cao tại cùng vùng hiển thị — "Khi người dùng nhấp chuột vào nút... hệ thống sẽ ẩn đi form Tìm kiếm nhanh, thay vào vùng của form tìm kiếm nhanh là form Tìm kiếm nâng cao" — (Phần 3, tr. 23–24).
- Tiêu chuẩn điều khiển phân trang hiển thị danh sách:
  - Thiết lập số dòng/trang: Nhập số lượng dòng vào ô nhập (`image15.png`), danh sách sẽ hiển thị số dòng tương ứng trên một trang — (Phần 3, tr. 23).
  - Nhảy trực tiếp tới trang n: Nhập số thứ tự trang muốn hiển thị vào ô nhập (`image5.png`) — (Phần 3, tr. 23).
  - Điều hướng trang: Nhấn nút Về trang trước (`image13.png`), Về trang đầu (`image2.png`), Sang trang tiếp theo (`image17.png`), Tới trang cuối cùng (`image19.png`) — (Phần 3, tr. 23).
- Chức năng xuất và in ấn danh sách: Hệ thống cung cấp nút Download (`image4.png`) để tải dữ liệu danh sách lớp học và nút In (`image1.png`) để mở giao diện in ấn (`image21.png`) — (Phần 3, tr. 23, 25).
- Chức năng thêm mới lớp học: Nút “Add New" cho phép thêm dữ liệu mới, liên kết tới màn hình Giao diện thêm mới lớp học (`image51.png`) — (Phần 3, tr. 23, 26).
- Quy trình xóa lớp học và xác nhận:
  - Chế độ xóa một dòng: Nhấn button xóa tại hàng tương ứng trên danh sách — "nhấn các button xoá tại hàng danh sách" — (Phần 3, tr. 23, 26).
  - Chế độ xóa nhiều dòng: Đánh dấu tick vào checkbox ở cột đầu tiên của các lớp cần xóa, sau đó nhấn nút "Delete" ở góc phải màn hình (`image35.png`) — "hoặc đánh dấu tick vô cột đầu tiên để chọn lựa nhiều lớp cần xoá rồi nhấn nút delete góc phải màn hình" — (Phần 3, tr. 23, 26).
  - Quy tắc xác nhận xóa: Khi thao tác xóa được kích hoạt, hệ thống luôn hiển thị popup xác nhận hỏi người dùng có chắc chắn muốn xóa hay không; người dùng nhấn “đồng ý” để thực hiện xóa hoặc nhấn “huỷ” để quay lại màn hình danh sách (`image40.png`) — "Khi đó hiện ra popup xác nhận người dùng có chắc chắn muốn xoá đi không, nếu có thì nhấn “đồng ý”, để trở lại nhấn “huỷ”" — (Phần 3, tr. 26).
- Quy trình xem chi tiết lớp học: Người dùng nhấn trực tiếp vào ID của từng lớp học trên danh sách, hệ thống mở màn hình chi tiết hiển thị các tab thông tin khác nhau liên quan đến lớp học (`image33.png`, `image20.png`, `image8.png`, `image3.png`) — "Để xem chi tiết lớp học, người dùng nhấn vào ID của từng lớp học, khi đó hiện lên các tab thông tin khác nhau liên quan đến lớp học" — (Phần 3, tr. 27).

## 2. Biểu mẫu, cột, trường, ID

### SRS-He thong quan ly.docx phần 1
- Bảng lịch sử sửa đổi tài liệu (Revision History):
  - Cột `Name`: Người sửa đổi / tác giả
  - Cột `Date`: Ngày chỉnh sửa
  - Cột `Changes`: Nội dung thay đổi
  - Cột `Version`: Phiên bản tài liệu
- Hệ thống định danh/mục số trong tài liệu (ID cấu trúc):
  - 1, 1.1, 1.2, 1.3, 1.3.1, 1.3.2, 1.3.3, 1.3.4, 1.3.5, 1.3.6, 1.3.7, 1.3.8, 1.3.9, 1.4
  - 2, 2.1, 2.2, 2.3, 2.4, 2.4.1, 2.4.2 (+2.4.2.1, 2.4.2.2, 2.4.2.3, 2.4.2.4, 2.4.2.5, 2.4.2.6), 2.4.3 (2.4.3.1, 2.4.3.2, 2.4.3.3, 2.4.3.4, 2.4.3.5), 2.5
  - 3, 3.1, 3.2 (3.2.1 đến 3.2.10), 3.3, 3.4, 3.5, 3.6 (3.6.1)
  - 4, 4.1, 4.2, 4.3, 4.4
  - 5

### SRS-He thong quan ly.docx phần 2
- Bảng tham số đầu vào API (REQUEST PARAM):
  - `PATHNAME`: `/quanlyhocvien/themmoihocvien`
  - `Method`: `POST`
  - Các cột: `No`, `Param`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`
  - Dòng 1: No: 1, Param: `tenhocvien`, Type: `string`, Duplicate: (trống), Mandatory: `O`, Sample value: `"Nguyễn Văn An"`, Description: (trống), Remark: (trống)
  - Dòng 2: No: 2, Param: `gioitinh`, Type: (trống), Duplicate: (trống), Mandatory: (trống), Sample value: `"nam"`, Description: (trống), Remark: (trống)
  - Dòng 3: No: 3, Param: `ngaysinh`, Type: `date`, Duplicate: (trống), Mandatory: `O`, Sample value: `"2022/4/5"`, Description: (trống), Remark: (trống)
  - Dòng 4: No: 4, Param: `diachi`, Type: `string`, Duplicate: (trống), Mandatory: (trống), Sample value: `"Hoàng Mai, Hà Nội"`, Description: (trống), Remark: (trống)
  - Dòng 5: No: 5, Param: `email`, Type: `string`, Duplicate: (trống), Mandatory: `O`, Sample value: `annv@gmail.com`, Description: (trống), Remark: (trống)
  - Dòng 6: No: 6, Param: `sodienthoai`, Type: `number`, Duplicate: (trống), Mandatory: `O`, Sample value: `"0967546877"`, Description: (trống), Remark: (trống)
  - Dòng 7: No: 7, Param: `khoahoc`, Type: `string`, Duplicate: (trống), Mandatory: `O`, Sample value: `"TOEIC Beginner"`, Description: (trống), Remark: (trống)
- Bảng trường dữ liệu phản hồi (RESPONSE FIELD):
  - Định dạng: `JSON`
  - Các cột: `No`, `Item New`, `Item (older)`, `Type`, `Duplicate`, `Mandatory`, `Sample value`
  - Dòng 1 đến 10: hoàn toàn để trống.
- Cấu trúc mẫu phản hồi (RESPONSE SAMPLE):
  - `status`: fail
  - Message: `"học viên đã tồn tại và đã đăng kí khóa học trên "`
- Các mã mục phân cấp:
  - 1.3.5, 1.3.6, 1.3.7, 1.3.8, 1.3.9
  - 1.4
  - 2, 2.1, 2.2, 2.3, 2.4, 2.4.1, 2.4.2, +2.4.2.1

### SRS-He thong quan ly.docx phần 3
- Bảng tham số đầu vào API Xóa tài khoản (REQUEST PARAM):
  - `PATHNAME`: `/quanlyhocvien/xoahocvien`
  - `Method`: `DELETE`
  - Các cột: `No`, `Param`, `Param (older)`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`
  - Dòng 1: No: 1, Param: `mahocvien`, Sample value: `"1"`, các cột `Param (older)`, `Type`, `Duplicate`, `Mandatory`, `Description`, `Remark` để trống.
  - Các dòng 2, 3, 4: để trống.
- Bảng trường dữ liệu phản hồi Xóa tài khoản (RESPONSE FIELD):
  - Định dạng (`FORMAT`): `JSON`
  - Các cột: `No`, `Item New`, `Item (older)`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`
  - Gồm 11 dòng dữ liệu hoàn toàn để trống.
- Cấu trúc mẫu phản hồi Xóa tài khoản (RESPONSE SAMPLE):
  - `status`: `pass`
  - Thông báo: `Xóa thành công`
- Hệ thống định danh/mã mục trong tài liệu (ID cấu trúc):
  - 2.4.2.2, 2.4.2.3, 2.4.2.4, 2.4.2.5

### SRS-He thong quan ly.docx phần 4
- Bảng mô tả Usecase Xem danh sách học viên:
  - `STT`: `B.1`
  - `Chức năng`: `Xem danh sách học viên`
  - `Mô tả`: (để trống)
  - `Tác nhân chính (Main Actor)`: `1. Nhân viên phòng Đào tạo`, `2. Nhân viên Chăm sóc khách hàng`, `3. Nhân viên Hỗ trợ đào tạo`
  - `Tác nhân phụ (Sub-Actors)`: (để trống)
  - `Thao tác/ giao dịch/ Transaction`: 5 bước tương tác chuẩn
  - `Phân loại`: `B`
  - `Độ phức tạp`: `TB`
- Các thành phần giao diện, trường nhập liệu và nút bấm (Mục Giao diện minh họa):
  - Form tìm kiếm nhanh: ô nhập từ khóa tìm kiếm, nút tìm kiếm (`image16.png`).
  - Nút Download dữ liệu (`image4.png`).
  - Nút In (`image1.png`).
  - Cụm điều khiển phân trang:
    - Ô nhập số dòng hiển thị mỗi trang (`image15.png`).
    - Ô nhập số trang nhảy tới (`image5.png`).
    - Nút về trang trước (`image13.png`).
    - Nút về trang đầu (`image2.png`).
    - Nút sang trang tiếp theo (`image17.png`).
    - Nút tới trang cuối cùng (`image19.png`).
  - Nút "Add New": thêm dữ liệu học viên mới.
  - Nút "Delete": xóa một hoặc nhiều dòng dữ liệu.
  - Nút cập nhật/hiệu chỉnh thông tin học viên (`image18.png`).
  - Nút mở Form tìm kiếm nâng cao (`image14.png`).
  - Form Tìm kiếm nâng cao (`image7.png`): gồm các tiêu chí lọc nâng cao, trong đó có trường địa chỉ hành chính: Tỉnh/ Thành phố, Quận/ Huyện, Xã/ Phường.
  - Nút đóng/thu gọn Form tìm kiếm nâng cao (`image10.png`).
- Hệ thống định danh/mã mục trong tài liệu (ID cấu trúc):
  - 2.4.2.6
  - 2.4.3, 2.4.3.1, 2.4.3.2, 2.4.3.3, 2.4.3.4, 2.4.3.5
  - Assumptions and Dependencies
  - Functional Requirements
  - Đăng nhập hệ thống
  - Quản lý học viên, 3.2.1 Xem danh sách học viên (Mã Use Case: `B.1`)

### SRS-He thong quan ly.docx phần 5
- Mã Use case / Chức năng:
  - `B.1.1`: Xem thông tin chi tiết học viên
  - `B.1.2`: Chỉnh sửa thông tin học viên
  - `G.1`: Xem danh sách lớp học
  - `FR-001`, `FR-002`: Mã yêu cầu chức năng (thuộc mẫu khung template [Module 1])
- Các Tab thông tin chi tiết học viên:
  - `TAB Xem danh sách khoá học/ lớp học đã học`
  - `TAB Xem lớp học hiện tại đang theo học`: chi tiết các buổi học, điểm danh, đánh giá 2 chiều (giáo viên/trợ giảng đánh giá học viên; học viên đánh giá giáo viên/trợ giảng)
  - `TAB Xem thông tin chăm sóc khách hàng, kết quả làm. bài kiểm tra`
  - `TAB Xem thông tin đóng học phí của học viên`
- Các trường thông tin / nút bấm thao tác học viên:
  - Nút "sửa" trên bản ghi
  - Nút lưu thông tin chỉnh sửa
  - Hộp thoại xác nhận thao tác lưu
- Các trường điều khiển trên giao diện danh sách lớp học:
  - Mục Quản lý lớp học (từ trang chủ)
  - Nút/chọn `tìm kiếm nhanh` / `tìm kiếm nâng cao`
  - Nút `tìm kiếm`
  - Ô chọn/nhập số bản ghi muốn hiển thị trên một trang
  - Các nút điều hướng chuyển trang: trang đầu tiên, trang cuối cùng, trang sau, trang trước đó, ô chỉ định trang muốn hiển thị

### SRS-He thong quan ly.docx phần 6
- Các cột và trường trên Giao diện trang hiển thị danh sách lớp học:
  - Cột đầu tiên: Checkbox đánh dấu tick chọn một hoặc nhiều lớp học cần xóa
  - Cột ID: ID của từng lớp học (dạng liên kết nhấn để xem chi tiết)
  - Cột thao tác: Button xóa hàng, Nút cập nhật/hiệu chỉnh thông tin lớp học (`image18.png`)
  - Ô nhập số dòng dữ liệu hiển thị trên mỗi trang (`image15.png`)
  - Ô nhập số trang muốn hiển thị (`image5.png`)
- Các nút chức năng (Buttons) và biểu tượng điều khiển:
  - Nút icon tìm kiếm nhanh (`image16.png`)
  - Nút icon chuyển mở form tìm kiếm nâng cao (`image14.png`)
  - Nút icon Download dữ liệu (`image4.png`)
  - Nút icon In (`image1.png`)
  - Nút "Add New" (thêm dữ liệu lớp học mới)
  - Nút "Delete" (xóa một hoặc nhiều dòng dữ liệu ở góc phải màn hình)
  - Nút điều hướng phân trang: Về trang trước (`image13.png`), Về trang đầu (`image2.png`), Sang trang tiếp theo (`image17.png`), Tới trang cuối cùng (`image19.png`)
  - Nút trên popup xác nhận xóa: Nút “đồng ý”, Nút “huỷ”
- Các màn hình và biểu mẫu nghiệp vụ:
  - `Giao diện trang hiển thị danh sách lớp học` (`image42.png`)
  - `Giao diện phần tìm kiếm nâng cao` (`image24.png`)
  - `Giao diện in` (`image21.png`)
  - `Giao diện thêm mới lớp học` (`image51.png`)
  - Màn hình chọn xóa nhiều lớp (`image35.png`)
  - Hộp thoại popup xác nhận xóa (`image40.png`)
  - `Xem chi tiết lớp học` gồm các tab thông tin liên quan đến lớp học (`image33.png`, `image20.png`, `image8.png`, `image3.png`)

## 3. Liên kết với phần, sheet, mục khác

### SRS-He thong quan ly.docx phần 1
- Tiếp nối với phần 2 (`T02-c002`) từ mục 1.3.5 "Marketing quảng bá khóa học" đến mục 2.4.2.1 "Service Đăng ký tài khoản".
- Mục lục tham chiếu toàn bộ các cấu phần chi tiết tiếp theo của hệ thống:
  - Đồng bộ AD hai chiều (Mục 2.4.2 và 2.4.3).
  - Quản lý học viên (Mục 3.2 với các chức năng chi tiết từ 3.2.1 đến 3.2.10).
  - Quản lý lớp học (Mục 3.6 với chức năng 3.6.1).

### SRS-He thong quan ly.docx phần 2
- Tiếp nối từ phần 1 (`T02-c001`) chứa Mục 1.1 đến 1.3.4.
- Nằm trong chuỗi các service đồng bộ giữa AD và Hệ thống đào tạo:
  - 2.4.2.1 Service Đăng ký tài khoản (phần hiện tại)
  - 2.4.2.2 Service Cập nhập thông tin tài khoản (tr. 9)
  - 2.4.2.3 Service Đổi mật khẩu tài khoản (tr. 10)
  - 2.4.2.4 Service xóa tài khoản (tr. 12)
  - 2.4.2.5 Service tìm kiếm tài khoản (tìm kiếm nhanh) (tr. 16)
  - 2.4.2.6 Service tìm kiếm tài khoản theo các thông tin chi tiết (tr. 18)
  - 2.4.3 Mô hình đồng bộ dữ liệu từ hệ thống quản lý trung tâm đào tạo sang AD (tr. 21)
- Liên kết với Module Quản lý học viên tại Mục 3.2 (đặc biệt là 3.2.5 Tạo thông tin học viên mới qua endpoint `/quanlyhocvien/themmoihocvien`).

### SRS-He thong quan ly.docx phần 3
- Tiếp nối từ phần 2 (`T02-c002`) chứa mục 1.3.5 đến mục 2.4.2.1 Service Đăng ký tài khoản.
- Nằm trong chuỗi các service đồng bộ dữ liệu từ AD sang Hệ thống Quản lý trung tâm đào tạo (Mục 2.4.2):
  - 2.4.2.1 Service Đăng ký tài khoản (ở phần trước)
  - 2.4.2.2 Service Cập nhập thông tin tài khoản (tr. 9)
  - 2.4.2.3 Service Đổi mật khẩu tài khoản (tr. 10)
  - 2.4.2.4 Service xóa tài khoản (tr. 12) — liên kết nghiệp vụ với phân hệ Quản lý học viên tại Mục 3.2.4 "Xóa thông tin học viên" thông qua endpoint `/quanlyhocvien/xoahocvien`.
  - 2.4.2.5 Service tìm kiếm tài khoản (tìm kiếm nhanh) (tr. 16)
  - 2.4.2.6 Service tìm kiếm tài khoản theo các thông tin chi tiết (ở phần tiếp theo, tr. 18)
- Chiều đồng bộ đối ứng từ Hệ thống quản lý sang AD tại Mục 2.4.3:
  - 2.4.3.1 Service Cập nhật thông tin tài khoản
  - 2.4.3.2 Service Đổi mật khẩu tài khoản
  - 2.4.3.3 Service Xóa tài khoản
  - 2.4.3.4 Service tìm kiếm tài khoản (tìm kiếm nhanh)

### SRS-He thong quan ly.docx phần 4
- Tiếp nối từ phần 3 (`T02-c003`) chứa các mục 2.4.2.2 đến 2.4.2.5.
- Mục 2.4.2.6 khép lại toàn bộ Mô hình đồng bộ dữ liệu từ AD sang Hệ thống Quản lý trung tâm đào tạo (Mục 2.4.2).
- Mục 2.4.3 mở ra và hoàn thành toàn bộ Mô hình đồng bộ dữ liệu đối ứng từ Hệ thống quản lý sang AD (Mục 2.4.3.1 đến 2.4.3.5).
- Mở đầu Phần 3 lớn "Functional Requirements" của hệ thống, đi vào phân hệ Quản lý học viên:
  - Usecase `B.1` (Xem danh sách học viên) liên kết trực tiếp tới:
    - Mục "[Tạo thông tin học viên mới](#tạo-thông-tin-học-viên-mới)" qua nút Add New.
    - Mục "[Xoá thông tin học viên](#xóa-thông-tin-học-viên)" qua nút Delete (với 2 chế độ: xóa 1 dòng và xóa nhiều dòng).
    - Mục "[Chỉnh sửa thông tin học viên](#chỉnh-sửa-thông-tin-học-viên)" qua nút cập nhật/hiệu chỉnh (image18).
    - Mục "Xem thông tin chi tiết học viên" (Mục 3.2.2 tiếp theo).
- Chuỗi liên kết với các phần tiếp theo trong đặc tả SRS (từ 3.2.2 Xem thông tin chi tiết học viên đến 3.2.10 Xem đánh giá của học viên và 3.6 Quản lý lớp học).

### SRS-He thong quan ly.docx phần 5
- Tiếp nối từ Phần 4 (`T02-c004`) sau use case `B.1` (Xem danh sách học viên).
- Nằm trong chuỗi các chức năng thuộc Mục 3.2 Quản lý học viên:
  - B.1.1 (Xem thông tin chi tiết học viên) và B.1.2 (Chỉnh sửa thông tin học viên) được gọi từ trang danh sách học viên (sau khi tìm kiếm).
  - Liên kết với các mục còn lại của Quản lý học viên: Mục 3.2.4 (Xóa thông tin học viên), 3.2.5 (Tạo thông tin học viên mới), 3.2.6 (Bảo lưu học viên), 3.2.7 (Chuyển đổi trạng thái học viên), 3.2.8 (Xếp lớp cho học viên), 3.2.9 (Lịch sử / quá trình học), 3.2.10 (Xem đánh giá của học viên).
- Chuyển tiếp sang Mục 3.6 Quản lý lớp học:
  - Use case G.1 (Xem danh sách lớp học) mở đầu phân hệ quản lý lớp học.
  - Các thao tác điều hướng, sơ đồ tuần tự, hoạt động, ERD và chi tiết giao diện của màn hình danh sách lớp học được tiếp nối đầy đủ ở Phần 6 (`T02-c006`).

### SRS-He thong quan ly.docx phần 6
- Nối tiếp trực tiếp từ Phần 5 (`T02-c005`) tại mục 3.6.1 Xem danh sách lớp học (ngay sau bảng Use case G.1).
- Liên kết nội bộ trong phân hệ Quản lý lớp học:
  - Nút "Add New" trên danh sách liên kết tới mục "Tạo thông tin lớp học mới" (Giao diện thêm mới lớp học).
  - Nút "Delete" trên danh sách liên kết tới mục "Xoá thông tin lớp học" (mục Xoá lớp học với hai chế độ xóa 1 dòng và xóa nhiều dòng).
  - Nút cập nhật/hiệu chỉnh thông tin lớp học (`image18.png`): Văn bản gốc dẫn liên kết chéo sang `[Chỉnh sửa thông tin học viên](#chỉnh-sửa-thông-tin-học-viên)` (lỗi tham chiếu nhầm đối tượng).
  - Cột ID trên bảng danh sách lớp học liên kết trực tiếp tới mục "Xem chi tiết lớp học".
- Kết thúc Mục 3 Functional Requirements và chuyển tiếp sang Mục 4 Nonfunctional Requirements (Hiệu năng, An toàn, Bảo mật, Thuộc tính chất lượng phần mềm) cùng Mục 5 Other Requirements (Thuật ngữ, Mô hình phân tích, Danh sách vấn đề mở), hoàn tất toàn bộ tài liệu đặc tả SRS.

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- `SRS-He-thong-quan-ly.docx`
- `Version 0.1`
- `Class BA2204`
- `Revision History`
- `Introduction`
- `Purpose`
- `Document Conventions`
- `Project Scope`
- `Nghiệp vụ tổng quan`
- `Khảo sát thị trường`
- `Xây dựng chương trình đào tạo`
- `Quản lý thư viện tài liệu`
- `Marketing quảng bá khóa học`
- `Chăm sóc khách hàng`
- `Mở lớp học`
- `Quản lý lớp học`
- `Quản lý chi phí lớp học`
- `References`
- `Overall Description`
- `Product Perspective`
- `Product Features`
- `User Classes and Characteristics`
- `Operating Environment`
- `Mô hình triển khai`
- `AD`
- `Hệ thống Quản lý trung tâm đào tạo`
- `Functional Requirements`
- `Nonfunctional Requirements`
- `Other Requirements`
- `BRD`
- `Mô hình đồng bộ dữ liệu`
- `hệ thống quản lý trung tâm anh văn`
- `Service Đăng ký tài khoản`
- `REQUEST PARAM`
- `PATHNAME`
- `Method`
- `POST`
- `/quanlyhocvien/themmoihocvien`
- `tenhocvien`
- `gioitinh`
- `ngaysinh`
- `diachi`
- `email`
- `sodienthoai`
- `khoahoc`
- `REQUEST SAMPLE`
- `RESPONSE FIELD`
- `Item New`
- `Item (older)`
- `RESPONSE SAMPLE`
- `status: fail`
- `Service Cập nhập thông tin tài khoản` (nguyên văn tài liệu dùng từ "Cập nhập")
- `Server Hệ thống quản lý`
- `Service Đổi mật khẩu tài khoản`
- `tài khoản đăng nhập`
- `Service xóa tài khoản`
- `DELETE`
- `/quanlyhocvien/xoahocvien`
- `mahocvien`
- `FORMAT`
- `JSON`
- `Duplicate`
- `Mandatory`
- `Sample value`
- `Description`
- `Remark`
- `status: pass`
- `Xóa thành công`
- `Service tìm kiếm tài khoản (tìm kiếm nhanh)`
- `Server Hệ thống quản lý trung tâm anh văn`
- `Biểu đồ tuần tự`
- `Sơ đồ Use case`
- `Biểu đồ hoạt động`
- `Biểu đồ quan hệ thực thể/ ERD`
- `Giao diện minh họa`
- `Service tìm kiếm tài khoản theo các thông tin chi tiết`
- `Sưe Quản lý trung tâm anh văn` (nguyên văn lỗi chính tả của tài liệu)
- `Mô hình đồng bộ dữ liệu từ hệ thống quản lý trung tâm đào tạo sang AD`
- `Service Cập nhật thông tin tài khoản`
- `hệ thống quản lý trung tâm tiếng anh`
- `hệ thống ECMS`
- `Service Xóa tài khoản`
- `hệ thống ESMC`
- `Server AD`
- `Service tìm kiếm tài khoản theo thông tin chi tiết`
- `Assumptions and Dependencies`
- `Đăng nhập hệ thống`
- `Quản lý học viên`
- `phần quyền truy cập` (nguyên văn: "phần quyền")
- `thông tin chi tiết học viên`
- `chỉnh sửa, xóa thông tin học viên`
- `tạo thông tin mới`
- `xếp lớp cho học viên`
- `trạng thái học tập và bảo lưu`
- `đánh giá của giảng viên/trợ giảng`
- `đánh giá của học viên`
- `Xem danh sách học viên`
- `Use-Case Description`
- `Main Actor`
- `Sub-Actors`
- `Transaction`
- `Nhân viên phòng Đào tạo`
- `Nhân viên Chăm sóc khách hàng`
- `Nhân viên Hỗ trợ đào tạo`
- `Phân loại: B`
- `Độ phức tạp: TB`
- `Tìm kiếm nhanh`
- `Tìm kiếm nâng cao`
- `Download`
- `In`
- `Phân trang hiển thị`
- `Add New`
- `Delete`
- `Xoá một dòng`
- `Xoá nhiều dòng`
- `cập nhật/ hiệu chỉnh thông tin học viên`
- `Tỉnh/ Thành phố`
- `Quận/ Huyện`
- `Xã/ Phường`
- `Biểu đồ thực thể quan hệ (ERD)/ Biểu đồ lớp`
- `Xem thông tin chi tiết học viên`
- `Chỉnh sửa thông tin học viên`
- `Xóa thông tin học viên`
- `Tạo thông tin học viên mới`
- `Bảo lưu học viên`
- `Chuyển đổi trạng thái học viên`
- `Xếp lớp cho học viên`
- `Lịch sử / quá trình học`
- `Xem đánh giá của học viên`
- `Xem danh sách lớp học`
- `phần quyền truy cập` (nguyên văn chính tả trong tài liệu)
- `TAB Xem danh sách khoá học/ lớp học đã học`
- `TAB Xem lớp học hiện tại đang theo học`
- `TAB Xem thông tin chăm sóc khách hàng, kết quả làm. bài kiểm tra`
- `TAB Xem thông tin đóng học phí của học viên`
- `Main Actor`, `Sub-Actors`, `Transaction`, `Phân loại`, `Độ phức tạp`
- `Độ phức tạp: TB`, `Độ phức tạp: ĐG`
- `tìm kiếm nhanh`, `tìm kiếm nâng cao`
- `trang hiệu chỉnh thông tin`
- `Biểu đồ tuần tự`, `Biểu đồ hoạt động`, `Biểu đồ thực thể quan hệ (ERD)/ Biểu đồ lớp`, `Giao diện minh họa`
- `[Module 1]`, `[Module 2] (and so on)`, `Description and Priority`, `Functional Requirements`, `FR-001`, `FR-002`
- `Giao diện trang hiển thị danh sách lớp học`
- `Tạo thông tin lớp học mới`
- `Xoá thông tin lớp học`
- `cập nhật/ hiệu chỉnh thông tin lớp học`
- `Form tìm kiếm nâng cao`
- `Giao diện phần tìm kiếm nâng cao`
- `Giao diện in`
- `Giao diện thêm mới lớp học`
- `Chỉnh sửa thông tin lớp học`
- `Xoá lớp học`
- `popup xác nhận`, `đồng ý`, `huỷ`
- `Xem chi tiết lớp học`, `ID của từng lớp học`, `các tab thông tin khác nhau`
- `Performance Requirements`
- `Safety Requirements`
- `Security Requirements`
- `Software Quality Attributes`
- `Appendix A: Glossary`
- `Appendix B: Analysis Models`
- `Appendix C: Issues List`

## 5. Chỗ chưa rõ, chưa kiểm chứng

### SRS-He thong quan ly.docx phần 1
- Không xem được hình `image29.png` (đường dẫn `./media/image29.png`) trong mục 1.3.1 Nghiệp vụ tổng quan do tài liệu không có ảnh đính kèm.
- Các mục 1.1 Purpose, 1.2 Document Conventions, 1.3 Project Scope mới chỉ là văn bản hướng dẫn mẫu (placeholder text tiếng Anh trong dấu `<...>`), chưa được điền nội dung thực tế của dự án (chưa kiểm chứng).
- Bảng Revision History để trống, chưa có bản ghi lịch sử cập nhật cụ thể (chưa kiểm chứng).
- Các mục 1.3.2 Khảo sát thị trường, 1.3.3 Xây dựng chương trình đào tạo, 1.3.4 Quản lý thư viện tài liệu chỉ có dòng tiêu đề, nội dung nghiệp vụ bên dưới bị bỏ trống hoàn toàn.

### SRS-He thong quan ly.docx phần 2
- Không xem được các hình ảnh:
  - `image34.png` (đường dẫn `./media/image34.png` tại mục 2.4.1 Mô hình triển khai)
  - `image54.png` (đường dẫn `./media/image54.png` tại mục 2.4.2 Mô hình đồng bộ dữ liệu từ AD sang Hệ thống Quản lý trung tâm đào tạo)
  - `image36.jpg` (đường dẫn `./media/image36.jpg` tại mục Biểu đồ tuần tự của 2.4.2.1)
  - `image30.jpg` (đường dẫn `./media/image30.jpg` tại mục Biểu đồ hoạt động của 2.4.2.1)
  do tài liệu không có file ảnh đính kèm.
- Các mục 1.3.5 đến 1.3.9 chỉ có tiêu đề, không có nội dung nghiệp vụ chi tiết.
- Các mục 1.4 References, 2.1 Product Perspective, 2.2 Product Features, 2.3 User Classes and Characteristics, 2.4 Operating Environment chỉ chứa văn bản hướng dẫn mẫu (placeholder text trong dấu `<...>`), chưa có nội dung cụ thể của dự án (chưa kiểm chứng).
- Các mục con của 2.4.2.1 gồm "Mô tả Use case", "Biểu đồ quan hệ thực thể/ ERD", "Giao diện minh họa" đều để trống nội dung.
- Bảng REQUEST PARAM: cột `Type` của `gioitinh` để trống (trong request sample là `"nam"`). Cột `Duplicate` của tất cả các dòng đều để trống. Cột `sodienthoai` ghi Type là `number` nhưng Sample value lại để trong dấu ngoặc kép `"0967546877"`.
- Bảng RESPONSE FIELD: 10 dòng trường dữ liệu hoàn toàn để trống, chưa rõ cấu trúc payload trả về khi thành công (chưa kiểm chứng).
- Cú pháp REQUEST SAMPLE có lỗi định dạng JSON nguyên bản: `""Nguyễn Văn An"` (thừa dấu ngoặc kép), `"gioitinh::"nam"` (thừa dấu hai chấm) (chưa kiểm chứng tính hợp lệ).
- RESPONSE SAMPLE chỉ mô tả kịch bản lỗi trùng lặp (`status: fail`), chưa có mẫu phản hồi thành công (`status: success`).

### SRS-He thong quan ly.docx phần 3
- Không xem được các hình ảnh do tài liệu không có file ảnh đính kèm:
  - `image48.png` (đường dẫn `./media/image48.png` tại Biểu đồ tuần tự của mục 2.4.2.2)
  - `image60.png` (đường dẫn `./media/image60.png` tại Sơ đồ Use case của mục 2.4.2.2)
  - `image43.jpg` (đường dẫn `./media/image43.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.2.3)
  - `image56.jpg` (đường dẫn `./media/image56.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.2.3)
  - `image46.jpg` (đường dẫn `./media/image46.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.2.4)
  - `image44.jpg` (đường dẫn `./media/image44.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.2.4)
  - `image41.jpg` (đường dẫn `./media/image41.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.2.5)
  - `image53.jpg` (đường dẫn `./media/image53.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.2.5)
- Mục 2.4.2.2: Các mục con "Mô tả Use case", "Biểu đồ hoạt động", "Biểu đồ quan hệ thực thể/ ERD", "Giao diện minh họa" đều để trống nội dung; không có bảng đặc tả API (REQUEST PARAM / RESPONSE FIELD).
- Mục 2.4.2.3: Đặt tiêu đề các mục con không đồng nhất ("Mô tả use case", "Mô tả biểu đồ tuần tự", "Mô tả biểu đồ hoạt động", "Mô tả biểu đồ quan hệ thực thể"); các mục "Mô tả use case", "Mô tả biểu đồ quan hệ thực thể", "Giao diện minh họa" để trống nội dung; không có bảng đặc tả API.
- Mục 2.4.2.3: Mô tả chức năng ghi "hệ thống quản lý sẽ trả lại kết quả tài khoản đã cập nhập tại AD" trong khi đây là chức năng Đổi mật khẩu tài khoản (dấu hiệu sao chép nhầm từ mục 2.4.2.2, chưa kiểm chứng).
- Mục 2.4.2.4: Các mục con "Mô tả use case", "Mô tả biểu đồ quan hệ thực thể", "Giao diện minh họa" để trống nội dung.
- Mục 2.4.2.4: Bảng REQUEST PARAM chỉ có tên trường `mahocvien`, cột `Type` để trống (chưa kiểm chứng là string hay number/integer), các cột `Duplicate`, `Mandatory`, `Description`, `Remark` để trống. Vùng REQUEST SAMPLE để trống hoàn toàn. Bảng RESPONSE FIELD gồm 11 dòng để trống hoàn toàn, không có danh sách trường cụ thể trả về trong payload JSON (chưa kiểm chứng).
- Mục 2.4.2.5: Các mục "Mô tả use case", "Giao diện minh họa" để trống nội dung; hoàn toàn thiếu bảng đặc tả API (REQUEST PARAM, REQUEST SAMPLE, RESPONSE FIELD, RESPONSE SAMPLE).

### SRS-He thong quan ly.docx phần 4
- Không xem được các hình ảnh do tài liệu không có file ảnh đính kèm:
  - `image52.jpg` (đường dẫn `./media/image52.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.2.6)
  - `image49.jpg` (đường dẫn `./media/image49.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.2.6)
  - `image58.png` (đường dẫn `./media/image58.png` tại Mô hình đồng bộ dữ liệu mục 2.4.3)
  - `image50.jpg` (đường dẫn `./media/image50.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.3.1)
  - `image57.jpg` (đường dẫn `./media/image57.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.3.1)
  - `image55.jpg` (đường dẫn `./media/image55.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.3.2)
  - `image59.jpg` (đường dẫn `./media/image59.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.3.2)
  - `image25.jpg` (đường dẫn `./media/image25.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.3.3)
  - `image26.jpg` (đường dẫn `./media/image26.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.3.3)
  - `image39.jpg` (đường dẫn `./media/image39.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.3.4)
  - `image23.jpg` (đường dẫn `./media/image23.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.3.4)
  - `image61.jpg` (đường dẫn `./media/image61.jpg` tại Mô tả biểu đồ tuần tự của mục 2.4.3.5)
  - `image31.jpg` (đường dẫn `./media/image31.jpg` tại Mô tả biểu đồ hoạt động của mục 2.4.3.5)
  - `image27.jpg` (đường dẫn `./media/image27.jpg` tại Biểu đồ tuần tự Xem danh sách học viên)
  - `image47.jpg` (đường dẫn `./media/image47.jpg` tại Biểu đồ hoạt động Xem danh sách học viên)
  - `image28.png` (đường dẫn `./media/image28.png` tại Biểu đồ thực thể quan hệ (ERD)/ Biểu đồ lớp Xem danh sách học viên)
  - `image32.png` (đường dẫn `./media/image32.png` tại Giao diện minh họa danh sách học viên)
  - `image16.png` (đường dẫn `./media/image16.png` - Icon nút tìm kiếm nhanh)
  - `image4.png` (đường dẫn `./media/image4.png` - Icon nút Download)
  - `image1.png` (đường dẫn `./media/image1.png` - Icon nút In)
  - `image15.png` (đường dẫn `./media/image15.png` - Ô nhập số dòng dữ liệu hiển thị mỗi trang)
  - `image5.png` (đường dẫn `./media/image5.png` - Ô nhập nhảy sang trang thứ n)
  - `image13.png` (đường dẫn `./media/image13.png` - Icon nút về trang trước)
  - `image2.png` (đường dẫn `./media/image2.png` - Icon nút về trang đầu)
  - `image17.png` (đường dẫn `./media/image17.png` - Icon nút sang trang tiếp theo)
  - `image19.png` (đường dẫn `./media/image19.png` - Icon nút tới trang cuối cùng)
  - `image18.png` (đường dẫn `./media/image18.png` - Icon nút cập nhật/hiệu chỉnh thông tin học viên)
  - `image14.png` (đường dẫn `./media/image14.png` - Icon/nút chuyển mở Form tìm kiếm nâng cao)
  - `image7.png` (đường dẫn `./media/image7.png` - Thiết kế Giao diện Form tìm kiếm nâng cao)
  - `image10.png` (đường dẫn `./media/image10.png` - Icon/nút đóng Form tìm kiếm nâng cao để quay lại tìm kiếm nhanh)
- Mục 2.4.2.6: Có lỗi chính tả nguyên bản "qua Sưe Quản lý trung tâm anh văn" (nhiều khả năng là "qua Server", chưa kiểm chứng); các mục con "Mô tả use case", "Mô tả biểu đồ quan hệ thực thể", "Giao diện minh họa" đều để trống; thiếu hoàn toàn bảng đặc tả API (REQUEST/RESPONSE).
- Mục 2.4.3: Hình ảnh tổng thể mô hình đồng bộ `image58.png` không xem được; không có đoạn văn bản giải thích tổng quan mô hình.
- Các mục từ 2.4.3.1 đến 2.4.3.5:
  - Tên gọi hệ thống nguồn/đích không nhất quán trong các mô tả chức năng: lúc dùng "hệ thống quản lý trung tâm tiếng anh", lúc dùng "hệ thống ECMS", lúc dùng "hệ thống quản lý trung tâm anh văn", lúc lại dùng "hệ thống ESMC" (chưa kiểm chứng tính nhất quán về tên gọi và mã viết tắt của hệ thống).
  - Tất cả 5 service đồng bộ từ hệ thống sang AD đều để trống các mục con Use case, ERD, Giao diện và không có bất kỳ bảng đặc tả API (REQUEST PARAM / RESPONSE FIELD) nào.
- Trước mục 2.4.3.5 có một dòng tiêu đề lỗi cú pháp markdown: `### \`.
- Mục Assumptions and Dependencies và Functional Requirements: Chỉ có văn bản hướng dẫn mẫu (placeholder text tiếng Anh trong dấu `<...>`), chưa có nội dung yêu cầu cụ thể của dự án (chưa kiểm chứng).
- Mục Đăng nhập hệ thống: Chỉ có tiêu đề `## Đăng nhập hệ thống`, nội dung bên dưới để trống hoàn toàn.
- Mục Quản lý học viên: Có lỗi chính tả nguyên văn "Người dùng được phần quyền truy cập" (thay vì "phân quyền").
- Bảng mô tả Usecase B.1: Cột `Mô tả` và cột `Tác nhân phụ (Sub-Actors)` để trống.
- Mục Ràng buộc dữ liệu địa lý bị bỏ lửng: `Ràng buộc dữ liệu giữa các thông tin: Tỉnh/ Thành phố với Quận/ Huyện và Xã/ Phường: …` (chưa kiểm chứng chi tiết quy tắc ràng buộc cụ thể).

### SRS-He thong quan ly.docx phần 5
- Không xem được các hình ảnh do tài liệu không có file ảnh đính kèm:
  - `image9.jpg` (đường dẫn `./media/image9.jpg` tại Biểu đồ tuần tự Xem thông tin chi tiết học viên)
  - `image22.png` (đường dẫn `./media/image22.png` tại Biểu đồ thực thể quan hệ (ERD)/ Biểu đồ lớp của Xem thông tin chi tiết học viên, Chỉnh sửa thông tin học viên, Xóa thông tin học viên)
  - `image12.jpg` (đường dẫn `./media/image12.jpg` tại Biểu đồ tuần tự Chỉnh sửa thông tin học viên)
  - `image6.png` (đường dẫn `./media/image6.png` tại Giao diện minh họa Chỉnh sửa thông tin học viên)
  - `image11.jpg` (đường dẫn `./media/image11.jpg` tại Giao diện minh họa Xóa thông tin học viên)
- Chỗ chưa rõ, chưa kiểm chứng trong tài liệu gốc:
  - Bảng use case B.1.1: Cột "Tác nhân chính (Main Actor)", "Tác nhân phụ (Sub-Actors)" và cột "Thao tác/ giao dịch/ Transaction" ở dòng đầu tiên để trống; lỗi chính tả nguyên văn: "Người dùng chỉ cẩn chọn", "Người dùng nhấn và TAB", "kết quả làm. bài kiểm tra".
  - Mục Xem thông tin chi tiết học viên: Biểu đồ hoạt động và Giao diện minh họa để trống hoàn toàn. Có một dòng tiêu đề lỗi markdown: `#### \`.
  - Bảng use case B.1.2: Cột "Tác nhân chính (Main Actor)", "Tác nhân phụ (Sub-Actors)" để trống; lỗi chính tả nguyên văn: "nhâp vào", "tương úng với", "cập nhâp thông tin".
  - Mục Chỉnh sửa thông tin học viên: Biểu đồ hoạt động để trống.
  - Mục 3.2.4 "Xóa thông tin học viên": Các mục con "Mô tả chức năng", "Mô tả use case", "Biểu đồ tuần tự", "Biểu đồ hoạt động", "Giao diện minh họa" đều để trống nội dung, chỉ chèn 2 hình ảnh `image22.png` và `image11.jpg`.
  - Các mục từ 3.2.5 đến 3.2.10 (Tạo thông tin học viên mới, Bảo lưu học viên, Chuyển đổi trạng thái học viên, Xếp lớp cho học viên, Lịch sử / quá trình học, Xem đánh giá của học viên): Chỉ có tiêu đề, hoàn toàn không có nội dung nghiệp vụ nào (chưa kiểm chứng).
  - Các mục `[Module 1]`, `[Module 2] (and so on)`, `.` : Là văn bản hướng dẫn mẫu (placeholder text) bằng tiếng Anh của template SRS chuẩn, chưa có nội dung thực tế của hệ thống (chưa kiểm chứng).
  - Mục Quản lý lớp học: Lỗi chính tả nguyên bản "Người dùng được phần quyền truy cập..." (thay vì "phân quyền").
  - Bảng use case G.1 (Xem danh sách lớp học): Cột "Mô tả", "Tác nhân chính (Main Actor)", "Tác nhân phụ (Sub-Actors)" để trống; lỗi chính tả nguyên văn "kế quả tìm kiếm" (thay vì "kết quả").

### SRS-He thong quan ly.docx phần 6
- Không xem được các hình ảnh do tài liệu không có file ảnh đính kèm:
  - `image38.png` (Biểu đồ tuần tự danh sách lớp học)
  - `image37.png` (Biểu đồ hoạt động danh sách lớp học)
  - `image45.png` (Biểu đồ thực thể quan hệ (ERD)/ Biểu đồ lớp danh sách lớp học)
  - `image42.png` (Giao diện trang hiển thị danh sách lớp học)
  - `image16.png` (Icon nút tìm kiếm nhanh)
  - `image4.png` (Icon nút Download dữ liệu)
  - `image1.png` (Icon nút In)
  - `image15.png` (Ô nhập số dòng dữ liệu hiển thị mỗi trang)
  - `image5.png` (Ô nhập nhảy sang trang thứ n)
  - `image13.png` (Icon nút về trang trước)
  - `image2.png` (Icon nút về trang đầu)
  - `image17.png` (Icon nút sang trang tiếp theo)
  - `image19.png` (Icon nút tới trang cuối cùng)
  - `image18.png` (Icon nút cập nhật/hiệu chỉnh thông tin lớp học)
  - `image14.png` (Icon nút mở/chuyển form tìm kiếm nâng cao)
  - `image24.png` (Giao diện phần tìm kiếm nâng cao)
  - `image21.png` (Giao diện in)
  - `image51.png` (Giao diện thêm mới lớp học)
  - `image35.png` (Giao diện bảng danh sách khi thao tác chọn xóa nhiều lớp)
  - `image40.png` (Giao diện popup xác nhận xóa)
  - `image33.png`, `image20.png`, `image8.png`, `image3.png` (Giao diện các tab trong Xem chi tiết lớp học)
- Chỗ chưa rõ, chưa kiểm chứng trong tài liệu gốc:
  - Lỗi tham chiếu nhầm đối tượng: Tại mô tả nút cập nhật/hiệu chỉnh thông tin lớp học, tài liệu viết: "Chi tiết chức năng xem trong mục Chỉnh sửa thông tin học viên" (lỗi copy-paste từ phân hệ Quản lý học viên, chưa kiểm chứng).
  - Mục `Chỉnh sửa thông tin lớp học`: Chỉ có tiêu đề in đậm `### **Chỉnh sửa thông tin lớp học**`, hoàn toàn không có nội dung mô tả chức năng, use case, sơ đồ hay giao diện nào (chưa kiểm chứng).
  - Mục `Giao diện thêm mới lớp học`: Chỉ có mã chèn ảnh `image51.png`, không có đặc tả chi tiết về các trường nhập liệu, kiểu dữ liệu, các trường bắt buộc hay quy tắc validate (chưa kiểm chứng).
  - Mục `Xem chi tiết lớp học`: Chỉ có một câu mô tả ngắn về việc bấm vào ID sẽ hiển thị các tab kèm 4 ảnh minh họa, không liệt kê cụ thể tên các tab và nội dung chi tiết trong từng tab dưới dạng văn bản (chưa kiểm chứng).
  - Toàn bộ Phần 4 `Nonfunctional Requirements` (Performance Requirements, Safety Requirements, Security Requirements, Software Quality Attributes) và Phần 5 `Other Requirements` (Appendix A: Glossary, Appendix B: Analysis Models, Appendix C: Issues List): Toàn bộ đều là văn bản hướng dẫn mẫu của template SRS chuẩn tiếng Anh trong dấu `<...>`, chưa được điền bất kỳ nội dung yêu cầu phi chức năng hay phụ lục cụ thể nào của dự án (chưa kiểm chứng).
  - Có các dòng tiêu đề markdown rỗng/lỗi phân tách giữa các mục như `### \`, `### `.
