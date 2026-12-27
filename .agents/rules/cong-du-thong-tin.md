---
trigger: always_on
description: "Cổng đủ thông tin: thiếu dữ kiện cốt lõi thì hỏi, không code mù."
---

# Cổng Đủ Thông Tin Trước Khi Code (Ready-to-Code Gate)

> **Quy tắc bắt buộc:** Thiếu thông tin cốt lõi → **DỪNG HỎI, CẤM CODE MÙ QUÁNG**. Tài liệu đầy đủ: `~/Documents/agent-base/agents/protocols/definition-of-ready.md`.

## 1. Ngưỡng được phép code (phân làn theo phạm vi ảnh hưởng chức năng, không đếm số file)
- **Làn 1 (Fix bug / Sửa cục bộ đúng 1 chức năng độc lập) — đủ 3/3:** (1) Lỗi/hiện tượng cụ thể · (2) Hành vi đúng mong muốn · (3) Mỏ neo vị trí *(chỉ áp dụng khi không đụng logic dùng chung, không đổi API/DB/phân quyền)*.
- **Làn 2 (Ảnh hưởng ≥ 2 chức năng / Logic dùng chung / Tính năng mới / DB–API–Quyền) — đủ 5/5:** (1) Mục tiêu & In/Out scope · (2) Luồng Input→Rule/Quyền→Output/DB–API · (3) Ca biên & Ca lỗi · (4) AC đo được · (5) Danh sách chức năng bị ảnh hưởng & tương thích ngược.

## 2. Khi prompt chưa chuẩn / thiếu ý
1. **Tự tra codebase/doc & lần vết điểm gọi trước** để nắm *As-Is* và xác định **những chức năng nào bị ảnh hưởng** (từ đó chốt Làn 1 hay Làn 2; không hỏi thứ có thể tự tra được).
2. **Chưa sửa file vội** — trả lời gọn theo 4 mục: *Tôi hiểu bạn muốn* · *Đã rõ* · *Đang thiếu (chặn code)* · *Câu hỏi chốt nhanh* (≤ 5 câu, ưu tiên chọn A/B/C + 1 khuyến nghị).
3. Chỉ bắt đầu sửa code sau khi người dùng chốt đủ ngưỡng.
4. Nếu phát hiện kiểu thiếu thông tin lặp lại gây hiểu lệch, đề xuất ghi 1 dòng vào bảng **Prompt Lessons** trong `definition-of-ready.md` để tối ưu cho lần sau.
