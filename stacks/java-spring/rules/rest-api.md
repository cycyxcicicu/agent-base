---
paths:
  - "**/*Controller.java"
---
- URL dùng danh từ số nhiều, không đặt động từ vào path; `GET` không kèm request body.
- Tách riêng Request/Response DTO, validate đầu vào (`@Valid`), không lộ Entity trực tiếp.
- Trả đúng HTTP status code (`200/201/400/403/404/409/422`), không trả `200` khi lỗi.
- Danh sách bắt buộc hỗ trợ phân trang (`page`, `size`, `sort`) và định dạng lỗi thống nhất.
- Skill chuẩn cần nạp khi thiết kế/sửa REST API: `api-design`.
