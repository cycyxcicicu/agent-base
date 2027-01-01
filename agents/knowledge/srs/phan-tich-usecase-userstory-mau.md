# Use case và user story trong mẫu: phân tích và bản viết lại

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc `agents/protocols/` thì theo các nơi đó.

Đọc chữ trong ô ngày 30/12/2026. Ba nguồn: sheet `Functions_Services_Detail_Desig` (mẫu v3, "mẫu A"), sheet `Use-Case01-PlaywrightCreateor` và `UserStories` (bản Copilot, "mẫu B"). Bản viết lại là **đề xuất**, chưa được người làm nghiệp vụ duyệt. Quy tắc quan hệ và thứ tự: `quy-trinh/chon-huong-phan-tich.md`.

## 1. Use case "Xem danh sách học viên" (mẫu A, dòng 6 đến 10)

| Ô | Vấn đề |
|---|---|
| Tiền điều kiện `G6` | nói về "CBQLTV, BĐ" và phân hệ **gia hạn mượn tài liệu**, không phải học viên: chép từ chức năng khác |
| Luồng chính `H6:H10` | xem, tìm kiếm, đổi số dòng, chuyển trang đều nằm ở luồng chính; ba việc sau là luồng thay thế |
| Thay thế, ngoại lệ `I`, `J` | để trống: không có ca không tìm thấy, nhập sai, không có quyền |
| Điều kiện sau `K6` | để trống |
| User story `C13:C22` | chỉ có khuôn và ví dụ "khóa người dùng bị báo cáo", không liên quan học viên |
| JSON mẫu `B107`, `B124` | sai cú pháp (`""Nguyễn`, `"gioitinh::"`); thuộc chức năng thêm học viên, không phải xem |

Viết lại:

- **Tên:** Xem danh sách học viên. **Tác nhân:** nhân viên Đào tạo, Chăm sóc khách hàng, Hỗ trợ đào tạo.
- **Tiền điều kiện:** đã đăng nhập, có quyền xem học viên.
- **Luồng chính:** 1. Người dùng mở mục Học viên. 2. Hệ thống hiện trang đầu của danh sách.
- **Thay thế:** A1 tìm nhanh hoặc nâng cao; A2 đổi số dòng mỗi trang; A3 chuyển trang.
- **Ngoại lệ:** E1 không có quyền: báo và không hiện dữ liệu; E2 không có kết quả: hiện bảng rỗng kèm thông báo; E3 điều kiện nhập sai: báo tại ô, giữ nội dung đã nhập; E4 lỗi hệ thống: báo, cho thử lại.
- **Sau:** không đổi dữ liệu.
- **Cần chốt:** ai được xem số điện thoại, địa chỉ; thứ tự sắp xếp mặc định; số dòng tối đa.

## 2. Use case "Tạo kịch bản" (mẫu B)

Được: tên nêu mục tiêu; có đủ luồng thay thế, ngoại lệ, điều kiện sau; số bước dẫn chiếu được.

| Vấn đề | Sửa |
|---|---|
| Tác nhân phụ liệt kê ChatAPI, các node, AgentState: là **bộ phận bên trong** hệ thống | chỉ giữ dịch vụ ngoài (mô hình AI) |
| Luồng chính kể node gọi node | use case nhìn hệ thống như hộp đen; gọi nội bộ đưa sang sequence |
| Quy tắc nằm lẫn trong luồng (10 lượt, 5 phút, thử lại) | tách thành BR có mã |
| Không có điều kiện sau khi thất bại | thêm |
| Mức cần thiết, độ phức tạp bỏ trống | điền |
| Một use case cho cả sheet, sheet `UserStories` có 49 mục | mỗi mục tiêu người dùng một use case |

Viết lại:

- **Tên:** Tạo kịch bản nội dung. **Tác nhân chính:** người tạo nội dung. **Phụ:** dịch vụ mô hình AI.
- **Tiền điều kiện:** đã đăng nhập.
- **Luồng chính:** 1. Người dùng gửi yêu cầu. 2. Hệ thống xác định loại nội dung và hỏi xác nhận. 3. Người dùng xác nhận. 4. Hệ thống hiện form. 5. Người dùng nhập và gửi. 6. Hệ thống hiện kịch bản nháp. 7. Người dùng duyệt. 8. Hệ thống lưu kịch bản.
- **Thay thế:** A1 (bước 3) loại sai: quay bước 2. A2 (bước 5) nhập qua chat: hệ thống tự điền form. A3 (bước 7) yêu cầu sửa: quay bước 4.
- **Ngoại lệ:** E1 thiếu thông tin: hỏi thêm. E2 không sinh được: báo, giữ dữ liệu. E3 quá số lượt (BR-01): kết thúc. E4 hết phiên (BR-02): nạp lại.
- **Sau, thành công:** kịch bản đã duyệt được lưu. **Thất bại:** không lưu kịch bản, giữ dữ liệu đã nhập.
- **BR lấy từ sheet:** BR-01 tối đa 10 lượt; BR-02 phiên quá 5 phút thì nạp lại trạng thái; BR-03 lỗi mạng khi gọi mô hình thử 3 lần, không đọc được kết quả thử 1 lần.

## 3. User story `US_01` (mẫu B, dòng 170 đến 210)

| Phần | Vấn đề |
|---|---|
| Story Points 13 | quá lớn, gộp bốn giao dịch; quy tắc công ty mỗi story tối đa 1 ngày công (`quy-trinh/cong-ty/user-story-viet-va-dem.md:46`) |
| AC1 "phân loại đúng" | không có ngưỡng đúng |
| AC3 "dữ liệu rác" | không định nghĩa, không test được |
| AC4 "đầy đủ thành phần", AC6 "thân thiện" | mơ hồ |
| AC | không theo Cho, Khi, Thì; thiếu giới hạn 10 lượt, hết phiên 5 phút mà use case có |
| Definition of Done | "ví dụ < 5s": còn là ví dụ, chưa chốt |
| Story map | hoạt động là việc của hệ thống ("Nhận diện ý định"); phải là việc của người dùng ("Gửi yêu cầu") |

Tách lại (cỡ từng story do người làm ước lượng):

| Story | Là người tạo nội dung, tôi muốn... để... | AC chính |
|---|---|---|
| US-01 | gửi yêu cầu bằng chat để biết hệ thống hiểu loại nội dung nào | Cho đã đăng nhập, khi gửi "Tạo video về cà phê", thì hiện loại được đoán và nút xác nhận, chọn lại |
| US-02 | bổ sung thông tin qua form để không phải tự nghĩ cần nhập gì | Cho loại đã xác nhận, khi mở form, thì hiện ô bắt buộc và tùy chọn của loại đó; bỏ trống ô bắt buộc thì báo tại ô |
| US-03 | xem kịch bản nháp để biết nội dung sẽ sản xuất | Cho form hợp lệ, khi gửi, thì hiện kịch bản gồm tổng quan, ý tưởng, từng cảnh; sinh lỗi thì báo, giữ dữ liệu |
| US-04 | duyệt hoặc yêu cầu sửa để kịch bản đúng ý trước khi sản xuất | Cho có bản nháp, khi bấm Sửa và ghi yêu cầu, thì hiện bản mới; khi bấm Duyệt, thì kịch bản được lưu |

**Cần chốt:** danh sách loại nội dung chính thức; thế nào là dữ liệu vô nghĩa; thời gian chờ tối đa mỗi bước.

## 4. Sheet `UserStories` (mẫu B, 49 mục `US/UC-x.y`)

| Vấn đề | Ví dụ |
|---|---|
| Mã gộp `US/UC`: không biết mục là story hay use case | cả sheet |
| Không theo khuôn story; lẫn câu người dùng gõ, yêu cầu hệ thống, phi chức năng | 1.3, 7.2, 9.5 |
| Phi chức năng (nhật ký, bảo mật, giới hạn tải) viết thành story | nhóm 7 |
| AC chỉ có ở một số mục, nằm trong cột "Ghi chú cho MVP" | cột `I` |
| Ô chép trùng nhau | `E46` trùng `G46`; `I34` trùng `G34` |
| Số giới hạn rải ở AC, không có danh mục BR | 3.5 (10 ảnh), 7.6 (10 và 50 yêu cầu mỗi phút) |

Được: có phân nhóm theo năng lực, có ca cụ thể, nhiều AC có số đo.

Sửa: tách thành ba danh sách: story (theo khuôn, mã `US`), yêu cầu phi chức năng (mã `NFR`), quy tắc (mã `BR`). Use case mã `UC` và liên kết nhiều-nhiều với story.

## 5. Soát nhanh

Use case: tác nhân nằm ngoài hệ thống; tiền điều kiện đúng chức năng này; luồng chính chỉ một đường thành công; đủ thay thế, ngoại lệ, điều kiện sau; quy tắc có mã.

Story: một vai, một giá trị; tối đa 1 ngày công; AC theo Cho, Khi, Thì và đo được; mọi luồng ngoại lệ của use case có AC tương ứng.
