---
name: testlink-happycase-gdt
description: Viết test case, happy case, happy path, business flow và file XML import TestLink cho tester dùng giao diện. Dùng khi viết kịch bản kiểm thử, test case, TestLink, Mantis, test plan.
---

# Happy case và TestLink

Nguồn công ty: nút tri thức `Design:cong-ty-kiem-thu-tdd-atdd` (slide kiểm thử TDD/ATDD). Chạy `python3 ~/Documents/agent-base/scripts/knowledge.py query -q "happy path happy case" --role qa` rồi đọc mục cần.

## Thuật ngữ (theo slide công ty)
Business flow (mọi nhánh) → Happy path (một đường thuận lợi nhất) → Happy case (happy path viết thành kịch bản chạy được). Happy path có thể thất bại khi chạy nhưng vẫn là Happy path. Nhiều happy case thì mỗi case phải phân biệt được bằng tiêu đề và dữ liệu.

## Ranh giới 3 nơi: Code – TestLink – Excel `SRS_FDD` (14 sheets)
- **Code (`*Test.java`, `*.test.ts`):** Lưu và chạy tự động `UT_xx` (Unit Test từng hàm, service, hook).
- **TestLink:** CHỈ lưu `HP_xx` / `EC_xx` — kịch bản chạy được trên hệ thống/giao diện để Dev nghiệm thu Bước 4 và QA chấm Bước 6. **Tách hẳn `UT_xx` khỏi TestLink** (không đưa unit test hàm, SQL hay chi tiết nội bộ code lên TestLink).
- **Excel `SRS_FDD` (14 sheets):** Sổ cái tổng khai báo & truy vết **cả 2**: `TDD_TestCases` chứa cả `UT_xx` lẫn `HP_xx/EC_xx`; `Function_RTM` dùng cột O (`Unit Test Reference`) cho code và cột P–R (`Integration/System/UAT`) trỏ TestLink; `Test_Execution_Report` tổng hợp kết quả cả 2.

### Bộ lọc "QA bấm tay được không?" (Testability Gate)
- **Cấm tuyệt đối đưa lên TestLink** các kịch bản mà QA không thể tự thao tác trên giao diện/staging: dừng RabbitMQ/DB/service, **ngắt kết nối mạng**, **giả lập/mock đối tác thứ 3 (J&T)**, **mô phỏng API lỗi 500**, **nạp seed DB lỗi**, **bắn webhook trễ/lặp/giả mạo**, chạy `curl`/Postman gọi API nội bộ (`POST /api/...`, `POST /internal/...`), phá/sửa `localStorage`, bơm JSON hỏng/đọc `DLQ`/`outbox`, chạy `bootstrap`, đo NFR (`< 100ms`), hoặc kiểm `Fail-Closed` khi tắt service.
- Toàn bộ các ca Dev-only/Infra/API này chỉ viết test tự động trong Code (`UT_xx`/`IT_xx`) và khai báo truy vết tại **`TDD_TestCases` + `Function_RTM` (cột O)** trong Excel `SRS_FDD`.

## SSOT Tên Suite & Quy cách 9 trường TestLink
- **Tên Suite cha từ `Planning`:** BẮT BUỘC lấy nguyên văn `[Mã task] <Tên task trên Google Sheet Planning>` (`<= 100` ký tự), cấm tự diễn đạt lại khác Plan.
1. **Test Suite cha (`name`):** `[Mã task] <Tên gốc trên Plan>` (`<= 100` ký tự).
2. **Test Suite con (`name`):** Đánh số La Mã tiếng Việt theo luồng (`I. Tổng quan`, `II. Lọc, tìm kiếm`...), cấm đặt tên mã code (`ORDER_SOURCE`, `ADDRESS_SPLIT`).
3. **Tên Test Case (`name`):** Nêu hành vi cụ thể (`<= 100` ký tự), không gắn mã thừa (`TC_NGD_xxx`, `TC3-OS-A-xx`, `HP_07`, `EC_10`) và cấm tiền tố thuật ngữ ngoại lai như `"Golden Thread:"`; với ca đã có `PASS`, giữ nguyên `name` cũ trừ trường hợp chứa thuật ngữ cấm (khi đó sửa `name` trực tiếp trên `version=1` qua `testlink_update_test_case` kèm Canary kiểm `tcversion_id` và `testlink_get_plan_totals`).
4. **`Summary`:** HTML 2 đoạn: `<p><b>Truy vết:</b> [C.I.xxx | US-x.x-xx A/C ... | Kỹ thuật]</p><p><b>Mục tiêu:</b> ...</p>` — cấm LaTeX thô (`\Delta`, `_{`), cấm lặp chuỗi/mã `US-`, cấm tên class `*Test`.
5. **`Preconditions`:** HTML 2 khối để ca chạy **độc lập 100%**: `<p><b>Điều kiện:</b> ...</p><p><b>Dữ liệu test:</b> Trường: Giá trị · ...</p>` — cấm `"Như HP_07"`, cấm `INSERT/SELECT`, `nhánh develop`, `localStorage`.
6. **`Step actions`:** **1 bước = 1 hành động**, nhãn màn hình/nút/cột đặt trong dấu `"..."`, giá trị cụ thể, không câu nghi vấn. **Cấm dán rập khuôn `[Hộp Xác minh Kỹ thuật]`** kèm SQL/API vào bước UI. Với luồng tích hợp ngầm (đồng bộ IAM → Kế toán, J&T trả hành trình), diễn đạt theo cặp *"Thao tác/kích hoạt màn nguồn → Kết quả quan sát màn đích"*.
7. **`Expected Results`:** Khớp 1-1 từng bước, chỉ 1 kết quả duy nhất quan sát được (cấm *"A hoặc B"*).
8. **`Execution Type` & `Importance`:** `execution_type = 1` (thủ công); `importance`: `3` Cao, `2` Trung bình, `1` Thấp.
9. **`Keywords`:** Gắn mã task (`C.I.xxx`) trong XML để lọc báo cáo.

## Viết test case
- Chỉ dùng chữ hiển thị trên giao diện (tên nút, badge, toast, tiêu đề cột) và ngôn ngữ nghiệp vụ tiếng Việt tự nhiên cho QA (ví dụ viết `"chia đều đơn"` thay vì thuật ngữ kỹ thuật/thuật toán như `"round-robin"`, `"xoay vòng"`). Cấm tên field backend, enum, API. Đọc thẳng file component UI để lấy chữ thật.
- Tiêu đề tự giải thích, không viết "hiển thị đúng 4 ô chỉ số" mà nêu rõ 4 ô.
- Bước làm được bằng tay. Dùng tổng số hệ thống đã hiển thị thay vì bắt đếm tay.
- Nút đổi nhãn theo trạng thái là MỘT nút nhãn động.
- Luồng tích hợp bên thứ ba: có bước kiểm đối tượng đã xuất hiện bên ngoài, không chỉ tin toast.
- Đối chiếu AC/BR để đủ case nhưng không chép thuật ngữ không có trên UI.

## Cập nhật qua MCP bảo toàn `PASS` & Linter
- Trước khi đẩy lên TestLink (XML hoặc MCP), bắt buộc chạy `python3 ~/Documents/agent-base/tools/qa/testlink-lint.py` đạt `0` lỗi.
- Với suite đã có lượt chạy `PASS`: cập nhật trực tiếp trên **`version=1`** (`testlink_update_test_case`), giữ nguyên `name` của ca đã `PASS`, chạy thử 1 ca Canary kiểm tra giữ nguyên `tcversion_id` và `testlink_get_plan_totals` trước khi chạy hàng loạt.

### An toàn trước khi Xóa trên TestLink (Pre-Delete Safety Gate)
- **Snapshot trước khi xóa (bắt buộc):** Trước khi đề xuất xóa bất kỳ suite/ca nào trên TestLink, bắt buộc gọi `testlink_list_plan_test_cases(testplan_id=...)` lưu snapshot trạng thái `PASS/FAIL` và `exec_on_build` ra file JSON.
- **Giải thích 1 dòng/nhóm trước danh sách xóa:** Chỉ rõ nhóm đề xuất xóa là ca Dev-only/Mock/Infra (đã nằm ở Unit/Integration Test + Excel `Function_RTM`), không xóa test thao tác UI thật — tránh xóa nhầm cây suite gốc hoặc suite còn dùng lại.
- **Tránh lỗi `DB Access Error — testcase->_blind_delete()` (TestLink 1.9.20):** API TestLink không có lệnh xóa ca/suite (và không dùng Chrome/DB tự xóa). Khi nhắc người dùng xóa tay trên TestLink Web UI, lưu ý **không xóa trực tiếp cây suite chứa ca đang gắn Test Plan hoặc đã có lịch sử chạy** — phải gỡ ca khỏi Test Plan (`Add / Remove Test Cases`) trước **hoặc** giữ nguyên vỏ suite cha và chỉ cập nhật/tạo lại sub-suite bên trong.

### Quy trình Đồng bộ Hàng loạt & Khôi phục `PASS` (Idempotent Reconcile)
1. **Lint trước khi đẩy:** Chạy `python3 ~/Documents/agent-base/tools/qa/testlink-lint.py --json <file> --plan-map <plan_map> --strict-names` đạt `errors=0`.
2. **Đẩy MCP đúng schema:** `testlink_create_test_case` chỉ nhận 7 tham số (`project_id`, `testsuite_id`, `name`, `author_login`, `summary`, `preconditions`, `steps` — **không truyền `importance`/`version`**). Lô nhỏ gọi `call_mcp_tool` trực tiếp; lô lớn qua `run_workflow` dùng `agent(..., model="flash")` (không dùng `call_tool` vì không tồn tại trong runtime workflow).
3. **Kiểm live & đối soát 2 chiều:** Quét `testlink_list_test_suites(project_id=...)` và `testlink_list_test_cases(deep=true, details="simple", ...)`, rồi chạy `python3 ~/Documents/agent-base/tools/qa/testlink-reconcile.py` kiểm `100%` suite khớp `--plan-map`, `within_subsuite_dup=0` theo Natural Key `(parent_id, name)`, `ext_dup=0`, `unmatched=0`, và xuất file `*_mapping.json`.
4. **Gắn Test Plan & khôi phục `PASS`:** Đảm bảo các ca mới đã gắn vào Test Plan rồi mới chạy batch `testlink_report_tc_result` theo đúng `old_build_id` từ `*_mapping.json`.

## XML TestLink
- Mỗi bước đánh số là một `<step>` riêng, mỗi step có `<expectedresults>` riêng.
- `internalid=""` luôn tạo case MỚI: nhắc xóa test suite cũ trước khi import lại.
- Xác nhận bản dữ liệu mới nhất với người dùng trước khi sinh XML. Parse lại để kiểm well-formed.
- Có mã task trong tiêu đề hoặc keyword để gắn TestLink. Mã case trong sheet `TDD_TestCases` của SRS_FDD (`HP_xx`, `EC_xx`, `UT_xx`) ghi vào keyword để truy vết.

Khung XML (đủ thẻ, mỗi bước một `<step>`):
```xml
<testsuite name="<tên suite>">
  <testcase internalid="" name="<tiêu đề tự giải thích>">
    <externalid>TC-01</externalid><version>1</version>
    <summary>...</summary><preconditions>...</preconditions>
    <execution_type>1</execution_type><importance>2</importance>
    <steps>
      <step><step_number>1</step_number><actions>...</actions>
        <expectedresults>...</expectedresults><execution_type>1</execution_type></step>
    </steps>
  </testcase>
</testsuite>
```
(`importance`: 1 thấp, 2 trung bình, 3 cao; `execution_type` 1 = thủ công.)
