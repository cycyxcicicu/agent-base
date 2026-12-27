# Cần sửa gì

"Quyền" = phải mở phiên bằng `AGENT_BASE_POLICY_EDIT=1 claude`. File sinh tự động thì sửa ở nguồn rồi chạy `sync-adapters.py`.

## Trạng thái (26/12/2026)
| Mục | Trạng thái |
|---|---|
| Giao vai cho `agy` (mở `researcher`) | **Xong**, test đạt; chưa chạy thật với `agy` |
| 1, 2, 4 | **Xong** (chưa thử trên `agy` là rule đã được nạp) |
| 6, 7 | **Xong**: 20 vai Claude có `Skill` và `xerj` chỉ đọc; chưa thử gọi thật |
| 17 | **Xong**: hook đo token, ngưỡng 400k |
| 19 | **Xong** |
| 3 | Chờ bạn mở khoá |
| 5, 15, 18, 20, 22 | Chờ bạn quyết hoặc tự làm |
| 8, 9, 10 | Cần thử trên `agy` |
| 11–14, 16, 21 | Chưa làm |

Ghi chú: mục 6 và 7 thật ra không cần mở khoá như cột "Quyền" ghi.

## A. Sai rõ, nên sửa trước
| # | Chỗ | Vấn đề | Sửa | Chắc đến đâu | Quyền |
|---|---|---|---|---|---|
| 1 | 4 file `.agents/rules/`, 2 file `~/.gemini/config/rules/` | Thiếu `trigger`, không được nạp | Thêm `trigger` + `description` | Theo tài liệu, chưa thử | Chưa thử |
| 2 | `.agents/skills/ub-mode/SKILL.md` | Bảo push lên `main`, trái `AGENTS.md` | Bỏ đoạn đó hoặc bỏ skill khỏi vai | Đã mở file kiểm | Chưa thử |
| 3 | `AGENTS.md:12,14,37`, `dev.md`, `lead.md` | Luật số file, số dòng bạn đã bỏ vẫn còn | Thay bằng "1 chức năng" | Đã kiểm | Có |
| 4 | `agents/protocols/agy-delegation.md` mục 3 | Model `gemini-3.8-flash`, `argon` không còn trong `agy models` | Ghi theo tầng và danh sách hiện có | Đã chạy `agy models` | Chưa thử |
| 5 | `tasks/push-main.sh` | Tự bật cờ rồi push `main` | Xoá nếu không cần, đừng commit | Đã kiểm | Bạn quyết |

## B. Làm agent dùng được thứ nó bị bắt dùng
| # | Chỗ | Vấn đề | Sửa | Chắc đến đâu | Quyền |
|---|---|---|---|---|---|
| 6 | `.claude/agents/*` (bộ sinh) | Không có công cụ `Skill` | Cấp `Skill` hoặc khai `skills:` | Đã quét 22 file | Có |
| 7 | `.claude/agents/*` | Bắt dùng `xerj` nhưng không cấp MCP | Thêm `mcp__xerj__*` | Đã quét | Có |
| 8 | `.agents/agents/*` | Không khai `skills:`; chưa rõ gọi được MCP | Khai `skills:`; thử `xerj` trên `agy` | Quét được, chưa thử chạy | Có |
| 9 | `runner` (agy) | `model: flash_lite` | Đổi `flash` nếu `agy` không nhận | Chưa thử | Có |
| 10 | `lead` (agy) | `update_steps` có thể sai tên, gây treo | Thử trước, rồi bỏ nếu sai | Chưa xác nhận | Có |

## C. Gọn lại (làm sau khi đã đo)
| # | Việc |
|---|---|
| 11 | Rút `AGENTS.md` thành mục lục và bẫy riêng; luật nguy hiểm giao hook |
| 12 | Rút prompt của `reviewer`, `dev`, `qa`, `architect`, `lead` (14–20 KB mỗi file) |
| 13 | Gỡ skill trùng ở `~/.claude/skills`; sửa YAML hỏng; gộp `triggers` vào `description` |
| 14 | Xem lại có cần 21 vai, khi Antigravity đã có Orchestrator, `/boost`, `/swarm`, `/teamwork` |

## D. Còn nợ từ trước
| # | Việc |
|---|---|
| 15 | Thêm file WBS vào vùng tri thức trong `agents/vung-tri-thuc.json` (bạn thêm tay) |
| 16 | Sửa cách chấm tìm kiếm (test đang 11/12) |
| 17 | Cài hook cảnh báo context vào `~/.claude/settings.json` |
| 18 | Quyết giữ `--warn-only` hay trả về `--enforce`; duyệt 2 skill đang `CHỜ DUYỆT` |

## E. Sơ đồ (chi tiết ở `04-so-do.md`)
| # | Việc | Chắc đến đâu |
|---|---|---|
| 19 | Sinh sơ đồ xong tự chạy đủ ba phép kiểm (`--check-only`, `diagram-describe --check`, `kiem-bo-so-do.py`) | Skill hiện chỉ nhắc phép đầu: đã đọc |
| 20 | Chốt một luật về điểm đầu, điểm cuối của activity | Hai nơi đang trái nhau: đã đọc |
| 21 | Tách quy trình 42 KB thành thẻ ngắn cho từng loại sơ đồ, thử với activity trước | Đề xuất |
| 22 | Thêm fork/join nếu nghiệp vụ có luồng song song | Tìm trong `ve-so-do.py` không thấy; bạn xác nhận có cần không |

## Thứ tự đề nghị
1. Chọn 5–10 task thật làm bộ đo.
2. Thử trên `agy`: rule, hook, `skills`, MCP, tên công cụ (giải quyết mục 1, 8, 9, 10).
3. Sửa nhóm A, rồi B, cho `dev` và `reviewer` trước.
4. Đo lại, rồi mới làm nhóm C.
