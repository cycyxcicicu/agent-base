---
name: liquibase-gdt
description: Viết changeset Liquibase, migration, thêm cột, đổi schema, file SQL và rollback cho các service Java của gdt-workspace (PostgreSQL). Dùng khi đụng changelog, changeset, liquibase, migration DB.
---

# Liquibase cho gdt-workspace

Nguồn chuẩn: `doc/architecture/engineering/liquibase-conventions.md` (đọc trước khi viết).

## Quy tắc bắt buộc
- Changeset mới có `author: ducnvh`. Không sửa ID, author, nội dung changeset đã apply (sẽ lỗi checksum).
- Một thay đổi logic = một changeset = một file SQL, kèm file `.rollback.sql` khi repo yêu cầu.
- Một cây changelog trung tính môi trường, tham chiếu SQL bằng `relativeToChangelogFile: true`. ID ổn định, ví dụ `3.create-content-jobs`.
- SQL kiểu PostgreSQL (`UUID`, `TIMESTAMPTZ`, `JSONB`), mỗi cột hoặc ràng buộc một dòng, kết thúc bằng `;`, đặt tên tường minh cho ràng buộc và index.
- SQL chạy lặp lại được: `IF NOT EXISTS`, `ON CONFLICT DO NOTHING`, `DROP CONSTRAINT IF EXISTS`.
- Không dùng `runOnChange` cho migration tạo bảng. Tránh khóa bảng lớn: đánh giá riêng migration trên bảng lớn. Khóa ngoại nằm trong ranh giới CSDL của service. Chỉ seed metadata hệ thống ổn định, không seed tài khoản hay bí mật.
- Tên file SQL của accounting-service: `YYYYMMDD.NN-<mô-tả>.sql` kèm `.rollback.sql`.
- Không tự chạy migration lên CSDL dùng chung. Viết lại lịch sử changeset chỉ khi người dùng duyệt rõ.

## Checklist trước khi báo xong
- [ ] Đọc changeset gần nhất để theo đúng ID và tên file.
- [ ] Có rollback hoặc ghi lý do không rollback được.
- [ ] Không đụng changeset cũ (xem `git diff`).
- [ ] Chạy `liquibase-guard.py` nếu repo có.
