---
name: accounting-service-gdt
description: Làm việc với accounting-service của gdt-workspace: đơn hàng, OrderStage, trạng thái đơn, check trùng, blacklist HNL, tách địa chỉ, xuất J&T, Pancake, kho, CSKH, đối soát, job nền, batch. Dùng khi sửa hoặc thiết kế chức năng trong accounting-service.
---

# accounting-service (gdt-workspace)

Đọc theo thứ tự, chỉ đọc phần liên quan:
1. `.ai-rules/du-an/accounting-service.md` (vòng đời đơn, controller, job nền, tích hợp). Ghi ngày kiểm tra lần cuối: quá 30 ngày thì đối chiếu lại code (xerj `prefix="gdt"`).
2. `business/accounting-service/CLAUDE.md` (sổ tay riêng, chặt hơn thì theo nó).
3. `doc/features/<UC>/` và `doc/references/integrations/` (cổng J&T: đọc trước khi hỏi lại về tham số hoặc trạng thái API J&T).

## Quy tắc an toàn hay bị quên
- Không chạy `./mvnw test` trần: luôn `-Dtest=<Lớp>`. Không `spotless:apply` toàn repo: chỉ `-DspotlessFiles='.*<Tên>\.java'`.
- Không chạy test ghi DB thật; có sẵn 8 test lỗi từ trước (không phải do thay đổi của bạn); test cần Docker.
- Changeset Liquibase mới: dùng skill `liquibase-gdt`.
- Hai datasource: DB chính và staging (`staging_data`). Worktree mới kiểm bằng `scripts/worktree-env-check.py`.
- Vòng đời đơn là `OrderStage` (NEW, DUPLICATE_CHECK, BLACKLIST_CHECK, ADDRESS_SPLIT, JNT_EXPORT, WAREHOUSE, DELIVERY, RECONCILE) cộng `process_status_code`; mỗi mã trạng thái map vào một trong 5 `OrderProcessStatus` (NEW/CANCELLED/IN_PROGRESS/SUCCESSFUL/RETURN). Bảng đầy đủ ở `.ai-rules/du-an/accounting-service.md`.
- Người gửi J&T cần đủ 6 trường (`NAME`, `MOBILE`, `PROV`, `CITY`, `AREA`, `ADDRESS`); thiếu thì bị chặn `CONFIG_ERROR`. `ADDRESS` chỉ gồm số nhà và tên đường, không dấu `/` thô, không lặp tỉnh/thành/barangay (J&T tự ghép). Kiểm bằng `scripts/jnt-env-check.py`.
- Timezone toàn cục `Asia/Ho_Chi_Minh`: không rải `ZoneId.of(...)`.
- Cập nhật hàng loạt (đã chốt 28/11, nút `Design:quy-chuan-da-chot`): một kiểu duy nhất, dễ đọc nhất. `@Query` JPQL dạng text block + `@Modifying`, chia lô theo khóa (`id > :lastId`, không `OFFSET`), commit từng lô tối đa 1.000 bản ghi. Không kéo entity lên RAM rồi `WHERE id IN (...)` (trần 65.535 tham số, OOM), không trộn stream Java với SQL. Chỉ dùng SQL khi JPQL không diễn đạt được, và viết trọn ở một chỗ.
- Chỉ một replica bật `PANCAKE_PUSH_JOB_ENABLED=true`.
- Không ghi khóa, token, mật khẩu vào file hay log.

## Lưu ý
`.ai-rules/du-an/accounting-service.md` vẫn ghi mô hình CTE SQL native cho batch; quyết định 28/11 là JPQL (xem trên). Khi hai nơi khác nhau thì theo quyết định đã chốt và báo người dùng cập nhật sổ tay.
