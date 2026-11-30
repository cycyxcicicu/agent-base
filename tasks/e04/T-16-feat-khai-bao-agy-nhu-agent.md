---
id: T-16
size: medium
status: review
owner: dev
epic: E04
phase: GĐ4
outputs: []
branch: fix/10-khoa-file-chinh-sach-cho-dev
requirements: []
slice_type: tracer-bullet
blast_radius: medium
blocked_by: [T-15]
scope_edit:
  - agents/executors/agy.md
  - agents/quyen-theo-vai.json
  - agents/quyen-theo-vai.schema.json
  - agents/protocols/agy-delegation.md
  - agents/manifest.txt
  - scripts/agy-giao.py
  - scripts/sync-adapters.py
  - scripts/ep-quyen-theo-vai.py
  - scripts/kiem-giao-viec.py
  - scripts/chinh-sach-check.py
  - .claude/agents/agy.md
  - tests/test_agy_giao.py
  - tests/test_kiem_giao_viec.py
  - tests/test_chinh_sach_check.py
  - tests/test_sync_adapters.py
  - tasks/e04/**
scope_deny:
  - .agents/hooks.json
  - AGENTS.md
  - CLAUDE.md
  - CODEX.md
  - GEMINI.md
  - agents/roles/**
  - tools/testlink-mcp/**
---

# T-16: Khai báo agy như một agent có thể giao việc

## 1. Bản chất bài toán
- **Hiện trạng (As-Is)**: `agy` chỉ được gọi bằng lệnh cầu nối tự do, không được khai báo như một agent. Vì vậy việc giao cho agy không đi qua cổng giám sát giao việc, không có nhật ký giao việc, không bị ép quyền theo vai, và bảng model của agy trong bảng tầng chưa có nơi nào đọc.
- **Mong muốn (To-Be)**: Gọi agy giống mọi agent khác (một lời gọi giao việc tới agent tên agy). Agent này chỉ là lớp bọc rẻ, chỉ được chạy đúng một lệnh giao việc cho cầu nối, không sửa file, không dùng mạng. Model của agy được chọn theo tầng của vai đang hưởng việc, từ chối model bị cấm và nhóm việc lõi không được giao agy. Khi chạy xong, báo cáo ghi thêm model yêu cầu so với model thực tế đọc từ cơ sở dữ liệu phiên (chỉ đọc), có chỉ dấu rõ khi không đọc được. Ma trận 21 vai không đổi.

## 2. Ba phương án
- (A) Khuyến nghị: khai báo agy thành "executor" (loại agent bọc, không phải vai) ở một thư mục riêng, quyền khai ở một mục riêng trong cấu hình quyền; cổng giao việc và hook quyền đọc gộp executor vào danh sách đích. Kèm một lệnh giao việc tự chọn model. Ma trận 21 vai nguyên vẹn; chỉ thêm quyền giao agy cho vai cần.
- (B) Thêm vai thứ 22 tên agy: đơn giản về cơ chế nhưng phá ma trận 21 vai, kéo theo mọi bảng/bài kiểm đếm vai và coi agy như một vai nghiệp vụ trong khi nó chỉ là kênh thực thi.
- (C) Chỉ viết tài liệu hướng dẫn gọi cầu nối: không có giám sát, không ép model, không có nhật ký; vẫn không ai đọc bảng model của agy.
- Chọn A. Rủi ro: thêm một loại thực thể mới nên chính sách và cổng kiểm phải phân biệt vai với executor; khắc phục bằng cổng kiểm có thông báo rõ và test.

- [x] Plan Approved by lead — người dùng: "a" (sau khi lead nêu phương án A: executor bọc + lệnh giao việc).

## Tiêu chí xong
- [x] AC-01 Có định nghĩa executor agy và cấu hình subagent Claude Code sinh tự động từ đó (tầng rẻ nhất), quyền chỉ cho chạy lệnh giao việc agy, cấm sửa file, cấm mạng; đồng bộ adapter báo khớp.
- [x] AC-02 Lệnh giao việc chọn model agy theo tầng của vai hoặc tầng chỉ định, từ chối model sai mẫu hoặc bị cấm, từ chối vai/nhóm việc lõi (hạ tầng dữ liệu, vận hành, độ tin cậy, bảo mật, nghiên cứu); chế độ chạy thử chỉ in kế hoạch, không chạy cầu nối.
- [x] AC-03 Lệnh giao việc truyền tiếp sự kiện mốc theo từng dòng có xả ngay, giữ nguyên ba dòng kết quả và mã thoát của cầu nối, thêm một dòng model yêu cầu/thực tế.
- [x] AC-04 Sau khi chạy, đọc cơ sở dữ liệu phiên ở chế độ chỉ đọc để lấy tên model thực tế; không đọc được thì ghi "không đọc được" và không làm hỏng lượt; không in nội dung hội thoại; báo cáo của cầu nối chỉ được nối thêm mục model và token (số token trong cơ sở dữ liệu ghi là tham khảo).
- [x] AC-05 Cổng giao việc coi agy là đích hợp lệ: lead, architect, reviewer được giao; dev, qa không (cảnh báo hoặc chặn theo chế độ); model bị cấm vẫn bị chặn; có ghi nhật ký loại giao, không ghi nội dung.
- [x] AC-06 Cổng đối chiếu chính sách phân biệt vai và executor (vẫn đúng 21 vai), kiểm executor có định nghĩa, file sinh khớp tầng rẻ nhất, quyền chỉ khớp lệnh giao việc, mọi id agy trong bảng tầng đúng mẫu và không bị cấm.
- [x] AC-07 Tài liệu giao việc agy có mục "Gọi agy như một agent" nêu rõ giới hạn.

## Giới hạn
- Chưa theo dõi trực tiếp trong lúc agy chạy: chỉ có sự kiện mốc (bắt đầu, kết thúc, từng dòng cầu nối in ra).
- Số token đọc từ cơ sở dữ liệu phiên là suy luận chưa có tài liệu xác nhận, có thể lệch số của cầu nối; chỉ để tham khảo.
- `--tier` không có danh tính vai nên lệnh giao việc không kiểm nhóm lõi (Trunk): người gọi tự chịu trách nhiệm; nên dùng `--vai` (đã chuẩn hóa chữ thường, chỉ `a-z0-9-`).
- Mẫu lệnh được phép của agy là mẫu glob (`*` khớp cả dấu cách) nên đã siết theo đường dẫn tuyệt đối/`~`/`$HOME` kèm danh sách cấm (`-c`, `$(`, backtick, chuyển hướng, `python3 *.py *agy-giao.py*`); vẫn là lớp chặn mẫu chuỗi, không phải phân tích cú pháp shell đầy đủ.
- Vòng 2: bỏ mẫu `python3 */scripts/agy-giao.py *`, chỉ giữ 3 mẫu neo đầu (`scripts/`, `~/Documents/agent-base/scripts/`, `$HOME/Documents/agent-base/scripts/`); deny thêm `python3 -*`, `python3 * -m *`, `*/../*`. Chặn theo mẫu chuỗi, không phân tích shell đầy đủ. Đã test bằng hook thật (subprocess `ep-quyen-theo-vai.py`, policy thật, agent_type agy): 12 chuỗi tấn công bị deny (`-Ic`, `-c"x"`, `-m timeit`, `-m pip`, `/tmp/evil/scripts/...`, `../../tmp/...`, `evil.py scripts/...`, `; rm`, `| tee CLAUDE.md`, `--dir $(id)`, `bash -c`, `scripts/../evil.py`) và 3 chuỗi hợp lệ qua. File chính sách so thêm theo ROOT repo; bridge nhận đường dẫn đã resolve.
- `--dir` chỉ cần tồn tại, không bắt buộc là repo hiện tại; `--allow-write`/`--task-file` bị ép nằm trong `--dir`, cấm glob, file chính sách và tên file bí mật.
- Chỉ giao việc ít rủi ro: tài liệu, phân tích, review chéo, việc nhánh lá trong thư mục làm việc riêng. Không giao việc lõi, migration, bảo mật, file chính sách.

## Điều chưa kiểm chứng được
- Chưa chạy agy thật và chưa chạy cầu nối thật (tốn hạn mức); mọi kiểm bằng giả lập và cơ sở dữ liệu tổng hợp.
- Định dạng cơ sở dữ liệu phiên là nội bộ của agy, có thể đổi theo phiên bản; khi đó lệnh giao việc sẽ ghi "không đọc được" thay vì lỗi.
- Hook Agent của Claude Code có nhận agent tên agy đúng như agent khác hay không: mới kiểm bằng dữ liệu giả.

## Thay đổi dùng chung cho agent-base
- File khung mới cần đưa ngược về agent-base: `agents/executors/agy.md`, `scripts/agy-giao.py`. File khung sửa: `agents/quyen-theo-vai.json`, `agents/quyen-theo-vai.schema.json`, `scripts/sync-adapters.py`, `scripts/ep-quyen-theo-vai.py`, `scripts/kiem-giao-viec.py`, `scripts/chinh-sach-check.py`, `agents/protocols/agy-delegation.md`, `agents/manifest.txt`.

## Nhật ký phiên
- Dev: viết card, đọc cầu nối, hook, đồng bộ adapter; chọn nơi khai executor là mục `executors` trong cấu hình quyền cộng thư mục `agents/executors/`. Hook quyền và hook giao việc gộp `executors` vào `roles` khi nạp cấu hình (hàm gộp ở `ep-quyen-theo-vai.py`), nên các script đếm/duyệt 21 vai không đổi.
- Test đỏ trước: `tests/test_agy_giao.py` đỏ 21/21 (thiếu `scripts/agy-giao.py`); xanh sau khi viết lệnh giao việc. Test hook, cổng kiểm và file sinh viết trước phần cài đặt rồi chạy xanh sau cài đặt (không chạy riêng lượt đỏ cho nhóm này). `agents/manifest.txt` đã bao `agents/` và `scripts/` nên không cần thêm dòng.
- Sửa một test đếm file sinh (`tests/test_sync_adapters.py`): từ 20 lên 21 do thêm subagent agy.

- Vá theo reviewer (FAIL có điều kiện): siết `bash_allow` agy (4 mẫu chặt + `bash_deny`), chuẩn hóa `--vai`, kiểm `--allow-write`/`--task-file`/`--dir` trước khi gọi cầu nối, `kiem-vung-tri-thuc.py` nhận executor (gộp bằng `gop_executors`; `vung_doc` rỗng của agy có hiệu lực), thêm test bộ giải protobuf với length cực lớn. Test đỏ trước (12 fail + 1 lỗi), xanh sau khi vá. Chưa chạy agy thật; token từ .db chỉ để tham khảo. File sửa thêm: `scripts/kiem-vung-tri-thuc.py`, `agents/executors/agy.md`.

## Kế hoạch commit
- `git add agents/executors agents/quyen-theo-vai.json agents/quyen-theo-vai.schema.json agents/protocols/agy-delegation.md agents/manifest.txt scripts/agy-giao.py scripts/sync-adapters.py scripts/ep-quyen-theo-vai.py scripts/kiem-giao-viec.py scripts/chinh-sach-check.py .claude/agents/agy.md tests/test_agy_giao.py tests/test_kiem_giao_viec.py tests/test_chinh_sach_check.py tasks/e04`
- `git commit -m "feat(agents): khai báo agy như executor bọc có giám sát giao việc và chọn model theo tầng"`
