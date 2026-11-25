# Bản Đồ Định Tuyến Kỹ Thuật Test Theo Lát Cắt Bài Toán

> **Loại: tham khảo.**
> Nguồn: tách từ istqb-test-engineering-playbook.md mục III & IV.
> Hướng dẫn nhận diện cấu trúc bài toán/code để chọn đúng kỹ thuật kiểm thử ISTQB.

## 1. Bản Đồ Định Tuyến Kỹ Thuật Heuristic

| Lát cắt bài toán | Tín hiệu nhận diện trong PRD / Code | Kỹ thuật đặc trị | Mục tiêu kiểm thử cốt tử |
|---|---|---|---|
| **1. Dữ liệu** | Dải số, độ dài chuỗi, ngày tháng, tiền tệ | **EP + BVA 2-point** | Bắt lỗi "Off-by-one", tràn số, ký tự dị |
| **2. Logic** | Nhiều `if-else` lồng nhau, bảng giá, voucher | **Decision Table (DTT)** | Bắt sót nhánh ẩn, mâu thuẫn chính sách |
| **3. Bộ lọc Form** | Màn hình tìm kiếm nhiều dropdown, checkbox | **Pairwise Testing** | Bắt xung đột 2 tham số, chống nổ tổ hợp |
| **4. Trạng thái** | Cột `status` với Enum (`DRAFT`, `SHIPPED`...) | **State Transition (STT)** | Bắt lỗi nhảy cóc lậu, thao tác đơn đã đóng |
| **5. Quyền hạn** | Đa Role (Admin, Telesale, Khách), đa Tenant | **CRUD Matrix + IDOR** | Bắt lỗ hổng leo quyền ngang/dọc, tráo ID |
| **6. Tranh chấp** | Trừ kho Flash Sale, chuyển tiền, trừ số dư | **Concurrency / Race Condition** | Bắt bán âm kho, sai số dư khi đồng thời |
| **7. Giao tiếp ngoài**| Cổng thanh toán, Webhook, API bên thứ 3 | **Idempotency (bắn 3 lần)** | Bắt ghi nhận 2 lần, treo timeout mạng |
| **8. Dữ liệu lớn** | Batch job, import file Excel 100k dòng | **Boundary Volumes + Rollback** | Bắt tràn Heap OOM, dữ liệu đứt gánh |

## 2. Bộ Kích Hoạt Tự Động Từ Mã Nguồn (Agentic Code Triggers)

Khi đọc Task Card hoặc quét file mã nguồn, tự động kích hoạt kỹ thuật tương ứng:

| Tín hiệu trong Mã Nguồn | Lát cắt kích hoạt | Kỹ thuật ISTQB bắt buộc áp dụng |
|---|---|---|
| `@RequestParam`, `@PathVariable`, DTO | Dữ liệu đầu vào | Rút EP + BVA (2-point biên) |
| `BigDecimal`, phép tính `+ - * /`, chuỗi `if` | Logic nghiệp vụ | Rút Bảng Quyết Định (Decision Table) |
| Nhiều Dropdown, Checkbox filter tổ hợp | Bộ lọc tổ hợp | Rút Ma trận trực giao Pairwise |
| Enum status, `changeStatus()`, State pattern | Vòng đời & Trạng thái | Rút STT (0-switch + Cạnh lậu trái phép) |
| `@PreAuthorize`, `SecurityContext`, Role | Quyền hạn & Sở hữu | Rút Ma trận CRUD + IDOR Negative Test |
| `@Transactional`, `@Version`, Pessimistic Lock | Đồng thời & Tranh chấp | Rút Race Condition Multithread Testing |
| `RestTemplate`, `WebClient`, Webhook, API | Giao tiếp bên ngoài | Rút Idempotency (Gửi lặp 3 lần + Timeout) |
| `List<T>` lớn, `MultipartFile`, BatchJob | Dữ liệu lớn & Khối lượng | Rút Boundary Volumes + Rollback Test |

## 3. Bản Đồ Áp Dụng Tri Thức Theo Loại Bài Toán (Với Cái Gì → Áp Dụng Kiến Thức Nào)

Bảng dưới đây ánh xạ trực tiếp **loại thay đổi / thành phần gặp phải** sang **tài liệu tri thức chuẩn**, **kỹ thuật kiểm thử ISTQB** và **bẫy thực chiến bắt buộc chặn**:

| Với những cái gì (Thành phần / Bối cảnh) | Áp dụng tài liệu tri thức nào | Kỹ thuật ISTQB & Phong cách viết Test Case | Bẫy thực chiến & Oracle bắt buộc kiểm |
|---|---|---|---|
| **Form nhập liệu, Validate & Lỗi Dialog (`*Dialog.tsx`, `useForm`)** | `frontend-patterns.md` (§3.4, §7.1) + `testing/istqb-blackbox-ep-bva.md` | **EP + 2-point BVA + Error Taxonomy**: tách riêng ca *Field-Level Error* vs *Non-Form Error Banner*. | Không lặp lỗi của ô nhập (`phone`, `address`, `remarks`) lên banner tổng `ERROR REASON`; banner chỉ hiện khi `hasNonFormError === true`. |
| **Bọc đa ngôn ngữ (i18n) trên logic sẵn có (`t(key, fallback)`)** | `frontend-patterns.md` (§7.2) + `AGENTS.md` (*i18n Scope Boundary*) | **Equivalence Partitioning + Golden Snapshot**: đối chiếu số nhánh trước/sau bọc i18n theo ngôn ngữ `VI` và `EN`. | Giữ nguyên 100% số nhánh `if/else` và điều kiện gốc (vd đúng 5 nhánh validate SĐT); chỉ kiểm tra văn bản dịch đúng ngôn ngữ. |
| **Bảng danh sách có SSE / Polling chạy ngầm (`isFetching`, `FloatingWidget`)** | `frontend-patterns.md` (§7.3) + `testing/istqb-blackbox-state-and-pairwise.md` | **State Transition (STT) + Concurrency UI**: test trong lúc job đang chạy, thu nhỏ widget, hoàn tất. | Khi `isJobRunning === true`, ngắt cờ `refreshing` để bảng không mờ (`opacity-60`) hay khóa chuột (`pointer-events-none`); debounce invalidate $\ge 2.5s$. |
| **Ngày giờ API BE ↔ FE & Truy vấn DTO (`LocalDateTime`, `cb.construct`)** | `ky-thuat/chuan-code-va-review.md` + `gdt-workspace` inbox `2026-11-25` | **EP (Format Variants) + Contract Test**: test đủ 3 đầu vào ngày giờ (ISO string, epoch ms, Jackson array `[y,m,d,H,M,S]`). | FE dùng helper chuẩn (`formatters.ts`), cấm ra `"Invalid Date"` hoặc crash `.substring is not a function`; BE chạy `check-cb-construct.py` khớp 100% constructor DTO. |
| **Bộ lọc đa chiều & Chọn hàng loạt (`Filter`, `Table`, `Selection`)** | `testing/istqb-blackbox-state-and-pairwise.md` + `testing/istqb-blackbox-ep-bva.md` | **Pairwise OATS ($L_4..L_{18}$) + 2-point BVA**: giữ chọn qua phân trang và xóa chọn sau xử lý. | Không nhân nổ tổ hợp $V^k$; kiểm đủ biên chọn `0 / 1 / max / max+1` và khớp số đếm giữa thẻ KPI, bảng và nút hành động. |
| **Tích hợp đối tác 3PL & Webhook (`*Client`, `*CallbackController`, `RabbitMQ`)** | `ky-thuat/enterprise-integration-and-microservices-patterns.md` (§3) + `ky-thuat/mcp-and-bdd-testing.md` (§4) | **Decision Table + STT (Monotonic) + Idempotency (3 lần) + Fault Injection + Security**: đóng gói 1 file Postman All-in-One. | Tách `CONFIG_ERROR` (trả đơn về chờ, dừng lượt, không đánh lỗi oan) khỏi `DATA_ERROR`; `@JsonAlias` & `BigDecimal`; lưu JSON thô; webhook chỉ tiến, chống trùng, chặn `digest` giả (`HTTP 401`). |
| **Background Job xử lý lô lớn (`@Scheduled`, Batch State Transition)** | `accounting-service.md` (*In-DB CTE Batching*) + `ky-thuat/sql-postgresql-and-jpa-hibernate.md` | **Boundary Volumes (`0 / 1 / batch / >batch`) + Transaction Rollback + Concurrency**: chạy với Postgres thật. | Cấm load Entity lên RAM rồi `IN (:ids)` (trần 65.535 JDBC / OOM); dùng Keyset `id > :lastId LIMIT :batchSize` + `UPDATE ... RETURNING` + `TransactionTemplate` từng lô $\le 1.000$. |
| **Phân quyền đa vai trò & Tách menu/dữ liệu (`@PreAuthorize`, IAM, Leader/Staff)** | `srs/chuan-form-happy-path-va-test-plan-excel.md` (§5) + `testing/test-heuristics-owasp-security.md` | **Ma trận RBAC CRUD 2 chiều (UI + API) + IDOR Negative Test**: kiểm tra từng vai `Read / CRU / No Access`. | Kiểm đủ cả 2 chiều: UI ẩn/disable đúng nút và menu; API trả `401/403` khi gọi trái quyền hoặc tráo ID đơn của nhân viên/phòng ban khác. |
| **Vòng đời thực thể & Chuyển trạng thái (`status`, `OrderStage`, `Workflow`)** | `testing/istqb-blackbox-state-and-pairwise.md` (§2) + `testing/istqb-whitebox-control-flow.md` | **State Transition (0-switch + Invalid Edge) + MC/DC ($n+1$)**: liệt kê đủ cạnh hợp lệ và cạnh nhảy cóc/lùi trái phép. | Mọi test case trạng thái phải có Oracle định lượng rõ: mã HTTP, trạng thái mới trong DB và bản ghi lịch sử phát sinh (hoặc giữ nguyên không đổi). |
| **Môi trường Worktree, Multi-Datasource & Deploy (`application.yml`, `run.sh`)** | `accounting-service.md` + `doc/notes/inbox/2026-11-25-*` | **Environment & Smoke Verification**: kiểm tra trước khi chạy E2E/UAT trên staging/worktree. | `STAGING_DATASOURCE_DB=dev_staging`; FE worktree có `VITE_PROXY_TARGET`; `run.sh` gọi `stop` trước `start`; Sender 3PL đủ 6 trường (`jnt-env-check.py`). |
| **Đặc tả SRS/FDD, Sơ đồ & Xuất bản Google Docs (`SRS`, `.spec.json`, `gdocs`)** | `srs/srs-fdd-writing-standard.md` + `srs/gdocs-publishing-runbook.md` + `diagrams/quy-trinh-ve-so-do-bang-json.md` | **RTM Hai Chiều (`US -> BR -> AC -> TC`) + Quality Gate Tài Liệu**: tách User Story/A/C nghiệp vụ khỏi `Tham chiếu kỹ thuật`. | ERD đối chiếu 3 nguồn (Entity + Liquibase + DBML), ảnh vuông `1:1` (`420x420pt`) + bảng 6 cột Navy, BR in đậm 100%, không chèn Markdown thô qua Docs API. |
