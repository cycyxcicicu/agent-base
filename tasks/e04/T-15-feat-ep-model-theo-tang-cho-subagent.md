---
id: T-15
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
blocked_by: [T-14]
scope_edit:
  - agents/model-theo-tang.json
  - agents/protocols/model-policy.md
  - scripts/model_theo_tang.py
  - scripts/sync-adapters.py
  - scripts/sinh-quyen.py
  - scripts/chinh-sach-check.py
  - scripts/kiem-giao-viec.py
  - .claude/agents/*.md
  - tests/test_model_theo_tang.py
  - tasks/e04/**
scope_deny:
  - .agents/hooks.json
  - AGENTS.md
  - CLAUDE.md
  - CODEX.md
  - GEMINI.md
  - agents/roles/**
  - agents/quyen-theo-vai.json
  - tools/testlink-mcp/**
---

# T-15: Ép model rẻ theo tầng cho subagent, cấm Fable

## 1. Bản chất bài toán
- **Hiện trạng (As-Is)**: Mọi subagent của Claude Code đều ghi cứng "kế thừa model của phiên chính" và không có mức nỗ lực suy luận, nên việc cơ học cũng chạy bằng model đắt nhất của phiên. Tầng model của từng vai đã khai báo sẵn nhưng chỉ Kilo dùng. Không có gì ngăn việc gọi model bị cấm.
- **Mong muốn (To-Be)**: Mỗi vai chạy đúng model và mức nỗ lực theo tầng của vai, lấy từ một bảng duy nhất có ngày kiểm tra và nguồn giá. Model bị cấm bị chặn khi giao việc ở mọi chế độ; nâng lên model mạnh nhất chỉ được cảnh báo và ghi vết. Cổng kiểm phát hiện bảng sai hoặc file sinh ra lệch bảng.

## 2. Ba phương án
- (A) Khuyến nghị: ghi model và mức nỗ lực vào cấu hình từng vai theo bảng tầng, cộng hook chặn model bị cấm và cổng kiểm đối chiếu. Ép được ở tầng cấu hình, có lớp chặn dự phòng, tắt/đổi bằng cách sửa một bảng.
- (B) Dùng biến môi trường ép model cho mọi subagent: nhanh nhưng người dùng phải tự đặt ở từng máy, không phân biệt tầng, ghi đè cả lựa chọn có chủ đích.
- (C) Chỉ dùng hook sửa đầu vào lúc gọi: chưa kiểm chứng được hook có sửa được model đầu vào hay không, rủi ro không có hiệu lực mà không ai biết.
- Chọn A. Biến môi trường ở (B) chỉ khuyến nghị người dùng đặt thêm như lưới an toàn.

- [x] Plan Approved by lead — người dùng: "được bây giờ làm luôn được không... những cái tiết kiệm token".

## Tiêu chí xong
- [x] AC-01 Bảng tầng là nguồn duy nhất, có ngày kiểm tra, nguồn giá, ba tầng cho Claude Code và Antigravity, điều kiện nâng lên model mạnh nhất, danh sách model bị cấm.
- [x] AC-02 Cấu hình subagent Claude Code của mỗi vai có model và mức nỗ lực theo tầng; vai không có tầng hoặc thiếu bảng thì giữ kế thừa mà không lỗi; hai nơi sinh cấu hình cho kết quả giống nhau (có test so sánh).
- [x] AC-03 Cổng đối chiếu chính sách kiểm bảng: đủ tầng, alias và mức nỗ lực hợp lệ, không có model bị cấm, mọi vai có tầng hợp lệ, file sinh ra khớp bảng; quá 30 ngày chưa kiểm thì chỉ cảnh báo.
- [x] AC-04 Hook giao việc chặn model bị cấm ở mọi chế độ (kể cả chế độ cảnh báo) và không ghi nội dung yêu cầu; model mạnh nhất chỉ cảnh báo kèm nhắc ghi điều kiện nâng vào card và ghi vết; model rẻ hơn đi qua im lặng; hành vi cũ không đổi.
- [x] AC-05 Tài liệu chính sách model mô tả đúng thực tế: ba trục chọn tầng, bảng việc theo tầng, ví dụ TestLink, giá có nguồn và đánh dấu cần xem lại, khuyến nghị tiết kiệm token, lưới an toàn do người dùng đặt.

## Kết quả kiểm
- Đỏ rồi xanh theo từng mục; các module liên quan và toàn bộ bộ test xem mục Nhật ký phiên. Bảng vai -> model/effort: hầu hết Sonnet medium; các vai tầng cao Sonnet high; runner Haiku medium.

## Giới hạn
- Việc chạy Antigravity theo bảng (ép model gọi qua cầu nối) và đọc cơ sở dữ liệu thuộc task T-16; task này chỉ ghi id Antigravity vào bảng.
- Biến môi trường ép model và cách mở phiên chính do người dùng đặt, không do agent làm.

## Điều chưa kiểm chứng được
- Trường mức nỗ lực trong cấu hình subagent có hiệu lực thật khi gọi Agent hay không: mới kiểm file sinh ra, chưa chạy thật một subagent để xác nhận.
- Hook Agent có nhận trường model trong dữ liệu đầu vào đúng tên hay không: dựa theo tài liệu công cụ, mới kiểm bằng dữ liệu giả.
- Giá trong bảng do researcher tra ngày 2026-11-30, cần xem lại định kỳ.

## Thay đổi dùng chung cho agent-base
- File khung mới cần đưa ngược về agent-base: `agents/model-theo-tang.json`, `scripts/model_theo_tang.py`. File khung sửa: `scripts/sync-adapters.py`, `scripts/sinh-quyen.py`, `scripts/chinh-sach-check.py`, `scripts/kiem-giao-viec.py`, `agents/protocols/model-policy.md`.

## Nhật ký phiên
- Dev (Sonnet 5.5, effort mặc định của phiên subagent): làm theo thứ tự bảng, ánh xạ, cổng kiểm, hook, tài liệu, mỗi mục viết test đỏ trước.
- Vá 3 điểm reviewer độc lập: (1) thêm `scripts/model_theo_tang.py` và `agents/model-theo-tang.json` vào `agents/manifest.txt`; (2) `chinh-sach-check.py`: kho trung tâm thiếu bảng tầng thì FAIL (downstream vẫn WARN), nhóm `claude`/`agy`/`claude_nang_opus` không phải đối tượng thì FAIL có thông báo thay vì AttributeError (3 test mới, đỏ rồi xanh); (3) `model-policy.md`: mục "Chọn model theo độ logic" đổi thành số 9 (không trùng mục 6 của Quy tắc riêng), tham chiếu ở phần Cài đặt cập nhật theo. 120 test của 8 module liên quan xanh.

## Kế hoạch commit
- `git add agents/model-theo-tang.json agents/protocols/model-policy.md scripts/model_theo_tang.py scripts/sync-adapters.py scripts/sinh-quyen.py scripts/chinh-sach-check.py scripts/kiem-giao-viec.py .claude/agents tests/test_model_theo_tang.py tasks/e04`
- `git commit -m "feat(agents): ép model và effort theo tầng cho subagent, cấm fable"`
