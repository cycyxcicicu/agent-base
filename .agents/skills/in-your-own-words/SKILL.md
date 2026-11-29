---
name: in-your-own-words
description: "Đọc hiểu, tóm tắt bằng lời tự nhiên, viết tài liệu kỹ thuật hướng người đọc (Diátaxis + Grounding + humanizer) và kiểm chứng trích dẫn Cite-or-Abstain."
---

# In Your Own Words

Kỹ năng giúp Agent **hiểu thật trước khi làm** và **viết cho con người dễ đọc**, không sao chép rập khuôn câu chữ yêu cầu hay nhồi nhét thuật ngữ AI.

## Khi nào bắt buộc dùng

- Trước khi thiết kế hoặc viết code cho task vừa/lớn (làm Comprehension Check 3–5 câu).
- Khi viết tài liệu dành cho người đọc (`README.md`, `docs/spec/**`, `docs/requirements/**`, `docs/product/**`, báo cáo phân tích, tài liệu bàn giao).
- Khi giải thích quy trình/luồng nghiệp vụ từ nhiều tài liệu dự án có nguy cơ cũ/mới chồng chéo.

> Phân biệt rạch ròi: Viết hướng dẫn cho **AI Agent** (`AGENTS.md`, `SKILL.md`) dùng skill `writing-for-agents`; viết cho **con người** dùng `in-your-own-words` kết hợp `humanizer`.

---

## Chế độ 1 — Comprehension Check (Hiểu thật trước khi thiết kế/code)

Trước khi vẽ sơ đồ hay mở file sửa code cho bài toán phức tạp, dừng 1 nhịp để diễn đạt lại bằng ngôn ngữ tự nhiên trong **3 đến 5 câu**:

1. **Bài toán thật sự là gì?** Người dùng hoặc hệ thống đang gặp vướng mắc gì ở đâu, mục tiêu cuối cùng giải quyết điều gì?
2. **Ranh giới không làm?** Phần nào cố tình đứng ngoài phạm vi đợt này để tránh phình scope?
3. **Dữ liệu và luồng tác động chính?** Dữ liệu vào từ đâu, đi qua bước biến đổi nào, ghi ra bảng/API/file nào, và rủi ro gãy nằm ở mắt xích nào?

**Cấm tuyệt đối:**
- Chép nguyên văn hoặc đảo trật tự từ trong prompt của người dùng rồi coi như đã hiểu.
- Nhảy thẳng vào liệt kê tên class/file/pattern khi chưa trả lời được 3 ý trên bằng tiếng Việt mạch lạc.

---

## Chế độ 2 — Human-First Synthesis (Tổng hợp theo Diátaxis & Grounding)

Khi biến kiến thức kỹ thuật thành tài liệu cho người đọc:

### 1. Grounding khái niệm trước thuật ngữ
- Đi từ **bối cảnh cụ thể → vấn đề → tên khái niệm/cơ chế**, tránh mở đầu bằng một chuỗi từ viết tắt hoặc thuật ngữ trừu tượng chưa được giải thích.
- Dùng động từ chủ động, nêu rõ ai/module nào làm gì; giữ câu ngắn, mỗi đoạn tập trung một ý.

### 2. Chọn đúng 1 trong 4 dạng Diátaxis (không trộn lẫn trong một bài)
| Dạng | Mục tiêu của người đọc | Đặc điểm bắt buộc |
|---|---|---|
| **Tutorial** | Mới tiếp cận, muốn tự tay chạy ra kết quả đầu tiên | Từng bước chắc chắn chạy được, bỏ qua ngoại lệ nâng cao |
| **How-to** | Đã hiểu cơ bản, cần xử lý một việc cụ thể | Mở đầu bằng điều kiện cần, đi thẳng vào thao tác và cách kiểm chứng |
| **Reference** | Đang làm việc, cần tra cứu chính xác tham số/API/schema | Ngắn, chuẩn xác, bảng biểu thống nhất, không pha giải thích dài |
| **Explanation** | Muốn hiểu *tại sao* hệ thống thiết kế như vậy | So sánh phương án, lý do đánh đổi (trade-off), sơ đồ luồng nếu cần |

### 3. Kết hợp `humanizer` loại bỏ AI slop
- Rà và cắt bỏ: lời mở đầu sáo rỗng ("trong bối cảnh chuyển đổi số...", "đóng vai trò then chốt..."), liệt kê ba vế máy móc lặp lại, lạm dụng gạch ngang dài (`—`), câu bị động né chủ thể.
- Sau khi viết xong, tự đối chiếu lại với `agents/knowledge/quy-trinh/human-technical-writing.md`.

---

## Chế độ 3 — Cite-or-Abstain (Có nguồn mới khẳng định)

Mọi nhận định về quy tắc nghiệp vụ, trạng thái dữ liệu, tên trường hay luồng xử lý của dự án phải tuân thủ 3 bước:

1. **Lọc nguồn Active trước**: Ưu tiên `DOC-INDEX.json`, `doc-preflight.py` / `tim-tai-lieu.py`; bỏ qua tuyệt đối thư mục `archive/`, tài liệu gắn nhãn `SUPERSEDED`, `cancelled` hoặc bản nháp cũ.
2. **Trích dẫn `file:dòng` đã đọc thật**: Mọi khẳng định quan trọng phải gắn tọa độ cụ thể (ví dụ `docs/spec/uc-05.md:42-58`). Không trích dẫn đường dẫn hay số dòng theo trí nhớ.
3. **Thiếu nguồn hoặc mâu thuẫn → DỪNG (Abstain)**: Nếu chưa đọc được nguồn Active hoặc phát hiện hai tài liệu Active nói ngược nhau, ghi rõ chỗ trống/mâu thuẫn và hỏi người dùng hoặc vai chủ vùng. **Cấm suy đoán lấp chỗ trống.**

---

## Checklist tự kiểm trước khi bàn giao tài liệu

- [ ] Đã tóm tắt được vấn đề trong 3–5 câu bằng lời tự nhiên, không chép đề bài.
- [ ] Xác định rõ bài viết phục vụ **con người** và thuộc đúng 1 dạng **Diátaxis**.
- [ ] Khái niệm mới được đặt bối cảnh (Grounding) trước khi dùng thuật ngữ chuyên sâu.
- [ ] Mọi con số, tên trường, luật nghiệp vụ đều có nguồn `file:dòng` Active kèm theo.
- [ ] Đã loại sạch mẫu văn phong AI sáo rỗng theo `humanizer`.
