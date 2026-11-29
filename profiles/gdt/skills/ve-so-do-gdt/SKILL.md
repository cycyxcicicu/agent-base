---
name: ve-so-do-gdt
description: Vẽ sơ đồ activity, use case, sequence, ERD, draw.io cho UC của gdt-workspace bằng ve-so-do.py từ spec JSON. Dùng khi vẽ sơ đồ, sơ đồ hoạt động, drawio, spec.json, PNG.
---

# Vẽ sơ đồ bằng JSON trước, draw.io sau

Quy trình đầy đủ: `agents/knowledge/diagrams/quy-trinh-ve-so-do-bang-json.md` (AGENTS.md mục 21).

## Các bước
1. Đọc mẫu chuẩn trong `agents/knowledge/diagrams/mau/`.
2. Lập bảng sự thật từ code thật (xerj), không vẽ theo trí nhớ.
3. Viết `<tên>.spec.json`.
4. Chạy `python3 ~/Documents/agent-base/scripts/ve-so-do.py <spec> --check-only`, sửa hết lỗi.
5. Sinh `.drawio` và `.png`, rồi mở xem từng ảnh bằng mắt.
6. Nhúng vào tài liệu và ghi nguồn.

## Cấm
- Viết XML draw.io bằng tay hoặc Mermaid thô.
- Sinh lại tab người dùng đã chỉnh tay: sửa tại chỗ, đồng bộ bằng `--lay-tu-drawio`.
- Khai báo `title` hoặc `note` trong spec: cấm. Sơ đồ chỉ vẽ hình, tiêu đề và giải thích nằm trong tài liệu markdown.
- Activity: mỗi làn là một lớp hoặc thành phần chạy mã (Controller, Service, PostgreSQL, RabbitMQ...), được thêm làn "Người dùng" và "Giao diện" ở đầu; không phân làn theo chức danh. Mũi tên trong một làn nét liền; gọi sang làn khác nét đứt và có nhãn ngắn. Chỉ vẽ logic chức năng.
- Quy trình gốc có 8 bước bắt buộc và mẫu báo cáo ba dòng ở mục 7: đọc `quy-trinh-ve-so-do-bang-json.md` trước khi báo xong.
