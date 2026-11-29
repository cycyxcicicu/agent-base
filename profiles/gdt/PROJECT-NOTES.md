# Sổ tay đặc thù Profile GDT (gdt-workspace & tiktok_shoppe_jt)

Các lưu ý, bẫy và quyết định gắn riêng với hệ sinh thái GDT (`accounting-service`, `ws-library`, `ws-scripts`, J&T Express, TikTok Shop, Shopee), được tách ra từ `docs/PROJECT-NOTES.md` để không làm ô nhiễm bộ khung dùng chung `agent-base`.

## Lưu ý và bẫy đã gặp

| ID | Ngày | Nguồn | Phạm vi | Lưu ý |
|---|---|---|---|---|
| N-009 | 2026-11-05 | `LEARN` | `tiktok_shoppe_jt` | Xử lý đồng bộ ngay trong Webhook controller làm cạn connection pool; không so sánh timestamp eventTime dẫn đến event cũ đè event mới; không cấu hình Manual ACK làm mất đơn khi worker chết giữa chừng. |
| N-010 | 2026-11-05 | `LEARN` | `tiktok_shoppe_jt` | [Bài học] Mô hình tích hợp đối tác qua Webhook + RabbitMQ + Worker (ShopSyncConsumer): Fast-Path Direct Update qua Pessimistic Lock, Slow-Path Refetch API, Self-Healing Token Refresh (401), Overlap Window 15 phút chống rớt đơn và Dead-Letter Queue (DLQ). |
| N-012 | 2026-11-06 | `LEARN` | `tiktok_shoppe_jt` | Dùng fixed worker gây cạn DB pool; không tách luồng backfill làm nghẽn real-time; gom đa sàn vào 1 bảng làm phình schema; không mã hóa token at-rest. |
| N-013 | 2026-11-06 | `LEARN` | `tiktok_shoppe_jt` | [Bài học] Tổng hợp 10 kỹ thuật tinh hoa từ tiktok_shoppe_jt: (1) Worker Auto-Scaler dựa trên HikariCP; (2) Deadlock Watchdog daemon; (3) Phân loại lỗi và Self-healing; (4) Tách luồng Backfill khỏi Real-time; (5) Dynamic OAuth Credential Resolver; (6) Cổng vận đơn J&T/Pancake; (7) Physical Table + Logical View; (8) Mã hóa AES DB at-rest; (9) RabbitMQ Priority & Deduplication; (10) Fuzzy Header Excel Mapping. |
| N-410 | 2026-11-20 | `LEARN-SYNC-DOCS` | `doc/`, `scripts/` | [Bài học] Đồng bộ tài liệu Google Drive & Draw.io: Khi đồng bộ tài liệu dự án, luôn chạy script trỏ đúng vào cấu trúc Enterprise Global (doc/references/thiet-ke-goc/ và doc/references/business-requirements/). File Draw.io tải về cần kiểm tra is_drawio() để sinh thêm đuôi .drawio giúp mở trực tiếp bằng IDE; luôn sao lưu vào doc/archive/backup_<date>/ trước khi ghi đè. |
| N-411 | 2026-11-20 | `CSKH-BATCH-FIX` | `accounting-service` / Dev Tool | [Lưu ý] Chạy Spotless đúng phạm vi: Cấm chạy `./mvnw spotless:apply` toàn bộ dự án làm bẩn git diff trên file cũ; luôn dùng `./mvnw spotless:apply -DspotlessFiles='.*<TenFile>\.java'`. |
| N-412 | 2026-11-20 | `CSKH-BATCH-FIX` | `accounting-service` | [Bẫy] Bẫy nạp Entity lên RAM để check rồi bulk update trong Background Job: Gây tràn giới hạn 65.535 tham số JDBC và OOM pod. Bắt buộc dùng In-DB CTE Batching (Keyset pagination `o.id > :lastId LIMIT :batchSize` + `UPDATE ... RETURNING` nguyên tử cả bảng phụ thuộc + commit từng lô bằng `TransactionTemplate`). |
| N-594 | 2026-11-25 | `LEARN` | `gdt-workspace` | create-branch.sh trùng 100% checkout-new-branch.sh; manage.sh trong ws-scripts trùng bản gốc. Script ghi DB hoặc đụng UAT/DEV (remote-checkout-build.sh, create-jt-webhook-order.sh, fix_*, import_*) phải hỏi người dùng và chạy --dry-run trước. |
| N-595 | 2026-11-25 | `LEARN` | `gdt-workspace` | [Bài học] ws-scripts là repo riêng (gdt-devops/ws-scripts) chứa script vận hành, trước đây không khai báo nên agent không biết dùng. Đã thêm vào PROJECT.md mục 1 và doc/architecture/services/ws-scripts.md. |
| N-1040 | 2026-11-29 | `HARVEST-ALL-CHATS` | `gdt-workspace` | Bẫy học vẹt code cũ: Khi tối ưu tính năng lọc, cấm bê nguyên logic cũ vào Use Case mới mà bắt buộc tự phản biện chuyển sang Generic Specification cho ws-library. |
| N-1044 | 2026-11-29 | `HARVEST-ALL-CHATS` | `gdt-workspace` | [Bài học] Bài học về luồng xuất đơn J&T: Không cần trạng thái trung gian chờ thừa thãi; bấm đẩy đơn là kết nối API J&T lấy Waybill và cập nhật ngay. |
| N-1045 | 2026-11-29 | `HARVEST-ALL-CHATS` | `gdt-workspace` | [Bài học] Bài học về ẩn/hiện cột kế toán: Cho phép lưu cấu hình hiển thị cột theo từng vai trò người dùng trong hệ thống kế toán nội bộ. |

## Quyết định quan trọng

| ID | Ngày | Quyết định | ADR |
|---|---|---|---|
| N-011 | 2026-11-05 | Áp dụng Sync-then-Serve: Webhook xác thực HMAC đẩy queue trả 200 OK ngay; Worker prefetch=1 manual ACK; findForUpdate chống race condition; Overlap 15 phút cronjob quét bù. | Theo `LEARN` |
| N-014 | 2026-11-06 | Áp dụng trọn bộ 10 patterns trong docs/architecture/10-CHUYEN-DE-KIEN-TRUC-CHUYEN-SAU.md làm blueprint cho các dự án kết nối bên thứ 3. | Theo `LEARN` |
| N-596 | 2026-11-25 | Tạo nhánh mới ưu tiên create-worktree-branch.sh; tài liệu script đặt ở doc/, không đặt trong repo ws-scripts. | Theo `LEARN` |
| N-1082 | 2026-11-29 | Quyết định áp dụng tư duy Generic-First: Mọi logic lọc và tìm kiếm dùng chung toàn hệ thống phải đưa vào ws-library với kiểu Generic <T>. | Theo `HARVEST-ALL-CHATS` |
| N-1084 | 2026-11-29 | Quyết định đối soát vận đơn J&T Express: Đẩy đơn trực tiếp nhận mã Waybill và đối soát cước tự động với sàn TikTok Shop & Shopee. | Theo `HARVEST-ALL-CHATS` |
