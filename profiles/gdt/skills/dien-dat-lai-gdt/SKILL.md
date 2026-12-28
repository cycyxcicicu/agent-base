---
name: dien-dat-lai-gdt
description: Cổng diễn đạt lại hiểu biết bằng lời của mình cho nhiệm vụ phức tạp, mơ hồ hoặc đa thực thể: làm rõ mục tiêu, phạm vi, giả định, câu hỏi mở, tiêu chí xong, rủi ro và yêu cầu ngầm dự án gdt-workspace; áp dụng khi học tri thức hay tài liệu mới.
---

# Diễn Đạt Lại Hiểu Biết Trước Khi Làm (`dien-dat-lai-gdt`)

## 1. Điều kiện kích hoạt và miễn trừ Fast-Path

**Kích hoạt bắt buộc** khi nhận yêu cầu từ người dùng có **ít nhất 1 tín hiệu** sau:
- **Từ khóa mơ hồ / mở rộng:** "cải thiện", "tối ưu", "làm lại", "bổ sung", "xử lý giúp", "thêm tính năng", "nâng cấp", "đồng bộ", "tích hợp" mà chưa chốt tiêu chí xong.
- **Độ dài & thiếu mỏ neo:** câu giao việc dài $\ge 15$ từ nhưng không có tên file, tên hàm, dòng code, ảnh lỗi hay log lỗi cụ thể.
- **Nhiều thực thể / nhiều tầng:** chạm $\ge 2$ thực thể nghiệp vụ, $\ge 2$ màn hình/API/bảng DB, hoặc đụng Trunk Code (schema DB, auth, shared lib, API dùng chung).
- **Học tri thức mới:** vừa đọc một nút tri thức, ADR, hoặc tài liệu UC mới trước khi áp dụng vào thiết kế/code.

**Bỏ qua (Fast-Path theo `AGENTS.md`)** — **KHÔNG kích hoạt** cho các việc nhỏ có mỏ neo rõ:
- Có ảnh chụp lỗi, stack trace hoặc log lỗi kèm tên file/class/endpoint cụ thể.
- Sửa cục bộ đúng một chức năng Leaf (sửa chữ, sửa typo, sửa nhãn i18n, chỉnh CSS cục bộ, vá 1 điều kiện rõ ràng).

---

## 2. Khung diễn đạt lại sáu ý

Trước khi lập kế hoạch chi tiết hoặc sửa code, xuất đúng 6 mục sau bằng **lời của mình**:

1. **Mục tiêu một câu:** Nêu kết quả nghiệp vụ cuối cùng cần đạt cho ai, để giải quyết vấn đề gì.
2. **Phạm vi làm và không làm:** Liệt kê rõ phần sẽ làm trong đợt này và phần cố ý không đụng tới để chặn phình phạm vi.
3. **Giả định đang dùng:** Nêu các giả định về dữ liệu, luồng hiện tại, quyền hạn hoặc môi trường đang mặc định là đúng.
4. **Câu hỏi còn mở:** Tối đa 3 câu hỏi quyết định nghiệp vụ/kỹ thuật còn thiếu; **mỗi câu bắt buộc kèm khuyến nghị mặc định** để người dùng chọn nhanh.
5. **Tiêu chí xong đo được:** Nêu điều kiện kiểm chứng cụ thể (test nào chạy xanh, API/UI trả về gì, cổng kiểm nào pass).
6. **Rủi ro lớn nhất:** Chỉ ra 1 rủi ro có tác động nặng nhất (khóa bảng DB, vỡ tương thích ngược, sai trạng thái đơn, OOM...) và hướng chặn.

---

## 3. Quy tắc bắt buộc

- **Dùng lời của mình, không chép nguyên văn:** Diễn giải lại ý đồ nghiệp vụ và kỹ thuật; tuyệt đối không lặp lại nguyên câu giao việc của người dùng.
- **Nêu yêu cầu ngầm của dự án:** Trước khi viết 6 dòng, rà nhanh `AGENTS.md` và hồ sơ UC liên quan trong `doc/features/<UC>/` (hoặc `.ai-rules/du-an/`) để lôi ra các ràng buộc người dùng không nói nhưng dự án bắt buộc (ví dụ: Liquibase `author: ducnvh`, timezone `Asia/Ho_Chi_Minh`, `OrderStage` vs `OrderProcessStatus`, feature flag mặc định OFF cho Leaf mới, giới hạn batch 1.000 bản ghi).
- **Cổng dừng chờ xác nhận:** Chỉ làm tiếp bước thiết kế/code sau khi người dùng xác nhận (hoặc trả lời các câu hỏi mở), trừ trường hợp việc thuộc Fast-Path.

---

## 4. Phiên bản học tri thức mới

Sau khi đọc một nút tri thức (`agents/knowledge/`), ADR hoặc tài liệu đặc tả mới:
1. **Viết 5 dòng bằng lời của mình:**
   - Dòng 1: Bản chất vấn đề mà tài liệu/nút tri thức này giải quyết.
   - Dòng 2: Quy tắc cốt lõi hoặc cơ chế hoạt động chính.
   - Dòng 3: Điều kiện áp dụng / ngoại lệ quan trọng.
   - Dòng 4: Bẫy hay gặp nếu làm sai.
   - Dòng 5: Mối liên hệ với quy ước khác của dự án.
2. **Một ví dụ áp dụng vào dự án:** Nêu 1 tình huống cụ thể trong `gdt-workspace` (ví dụ `accounting-service` hoặc hồ sơ UC) sẽ dùng tri thức đó như thế nào.
3. **Tự đối chiếu với nguồn:** So lại 5 dòng vừa viết với tài liệu gốc để kiểm tra xem có bịa thêm chi tiết, sót điều kiện biên hay hiểu ngược thuật ngữ nào không; nếu lệch thì sửa ngay trước khi dùng.

---

## 5. Ví dụ tốt và xấu (dự án `gdt-workspace`)

**Đề bài người dùng:** *"Thêm lọc theo trạng thái cho màn hình đơn."*

### Ví dụ XẤU (chép lại nguyên văn, bỏ sót yêu cầu ngầm)
> - Mục tiêu: Thêm bộ lọc theo trạng thái cho màn hình đơn hàng.
> - Phạm vi: Sửa màn hình đơn và API lấy danh sách đơn.
> - Giả định: Hệ thống đã có trường trạng thái.
> - Câu hỏi: Bạn muốn lọc những trạng thái nào?
> - Tiêu chí xong: Lọc được trạng thái trên màn hình.
> - Rủi ro: Có thể chậm query.

*Lý do xấu:* Lặp lại nguyên chữ "thêm lọc theo trạng thái cho màn hình đơn", không phân biệt `OrderStage` và `OrderProcessStatus` trong `accounting-service`, câu hỏi mở không có khuyến nghị mặc định, tiêu chí xong không đo được.

### Ví dụ TỐT (diễn đạt lại bằng lời của mình, có yêu cầu ngầm)
> 1. **Mục tiêu một câu:** Giúp vận hành/CSKH thu hẹp nhanh danh sách đơn hàng trên giao diện theo từng bước xử lý hoặc nhóm kết quả cuối thay vì phải cuộn tìm thủ công.
> 2. **Phạm vi làm và không làm:** Làm bộ lọc đa chọn ở API truy vấn danh sách đơn (`accounting-service`) và thanh lọc trên UI danh sách đơn; **không** thay đổi luồng chuyển trạng thái đơn và **không** thêm màn hình báo cáo mới.
> 3. **Giả định đang dùng:** Màn hình đơn đang dùng dữ liệu từ `accounting-service`, nơi đơn hàng tách thành 2 lớp là giai đoạn xử lý (`OrderStage`) và nhóm trạng thái kết quả (`OrderProcessStatus`), cùng dữ liệu phân trang hiện có.
> 4. **Câu hỏi còn mở:**
>    - *Q1:* Cần lọc theo `OrderStage` (8 bước như `NEW`, `JNT_EXPORT`, `DELIVERY`...) hay `OrderProcessStatus` (`NEW`, `IN_PROGRESS`, `SUCCESSFUL`, `CANCELLED`, `RETURN`), hay cả hai? *(Khuyến nghị mặc định: lọc theo `OrderProcessStatus` ở chế độ cơ bản, mở rộng `OrderStage` trong bộ lọc nâng cao).*
>    - *Q2:* Có cần lưu trạng thái bộ lọc vào URL query params để chia sẻ link/F5 không mất lọc không? *(Khuyến nghị mặc định: có, đồng bộ qua URL query params).*
> 5. **Tiêu chí xong đo được:** API trả đúng tập đơn khớp bộ lọc với test tích hợp xanh (`-Dtest=...`), không sinh N+1 query, UI hiển thị đúng số lượng và giữ lọc khi tải lại trang, `Console errors: 0`, `verify-repos.py` PASS.
> 6. **Rủi ro lớn nhất:** Truy vấn lọc trên bảng đơn hàng lớn gây quét toàn bảng (full table scan) nếu thiếu index phù hợp; hướng chặn là kiểm tra execution plan và giữ phân trang keyset/giới hạn trang rõ ràng.
