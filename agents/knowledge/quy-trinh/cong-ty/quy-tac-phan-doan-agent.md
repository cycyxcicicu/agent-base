---
id: Design:quy-tac-phan-doan-agent
kind: Design
title: Bốn quy tắc phán đoán kỹ thuật cho agent
owner_role: lead
keywords: quy tắc phán đoán tên task lệch happy path failed blocked nhiều happy case discriminative title tự kích hoạt skill signal matrix
summary: Bốn quy tắc phán đoán kỹ thuật giúp agent tự động tư duy, phản biện và hành động chuẩn xác từ tài liệu công ty và AGENTS.md.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
---

# Bốn quy tắc phán đoán kỹ thuật cho agent

> **Loại: tham khảo.** Rút từ đối chiếu tài liệu công ty (R5, S07, S03, S02) và AGENTS.md. Tra cứu nhanh, dung lượng < 9.000 ký tự.

---

## QUY TẮC 1: TÊN TASK LỆCH VỚI KẾT QUẢ PHÂN TÍCH

### 1. Điều kiện kích hoạt (Trigger)
Kích hoạt sau bước Khảo sát & Phân tích nguyên nhân gốc rễ (RCA) nếu phát hiện:
- Lệch tầng kiến trúc (tiêu đề ghi lỗi Frontend nhưng gốc rễ ở Backend: API 500, lỗi SQL, sai schema).
- Lệch phạm vi (tiêu đề theo hiện tượng bề nổi nhưng bản chất là luồng bị chặn: thiếu quyền, hết phiên).
- Lệch hành động hoặc tên task mơ hồ ("Tạo mới..." thay vì "Bổ sung...", "Fix bug").

### 2. Hành động của Agent
CẤM âm thầm sửa code theo tên sai; CẤM tự ý đổi tên không giải trình. Thực hiện:
1. **Báo cáo lệch pha:** Đối chiếu hiện tượng bề nổi với nguyên nhân gốc rễ (file, hàm, mã lỗi).
2. **Đề xuất tiêu đề chuẩn:** `[Mã Task] : <Động từ nghiệp vụ> + <Đối tượng/Hành vi> + <Bối cảnh/Điều kiện>`. Dùng ngôn ngữ nghiệp vụ thuần chữ, cấm tên file/class/method (AGENTS.md §5-8).
3. **Nêu rõ lý do:** Bảo toàn RTM, gắn Keyword TestLink, thỏa DoD (Rename issue's title).

### 3. Ví dụ tốt
- **Bối cảnh:** Task `T-08: Sửa lỗi giao diện không hiển thị tin nhắn cũ khi cuộn`.
- **RCA:** Frontend cuộn bình thường; API `GET /chat/interaction/context` lỗi 500 do thiếu `center_message_id` ở Backend.
- **Xử lý:** Báo cáo lỗi Backend; đề xuất đổi tên: `T-08: Khắc phục lỗi API truy xuất tin nhắn lịch sử trả về HTTP 500 khi cuộn trang`; giải trình phục vụ DoD và TestLink.

### 4. Ví dụ xấu
- Âm thầm sửa Backend nhưng giữ tên "Sửa lỗi giao diện" khiến QA test sai tầng.
- Đổi tên vi phạm luật: `T-08: Sửa hàm getContext() trong ChatClient.js` (chứa tên hàm/file).
- Tự ý sửa tên task trên board mà không báo cáo giải trình.

### 5. Căn cứ nguồn
- `ket-qua/S03/c001.md:23,66` (DoD: Rename issue's title); `ket-qua/S07/c001.md:88`, `c003.md:33,82` (Keyword TestLink); `AGENTS.md` §5-8 (Ngôn ngữ nghiệp vụ).

---

## QUY TẮC 2: HAPPY PATH THẤT BẠI KHI CHẠY VẪN LÀ HAPPY PATH (PHÂN BIỆT BUG VÀ SAI TẦNG)

### 1. Điều kiện kích hoạt (Trigger)
Kích hoạt khi thực thi test case Happy Path/Happy Case trên môi trường test và nhận kết quả `Failed` hoặc `Blocked`.

### 2. Hành động của Agent
Phân định rạch ròi giữa **Thiết kế kịch bản (Specification)** và **Trạng thái chạy mã nguồn (Execution State)**:
1. **Bug trên Happy Path (Dữ liệu chuẩn, môi trường tốt nhưng chạy sai):** Khẳng định **vẫn là Happy Path**. Chấm **`Failed`** trên TestLink, ghi Notes, tạo bug Mantis (Crash/Major), không hạ cấp hay xóa case.
2. **Bị chặn do môi trường ngoài (Sập server, mất mạng, lỗi hạ tầng):** Chấm **`Blocked`**, ghi rõ nguyên nhân chờ hạ tầng. CẤM chấm `Failed`.
3. **Sai tầng hoặc sai loại test:** Case Happy Path nhưng nhập dữ liệu sai, hoặc Unit Test gọi DB thật. Tách sang Negative/Boundary case hoặc thêm mock.

### 3. Ví dụ tốt
- **Bối cảnh:** `TC_ACC-197: Đăng nhập thành công với tài khoản đang hoạt động` (`user01@company.com / P@ssw0rd123`). Thực tế: API trả về 200 nhưng giao diện báo lỗi, không chuyển hướng `/dashboard`.
- **Xử lý:** Khẳng định kịch bản chuẩn Happy Path; chấm `Failed` trên TestLink; tạo bug Mantis Major/Crash liên kết `TC_ACC-197`; cảnh báo dừng các case phụ thuộc.

### 4. Ví dụ xấu
- Sửa `Expected Result` thành "Hiển thị thông báo lỗi" để ép Pass (Fake Pass gian lận kiểm thử).
- Tự đổi loại case: "Vì bị lỗi nên không phải Happy case nữa, đổi sang Negative test".
- Mất mạng toàn công ty nhưng chấm `Failed` cả 50 case và tạo 50 bug Mantis thay vì chấm `Blocked`.

### 5. Căn cứ nguồn
- `ket-qua/S07/c001.md:66-71` (Happy path gãy làm dừng nhóm phụ thuộc); `c002.md:91-109` (4 điều kiện Happy path); `c003.md:44-53` (Passed, Failed, Blocked).

---

## QUY TẮC 3: NHIỀU HAPPY CASE CÙNG MỘT HAPPY PATH: PHÂN BIỆT BẰNG TIÊU ĐỀ VÀ DỮ LIỆU

### 1. Điều kiện kích hoạt (Trigger)
Kích hoạt khi một Happy Path có nhiều kịch bản thành công hợp lệ (nhiều vai trò, phương thức thanh toán, định dạng dữ liệu).

### 2. Hành động của Agent
1. **Tiêu đề phân định:** Cấm đặt trùng hoặc đánh số (`Case 1`, `Case 2`). Cấu trúc: `[Mã Case] : <Hành động thành công> + [với/bằng/cho] + <Biến thể dữ liệu / Vai trò / Kênh>`.
2. **Dữ liệu cụ thể, độc lập:** Dữ liệu tường minh, kiểm chứng được (S07 slide 14-15; cấm ghi "dữ liệu hợp lệ"). Không dùng chung dữ liệu để tránh lưu cache.
3. **Kết quả quan sát duy nhất:** Tương ứng chính xác với dữ liệu đầu vào của case đó.
4. **Loại bỏ trùng lặp phân vùng (Zero Redundancy):** Nếu hai case cùng logic và hành vi (nhập tên A và tên B cùng pass), loại bớt 1 case theo tiêu chí Minimal Spanning Test Suite.

### 3. Ví dụ tốt
- `TC_AUTH_HP_01: Đăng nhập Email với vai trò Admin` (data: `admin01@company.com`, mong đợi: `/admin-dashboard`, menu Quản trị).
- `TC_AUTH_HP_02: Đăng nhập SĐT với vai trò Tuyển dụng` (data: `0912345678`, mong đợi: `/recruitment/candidates`, danh sách hồ sơ).
- `TC_AI_HP_01: Tạo kịch bản video 60s dọc 9:16 giọng Cổ điển` (mock file `script_generator_02_...json`, mong đợi Hook-Content-CTA, score 9.0).

### 4. Ví dụ xấu
- Đánh số vô nghĩa: `TC_01: Đăng nhập thành công (Case 1)`, `TC_02: Đăng nhập thành công (Case 2)` kèm dữ liệu "user hợp lệ".
- Trùng lặp phân vùng: Tạo liên tiếp 3 case nhập 3 email khác nhau cùng chung luồng xử lý.

### 5. Căn cứ nguồn
- `ket-qua/S07/c002.md:148-166` (Quy tắc viết test case, TC_ACC-197/198); `ket-qua/S07/c005.md:143-154` (Mock Data riêng từng bước Happy Path).

---

## QUY TẮC 4: AGENT TỰ ÁP DỤNG KIẾN THỨC VÀ SKILL MÀ KHÔNG CẦN NGƯỜI NHẮC

### 1. Điều kiện kích hoạt (Trigger)
Hoạt động thường trực: Khi tiếp nhận chỉ thị, gặp từ khóa, đụng loại file, hoặc chạm ngữ cảnh kỹ thuật, Agent phải **TỰ KÍCH HOẠT** tra cứu tri thức và nạp Skill tương ứng, **TUYỆT ĐỐI KHÔNG CHỜ NHẮC**.

### 2. Hành động của Agent
1. **Tra cứu trước khi làm:** Đọc tài liệu chuẩn/SOP tương ứng.
2. **Kích hoạt Skill chuyên biệt:** Tự nạp và tuân thủ `SKILL.md` tương ứng.
3. **Xuất trình bằng chứng:** Ghi rõ bằng chứng tuân thủ (quy tắc, file, dòng code, test) trong phản hồi (AGENTS.md §17).

### 3. Ma trận tín hiệu kích hoạt tự trị

| Ngữ cảnh / Dấu hiệu | Tri thức chuẩn | Skill & Công cụ | Bằng chứng xuất trình |
| :--- | :--- | :--- | :--- |
| **Vẽ sơ đồ:** diagram, drawio, sequence | `quy-trinh-ve-so-do-bang-json.md`, S07 | Skill `diagram-design`/`archify`, `ve-so-do.py` | File `.spec.json`, `.drawio`, `.png` nét cao. Cấm Mermaid thô. |
| **Kiểm thử:** test case, happy path, TDD | `istqb-test-engineering-playbook.md`, S07 | Skill `tdd-workflow`, `springboot-tdd` | RTM 2 chiều, TestLink XML gắn `Keyword = mã task`. |
| **Java/Spring:** file `*.java`, `pom.xml` | `agents/stacks/java-spring-boot.md`, S04 | Skill `springboot-patterns`, `java-coding-standards` | Code sạch, chạy `spotless:apply`, assert thực chất. |
| **Frontend:** file `*.tsx`, component UI | `frontend-patterns.md`, T04 | Skill `design-taste-frontend`, `chrome-devtools` | Xác minh Playwright/CDP: PASS, layout chuẩn, console error = 0. |
| **CSDL:** thư mục `db/changelog/`, file `.sql` | `liquibase-conventions.md`, quy tắc DB | Skill `database-migrations`, `postgres-patterns` | Changeset author="ducnvh", có rollback, cấm sửa file cũ. |
| **Nhãn UI:** thông báo, nhãn form, nút | `GLOSSARY.json`, S07 | Tool `safe-search`, `glossary-check` | Chuẩn: Trạng thái, Mã vận đơn, Người bán, Xuất dữ liệu. |
| **Lệnh lỗi:** exit code $\neq 0$, test fail | `bug-repro.md`, S07 slide 19, 21 | Làn Fast-Path, `task-checkpoint.py` | 1 test tái hiện (Red), sửa tối thiểu để xanh (Green). |
| **Chấn chỉnh:** nhắc "sai rồi", "chú ý luật", `/learn` | `lesson-learned.md`, AGENTS.md §20 | `knowledge.py learn`, `harness-reflect.py` | Ghi nhận bài học, đóng gói script nếu lặp lại $\ge 2$ lần. |
| **Báo xong/MR:** chuẩn bị kết thúc task, tạo MR | S03 slide 3 (DoD), AGENTS.md §22 | `verify-gate.py run`, `hard-check.py` | Khối `AGENTIC VALIDATION PROOF`, diff sạch 100%. |

### 4. Ví dụ tốt
Yêu cầu "Xuất danh sách đối soát": Tự tra `GLOSSARY.json` dùng nhãn "Xuất dữ liệu" và "Đợt thanh toán"; tự nạp `tdd-workflow` tạo 3 case (Happy, Edge, Boundary); tự dùng `ve-so-do.py` sinh sơ đồ `.png` từ `.spec.json`; tự chạy `hard-check.py` và xuất trình bằng chứng.

### 5. Ví dụ xấu
Xuất Mermaid thô chờ nhắc mới vẽ tool; viết code Java không nạp `springboot-patterns`; đặt nhãn nút bấm "Export dữ liệu" vi phạm `GLOSSARY.json`.

### 6. Căn cứ nguồn
- `ket-qua/S03/c001.md:23` (DoD), `ket-qua/S07/c001-c005` (Quy trình kiểm thử), `GLOSSARY.json`, `AGENTS.md` (§17, §18, §20, §22).
