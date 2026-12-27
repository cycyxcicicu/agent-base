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
5. Sinh `.drawio` và `.png`, rồi mở xem từng ảnh bằng mắt. Sau đó chạy thêm hai phép kiểm, sửa hết lỗi:
   - `python3 ~/Documents/agent-base/scripts/diagram-describe.py <file.drawio> --check` (cấu trúc activity: mũi tên, nhánh quyết định, nút mồ côi).
   - `python3 ~/Documents/agent-base/tools/diagrams/kiem-bo-so-do.py <thư mục hình>` (đủ bộ, tên lớp khớp giữa các sơ đồ).
6. Nhúng vào tài liệu và ghi nguồn.

## Cấm
- Viết XML draw.io bằng tay hoặc Mermaid thô.
- Sinh lại tab người dùng đã chỉnh tay: sửa tại chỗ, đồng bộ bằng `--lay-tu-drawio`.
- Khai báo `title` hoặc `note` trong spec: cấm. Sơ đồ chỉ vẽ hình, tiêu đề và giải thích nằm trong tài liệu markdown.
- Activity: mỗi làn là một lớp hoặc thành phần chạy mã (Controller, Service, PostgreSQL, RabbitMQ...), được thêm làn "Người dùng" và "Giao diện" ở đầu; không phân làn theo chức danh. Mũi tên trong một làn nét liền; gọi sang làn khác nét đứt và có nhãn ngắn. Chỉ vẽ logic chức năng.
- Quy trình gốc có 8 bước bắt buộc và mẫu báo cáo ba dòng ở mục 7: đọc `quy-trinh-ve-so-do-bang-json.md` trước khi báo xong.

## Lưu ý thực chiến (tránh lặp lỗi)
- **Cổng duyệt cứng:** Chỉ báo xong khi `ve-so-do.py <spec> --check-only` đạt `KIỂM: đạt (0 cảnh báo)` và đã mở `.png` kiểm tra trực tiếp bằng mắt (0 cắt hộp, 0 đè chữ).
- **ERD:** Giữ `≤ 7–8` bảng/ảnh; **chỉ nối giữa 2 cột liền kề (`col k ↔ col k+1`)** — tách thành 2 sơ đồ con nếu nhiều bảng hơn; tên bảng/cột giữ sạch (cấm gắn `(2.*)` / `(baseline)` lên hình).
- **State Machine (`run_statemachine`):** Dùng lưới gọn (`col` `0..3`); `run_statemachine` **bỏ qua `lab_x`** (luôn đặt nhãn gần đầu xuất phát `near_source_labelx`; ở các loại sơ đồ khác `lab_x` là hệ số `-1.0..+1.0`, không phải pixel). Cặp chuyển 2 chiều `A ↔ B` đặt khác hàng & khác cột và **cả hai** cùng dùng mặc định (ngang trước, dọc sau) để tạo hình chữ nhật (cấm trộn mặc định + `first: "v"`). Nhánh phụ cùng phía tách bằng `via` (pixel) + `yin` (offset) hoặc `first: "v"`.
- **Đồng bộ Mermaid cho `engineering-knowledge/`:** Khi cần đưa sơ đồ sang repo dùng chung `.mmd`, chạy `python3 engineering-knowledge/scripts/spec-to-mermaid.py <spec.json> -o <out.mmd>` từ cùng 1 file `.spec.json`.
- **SVG nền trắng bắt buộc (chống chìm nét trên Dark Mode):** Khi xuất `.svg` từ `.drawio`, luôn truyền `--theme light` (`/Applications/draw.io.app/Contents/MacOS/draw.io -x -f svg -b 16 --theme light -o <out>.svg <in>.drawio`), rồi đổi `style` thành `background: #ffffff; background-color: #ffffff; color-scheme: light;` và chèn `<rect width="100%" height="100%" fill="#ffffff"/>` ngay sau `<defs/>`.
- **Activity & Data Flow đúng 2 chấm tròn:** Mỗi sơ đồ chỉ có **đúng 1 điểm bắt đầu (`start`) và 1 điểm kết thúc (`end`)**; mọi nhánh lỗi hoặc nhánh rẽ đều gom về cùng 1 nút `end` duy nhất. Tên làn Activity viết sạch tên lớp/thành phần, cấm ghi `sub 0` / `sub 1`.
- **Độ gọn nhãn:** Data Flow giữ nhãn hộp ngắn gọn (`2–5` từ/hộp); Sequence Diagram không tự đánh số thứ tự trong `label` vì `ve-so-do.py` tự động đánh số.
