---
name: cap-nhat-skill
description: Cập nhật skill từ repo nguồn. Dùng khi người dùng bảo cập nhật, đồng bộ, kiểm tra bản mới của skill hay repo skill.
---

# Cập nhật skill

Dùng `scripts/cap-nhat-skill.py`. Không viết script tạm mới cho việc này; thiếu gì thì sửa chính script đó và thêm test.

1. `python3 scripts/cap-nhat-skill.py` để xem (chỉ đọc). Cuối báo cáo có sẵn lệnh `fetch` và `pull --ff-only`.
2. Chạy từng lệnh git đó thẳng, không bọc trong vòng lặp hay script.
3. Chạy lại bước 1, đọc các dòng đáng ngờ, rồi `--apply`.
4. Skill "ĐÃ SỬA TAY": cho người dùng xem phần khác trước; chỉ dùng `--apply --de <tên>` khi họ đồng ý.
5. `python3 scripts/refresh.py`, `python3 scripts/check-skills.py`, rồi chạy test.

Mã đi kèm skill bên thứ ba không chạy khi chưa đọc.
