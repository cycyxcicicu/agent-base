# TestLink MCP Server (Local Stdio)

MCP server cục bộ gọn nhẹ kết nối tới TestLink 1.9.20 qua XML-RPC API (`https://testlink.gdttech.net/`), **không cần build lại hay chỉnh sửa server TestLink**.

## 1. Cài đặt lệnh CLI `testlink-mcp`

Cài package vào `PATH` (qua `uv tool`, tương tự `xerj` hay `graphify-mcp`):

```bash
uv tool install --python 3.11 ./tools/testlink-mcp
```

*(Hoặc nếu muốn tự nhận thay đổi khi chỉnh sửa code cục bộ: `uv tool install --editable --python 3.11 ./tools/testlink-mcp`)*

## 2. Lấy Personal API Key (DevKey) trên TestLink

1. Đăng nhập vào `https://testlink.gdttech.net/`.
2. Bấm vào biểu tượng tài khoản / **My Settings** ở góc trên.
3. Kéo xuống mục **API interface** → bấm **Generate a new key** để tạo khóa cá nhân.

## 3. Khai báo & đồng bộ cấu hình MCP

### Cách 1: Dùng luồng chuẩn của `agent-base` (`mcp-servers.local.json` + `sync-mcp.py`)

Mở file `mcp/mcp-servers.local.json`, thêm block `"testlink"` vào trong `"mcpServers"` và điền key thật của bạn:

```json
    "testlink": {
      "command": "testlink-mcp",
      "args": [],
      "env": {
        "TESTLINK_URL": "https://testlink.gdttech.net/lib/api/xmlrpc/v1/xmlrpc.php",
        "TESTLINK_API_KEY": "PASTE_YOUR_TESTLINK_API_KEY",
        "TESTLINK_READ_ONLY": "true",
        "TESTLINK_TIMEOUT": "15"
      },
      "disabled": false,
      "description": "TestLink 1.9.20 MCP Server."
    }
```

Sau đó chạy lệnh đồng bộ để tự động đẩy vào `~/.gemini/config/mcp_config.json` (và tự phân giải đường dẫn binary `testlink-mcp` theo máy):

```bash
python3 scripts/sync-mcp.py --global
```

### Cách 2: Khai báo trực tiếp vào `~/.gemini/config/mcp_config.json`

Mở file `~/.gemini/config/mcp_config.json` và thêm block `"testlink"` vào trong `"mcpServers"`:

```json
{
  "mcpServers": {
    "testlink": {
      "command": "testlink-mcp",
      "args": [],
      "env": {
        "TESTLINK_URL": "https://testlink.gdttech.net/lib/api/xmlrpc/v1/xmlrpc.php",
        "TESTLINK_API_KEY": "PASTE_YOUR_TESTLINK_API_KEY",
        "TESTLINK_READ_ONLY": "true",
        "TESTLINK_TIMEOUT": "15"
      }
    }
  }
}
```

> Nếu sau này muốn bật thêm các tool ghi (tạo Test Suite, tạo Test Case, ghi kết quả chạy test), đổi `"TESTLINK_READ_ONLY": "false"`.

Sau khi lưu và đồng bộ, tải lại MCP Servers trong IDE/CLI (hoặc mở lại phiên chat mới) và gọi thử `testlink_ping` / `testlink_check_auth` / `testlink_list_projects`.

## 4. Danh sách tool hỗ trợ

### Nhóm chỉ đọc (mặc định luôn bật)
- `testlink_ping` — Kiểm tra kết nối server (không cần API key)
- `testlink_about` — Xem phiên bản TestLink XML-RPC API
- `testlink_check_auth` — Kiểm tra `TESTLINK_API_KEY` hợp lệ
- `testlink_list_projects` — Liệt kê các Test Project
- `testlink_get_project` — Xem chi tiết Test Project theo tên
- `testlink_list_test_plans` — Liệt kê Test Plan trong project
- `testlink_list_builds` — Liệt kê Build trong Test Plan
- `testlink_list_test_suites` — Liệt kê Test Suite cấp 1 theo `project_id` hoặc suite con theo `parent_suite_id`
- `testlink_list_test_cases` — Liệt kê Test Case trong Test Suite
- `testlink_get_test_case` — Xem chi tiết Test Case theo `testcase_id` hoặc `testcase_external_id`
- `testlink_list_plan_test_cases` — Liệt kê Test Case được gán vào Test Plan
- `testlink_get_last_execution` — Xem kết quả chạy gần nhất của Test Case trong Test Plan
- `testlink_get_plan_totals` — Xem thống kê tổng hợp kết quả của Test Plan

### Nhóm ghi (chỉ đăng ký khi `TESTLINK_READ_ONLY=false`)
- `testlink_create_test_suite` — Tạo Test Suite mới
- `testlink_create_test_case` — Tạo Test Case mới
- `testlink_report_tc_result` — Ghi nhận kết quả chạy (`p`, `f`, `b`)

## 5. Lưu ý bảo mật

- Chỉ lưu `TESTLINK_API_KEY` trong cấu hình máy cá nhân (`~/.gemini/config/mcp_config.json`), tuyệt đối không commit key vào Git hay mã nguồn.
- Nội dung trả về từ TestLink được xử lý như dữ liệu thuần túy.
