# Cổng Đủ Thông Tin Trước Khi Code (Ready-to-Code Gate)

Tài liệu chuẩn hóa **khi nào AI được phép bắt tay sửa code**, cách AI xử lý khi prompt người dùng chưa rõ ràng hoặc còn thiếu dữ kiện, và sổ ghi nhận để tối ưu dần cho các lần sau.

---

## 1. Nguyên tắc cứng

1. **Cấm code mù quáng:** Khi thiếu thông tin cốt lõi thuộc ngưỡng bắt buộc bên dưới, AI **phải dừng lại báo người dùng**, tuyệt đối không tự đoán nghiệp vụ rồi sửa code.
2. **Tự tra code trước khi hỏi (As-Is First):** Trước khi đặt câu hỏi, AI phải tự đọc mã nguồn, cấu hình hoặc tài liệu sẵn có trong repo để tự điền trạng thái hiện tại. Không hỏi những thứ có thể tự tra được.
3. **Hỏi gọn, đúng trọng tâm:** Chỉ hỏi phần còn thiếu, tối đa **3–5 câu ngắn**, ưu tiên đưa **3 phương án (A/B/C) + 1 khuyến nghị** để người dùng chốt nhanh trong vài giây.

---

## 2. Ngưỡng Ready-to-Code (Khi nào được phép code?)

### Làn 1 — Fix bug / Sửa cục bộ (1 chức năng độc lập)
Chỉ áp dụng khi **chỉ ảnh hưởng đúng 1 chức năng/luồng độc lập** (không đụng hàm/logic dùng chung, không đổi API contract, DB schema hay phân quyền). Cần đủ **3/3** mục sau là được code ngay:
1. **Lỗi / hiện tượng cụ thể:** Ảnh màn hình, log lỗi, hoặc mô tả sai ở đâu.
2. **Hành vi đúng mong muốn:** Đáng lẽ phải hiển thị/trả về/xử lý thế nào.
3. **Mỏ neo xác định vị trí:** Tên màn hình, API, nút bấm, mã lỗi hoặc tên file/hàm *(nếu người dùng chỉ nêu tên tính năng, AI tự tra codebase và lần vết xem có lan sang chức năng khác không)*.

### Làn 2 — Ảnh hưởng nhiều chức năng / Logic dùng chung / Tính năng mới
Bắt buộc áp dụng khi sửa **từ $\ge 2$ chức năng**, đụng **hàm/component/service dùng chung**, hoặc thay đổi **DB, API contract, phân quyền, tích hợp ngoài** *(dù chỉ sửa 1 file cũng thuộc Làn 2 nếu nhiều chức năng gọi chung file đó)*. Phải đủ **5/5** mục sau mới được code; thiếu bất kỳ mục nào → **chặn code & hỏi lại**:
1. **Mục tiêu & Phạm vi (In / Out Scope):** Làm cái gì và **không** làm cái gì (tránh sửa lan).
2. **Luồng & Dữ liệu (Input → Rule → Output / Quyền):** Đầu vào gồm gì, quy tắc xử lý/phân quyền ra sao, kết quả trả về hoặc trường DB/API thay đổi thế nào.
3. **Ca biên & Ca lỗi (Edge & Error Cases):** Dữ liệu rỗng, trùng lặp, sai quyền, lỗi hệ thống thì xử lý/báo lỗi gì.
4. **Tiêu chí nghiệm thu (AC đo được):** Xong thì kiểm chứng bằng cách nào (test case, luồng UI, HTTP status/response) để xác nhận đúng.
5. **Danh sách chức năng bị ảnh hưởng & Kiểm soát hồi quy (Blast Radius):** Liệt kê rõ chỗ sửa tác động đến **những chức năng/màn hình/service/job nào** đang gọi chung (không đo bằng số file); có cần giữ tương thích ngược cho chức năng khác không.

---

## 3. Quy trình 3 bước khi prompt chưa chuẩn / thiếu ý

1. **Bước 1 — AI tự điền *As-Is* & lần vết chức năng bị ảnh hưởng:** Tìm đọc code/doc liên quan và truy ngược các điểm gọi (`callers`/`consumers`) để xác định **những chức năng nào bị ảnh hưởng**, từ đó chốt đúng Làn 1 hay Làn 2.
2. **Bước 2 — Phản hồi theo đúng khung 4 mục (cấm sửa file ở bước này):**
   - **Tôi hiểu bạn muốn:** Diễn giải lại yêu cầu bằng ngôn ngữ nghiệp vụ rõ ràng (1–2 câu).
   - **Đã rõ (từ prompt + đã tra code):** Liệt kê ngắn những gì đã chắc chắn.
   - **Đang thiếu (lý do chặn code):** Chỉ rõ đang thiếu mục nào trong ngưỡng 3/3 (Làn 1) hoặc 5/5 (Làn 2).
   - **Câu hỏi chốt nhanh:** Đánh số 1..N (tối đa 5 câu), ưu tiên trắc nghiệm A/B/C kèm lựa chọn khuyến nghị.
3. **Bước 3 — Xác nhận rồi mới làm:** Chỉ khi người dùng trả lời đủ ngưỡng (hoặc chốt rõ phương án/chấp nhận mặc định), AI mới chuyển sang sửa code và kiểm thử.

---

## 4. Mẫu prompt gọn 4 dòng (cho người dùng đi thẳng vào code)

```text
- Mục tiêu & Phạm vi: [Làm gì / Không làm gì]
- Luồng & Dữ liệu: [Input -> Rule/Quyền -> Output hoặc DB/API]
- Ca biên / Lỗi: [Rỗng / Trùng / Sai quyền -> xử lý sao]
- Tiêu chí xong (AC): [Cách kiểm chứng đạt]
```

---

## 5. Prompt Lessons — Sổ ghi nhận & tối ưu dần

Sau mỗi lần làm việc mà phát hiện prompt ban đầu hay thiếu cùng một kiểu dữ kiện hoặc AI từng hiểu lệch, thêm 1 dòng vào bảng dưới đây để mọi phiên sau chủ động hỏi chặn đúng điểm đó từ lượt đầu:

| Ngày | Kiểu thông tin hay bị thiếu / hiểu lệch | Hệ quả nếu tự đoán | Câu hỏi / mẫu bổ sung cho lần sau |
|---|---|---|---|
| 2026-12-14 | Phân loại mức độ rủi ro theo "số file sửa" thay vì "số chức năng bị ảnh hưởng" | Sửa 1 file dùng chung nhưng làm hỏng nhiều chức năng khác mà không được đánh giá hồi quy | Luôn truy vết điểm gọi trước để liệt kê **các chức năng bị ảnh hưởng**; đụng logic dùng chung hoặc ≥ 2 chức năng là buộc qua Làn 2 |
| *Ví dụ* | *Chưa chốt hành vi khi dữ liệu rỗng hoặc trùng* | *Code theo happy-path, QA test ca biên bị fail* | *Hỏi ngay: Khi trùng/rỗng thì chặn báo lỗi hay tự bỏ qua/ghi đè?* |
