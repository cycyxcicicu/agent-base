# Tư duy Kỹ nghệ, Vùng ảnh hưởng & Đối kháng (Engineering Mindsets & Blast Radius)

Tài liệu chi tiết bổ trợ cho `AGENTS.md` §0, giúp giữ `AGENTS.md` gọn nhẹ mà vẫn bảo toàn đầy đủ nguyên tắc thiết kế và kiểm soát rủi ro.

## 1. Mô hình Cây & Vùng Ảnh Hưởng (Tree Model & Blast Radius)
- **Trunk Code (Thân & Rễ):** Core, Infra, Shared State, Auth, DB Schema, Network, Common Libs. Rủi ro lan tỏa cao (one-way door) → BẮT BUỘC **Deep Inspection** (soi kỹ từng dòng, phân tích side-effects, cấm Fast-Path bỏ qua review dù diff nhỏ).
- **Leaf Code (Nhánh Lá):** Isolated UI, Standalone Endpoint, Decoupled Worker. Vùng ảnh hưởng hẹp → BẮT BUỘC **Feature Gating** (bọc sau feature flag / kill-switch, mặc định `OFF`) và review **Fast-Skim** dựa trên `AGENTIC VALIDATION PROOF`.
- **Feature Gating by Default:** Mọi tính năng Leaf mới phải trả lời được: *"Nếu chạy sai trên Prod, tắt flag có rollback ngay lập tức mà không ảnh hưởng luồng cũ không?"*

## 2. Cơ chế Đối kháng Builder vs Breaker (1 Thằng Làm - 1 Thằng Phá)
- **Builder (Dev / Architect):** Thiết kế và giải trình: *"Tại sao code như này? Tối giản ra sao? Khi mở rộng thêm 10 kênh/nghiệp vụ nữa có phải sửa hàm cũ không (Open-Closed Principle)?"*
- **Breaker (QA / Adversarial Reviewer):** Chạy ở subagent độc lập ngữ cảnh (`zero-context`), chỉ đọc diff + spec + hard-rules để bẻ gãy bằng Edge Cases, Null, Race Condition, Deadlock, tiền lẻ làm tròn, 10x Scale OOM và gian lận test; bỏ qua lỗi format nhỏ (nits).

## 3. 5 Trụ cột Tư duy Kỹ nghệ (The 5 Engineering Mindsets)
1. **Deep Modules (John Ousterhout):** Interface mỏng, nông, đơn giản; implementation sâu, giấu kín phức tạp. Chống shallow modules (wrapper rỗng chuyển tiếp).
2. **Data-Shape First (Linus Torvalds):** Khóa Data Contract, Schema và cấu trúc dữ liệu chuẩn trước khi viết logic; cấm chắp vá flag tạm bợ.
3. **Subtraction First / Occam's Razor:** Code súc tích nhất giải quyết trọn vẹn vấn đề; một quyết định logic chỉ sống ở một nơi duy nhất (Single Source of Truth).
4. **Inversion / Pre-Mortem:** Luôn hỏi *"Tính năng này sẽ chết/sập ở đâu khi chạy thật?"* (Null, Concurrency, Timeout, OOM, Leak) trước khi gõ code.
5. **Make it Work → Make it Right → Make it Fast:** Sau khi test xanh, bắt buộc refactor sạch: áp dụng Strategy Pattern/Polymorphism, hàm $\le 45$ dòng, lồng nhau $\le 3$ tầng.
