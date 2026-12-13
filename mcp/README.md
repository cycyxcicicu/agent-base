# Quản lý tập trung MCP Servers (`agent-base/mcp/`)

Thư mục này là **Nguồn Sự Thật Duy Nhất (Single Source of Truth — SSOT)** cho cấu hình Model Context Protocol (MCP) trên toàn bộ các dự án và công cụ AI.

## 1. Cấu trúc tệp nguồn

- `mcp-servers.template.json`: Danh mục MCP mẫu dùng chung (an toàn, được commit lên Git).
- `mcp-servers.local.json`: Danh mục ghi đè & thông tin kết nối/secret cá nhân trên máy (được `.gitignore` chặn, không commit).

## 2. Phân tầng phạm vi (`scope` & `projects`)

Mỗi server trong `mcpServers` hỗ trợ các trường siêu dữ liệu tùy chọn (sẽ tự động được lọc bỏ khi xuất ra file cho từng công cụ):

- `"scope": "global" | "project"` *(mặc định: `"global"`)*:
  - `"global"`: Xuất ra cả cấu hình toàn cục (`~/.gemini/config/mcp_config.json`, `~/.claude.json`) và từng dự án.
  - `"project"`: Chỉ xuất cho các dự án khớp trong danh sách `"projects"`, **không** đưa vào cấu hình toàn cục để tránh phình schema context ở dự án khác.
- `"projects": ["<tên-thư-mục-dự-án>"]`: Danh sách tên thư mục dự án (khớp `target_dir.name`, ví dụ `["gdt-workspace"]`) được nạp server khi `scope = "project"`.

## 3. Tệp đích theo từng công cụ AI

Chạy lệnh đồng bộ:

```bash
python3 scripts/sync-mcp.py --global --all-projects
```

| Công cụ | Tệp đích | Ghi chú |
|---|---|---|
| **Claude Code** (Project) | `<project>/.mcp.json` | Bắt buộc có dấu chấm `.` đầu tên file; các file `mcp.json` cũ ở gốc dự án sẽ tự động bị xóa để tránh nhầm lẫn. |
| **Claude Code** (Global) | `~/.claude.json` | Hợp nhất các server có `scope != "project"`. |
| **Antigravity CLI / 2.0 / IDE** | `~/.gemini/config/mcp_config.json` | Antigravity chỉ đọc cấu hình Global & Plugin; `~/.gemini/antigravity/mcp_config.json` và `~/.gemini/antigravity-ide/mcp_config.json` được symlink về file này. |
| **Kilo Code** | `<project>/.kilo/mcp.json` | Lọc theo project (kèm trạng thái `disabled`). |
| **Cursor IDE** | `<project>/.cursor/mcp.json` | Lọc theo project (chỉ các server đang bật). |
