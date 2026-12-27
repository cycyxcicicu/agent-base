---
paths:
  - "docs/**/*.md"
  - "doc/**/*.md"
---
# Quy chuẩn Viết Tài Liệu 2 Lượt (Grounding + Khử văn AI)

Mọi tài liệu đặc tả nghiệp vụ (SRS/FDD) hoặc tài liệu kỹ thuật/ADR đều phải đi qua **2 lượt bắt buộc**:

1. **Lượt 1 — Grounding (`in-your-own-words`, Cite-or-Abstain):**
   - Mọi khẳng định về luồng nghiệp vụ, API, bảng DB hoặc hành vi hệ thống phải bám nguồn thật (file/dòng code, tài liệu gốc, số đo đã chạy).
   - Không tự suy diễn lấp chỗ trống; thiếu dữ kiện thì ghi rõ `[CẦN XÁC NHẬN]`.
2. **Lượt 2 — Khử văn phong AI (`humanizer`):**
   - Xóa các câu mở đầu/kết luận hoa mỹ, sáo rỗng ("trong bối cảnh...", "đóng vai trò then chốt...").
   - Bỏ liệt kê 3 vế máy móc, bỏ từ đệm phóng đại; dùng câu chủ động, ngắn gọn, đi thẳng vào quy tắc, bảng trạng thái và ca biên.
   - Giữ nhất quán thuật ngữ theo Domain Glossary của dự án.
3. **Đối chiếu Golden Example trước khi bàn giao:**
   - Đặc tả nghiệp vụ: tham khảo `agents/templates/golden-examples/srs-nghiep-vu-mau.md`.
   - Tài liệu kỹ thuật / ADR: tham khảo `agents/templates/golden-examples/tai-lieu-ky-thuat-adr-mau.md`.
