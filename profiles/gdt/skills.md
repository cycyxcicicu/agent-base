# Sổ đăng ký skill — Profile `gdt`

Các skill đặc thù của hệ sinh thái `gdt-workspace`, được tách khỏi `.agents/skills/` dùng chung để tránh rò rỉ domain khi bootstrap sang dự án khác.

| Skill | Nguồn (URL) | Phiên bản hoặc mã commit | Ngày duyệt | Người duyệt | Vai được dùng | Có script không | Ghi chú |
|---|---|---|---|---|---|---|---|
| accounting-service-gdt | Nội bộ gdt-workspace | local | 2026-11-29 | User | dev, architect, ba, analyst, qa | Không | Quy tắc đơn hàng, OrderStage, blacklist HNL, tách địa chỉ, J&T, Pancake, đối soát trong accounting-service |
| dien-dat-lai-gdt | Nội bộ gdt-workspace | local | 2026-11-29 | User | lead, ba, analyst, architect | Không | Cổng diễn đạt lại hiểu biết cho yêu cầu phức tạp/mơ hồ trong gdt-workspace |
| liquibase-gdt | Nội bộ gdt-workspace | local | 2026-11-29 | User | dev, dba, architect | Không | Quy tắc changeset Liquibase PostgreSQL (author ducnvh, cấm sửa changeset cũ) |
| testlink-happycase-gdt | Nội bộ gdt-workspace | local | 2026-11-29 | User | qa, ba, dev | Không | Viết test case happy path và xuất XML TestLink cho hệ thống gdt-workspace |
| ve-so-do-gdt | Nội bộ gdt-workspace | local | 2026-11-29 | User | architect, ba, designer | Có (`scripts/ve-so-do.py`) | Quy trình vẽ sơ đồ JSON-first bằng `ve-so-do.py` cho Use Case của gdt-workspace |
| delivery-handover-gdt | Nội bộ gdt-workspace | local | — | CHỜ DUYỆT | dev, lead | Không | Bàn giao một lượt: Planning, commit/push khi được yêu cầu, MantisBT, TestLink, GitLab. Dòng khai báo để cổng kiểm; người dùng chưa duyệt. |
