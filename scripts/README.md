# Danh Mục & Hướng Dẫn Công Cụ (`scripts/`)

Tài liệu này tổng hợp các nhóm script vận hành cốt lõi tại `agent-base/scripts/`. Các công cụ chạy độc lập theo nhu cầu (eval, TestLink/RTM, dashboard, thu thập media, kiểm bộ sơ đồ, nghiên cứu) đã được tách có cấu trúc sang `tools/` (xem [tools/README.md](../tools/README.md)).

## Mục lục phân nhóm nhanh

| Nhóm | Script tiêu biểu | Mục đích |
|---|---|---|
| **Cổng kiểm & Bảo mật** | `verify-gate.py`, `verify-repos.py`, `hard-check.py`, `glossary-check.py`, `test-integrity-check.py`, `code-craft-check.py`, `cso.py`, `merge-gate.py`, `launch-gate.py`, `ap-dung-gate.py`, `claim-verify.py` | Chặn vi phạm luật cứng, gian lận test, an ninh, phạm vi MR và bằng chứng áp dụng tri thức |
| **Bootstrap, Profile & Adapter** | `bootstrap-project.py` (`--profile <tên>`), `sync-adapters.py`, `link-skills.py` (`--profile <tên>`), `check-skills.py`, `setup-project.py`, `doctor.py` | Cài dự án mới theo Core hoặc kèm Profile (`profiles/gdt/`), sinh adapter đa AI, nối/kiểm skill |
| **Tri thức & Định tuyến Skill** | `knowledge.py`, `knowledge-hook.py`, `skill-router.py`, `harness-reflect.py`, `harvest-chat.py`, `bilingual-query.py`, `lay-doan.py` | Tra cứu tri thức JIT, chọn Top-k skill, thu hoạch và phản tư khử trùng lặp vào `PROJECT-NOTES.md` |
| **Quản trị Quyền, Task & Worktree** | `worktree-manager.py`, `task-branch.py`, `task-board.py`, `task-gate.py`, `task-checkpoint.py`, `sinh-quyen.py`, `chon-vai.py`, `ep-quyen-theo-vai.py` | Tạo worktree ngoài workspace, quản lý task card/board, phân quyền vai trò |
| **Tìm kiếm & An toàn Runtime** | `safe-search.py`, `safe-exec.py`, `hybrid-search.py`, `bash_ghi_file.py`, `test-lock.py` | Tìm chuỗi UI/i18n giới hạn dòng, nén output test, khóa toàn vẹn test |
| **Đo lường & Tài liệu** | `build-doc-index.py`, `tim-tai-lieu.py`, `ve-so-do.py`, `gdoc-tool.py`, `agy-queue.py` *(evals & media xem `tools/README.md`)* | Lập chỉ mục tài liệu, vẽ sơ đồ JSON-first, tương tác Google Docs, chạy queue đa làn |

---

## 1. `verify-repos.py`

### Mục đích
Chạy cổng kiểm soát tổng hợp (`verify-gate.py run`) trên **mọi repo con** có thay đổi chưa commit trong workspace đa kho (multi-repo). Khi thư mục gốc không phải repo Git, chạy trực tiếp `verify-gate run --root .` sẽ báo lỗi; script này tự dò tìm các repo con (sâu tối đa 3 cấp, bỏ qua thư mục ẩn, `node_modules`, `worktrees`, `target`, `dist`, `build`) và chỉ kích hoạt kiểm tra trên repo có diff so với `HEAD`.

### Cách dùng
```bash
python3 scripts/verify-repos.py [--root <thư-mục-gốc>]
```

### Tham số
- `--root ROOT`: Thư mục gốc bắt đầu quét (mặc định: thư mục hiện tại `.`).

### Mã thoát
- `0`: Thành công. Không có repo nào thay đổi, hoặc mọi repo con có thay đổi đều vượt qua toàn bộ các cổng kiểm tra.
- `2`: Thất bại. Có ít nhất một repo con vi phạm cổng kiểm tra (in danh sách repo vi phạm ra `stderr` để Stop Hook chặn agent kết thúc).

### Ví dụ
```bash
# Quét và kiểm tra mọi repo con trong workspace hiện tại
python3 scripts/verify-repos.py

# Quét từ thư mục gốc chỉ định
python3 scripts/verify-repos.py --root .
```

---

## 2. `verify-gate.py`

### Mục đích
Cổng kiểm tổng hợp 3-trong-1 (kết hợp `hard-check`, `glossary-check`, `task-gate`, các chốt an toàn an ninh/Clean Code và lệnh test máy thực hiện). Script hỗ trợ hai chế độ vận hành: chạy trực tiếp nghiệm thu task/MR (`run`) và làm Stop Hook tin cậy cho Claude Code (`hook`), kèm cơ chế xác thực danh tính dự án (`--trust`).

### Cách dùng
```bash
# 1. Chế độ nghiệm thu trực tiếp trước khi báo xong hoặc tạo MR
python3 scripts/verify-gate.py run [--root <đường-dẫn>] [--changed-against <nhánh-gốc>] [--card <file-card>] [--strict-ac] [--require-challenge] [--fast-path] [--test-cmd "<lệnh-test>"]

# 2. Xác thực tin cậy dự án cho Stop Hook trên máy hiện tại
python3 scripts/verify-gate.py --trust [--root <đường-dẫn>] [--trust-file <file-trust>]

# 3. Chế độ Stop Hook (do Claude Code tự gọi)
python3 scripts/verify-gate.py hook [--root <đường-dẫn>] [--trust-file <file-trust>]
```

### Tham số chính
- **Chế độ `run`**:
  - `--root ROOT`: Thư mục gốc dự án hoặc worktree (mặc định: `.`).
  - `--changed-against REF`: Nhánh gốc để so sánh diff (ví dụ: `develop`, `origin/develop`, `HEAD`).
  - `--card CARD`: Đường dẫn tới file Task Card (`tasks/.../T-xxx.md`).
  - `--strict-ac`: Bật kiểm tra nghiệm thu Tiêu chí Nghiệm thu nghiêm ngặt.
  - `--require-challenge`: Bắt buộc có kịch bản thử thách trong task card.
  - `--fast-path`: Bỏ qua `task-gate`, chỉ chạy `hard-check` và `glossary-check` trên các thay đổi nhỏ.
  - `--test-cmd TEST_CMD`: Lệnh test do chính cổng thực thi và kiểm chứng độc lập (ghi nhật ký và băm SHA256 vào `.local/verify-test-run.json`).
- **Tùy chọn xác thực `--trust`**:
  - `--trust`: Đọc dòng `<!-- agentbase:verify: <lệnh> -->` trong `CLAUDE.md` của `--root` và lưu dấu vân tay SHA256 vào file trust máy (mặc định: `~/.agentbase/verify-gate-trust.tsv`).

### Mã thoát
- `0`: Toàn bộ các bước kiểm tra đạt yêu cầu. Ở chế độ `hook`, thoát `0` nếu lệnh kiểm tra thành công, hoặc khi repo chưa được xác thực `--trust` (fail-open an toàn).
- `2`: Chặn dừng. Lệnh kiểm tra thất bại, hoặc chưa tìm thấy khai báo lệnh verify khi chạy `--trust`.
- `1` hoặc mã khác: Một trong các kiểm thử nội bộ hoặc cổng thành phần báo lỗi.

### Ví dụ
```bash
# Chạy cổng kiểm tra đầy đủ kèm lệnh test tự động
python3 scripts/verify-gate.py run --root . --changed-against develop --card tasks/T-12.md --test-cmd "mvn test -Dtest=OrderServiceTest"

# Xác thực tin cậy lệnh kiểm tra của workspace trên máy làm việc mới
python3 scripts/verify-gate.py --trust --root .
```

---

## 3. `hard-check.py`

### Mục đích
Kiểm tra các luật cứng của dự án được khai báo bằng file JSON (`HARD-RULES.json`). Chuyển hóa các góp ý review lặp đi lặp lại thành hàng rào kiểm tra tự động mà không cần viết linter riêng. Hỗ trợ cơ chế tự động tìm kiếm file luật ngược lên thư mục cha tối đa 4 cấp (giúp workspace multi-repo dùng chung một file `doc/HARD-RULES.json` ở gốc mà không cần sao chép vào từng repo con).

### Cách dùng
```bash
python3 scripts/hard-check.py [--rules <file-luật>] [--changed-against <nhánh-gốc>] [--diff-lines] [--root <thư-mục>]
```

### Tham số
- `--rules RULES`: Đường dẫn file luật (mặc định tìm `docs/HARD-RULES.json`, `doc/HARD-RULES.json` tại thư mục hiện tại hoặc các cấp cha).
- `--changed-against REF`: Chỉ quét các file thay đổi so với nhánh gốc (tránh báo đỏ code cũ).
- `--diff-lines`: Chỉ áp dụng luật `forbid_regex` trên những dòng mã mới thêm/sửa trong Git diff.
- `--root ROOT`: Thư mục gốc cần quét.

### Các loại luật hỗ trợ
1. `forbid_regex`: Cấm pattern Regex xuất hiện trong code. Bỏ qua có lý do bằng cú pháp `hard-ignore: <id> <lý do>`.
2. `max_file_lines`: Giới hạn độ dài tối đa của file mã nguồn.
3. `path_must_match`: Ràng buộc file thuộc phạm vi `include` bắt buộc phải đặt đúng cấu trúc thư mục quy ước trong `allow`.

### Mã thoát
- `0`: Không có vi phạm nào (hoặc dự án chưa khai báo file luật).
- `1`: Phát hiện ít nhất một vi phạm có mức độ `error`.
- `2`: File JSON cấu hình luật bị sai định dạng cú pháp hoặc tham số không hợp lệ.

### Ví dụ
```bash
# Quét kiểm tra các file thay đổi trên nhánh làm việc so với develop
python3 scripts/hard-check.py --changed-against origin/develop --diff-lines

# Quét toàn bộ repo với file luật cụ thể
python3 scripts/hard-check.py --rules docs/HARD-RULES.json
```

---

## 4. `test-integrity-check.py`

### Mục đích
Cổng kiểm định độ toàn vẹn kiểm thử và chống gian lận (Anti-Gaming Gate). Ngăn chặn tình trạng agent sửa mã test cũ để ép bài test xanh giả tạo, xóa assertion, chèn assert vô nghĩa hoặc bỏ qua ca kiểm thử. Hỗ trợ phân tích AST Python sâu, kiểm tra văn bản Java chuyên sâu và bắt lỗi xóa bài test so với nhánh gốc.

### Cách dùng
```bash
python3 scripts/test-integrity-check.py [--changed-against <nhánh-gốc>] [đường-dẫn-file...]
```

### Tham số
- `paths`: Danh sách các file hoặc thư mục test cụ thể cần kiểm tra. Nếu để trống, script tự động quét thư mục `tests/` và `src/`.
- `--changed-against CHANGED_AGAINST`: So sánh danh sách file test và số lượng assertion so với commit/nhánh gốc (ví dụ: `origin/develop`).

### Các hành vi vi phạm bị chặn
1. **Assert vô nghĩa (`TRIVIAL_ASSERT`)**: `assert True`, `1 == 1`, `assertTrue(true)`, `assertEquals(a, a)`.
2. **Trốn test (`TEST_SKIP_GAMING`)**: `@unittest.skip`, `@pytest.mark.skip`, `@Disabled`, `@Ignore`, `it.skip`, `Assume.assumeTrue(false)`.
3. **Thân test rỗng (`EMPTY_TEST`)**:
   - Python: Hàm test không có câu lệnh assertion nào hoặc chỉ chứa lệnh `pass`.
   - Java: Phương thức `@Test void testX() {}` để trống hoặc khối `catch (Exception/Throwable e) {}` rỗng nuốt ngoại lệ.
4. **Giảm số assertion (`TEST_DILUTION`)**: Số câu lệnh assert trong file test thấp hơn bản gốc trên nhánh so sánh.
5. **Xóa file test (`TEST_DELETED`)**: File test bị xóa khỏi Git so với nhánh gốc mà không có phê duyệt.

### Mã thoát
- `0`: Toàn bộ các file test đều toàn vẹn, hợp lệ và thực chất.
- `1`: Phát hiện hành vi gian lận bài test, suy giảm assertion hoặc trốn test.

### Ví dụ
```bash
# Kiểm tra độ toàn vẹn của các file test thay đổi so với nhánh develop
python3 scripts/test-integrity-check.py --changed-against origin/develop

# Quét kiểm tra trực tiếp một file test cụ thể
python3 scripts/test-integrity-check.py tests/test_payment.py
```

---

## 5. `skill-router.py`

### Mục đích
Bộ định tuyến kỹ năng thông minh (SkillRouter) dựa trên thuật toán BM25 kết hợp trích xuất từ khóa song ngữ Anh - Việt. Giải quyết vấn đề "mù kỹ năng" (Skill Blindness) khi kho có nhiều skill nhưng agent không biết chọn hoặc chọn sai. Tự động đề xuất top 2-3 kỹ năng sát sườn nhất kèm bảng kiểm (checklist) quy tắc bắt buộc.

### Cách dùng
```bash
python3 scripts/skill-router.py -t "<mục tiêu task>" [-k <số lượng>] [--min-score <điểm>] [--json]
```

### Tham số
- `-t, --task TASK` *(bắt buộc)*: Nội dung yêu cầu, mục tiêu công việc hoặc mô tả bài toán cần làm.
- `-k, --top-k TOP_K`: Số lượng kỹ năng hàng đầu cần đề xuất (mặc định: `3`).
- `--min-score MIN_SCORE`: Điểm tương đồng tối thiểu để đưa vào gợi ý (mặc định: `0.5`, đặt `0` để tắt lọc ngưỡng).
- `--json`: Xuất kết quả dưới dạng JSON có cấu trúc (dành cho agent nạp động JIT).

### Đặc điểm định tuyến
- Mở rộng ngữ nghĩa song ngữ tự động (ví dụ: "kế toán" map với `accounting`, `ledger`; "sơ đồ" map với `diagram`, `drawio`).
- Tự động cộng thưởng điểm (+4.0) cho các kỹ năng chuyên biệt của dự án có hậu tố `-gdt` (như `accounting-service-gdt`, `liquibase-gdt`, `ve-so-do-gdt`, `testlink-happycase-gdt`) khi khớp tối thiểu 2 từ khóa.

### Mã thoát
- `0`: Thành công và xuất kết quả đề xuất.
- `2`: Thiếu tham số bắt buộc `-t/--task` hoặc cú pháp không hợp lệ.

### Ví dụ
```bash
# Tìm kỹ năng phù hợp cho việc viết changeset CSDL
python3 scripts/skill-router.py -t "viết changeset liquibase tạo bảng mới cho phân hệ kế toán"

# Xuất dạng JSON nạp động cho kịch bản tự động
python3 scripts/skill-router.py -t "vẽ sơ đồ hoạt động xử lý đơn hàng" --json
```

---

## 6. `xlsx-dien-mau.py`

### Mục đích
Điền dữ liệu dự án và xóa dữ liệu mẫu trong file bảng tính `.xlsx` bằng cách thao tác trực tiếp trên các file XML bên trong gói nén ZIP. Công cụ này **không** sử dụng hàm lưu lại của các thư viện bảng tính cấp cao (như openpyxl/pandas), bảo toàn 100% từng byte các thành phần nhúng: hình vẽ vector, sơ đồ, hộp văn bản, bình luận, dropdown validation, công thức và độ rộng cột.

### Cách dùng
```bash
# 1. Khảo sát cấu trúc sheet, vùng ô và kích thước dữ liệu mẫu
python3 scripts/xlsx-dien-mau.py inspect <file.xlsx>

# 2. Xóa trắng dữ liệu trong các ô mẫu theo đặc tả JSON
python3 scripts/xlsx-dien-mau.py clear <file.xlsx> <file-ra.xlsx> --spec <spec.json> [--force-formula]

# 3. Điền giá trị mới vào các ô cụ thể theo dữ liệu JSON
python3 scripts/xlsx-dien-mau.py fill <file.xlsx> <file-ra.xlsx> --data <data.json> [--force-formula]

# 4. Đối chiếu kiểm định file trước và sau khi sửa để bảo toàn cấu trúc
python3 scripts/xlsx-dien-mau.py verify <file-gốc.xlsx> <file-sau-sửa.xlsx>
```

### Tham số
- `--spec SPEC`: File JSON chỉ định danh sách vùng ô cần xóa theo từng sheet (ví dụ: `{"SRS": ["A5:K50", "B2"]}`).
- `--data DATA`: File JSON chỉ định giá trị cần điền theo từng ô (ví dụ: `{"SRS": {"B3": "Tên dự án", "C4": 100}}`).
- `--force-formula`: Cho phép ghi đè lên các ô chứa công thức toán học (`<f>`). Mặc định công cụ bảo vệ không ghi đè ô công thức.

### Quy tắc an toàn
- Không ghi vào các ô con phụ thuộc trong vùng ô gộp (merged cells), chỉ ghi ô góc trên bên trái.
- Luôn chạy lệnh `verify` sau khi điền để xác nhận số lượng phần vẽ, media và liên kết XML không bị suy hao.

### Mã thoát
- `0`: Thao tác thành công. Lệnh `verify` xác nhận cấu trúc tài liệu được bảo toàn nguyên vẹn.
- `1`: Lệnh `verify` phát hiện mất mát/thay đổi bất thường về cấu trúc hoặc thành phần nhúng.
- `2`: Sai tham số, file không tồn tại, hoặc cố ghi đè ô công thức khi chưa bật cờ `--force-formula`.

### Ví dụ
```bash
# Điền dữ liệu từ data.json vào mẫu SRS
python3 scripts/xlsx-dien-mau.py fill templates/SRS_Mau.xlsx out/SRS_DuAn.xlsx --data data.json

# Kiểm định bảo toàn cấu trúc file
python3 scripts/xlsx-dien-mau.py verify templates/SRS_Mau.xlsx out/SRS_DuAn.xlsx
```

---

## 7. `sync-adapters.py`

### Mục đích
Đồng bộ cấu hình từ nguồn sự thật duy nhất (`AGENTS.md`, `agents/roles/`, `mcp/`) sang cấu hình tương thích cho tất cả các công cụ và nền tảng: Claude Code, Kilo Code, Antigravity, Cursor, Codex, Qoder và Copilot. Sinh tự động cấu hình Stop Hook trong `.claude/settings.json` kết nối với `verify-gate.py hook` thông qua biến môi trường `$AGENT_BASE_DIR`.

### Cách dùng
```bash
python3 scripts/sync-adapters.py
```

### Chức năng chính
1. Chuyển đổi ma trận vai trò, quyền đọc/ghi file và quyền shell của từng vai trò sang định dạng của từng nền tảng agent.
2. Sinh tài liệu chỉ dẫn agent (`CLAUDE.md`, `GEMINI.md`, `CODEX.md`, `.github/copilot-instructions.md`).
3. Sinh cấu hình Stop Hook bảo vệ cho Claude Code:
   ```json
   "Stop": [
     {
       "hooks": [
         {
           "type": "command",
           "command": "python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/verify-gate.py\" hook --root ."
         }
       ]
     }
   ]
   ```
4. Tự động đồng bộ các MCP server cấu hình tập trung sang các nền tảng được hỗ trợ.

### Mã thoát
- `0`: Đồng bộ toàn bộ các adapter thành công.
- `1`: Báo lỗi khi thiếu file nguồn hoặc gặp lỗi cú pháp cấu hình.

---

## 8. `youtube-transcript.py`

### Mục đích
Trích xuất phụ đề video YouTube từ trình duyệt đã đăng nhập thông qua Console DevTools và bộ nhớ tạm (Clipboard), sau đó lưu thành tài liệu Markdown chuẩn hóa. Khắc phục triệt để lỗi chặn IP hoặc giới hạn API của YouTube đối với các kịch bản chạy tự động không có phiên đăng nhập.

### Cách dùng
```bash
# 1. In đoạn JavaScript cần chạy trên Console trình duyệt YouTube
python3 tools/media/youtube-transcript.py snippet

# 2. Lưu phụ đề đã copy từ bộ nhớ tạm vào file Markdown
python3 tools/media/youtube-transcript.py luu [--link <url-video>] [--tieu-de "<tiêu-đề>"] <đường-dẫn-file.md>
```

### Tham số
- `snippet`: In mã JS tự động kích hoạt nút mở bản chép lời trên giao diện YouTube, lọc bỏ timestamp thừa và gom nội dung văn bản vào ô nhớ.
- `luu <dest>`:
  - `dest`: Đường dẫn file Markdown kết quả.
  - `--link LINK`: URL video gốc để gắn nguồn tham chiếu ở đầu tài liệu.
  - `--tieu-de TIEU_DE`: Tiêu đề video để tạo phần đầu trang chuẩn hóa.

### Quy tắc xử lý
- Chuẩn hóa thời lượng dạng `[m:ss] Nội dung` (ví dụ: chuyển đổi `1 tiếng, 17 phút, 59 giây` thành timestamp chuẩn).
- Từ chối lưu và báo lỗi nếu nội dung trong bộ nhớ tạm rỗng hoặc dưới 500 ký tự.
- Luôn đính kèm cảnh báo: *"Phụ đề tự động, có thể sai chính tả"* ở đầu tài liệu.

### Mã thoát
- `0`: Lưu file phụ đề thành công.
- `1`: Bộ nhớ tạm rỗng, nội dung quá ngắn hoặc lỗi đọc hệ thống clipboard.

---

## 9. `fetch-web-text.py`

### Mục đích
Tải trang web công khai về dạng văn bản thuần phục vụ làm tài liệu đầu vào cho agent nghiên cứu. Sử dụng `curl` để tải HTML và bóc tách nội dung chính, tự động loại bỏ thẻ script, style, header, footer và điều hướng để giữ lại nội dung nghiệp vụ cốt lõi.

### Cách dùng
```bash
python3 tools/media/fetch-web-text.py [--giu-menu] <url> <file-đích>
```

### Tham số
- `url`: Địa chỉ trang web công khai cần tải.
- `dest`: Đường dẫn file văn bản đích cần lưu.
- `--giu-menu`: Tùy chọn giữ lại nội dung trong các thẻ `<nav>` và `<header>` (mặc định bị loại bỏ để giảm nhiễu văn bản).

### Khả năng tự phục hồi
- Tự động thử lại 2 lần (tổng 3 lần gọi `curl`) khi gặp sự cố mạng chập chờn.
- Nhận diện và phát hiện trang bị chặn bảo vệ (Cloudflare, Attention Required, Sorry you have been blocked).
- Kiểm tra dung lượng tối thiểu: nếu nội dung bóc tách được ít hơn 200 ký tự, script sẽ từ chối lưu và báo lỗi.

### Mã thoát
- `0`: Tải và lưu văn bản thành công.
- `1`: Lỗi kết nối mạng sau 3 lần thử, trang bị Cloudflare chặn, hoặc nội dung văn bản thu được dưới 200 ký tự.

---

## 10. `save-drive-result.py`

### Mục đích
Lưu kết quả JSON từ các công cụ tích hợp Google Drive thành file tài liệu thật trên máy. Xử lý chuẩn xác hai định dạng dữ liệu trả về: văn bản tài liệu trực tiếp và dữ liệu nhị phân mã hóa Base64.

### Cách dùng
```bash
python3 tools/media/save-drive-result.py {doc|tai} <file-json-nguồn> <file-đích>
```

### Tham số
- `doc`: Xử lý kết quả từ công cụ đọc tài liệu Google Docs. Đọc chuỗi nội dung từ trường `fileContent` trong JSON và lưu ra file văn bản/Markdown.
- `tai`: Xử lý kết quả từ công cụ tải file Google Drive. Giải mã chuỗi Base64 từ trường `fileContent` và ghi ra file nhị phân (PDF, DOCX, XLSX, PNG...).
- `src`: Đường dẫn file JSON chứa phản hồi từ công cụ Google Drive.
- `dest`: Đường dẫn file thật cần ghi ra đĩa.

### Mã thoát
- `0`: Chuyển đổi và lưu file thành công.
- `1`: File JSON hỏng cấu trúc cú pháp, thiếu trường `fileContent`, hoặc chuỗi Base64 không hợp lệ.

---

## 11. `heldout-run.py`

### Mục đích
Cổng thực thi bộ kiểm thử độc lập (Held-Out Test Suite) phục vụ nghiệm thu chức năng khách quan. Bộ test này do QA Lead hoặc Agent cách ly viết dựa trên Spec/AC mà không nhìn thấy mã nguồn của lập trình viên. Công cụ sao chép tạm thời bộ test vào repo, kiểm tra chữ ký băm SHA256 chống sửa tráo bài test, thực thi test và tự động dọn sạch sau khi chạy.

### Cách dùng
```bash
python3 tools/evals/heldout-run.py --repo <đường-dẫn-repo> --task <mã-task> --test-cmd "<lệnh-chạy-test>" [--heldout-dir <thư-mục-heldout>] [--manifest <file-manifest>] [--keep-files]
```

### Tham số
- `--repo REPO`: Đường dẫn repository đang cần nghiệm thu (mặc định: `.`).
- `--task TASK` *(bắt buộc)*: Mã task cần kiểm tra (ví dụ: `T-12.1`, `G6`).
- `--test-cmd TEST_CMD` *(bắt buộc)*: Lệnh chạy bộ kiểm thử (ví dụ: `"pytest tests/heldout"` hoặc `"./mvnw test -Dtest=*HeldOutTest"`).
- `--heldout-dir HELDOUT_DIR`: Thư mục lưu trữ các bộ test độc lập (mặc định: `~/Documents/heldout-tests/<tên-repo>/<mã-task>`).
- `--manifest MANIFEST`: Đường dẫn file manifest chốt vân tay SHA256 của bộ test.
- `--keep-files`: Giữ lại các file test trong repo sau khi chạy xong để debug (mặc định: luôn xóa dọn sạch).

### Nguyên tắc bảo vệ
- Bắt buộc kiểm tra khớp 100% băm SHA256 trong file `manifest.json` trước khi thực thi.
- Cấm hành vi trốn test: nếu kết quả chạy test có bất kỳ test case nào bị bỏ qua (`skipped > 0`), cổng lập tức đánh trượt.
- Ghi nhận chứng thực kết quả vào `.local/heldout-run.json`.

### Mã thoát
- `0`: Toàn bộ các test case độc lập chạy thành công và không có test nào bị skip.
- `1`: Sai băm manifest, bài test thất bại, có test bị skip, hoặc không tìm thấy bộ test.

---

## 12. `test-lock.py`

### Mục đích
Khóa và giám sát độ toàn vẹn của toàn bộ hệ thống file test trong dự án. Ngăn ngừa tình trạng lập trình viên âm thầm chỉnh sửa nội dung bài test cũ, giảm bớt điều kiện assert hoặc xóa test để làm cho kết quả hiển thị xanh.

### Cách dùng
```bash
# 1. Đóng băng dấu vân tay bài test khi bắt đầu nhận task
python3 scripts/test-lock.py lock [--root <thư-mục-repo>] [--out <file-snapshot>]

# 2. Kiểm tra đối chiếu độ toàn vẹn bài test trước khi bàn giao
python3 scripts/test-lock.py check [--root <thư-mục-repo>] [--lock-file <file-snapshot>] [--allow-file <file-cho-phép>] [--approvers <danh-sách-người-duyệt>]
```

### Tham số
- **Lệnh `lock`**:
  - `--root ROOT`: Thư mục gốc repo cần đóng băng test (mặc định: `.`).
  - `--out OUT`: Đường dẫn file snapshot lưu dấu vân tay (mặc định: `<root>/.local/test-lock.json`).
- **Lệnh `check`**:
  - `--root ROOT`: Thư mục gốc repo cần kiểm tra.
  - `--lock-file LOCK_FILE`: Đường dẫn file snapshot để đối chiếu.
  - `--allow-file ALLOW_FILE`: Đường dẫn file JSON cấu hình miễn trừ sửa test có phê duyệt.
  - `--approvers APPROVERS`: Danh sách tài khoản người phê duyệt hợp lệ (phân tách bằng dấu phẩy).

### Cơ chế kiểm soát
- Ghi nhận đường dẫn, hàm băm SHA256 nội dung và tổng số lượng câu lệnh assertion của từng file test.
- Cho phép thêm file test mới. Nghiêm cấm sửa đổi, xóa bỏ hoặc giảm số lượng assertion trong các file test đã bị khóa trừ khi có cấu hình phê duyệt trong `allow-file`.

### Mã thoát
- `0`: Bản snapshot được ghi thành công (`lock`), hoặc toàn bộ file test cũ giữ nguyên vẹn (`check`).
- `1`: Phát hiện file test cũ bị sửa đổi, xóa bỏ hoặc suy giảm assertion trái phép.

---

## 13. `claim-verify.py`

### Mục đích
Cổng thẩm định tính xác thực của Handoff Note trước khi kết thúc phiên làm việc. Tự động trích xuất toàn bộ các khẳng định kỹ thuật (lời khai của agent: số lượng test đã chạy, danh sách file sửa đổi, cam kết không sửa test cũ) và đối chiếu trực tiếp với bằng chứng khách quan trên Git diff và các file nhật ký máy thực thi (`.local/verify-test-run.json`, `.local/test-lock.json`, `.local/heldout-run.json`).

### Cách dùng
```bash
python3 scripts/claim-verify.py --handoff <file-handoff-note.md> [--repo <thư-mục-repo>] [--strict] [--warn-only]
```

### Tham số
- `--handoff HANDOFF` *(bắt buộc)*: Đường dẫn tới file Handoff Note của agent (`docs/notes/inbox/T-xxx-slug-role.md`).
- `--repo REPO`: Thư mục gốc repository cần đối chiếu (mặc định: `.`).
- `--strict`: Chế độ nghiêm ngặt. Bắt buộc mọi khẳng định phải có file nhật ký máy chứng thực đi kèm, cấm thiếu chứng cứ.
- `--warn-only`: Chế độ cảnh báo. In thông tin các điểm mâu thuẫn nhưng luôn thoát mã `0` (dùng trong giai đoạn chuyển đổi).

### Các điểm đối chiếu tự động
1. **Khẳng định danh sách file đã sửa**: Đối chiếu với `git status --porcelain` và `git diff --name-only`. Nếu agent khai sửa 2 file nhưng git diff có 5 file -> Phát hiện vi phạm.
2. **Khẳng định kết quả kiểm thử**: Đối chiếu số test pass/fail và mã băm đầu ra với file `.local/verify-test-run.json`. Khẳng định test xanh nhưng không có log máy -> Đánh trượt.
3. **Khẳng định tính toàn vẹn test**: Đối chiếu với kết quả của `.local/test-lock.json`. Khai "không sửa test cũ" nhưng Git diff có sửa file test -> Bắt lỗi sai sự thật.

### Mã thoát
- `0`: Toàn bộ lời khai của agent khớp đúng 100% với dữ liệu thực tế.
- `1`: Phát hiện mâu thuẫn, khai sai sự thật hoặc thiếu chứng cứ thực thi khách quan.

---

## 14. `knowledge-hook.py`

### Mục đích
Tự động đẩy con trỏ tri thức và kỹ năng đúng lúc (Just-In-Time Push) dựa trên phân tích ngữ cảnh câu lệnh/prompt của người dùng, hoặc ghim gói tri thức và kỹ năng cần thiết vào Task Card (`--task-card`). Giúp agent tiếp cận ngay các quy tắc nghiệp vụ trọng yếu trước khi bắt đầu lập trình.

### Cách dùng
```bash
# 1. Đẩy gợi ý tri thức JIT dựa trên nội dung prompt
python3 scripts/knowledge-hook.py -p "<nội-dung-prompt>" [--session-id <id>] [--bypass-dedup]

# 2. Ghim khối tri thức và kỹ năng tự sinh vào file Task Card
python3 scripts/knowledge-hook.py --task-card <đường-dẫn-task-card.md> [--root <gốc-agent-base>]
```

### Tham số
- `-p, --prompt PROMPT`: Nội dung câu lệnh hoặc yêu cầu của người dùng để phân tích từ khóa.
- `--task-card TASK_CARD`: Đường dẫn file Task Card cần bổ sung khối tri thức `## Gói tri thức và skill (tự sinh)`.
- `--root ROOT`: Thư mục gốc của `agent-base` (mặc định: tự suy diễn từ vị trí script).
- `--session-id SESSION_ID`: Khóa phiên làm việc để quản lý khử trùng lặp thông báo trong cùng một phiên.
- `--bypass-dedup`: Bỏ qua cơ chế khử trùng lặp (luôn xuất tri thức dù đã xuất trong phiên).
- `--reset-session`: Xóa lịch sử đã gửi của phiên hiện tại.

### Mã thoát
- `0`: Phân tích và đẩy tri thức thành công hoặc ghim thành công vào Task Card.
- `1`: Lỗi đọc ghi file Task Card hoặc không phân tích được ngữ cảnh.

---

## 15. `ap-dung-gate.py`

### Mục đích
Cổng kiểm chứng thực tế áp dụng tri thức và kỹ năng (Evidence Gate). Đối chiếu 3 bên khép kín giữa:
1. Gói tri thức đã ghim trong Task Card (`--card`).
2. Nhật ký tra cứu tri thức thực tế của agent trong phiên (`.local/knowledge-usage.jsonl`).
3. Dẫn chứng và lý do kỹ thuật được trình bày trong Handoff Note (`--handoff`).
Bảo đảm agent thực sự đọc hiểu và áp dụng quy tắc nghiệp vụ, chống hiện tượng "mù tri thức" hoặc "bỏ qua quy định đã ghim".

### Cách dùng
```bash
python3 scripts/ap-dung-gate.py --handoff <file-handoff-note.md> [--card <file-task-card.md>] [--task "<mô-tả-task>"] [--usage-log <file-log>] [--warn-only]
```

### Tham số
- `--handoff, --note HANDOFF` *(bắt buộc)*: Đường dẫn tới file Handoff Note cần thẩm định.
- `--card CARD`: Đường dẫn file Task Card (chứa mục `## Gói tri thức và skill (tự sinh)`).
- `--task TASK`: Mô tả nhiệm vụ (dùng để tính toán lại gói tri thức cần thiết nếu task chưa có Task Card).
- `--usage-log USAGE_LOG`: Đường dẫn file nhật ký sử dụng tri thức (mặc định: `.local/knowledge-usage.jsonl`).
- `--warn-only`: Chế độ cảnh báo, in cảnh báo vi phạm nhưng không chặn thoát lỗi.

### Mã thoát
- `0`: Xác nhận có đầy đủ bằng chứng tra cứu và áp dụng tri thức nghiệp vụ trong Handoff Note.
- `1`: Phát hiện agent không tra cứu các tri thức bắt buộc đã được ghim hoặc không nêu dẫn chứng áp dụng trong note.

---

## 16. Các Công Cụ Đã Tích Hợp Từ Đợt Rà Soát

Các công cụ dưới đây đã được tích hợp trực tiếp vào `scripts/` kèm bộ kiểm thử tại `tests/`:

| Công cụ | Mục đích chính | File kiểm thử đi kèm |
|---|---|---|
| `cham-cau-tra-loi.py` | Chấm điểm tự động câu trả lời theo tiêu chí định lượng | `tests/test_cham_cau_tra_loi.py` |
| `do-chon-dung.py` | Đo tỷ lệ chọn đúng tri thức và kỹ năng qua kịch bản benchmark | `tests/test_do_chon_dung.py` |
| `quet-dung-lan.py` | Quét phát hiện dùng lẫn thuật ngữ giữa tài liệu và mã nguồn | `tests/test_glossary_de_xuat.py` |
| `kiem-ke.py` | Kiểm kê bề mặt cấu hình và tài liệu quản trị đa workspace | — |
| `sinh-quyen.py` | Sinh ma trận phân quyền chi tiết theo 20 vai trò | `tests/test_ma_tran_quyen.py` |
| `chon-vai.py` | Gợi ý lựa chọn vai trò agent tối ưu cho từng loại việc | `tests/test_ma_tran_quyen.py` |
| `ep-quyen-theo-vai.py` | Ép cấu hình giới hạn quyền thực thi theo vai trò | `tests/test_ma_tran_quyen.py` |
| `build-doc-index.py` | Đánh chỉ mục siêu dữ liệu tài liệu trong `doc/` / `docs/` | `tests/test_doc_index.py` |
| `tim-tai-lieu.py` | Tra cứu nhanh tài liệu dựa trên chỉ mục đã xây dựng | `tests/test_doc_index.py` |
