# Mẫu Giọng Văn Tài Liệu Kỹ Thuật / ADR (Golden Example)

> **Cách dùng:** Ngắn, bám số liệu và đánh đổi thật; không viết dài dòng lý thuyết chung chung.

# ADR-014: Tách cấu hình dự án ra `.agentbase/project.json`

- **Trạng thái:** Đã duyệt (2026-12-27)
- **Phạm vi:** `agent_core/core/project_config.py`, `scripts/liquibase-guard.py`, `scripts/chan-khi-chua-doc-goi.py`

## 1. Bối cảnh
Trước đây `liquibase-guard.py` và `chan-khi-chua-doc-goi.py` mặc định dùng cấu hình của GDT (`author: ducnvh`, bắt buộc skill TestLink). Khi cắm `agent-base` sang dự án ngoài GDT (`tiktok_shoppe_jt`, `Devop`), các guard này bắn nhầm.

## 2. Quyết định
Tách cấu hình thành 3 lớp: lõi trung lập → `stacks/<tech>/rules/` → `profiles/<org>/`. Mỗi dự án khai báo hồ sơ tại `.agentbase/project.json`. Các script đọc qua `load_project_config(project_root)`.

## 3. Đánh đổi & Rủi ro
- **Được:** Dự án ngoài GDT không dính rule/guard đặc thù; thêm dự án mới chỉ cần 1 file JSON.
- **Mất:** Phải đồng bộ `.agentbase/project.json` cho các dự án đã cài trước đó.
- **Giảm thiểu:** Giữ fallback tương thích ngược cho dự án cũ chưa có file cấu hình, nhưng chỉ tắt guard đặc thù ngay khi có `.agentbase/project.json`.
