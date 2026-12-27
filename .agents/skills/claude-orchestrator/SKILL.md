---
name: claude-orchestrator
description: "Điều phối, chọn model tiết kiệm token và theo dõi tiến độ realtime khi gọi claude, điều khiển claude, chạy Claude CLI, theo dõi claude, kiểm tra claude làm đến đâu hoặc xem kết quả claude."
triggers:
  - gọi claude
  - điều khiển claude
  - chạy claude
  - claude cli
  - theo dõi claude
  - claude làm đến đâu
  - kết quả claude
---

# claude-orchestrator — Điều phối & Theo dõi Claude CLI

> [!IMPORTANT]
> **Quy tắc kích hoạt cứng:** CHỈ gọi `claude` CLI khi người dùng **yêu cầu rõ** (ví dụ: "gọi claude làm...", "nhờ claude review...", "hỏi claude..."). Không tự ý gọi khi người dùng chưa yêu cầu.

## 1. Quy trình 4 bước chuẩn

1. **Agent chính lọc ngữ cảnh trước (chống đốt token):**
   - Khoanh vùng sẵn file, hàm, dòng code liên quan, lỗi cụ thể và tiêu chí xong (AC) rồi mới viết prompt ngắn gọn cho Claude. Không đẩy cả repo để Claude tự đi dò.
   - Nếu prompt dài hoặc nhiều dòng, ghi tạm vào file và truyền `--prompt-file` thay vì nhồi lên dòng lệnh.
   - Nếu là bước làm tiếp trên việc cũ, dùng `--resume <run_id>` (script tự tra `session_id` tương ứng).

2. **Chọn cặp `(model, effort, budget, permission-mode)` theo ma trận:**

| Loại task | `--model` | `--effort` | `--max-budget-usd` | `--permission-mode` |
|---|---|---|---|---|
| Đọc hiểu nhanh, tóm tắt, boilerplate, sửa nhỏ 1–2 file rõ sẵn | `haiku` | `low` | `0.20` | `plan` (chỉ đọc) hoặc `acceptEdits` (khi cần sửa) |
| Viết tính năng, fix bug logic, refactor vừa, viết unit test | `sonnet` | `medium` | `1.00` | `plan` hoặc `acceptEdits` |
| Thiết kế kiến trúc, bug concurrency/DB/transaction khó, review rủi ro cao | `opus` | `high` | `3.00` | `plan` hoặc `acceptEdits` |

- Mặc định luôn dùng `--permission-mode plan` (chỉ đọc, không sửa file) cho các việc phân tích, review, điều tra. Chỉ bật `acceptEdits` khi người dùng yêu cầu Claude trực tiếp sửa file.
- Nếu không chắc cấu hình trước khi chạy, thêm `--dry-run` để kiểm tra lệnh.

3. **Chạy qua wrapper `claude-runner.py`:**
   ```bash
   python3 ~/.agents/skills/claude-orchestrator/scripts/claude-runner.py run \
     --task "<mô tả ngắn>" \
     --model <haiku|sonnet|opus> \
     --permission-mode <plan|acceptEdits> \
     --cwd "<thư_mục_làm_việc>" \
     --prompt "<prompt gọn>"
   ```
   - Với task chạy lâu, có thể chạy background rồi theo dõi tiến độ realtime bằng `status` thay vì đoán.

4. **Theo dõi, kiểm chứng và báo cáo trên chat:**
   - Khi người dùng hỏi *"claude làm đến đâu rồi"*: chạy `status [run_id]` để lấy bước hiện tại, số tool đã gọi, các file đã chạm và 10 dòng `progress.log` mới nhất.
   - Khi xong: đọc `result.txt` (qua `show <run_id>`), kiểm chứng độc lập lại thay đổi của Claude (đọc `git diff`, chạy test/lint nếu Claude sửa code), rồi **phân tích & tóm tắt gọn ngay trên đoạn chat** cho người dùng (kèm `run_id`, model đã dùng, chi phí và các file đã chạm).

## 2. Bộ lệnh tra cứu nhanh

- Xem cấu hình & lệnh sẽ chạy (0 token):
  `python3 ~/.agents/skills/claude-orchestrator/scripts/claude-runner.py run --dry-run --task "..." --model haiku --prompt "..."`
- Chạy nối tiếp phiên cũ (giữ ngữ cảnh, đỡ tốn token gửi lại):
  `python3 ~/.agents/skills/claude-orchestrator/scripts/claude-runner.py run --resume <run_id> --task "..." --prompt "..."`
- Theo dõi tiến độ realtime (phiên đang chạy hoặc gần nhất):
  `python3 ~/.agents/skills/claude-orchestrator/scripts/claude-runner.py status [run_id]`
- Liệt kê lịch sử các phiên đã chạy & chi phí:
  `python3 ~/.agents/skills/claude-orchestrator/scripts/claude-runner.py list [--limit 10] [--status running|done|failed]`
- Xem kết quả đầy đủ / nhật ký từng bước của 1 phiên:
  `python3 ~/.agents/skills/claude-orchestrator/scripts/claude-runner.py show <run_id> [--progress | --raw]`

## 3. Nơi lưu trạng thái & nhật ký

- Mặc định lưu tại `~/.local/state/claude-orchestrator/` (có thể đổi bằng biến môi trường `CLAUDE_ORCH_STATE_DIR`):
  - `runs.jsonl`: sổ tổng hợp các phiên đã hoàn thành.
  - `runs/<run_id>/status.json`: trạng thái hiện tại (`running|done|failed`, `pid`, `current_step`, `steps_count`, `files_touched`, `cost_usd`).
  - `runs/<run_id>/progress.log`: dòng tiến độ theo thời gian thực (`[START]`, `[TOOL]`, `[MSG]`, `[DONE]`, `[ERROR]`).
  - `runs/<run_id>/result.txt`, `raw.jsonl`, `stderr.log`.
