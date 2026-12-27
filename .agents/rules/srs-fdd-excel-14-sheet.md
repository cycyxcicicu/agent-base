---
trigger: model_decision
description: "Viết đặc tả Use-Case, Test Scenario, Test Case theo chuẩn Excel 14 sheet."
---

# Quy chuẩn viết đặc tả Use-Case, Test Scenario & Test Cases (chuẩn Excel 14 sheet)

Áp dụng mỗi khi viết hoặc cập nhật tài liệu đặc tả Use-Case (`Use-Case-*.md`), kịch bản kiểm thử (`test-scenarios.md`) hoặc test case (`test-cases.md`) trong `engineering-knowledge/`.

## 1. Cổng đọc mẫu trước khi viết
- Luôn đối chiếu trực tiếp tab mẫu trên Google Sheets dự án (nếu có) hoặc tóm tắt chuẩn trong `~/Documents/agent-base/agents/knowledge/quy-trinh/cong-ty/mau-srs-fdd-copilot-14-sheet-sheet/`. Không viết theo trí nhớ.
- Khi đặc tả có gọi API nội bộ sang service khác (ví dụ `workspace-asset-service`), bắt buộc đọc code controller/entity/response thật trước khi chốt tên trường và endpoint (không suy đoán).

## 2. Quy ước cấp độ `Use-CaseNN-<mã Cấp 4>`
- Theo cấu trúc `WBS` và tab mẫu `Use-Case-<usecase_id>` (ví dụ `Use-Case01-A.01.01`): **1 file/tab đại diện cho 1 màn hình hoặc cụm User Story (Cấp 4 trên WBS)**; bên trong bảng `1.a. Mô tả use-case` liệt kê từng dòng Use-Case con (Cấp 5) để tránh nhân bản dữ liệu ERD/UI/API trùng lặp. Chỉ tách file riêng cho Cấp 5 khi PM/Lead yêu cầu rõ.

## 3. Chuẩn 11+1 mục cho `Use-Case-*.md`
- **Tác nhân (Mục `1.a` & `2`):** Viết đúng định dạng **`Tên đầy đủ (VIẾT TẮT)`** trực tiếp trong bảng `1.a` (khớp `Actors_Peronas`), tách dòng bằng `<br>`. **Không** chèn bảng chú giải tác nhân hay khối phân biệt vai trò lặp lại trước Mục `1.a` (giữ `## 1.` đi thẳng vào `### a.` đúng mẫu Excel `R4 → R5`; nếu cần lưu ý mã bổ sung chỉ ghi 1 dòng nhỏ ngay dưới bảng `1.a`). Tránh cụm từ tối nghĩa (ví dụ dùng *"người lập báo cáo"* thay vì *"người được giao nộp"*).
- **Phân loại (Mục `1.a`):** Ghi kèm ký hiệu `<C/R/U/D>` (`Truy vấn (R)`, `Tạo mới / Cập nhật (C/U)`, `Tạo mới / Xóa liên kết (C/D)`...).
- **Mục 3 (`Tiêu chí chấp nhận`):** Trình bày dạng **bảng 2 cột (`Tiêu chí | Mô tả đo được`)**, mỗi AC một dòng ngắn gọn viết **thuần tiếng Việt nghiệp vụ / hành vi UI** dạng điều kiện → kết quả (**`"Khi … thì …"`** — **không** dùng `Given / When / Then` tiếng Anh, **không** đặt tên người giả như `Bình`, `Lan`, `Minh`, mà phải nêu rõ **vai trò chuẩn + quyền IAM / RACI**). Cấm trộn tên enum, cột DB, mã HTTP/WMT vào bảng AC — gom phần kỹ thuật xuống 1 dòng `> *Tham chiếu kỹ thuật:*` ngay bên dưới bảng. `acceptance-criteria.md` dùng cùng chuẩn bảng 2 cột `"Khi … thì …"` kèm bảng phân quyền tài khoản mẫu và ma trận truy vết `BR ↔ AC`. Cột vai trò chỉ ghi đúng mã vai trò chuẩn (`STF`, `PM`, `HOD`, `POBA`, `INT`…), **cấm** gắn hậu tố tự chế như `*(khác)*` hay `(phòng khác)` — chuyển phần phân biệt (tài khoản thứ 2, khác phòng, ngoài RACI) sang cột mô tả kế bên; dùng từ thuần Việt (ví dụ `con trỏ` thay vì `focus`).
- **Mục 6 (`User Story Map`):** Giữ đúng 4 nhãn hàng chuẩn: `Hoạt động (Activity)`, `Nhiệm vụ (Tasks)`, `Release 1 (MVP)`, `Release 2`.
- **Mục 8.b (`API`):** Cột `Mandatory` dùng `O` (bắt buộc) và `—` (tùy chọn).
- **Mục 5 (`DoD`) & Mục 12 (`Danh mục`):** Ghi chính xác tổng số kịch bản và tổng số test case (tách rõ thủ công vs tự động) khớp 100% với `test-scenarios.md` và `test-cases.md`.

## 4. Chuẩn `TDD-TestScenario` (`test-scenarios.md`)
- Giữ đúng **6 cột** chuẩn (`No | Thứ tự luồng | Test Case ID | Hành động của người dùng (UAT Tester) | Kết quả mong đợi (User Perspective) | Use-Case / AC`).
- **Không giới hạn 3 khối La Mã:** Ngoài `I. Happy Path`, `II. Edge Cases`, `III. Bảo mật`, luôn mở rộng thêm `IV.`, `V.`, `VI.`... (tìm kiếm/lọc/lazy load 80%, phân quyền theo vai trò, đồng bộ liên màn hình...) theo dòng mở `<IV.>` của mẫu.

## 5. Chuẩn `TDD_TestCases` (`test-cases.md`) & Phân tách Chế độ A vs B
- Giữ đúng **11 cột** chuẩn và **5 nhóm La Mã** + `VI.` mở rộng khi cần.
- **Quy ước cột `Name`:**
  - Nhóm `I`, `II`, `IV`, `V`, `VI`: mô tả ngắn gọn hành vi nghiệp vụ / kỹ thuật.
  - **Nhóm `III. Unit Test Specs`:** Cột `Name` **bắt buộc là tên hàm / phương thức cụ thể** (`ClassName.methodName() [dự kiến]` khớp `class.md` ở Chế độ A; đổi sang tên thật sau khi code).
- **Gắn kỹ thuật ISTQB & phủ 100% `BR`:** Cột `Ghi chú` gắn nhãn kỹ thuật (`[EP]`, `[BVA]`, `[Decision Table]`, `[State Transition]`, `[Concurrency]`, `[Volume]`, `[Security/IDOR]`, `[E2E]`); mọi `BR-xx` của story đều phải được phủ trong ma trận `BR ↔ AC` và trích dẫn trong `test-cases.md` (không để `BR` hoặc `AC` bị sót).
- **Phân tách mốc cập nhật ngay đầu file:**
  - **Trước khi code (Chế độ A — Thiết kế / ATDD):** Nhóm `I, II, VI` viết tiếng Việt nghiệp vụ thuần túy, **chưa bịa** wording toast/i18n và **chưa đẩy** TestLink; Nhóm `III` ghi hàm `[dự kiến]`; cột `Trạng thái test = Not run`, `ID issues = —`, `Trạng thái dev xử lý = —`.
  - **Sau khi code & chạy test (Chế độ B — Nghiệm thu):** Rà khớp 100% nhãn nút/i18n thật rồi mới đẩy TestLink; cập nhật tên `ClassName.methodName()` thật và đường dẫn file test thật vào cột `Ghi chú`; điền `Pass / Fail / Blocked` và mã MantisBT (nếu Fail).

## 6. Cổng kiểm tra chéo sau khi sửa
Trước khi báo xong, chạy script kiểm tra: (1) `0` link hỏng (có `unquote`), (2) mọi bảng cân đối số cột (tách bằng `(?<!\\)\|`), (3) ánh xạ 1-1 mọi `Test Case ID` giữa `test-scenarios.md` và `test-cases.md`, (4) mọi hàm `UT_` tồn tại trong `class.md`, và (5) `graph.py validate` đạt `0 errors`.

## 7. Chuỗi 7 bước thực hiện chuẩn (Phân tích → Excel 14 sheet → `story-tdd` ADR-025)
1. **Bước 0 — Đọc tri thức & mẫu:** Mở `WBS`, `site-map`, `Actors_Peronas`, `domains/<d>/`, `decisions/ADR-*`, rule này và tra cứu `knowledge.py query` (đặc biệt 4 file lõi: `story-ac-test-cau-noi.md`, `danh-gia-user-story.md`, `istqb-test-engineering-playbook.md`, `srs-fdd-writing-standard.md`).
2. **Bước 1 — Viết 9 file lõi story:** `user-story`, `business-rules`, `acceptance-criteria` (bảng 2 cột tiếng Việt `"Khi … thì …"` theo vai trò & quyền IAM/RACI + dữ liệu mẫu + ma trận `BR ↔ AC`), `domain-entity`, `api-integration`, `ui-component`, `class`, `test-scenarios` (6 cột, mở rộng khối La Mã), `test-cases` (11 cột, Chế độ A, Nhóm III ghi hàm `[dự kiến]` khớp `class.md`).
3. **Bước 2 — Vẽ 3 sơ đồ & viết `Use-Case-<id>.md` (11+1 mục):** Vẽ `sequence`, `activity` (2 chấm tròn), `dataflow` (chữ gọn) qua `ve-so-do.py` (`0 cảnh báo`), xuất `.svg` nền trắng `--theme light` + `#ffffff`; viết `Use-Case-<id>.md` khớp khung Excel (Mục 3 AC bảng 2 cột, tác nhân `Tên đầy đủ (VIẾT TẮT)`, gắn mã ánh xạ `US-*`).
4. **Bước 3 — Kiểm chứng chéo & duyệt Giai đoạn 1:** Kiểm `0` link hỏng, cân đối cột bảng, ánh xạ 1-1 `TS ↔ TC`, hàm `UT_` khớp `class.md`, `graph.py validate` (`0 errors`) và `kg_build.py --dry-run`. **Dừng chờ người dùng duyệt** (chưa code, chưa đẩy Google Sheets).
5. **Bước 4 — Mở CR & viết test đỏ (TDD — Giai đoạn 2):** Chạy `story_flow.py new --kind new ...` → `submit-plan` → `DUYỆT PLAN CR` → viết test (`@Tag(...)`, `Class#method`) → `red` → `DUYỆT TEST CR`.
6. **Bước 5 — Code BE/FE & chạy xanh (`verify`):** Migration Liquibase mới (`author: ducnvh`), implement BE + FE, chạy test & `verify`.
7. **Bước 6 — Cập nhật Chế độ B & bàn giao:** Đổi tên hàm `UT_` `[dự kiến]` → `Class#method` thật + đường dẫn file test, rà khớp 100% nhãn UI/i18n thật, điền `Pass/Fail/Blocked` + mã MantisBT, đồng bộ Google Sheets / TestLink và `delivery-handover-gdt` (chỉ commit/push khi người dùng yêu cầu).


## 8. Quy chuẩn đồng bộ lên Google Sheets chia sẻ (`workflow_wbs`)

Áp dụng mỗi khi đẩy đặc tả Use-Case, Test Scenario, Test Cases hoặc RTM lên Google Sheets dùng chung cho cả đội:

1. **Bảo toàn 100% định dạng mẫu (màu nền tiêu đề, màu chữ, phông, viền, căn lề):**
   - Luôn nhân bản (`Duplicate`) từ tab mẫu (`Use-Case-<usecase_id>`, `TDD-TestScenario`, `TDD_TestCases`) thay vì tạo tab trắng.
   - Khi cần chèn thêm dòng/bảng (như `3b`, mở rộng API `8b`, nhóm `V–VI`), luôn chèn bằng `insertDimension(..., inheritFromBefore: true)` theo thứ tự **từ dưới lên trên** (tránh lệch chỉ số dòng), dùng `copyPaste(PASTE_FORMAT)` từ đúng dòng tiêu đề/dòng dữ liệu mẫu để giữ nguyên màu nền, màu chữ, cỡ chữ, căn lề, và kẻ lại viền mảnh (`#D9D9D9`) bằng `updateBorders`.
   - Sau khi ghi đè ô chữ xám/chữ xanh ví dụ của template, kiểm tra lại màu chữ/nền ô để đảm bảo đồng bộ màu chữ dữ liệu thật (không để sót màu chữ ví dụ xanh/xám hay mất màu nền tiêu đề).
2. **Không tham chiếu file local:** Mục `4 (DoR)`, `5 (DoD)`, `10 (Đánh giá tác động)` và cột `PS Reference` trên `Function_RTM` chỉ trỏ về **tên tab + số mục** trong cùng Google Sheet (vd `Use-Case02-J.06.01 (Mục 7, Mục 8b)`); **cấm** ghi tên file/đường dẫn local (`class.md`, `*.md`, `doc/design/img/...`).
3. **Nhúng ảnh trực tiếp vào ô:** Toàn bộ sơ đồ (Mục `1b`) và ảnh mockup (Mục `8a`) phải chèn vật lý thẳng vào ô (`Chèn → Hình ảnh → Chèn hình ảnh trong ô`), gộp cột rộng và đặt chiều cao dòng `300–380px`; **không** tự tạo thư mục Drive ngoài hay gắn `=HYPERLINK`.
4. **Một nguồn sự thật cho Business Rules & thuần tiếng Việt ở Mục `8a`:**
   - Lập bảng `3b. Quy tắc nghiệp vụ chung (BR-01..BR-xx)` (`Mã BR | Tên quy tắc | Nội dung chi tiết | Nơi thi hành`) ngay dưới Mục `3`.
   - Tại Mục `8a`, cột `Thành phần` chỉ dùng **tiếng Việt nghiệp vụ giao diện** (cấm lọt từ kỹ thuật như `?highlight`, `DRAFT`, `SUBMITTED`, `APPROVED`, `RETURNED`, `version`, `score`, `409`, `badge`, `URL`); cột `Business rules` (`D`) **chỉ ghi danh sách mã `BR-xx`**, không lặp diễn giải.
5. **Mục `8b` (API Design) bóc đủ 1 dòng = 1 trường:** Liệt kê từng Request Param và Response Field (kèm trường con dot-notation như `items[].rounds[].files[].assetId`) khớp 100% DTO Backend thật và đầy đủ `RESPONSE SAMPLE`; cấm gộp nhiều trường vào cùng 1 dòng.
6. **Đúng ranh giới cột trên `Function_RTM`:** Dev chỉ điền 2 cột `Coding` (`PS Reference`, `Code Reference`), không chạm các cột thuộc vai trò khác (`BRD`, `SRS`, `UI`, `SS`, `Testing`).
7. **An toàn khi ghi qua vùng gộp ô (`gsheets`) & kiểm chứng sau khi ghi:** Khi ghi bảng có ô gộp ngang (vd `D:G`), luôn đệm chuỗi rỗng `""` cho các ô bị gộp và kiểm tra lại bằng `gsheets readonly read ... --json` (`len(row)`) + kiểm tra trực quan để không mất cột kế tiếp (`H`) hay vỡ định dạng.
8. **Truy vết đủ 100% mã BR trên cả 2 sheet test:** Mọi dòng kịch bản trên `TDD-TestScenario` (cột `F`) và mọi test case trên `TDD_TestCases` (cột `K`) đều phải gắn đầy đủ mã `BR-xx` tương ứng (khớp 1-1 với bảng `3b` trên `Use-CaseNN`), không để dòng test nào thiếu mã BR.
