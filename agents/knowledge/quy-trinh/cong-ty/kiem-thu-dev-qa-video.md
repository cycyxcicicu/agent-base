---
id: Design:cong-ty-video-kiem-thu-dev-qa
kind: Design
title: Kỹ thuật kiểm thử phần mềm cho Dev và QA (video đào tạo)
owner_role: lead
keywords: kiem thu phan mem dev va qa phan vung tuong duong gia tri bien bang quyet dinh pairwise testing doan loi unit test automation test
summary: Tóm tắt buổi đào tạo nội bộ về kỹ thuật kiểm thử phần mềm cho Dev và QA, hệ thống hóa các kỹ thuật hộp đen toán học (phân vùng tương đương, giá trị biên, bảng quyết định, chuyển trạng thái, pairwise), tư duy kiểm thử, vai trò trách nhiệm giữa Dev và QA trong dự án thực tế.
version: 1
---

> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

# Kỹ thuật kiểm thử phần mềm cho Dev và QA

## 1. Chủ đề và đối tượng
- **Chủ đề**: Kỹ thuật thiết kế ca kiểm thử (Testing Techniques) và tư duy phối hợp Dev - QA/QC [0:00].
- **Đối tượng**: Dev (cần tư duy test trước và sau khi code) và QA/QC (chuẩn hóa kỹ thuật hộp đen, tối ưu độ bao phủ) [1:09, 1:49, 1:04:14].
- **Mục tiêu**: Xóa thói quen "code xong mới nghĩ test", trang bị phương pháp toán học giảm số ca test nhưng tối đa phát hiện lỗi; phân định vai trò Automation test (QA) và Unit test (Dev) [2:06, 1:04:47].

## 2. Các phần của video kèm mốc thời gian
- `[0:00]` Khởi động: Mục tiêu, giáo trình cao học (92 trang), thực trạng tư duy test.
- `[3:00]` Khái niệm: Chuỗi lỗi (Error/Bug/Fault/Failure), Verification vs Validation, V-Model.
- `[13:40]` Tâm lý học kiểm thử: Khác biệt tư duy Dev vs QA, bẫy thiên kiến chủ quan.
- `[20:00]` Phân loại kiểm thử: Hộp đen, hộp trắng, hộp xám, kiểm thử hồi quy, phi chức năng.
- `[24:30]` Phân vùng tương đương (EP) & Phân tích giá trị biên (BVA).
- `[35:40]` Bảng quyết định (Decision Table) & Chuyển trạng thái (State Transition).
- `[45:10]` Kiểm thử theo cặp (Pairwise Testing) & Ma trận trực giao.
- `[53:00]` Kỹ thuật kinh nghiệm: Đoán lỗi (Error Guessing) & Free testing (~2h).
- `[56:30]` Quy trình báo cáo và vòng đời lỗi (Defect Lifecycle / Bug report).
- `[1:03:00]` Phân công thực tế: QA làm Automation test vs Dev tự viết Unit test.

## 3. Mọi quy tắc, quy trình, bước làm đúng thứ tự
1. **Chuỗi phát sinh lỗi** `[4:30]`: Con người sai lầm (Human Error) → Tạo khuyết tật tài liệu/code (Fault/Defect/Bug) → Hệ thống thực thi sai hỏng (Failure).
2. **Quy trình Verification và Validation** `[6:40]`:
   - *Verification* ("Doing things right"): QA thẩm định nội bộ từng bước theo đặc tả (Spec/SRS).
   - *Validation* ("Doing the right thing"): Thẩm định theo nhu cầu thực tế người dùng (UAT).
   - *Lệch pha đặc tả* `[8:30]`: Đặc tả sai thì Verification Pass nhưng bàn giao Validation sẽ Fail.
3. **Mô hình chữ V (V-Model) & Chiến lược hồi quy** `[10:15]`:
   - Yêu cầu ↔ System Test; Thiết kế ↔ Integration Test; Mã nguồn ↔ Unit Test.
   - Sửa code không chạy lại toàn bộ mù quáng; quy tắc là truy vết Data Flow và luồng nghiệp vụ liên quan để khoanh vùng kiểm thử hồi quy (Regression test) [12:00].
4. **Quy tắc tư duy Dev trước khi code (Checklist-first)** `[14:20]`:
   - Dev thường mắc bẫy thiên kiến, chỉ test ca chạy được (happy path) rồi giao [14:40].
   - *Bước 1*: Đọc yêu cầu, liệt kê toàn bộ ca test (happy path + edge cases + ngoại lệ) ra giấy/Notepad/comment [16:00].
   - *Bước 2*: Viết mã bám sát checklist.
   - *Bước 3*: Tự chạy lại checklist trước khi giao QA. Bài học: Kỹ sư nước ngoài dành 1 tuần viết test/checklist kỹ gần như 0 bug; Dev làm ẩu 3 ngày xong mất 3 ngày sửa lỗi bị đánh giá kém [17:40].
5. **Kỹ thuật Phân vùng tương đương (EP)** `[24:50]`:
   - *Bước 1*: Xác định miền dữ liệu đầu vào.
   - *Bước 2*: Chia thành các vùng tương đương hợp lệ (Valid) và không hợp lệ (Invalid).
   - *Bước 3*: Chọn 1 giá trị đại diện cho mỗi vùng; các giá trị cùng vùng giả định có cùng hành vi [26:15].
6. **Kỹ thuật Phân tích giá trị biên (BVA)** `[28:30]`:
   - Lỗi tập trung tại biên do nhầm lẫn toán tử (`>`, `>=`, `<`, `<=`) [29:00].
   - *Biên 2 giá trị*: Chọn giá trị ngay biên và sát biên ngoài [30:10].
   - *Biên 3 giá trị (biên mạnh)*: Chọn giá trị tại biên, biên - 1, biên + 1 (đoạn [1, 200] test: 0, 1, 2 và 199, 200, 201) [31:40].
   - *Quy tắc*: Kết hợp EP (phủ vùng giữa) và BVA (rà soát ranh giới) [34:20].
7. **Kỹ thuật Bảng quyết định (Decision Table)** `[35:50]`:
   - Áp dụng cho logic nhiều điều kiện kết hợp tạo nhiều hành động.
   - *Bước 1*: Liệt kê Conditions (đầu vào) và Actions (đầu ra).
   - *Bước 2*: Lập bảng $2^n$ tổ hợp quy tắc.
   - *Bước 3*: Rút gọn bảng: Nếu một điều kiện không ảnh hưởng kết quả khi điều kiện khác đã thỏa mãn (bản chất Don't care), gộp cột để giảm số ca test [37:45].
8. **Kỹ thuật Chuyển trạng thái (State Transition)** `[40:10]`:
   - Áp dụng cho đối tượng có vòng đời (Giỏ hàng, Đơn hàng, Tài khoản).
   - *Bước 1*: Xác định các trạng thái hợp lệ của thực thể.
   - *Bước 2*: Xác định sự kiện kích hoạt chuyển trạng thái (Trigger/Event).
   - *Bước 3*: Thiết kế ca test phủ toàn bộ chuyển đổi hợp lệ và bắt buộc kiểm tra chuyển đổi bất hợp lệ (ví dụ: Giỏ rỗng không thể bấm Thanh toán) [42:30].
9. **Kỹ thuật Kiểm thử theo cặp (Pairwise Testing)** `[45:15]`:
   - Giải quyết bùng nổ tổ hợp ($10^{20}$ ca test trên form 20 trường) [46:00].
   - *Nguyên lý*: Đa số lỗi phát sinh từ tương tác 2 biến đơn lẻ, hiếm khi do đồng thời ≥ 3 biến.
   - *Công thức xấp xỉ*: $N \approx \text{Max}_1 \times \text{Max}_2$ ($\text{Max}_1, \text{Max}_2$ là số giá trị lớn nhất của 2 trường trong form) [48:30]. Dùng tool hoặc Ma trận trực giao sinh ca test tối ưu [50:10].
10. **Kỹ thuật Đoán lỗi & Kiểm thử tự do (Error Guessing / Free Testing)** `[53:15]`:
    - Dựa vào kinh nghiệm, trực giác thử tình huống dị thường. Quy tắc: Time-box ~2 tiếng [54:20].
    - *Bắt buộc*: Phải bật phần mềm quay video màn hình; khi gặp lỗi chập chờn khó tái lập, video là căn cứ duy nhất để Dev phân tích sửa lỗi [55:10].
11. **Quy trình báo cáo lỗi (Defect Reporting)** `[57:10]`:
    - Phân mức nghiêm trọng: Nghiêm trọng (Crash/Hỏng hệ thống), Trung bình (Sai logic), Nhẹ (Lệch giao diện, text) [58:40].
    - Vòng đời: QA mở lỗi (Open) → Dev sửa lỗi (Fix) → QA xác minh (Verify) → QA đóng lỗi (Close). Dev không được tự ý đóng bug nếu QA chưa xác nhận [1:00:20].

## 4. Thuật ngữ và định nghĩa người giảng dùng
- **Verification** `[6:40]`: Thẩm định quy trình nội bộ ("Doing things right"), kiểm tra sản phẩm đúng theo đặc tả (Spec/SRS).
- **Validation** `[7:10]`: Thẩm định thực tế ("Doing the right thing"), kiểm tra sản phẩm đáp ứng đúng nhu cầu người dùng.
- **Phân vùng tương đương (EP)** `[24:50]`: Chia miền đầu vào thành các tập tương đương; chọn 1 giá trị đại diện cho mỗi tập.
- **Phân tích giá trị biên (BVA)** `[28:30]`: Kiểm tra các giá trị tại ranh giới và sát ranh giới giữa các phân vùng.
- **Bảng quyết định (Decision Table)** `[35:50]`: Bảng tổ hợp các điều kiện đầu vào tương ứng với hành vi đầu ra.
- **Chuyển trạng thái (State Transition)** `[40:10]`: Kiểm tra ứng xử hệ thống khi thực thể biến đổi trạng thái theo sự kiện.
- **Pairwise Testing (All-pairs)** `[45:15]`: Kiểm thử toàn bộ các cặp 2 yếu tố nhằm giảm số lượng ca test tổ hợp.
- **Error Guessing (Đoán lỗi)** `[53:15]`: Kiểm thử phi hình thức dựa trên kinh nghiệm về nơi dễ sinh lỗi.
- **Kiểm thử hồi quy (Regression Test)** `[12:00]`: Kiểm tra lại các luồng liên quan sau sửa code để bảo đảm không sinh lỗi mới.
- **Happy path / Happy case** `[14:40]`: Luồng thực thi chuẩn, dữ liệu hợp lệ, không phát sinh ngoại lệ.

## 5. Ví dụ và con số cụ thể
- **Bài toán Tam giác (EP & BVA)** `[31:40]`: Ba cạnh $a, b, c \in [1, 200]$. Biên cần test: 0 (ngoài), 1 (biên dưới), 2 (trong), 199 (trong), 200 (biên trên), 201 (ngoài).
- **Rút gọn Bảng quyết định vé tàu** `[37:00]`: 3 điều kiện (Đối tượng, Mùa, Chuyến) tạo $2^3 = 8$ ca test; sau khi rút gọn điều kiện không phụ thuộc giảm còn 6 ca.
- **Chuyển trạng thái Giỏ hàng** `[41:30]`: 4 trạng thái (Giỏ rỗng → Có hàng → Thanh toán → Hoàn tất/Hủy); 7 chuyển đổi hợp lệ và các ca bất hợp lệ (Giỏ rỗng bấm Thanh toán).
- **Pairwise Form đặt xe** `[47:20]`: Form 20 trường sinh $10^{20}$ ca test. Với màn hình đặt xe gồm 3 trường (Điểm đón: 4, Loại xe: 3, Thanh toán: 6), tổ hợp là $4 \times 3 \times 6 = 72$ ca; áp dụng $N \approx \text{Max}_1 \times \text{Max}_2 = 6 \times 4$ rút gọn còn 12–24 ca mà vẫn phủ hết các cặp.
- **Thời lượng Free testing** `[54:20]`: Giới hạn phiên test khoảng 2 tiếng.

## 6. Công cụ nhắc tới và cách dùng
- **Phần mềm quay màn hình** `[55:10]`: Bắt buộc bật khi Free test để lưu bằng chứng thao tác tái hiện lỗi bất định.
- **Mantis Bug Tracker** `[57:40]`: Hệ thống quản lý lỗi (nhắc thời trước), lưu trạng thái và phân công sửa bug.
- **Tool sinh Pairwise / Ma trận trực giao** `[50:10]`: Tool tự động sinh bộ test theo cặp từ bảng ma trận trực giao.
- **JUnit trong Java (Unit Test)** `[1:04:14]`: Dev dùng viết mã test tự động bọc API, logic nghiệp vụ, thủ tục CSDL.
- **Công cụ Automation Test** `[1:03:40]`: QA chuyên trách sử dụng chạy hàng nghìn ca kiểm thử hồi quy tự động.
- **Excel / Notepad** `[16:00, 1:04:47]`: Dev dùng phác thảo checklist ca test trước khi code, không cần form rườm rà.

## 7. Lưu ý và lỗi thường gặp
- **Bẫy tự tin của Dev** `[14:40]`: Chỉ test luồng thông thường (happy path), tự tin code đúng nên bỏ quên ngoại lệ và dữ liệu bất thường.
- **Thiếu bằng chứng khi test tự do** `[55:10]`: Free test không quay màn hình; gặp lỗi chập chờn không nhớ chuỗi thao tác khiến Dev không sửa được.
- **Lầm tưởng QA chỉ click tay** `[1:03:40]`: Hiểu sai vai trò QA; thực tế dự án lớn QA tập trung viết Automation test hồi quy.
- **Bùng nổ số ca test không cần thiết** `[46:00]`: Test vét cạn mọi tổ hợp thay vì dùng Pairwise hoặc Bảng quyết định.
- **Bỏ quên kiểm thử biên** `[29:00]`: Lỗi phổ biến nhất của Dev là nhầm lẫn toán tử biên (`>` thay vì `>=`, `<=` thay vì `<`).

## 8. Chỗ video nói khác slide đào tạo công ty
1. **Trọng tâm**: Video dùng slide cao học 92 trang chuyên sâu toán học ISTQB (EP, BVA, Decision Table, State Transition, Pairwise, Orthogonal Array) [0:50, 45:15]. Slide công ty (`Design:cong-ty-kiem-thu-tdd-atdd`) tập trung quy trình 7 bước trên TestLink và Mantis.
2. **Quy định công cụ**: Slide công ty bắt buộc dùng TestLink (chuẩn Keyword mã task, phân biệt Failed vs Blocked) và Mantis bắt buộc quản lý lỗi. Video không nhắc TestLink; chỉ nhắc Mantis thời xưa và khuyên Dev chỉ cần ghi chú Excel/Notepad [16:00, 57:40, 1:04:47].
3. **Phân định trách nhiệm**: Slide công ty phân chia việc kiểm thử thủ công chức năng. Video phản ánh thực tế: QA tập trung Automation test hồi quy hàng nghìn ca; Dev tự chịu trách nhiệm bằng Unit test Java bọc API/DDL [1:03:40, 1:04:14].
4. **Kỹ thuật kiểm thử**: Video bổ sung Pairwise testing và Ma trận trực giao giải quyết bùng nổ test case [45:15]. Slide công ty cập nhật các mô hình hiện đại như ATDD, kiểm thử Multi-Agent AI (Mock data, AI-evaluates-AI) mà video không có.

## 9. Chỗ nghe không rõ hoặc đoán
- `[6:40]` Âm thanh "đo in think day" / "đo in đơ zai thinh": Đoán là ngạn ngữ ISTQB *"Doing things right"* (Verification) và *"Doing the right thing"* (Validation).
- `[10:15]` Âm thanh "vi mô đèo": Đoán là mô hình V-Model.
- `[30:10]` Âm thanh "tu ve lưu" / "tri ve lưu": Đoán là kỹ thuật phân tích biên 2 giá trị (2-value) và 3 giá trị (3-value / Robust BVA).
- `[37:45]` Âm thanh "2 mũ 5 là 16": Đoán người giảng nói nhầm toán học (chính xác $2^4=16$ hoặc $2^5=32$).
- `[45:15]` Âm thanh "phe ngoai test tinh": Đoán là Pairwise Testing (All-pairs testing).
- `[47:20]` Âm thanh "mười mũ hai mươi": Nói hình tượng hóa số tổ hợp ca test ($10^{20}$) để nhấn mạnh bùng nổ tổ hợp.
- `[50:10]` Âm thanh "o thô gô no an rai": Đoán là Orthogonal Array (Ma trận trực giao).
- `[53:15]` Âm thanh "phi tét" / "e gơ rét sinh": Đoán là Free testing và Error Guessing.
- `[57:40]` Âm thanh "man tít": Đoán là hệ thống quản lý lỗi Mantis Bug Tracker.
- `[1:04:14]` Âm thanh "dép" / "du nít test": Đoán là Dev (Developer) và Unit Test.
