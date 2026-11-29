# Chuẩn Viết Tài Liệu Kỹ Thuật Cho Con Người (Human Technical Writing)

> **Loại: tham khảo.** Tài liệu này quy định cách soạn thảo mọi văn bản dành cho **con người** đọc (tài liệu đặc tả, hướng dẫn vận hành, README, giải thích kiến trúc, báo cáo phân tích và bàn giao).

## 1. Tách rạch ròi 2 đối tượng đọc: Người vs AI Agent

Không viết chung một giọng văn cho cả người lẫn máy:

| Tiêu chí | Viết cho **Con người** (`human`) | Viết cho **AI Agent** (`agent`) |
|---|---|---|
| Skill chính | `in-your-own-words` + `humanizer` | `writing-for-agents` |
| Mục tiêu | Đọc một lần là hiểu đúng bối cảnh, lý do và quyết định | Nạp đúng con trỏ file, ranh giới cấm/được, lệnh CLI |
| Cấu trúc | Bối cảnh → Vấn đề → Giải pháp → Bảng/ví dụ đối chiếu | Tầng chỉ dẫn ngắn, frontmatter, rule, pointer |
| Ví dụ | `README.md`, `docs/spec/**`, `docs/requirements/**`, `docs/product/**`, `docs/adr/**` | `AGENTS.md`, `SKILL.md`, `agents/roles/*.md` |

Vai có `writing_audience: "mixed"` (như `lead`, `architect`, `dev`, `dba`, `ai-eng`) phải kiểm tra xem file mình sắp mở thuộc nhóm nào trước khi chọn giọng viết.

---

## 2. Khung Diátaxis 4 dạng (không trộn lẫn trong một mục)

Trước khi đặt bút viết, chốt rõ tài liệu này giải quyết nhu cầu nào của người đọc:

1. **Tutorial (Học qua thực hành):** Dẫn người mới đi một mạch từ trạng thái trắng tới kết quả chạy được. Giữ lộ trình an toàn, không chen ngang các tùy chọn nâng cao.
2. **How-to Guide (Giải quyết một việc cụ thể):** Người đọc đã biết việc mình cần làm. Nêu điều kiện tiên quyết, các bước thao tác ngắn gọn, và cách kiểm chứng kết quả.
3. **Reference (Tra cứu chính xác):** Dành cho người đang tra thông số API, cấu hình JSON, bảng mã lỗi hoặc luồng trạng thái. Trình bày nhất quán, súc tích, tránh bình luận dài dòng.
4. **Explanation (Giải thích lý do & đánh đổi):** Làm rõ *vì sao* hệ thống chọn thiết kế này thay vì phương án khác, các ràng buộc dữ liệu, rủi ro và cách giảm thiểu.

---

## 3. Ba kỷ luật cốt lõi khi viết (`in-your-own-words`)

### 3.1 Grounding — Đặt nền trước khi gọi tên
- Luôn đi từ bài toán hoặc tình huống thực tế rồi mới gắn tên thuật ngữ kỹ thuật.
- Tránh mở đoạn bằng cụm từ kiểu *"Hệ thống sử dụng kiến trúc Event-Driven CQRS tối ưu..."* khi chưa giải thích sự kiện nào phát sinh và đọc/ghi tách nhau để giải quyết tắc nghẽn nào.

### 3.2 In Your Own Words — Hiểu thật bằng lời tự nhiên
- Diễn đạt lại yêu cầu hoặc đặc tả bằng **3–5 câu tự nhiên** trước khi thiết kế hay chia task.
- Không copy-paste nguyên văn prompt hoặc văn bản pháp quy dài dòng vào phần tóm tắt mà không rút trích ý chính.

### 3.3 Cite-or-Abstain — Khẳng định phải có nguồn Active
- Mọi quy tắc nghiệp vụ, tên trường, giới hạn số học phải chỉ rõ `file:dòng` từ nguồn Active (đã lọc bỏ `archive/`, `SUPERSEDED`, `cancelled`).
- Không rõ hoặc hai nguồn Active đá nhau → dừng viết, ghi rõ mục `[CẦN XÁC NHẬN]` kèm hai đường dẫn mâu thuẫn để hỏi người dùng.

---

## 4. Checklist đối chiếu: Văn AI Slop vs Văn Kỹ Thuật Cho Người Thật

Trước khi hoàn thành tài liệu, rà toàn văn theo bảng dưới đây (kết hợp skill `humanizer`):

| Dấu hiệu **AI Slop** (Cần xóa/viết lại) | Chuẩn **Văn Người Thật** (Cần đạt) |
|---|---|
| Mở bài sáo rỗng: *"Trong kỷ nguyên số..."*, *"Đóng vai trò xương sống..."* | Vào thẳng vấn đề: mục tiêu tài liệu này giải quyết gì, cho ai. |
| Lặp cấu trúc ba vế máy móc (*nhanh chóng, an toàn và hiệu quả*) | Nêu con số hoặc cơ chế cụ thể (vd: timeout 3s, rollback tự động). |
| Lạm dụng dấu gạch ngang dài (`—`) và ngoặc đơn chồng chéo | Tách câu ngắn gọn; dùng dấu chấm hoặc danh sách có chủ đích. |
| Câu bị động né chủ thể (*"Dữ liệu được xử lý và lưu trữ..."*) | Chỉ rõ chủ thể thực thi (*"`BatchProcessor` đọc file XML rồi ghi bảng `journal_entry`"*). |
| Tự khen không bằng chứng (*"giải pháp toàn diện, vượt trội"*) | Nêu rõ phạm vi đáp ứng và giới hạn chưa xử lý (trade-off). |
| Trích dẫn file/hàm theo trí nhớ hoặc dùng cụm *"theo quy chuẩn chung"* | Dẫn đúng `path/to/file:line` đã mở đọc thực tế. |
