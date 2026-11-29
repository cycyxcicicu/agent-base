# Hướng Dẫn Thiết Lập Máy Mới (Onboarding Checklist)

Tài liệu này cung cấp danh sách kiểm tra và các bước thiết lập bắt buộc khi chuyển sang máy làm việc mới hoặc cài đặt lại môi trường từ đầu. Mỗi bước đều có thao tác thực hiện, giải thích kỹ thuật và câu lệnh kiểm tra "đã đạt" cụ thể.

---

## 1. Tóm Tắt Các Bước Cài Đặt

| Bước | Nội dung | Lệnh chính | Điều kiện đã đạt |
|---|---|---|---|
| **1** | Clone kho `agent-base` | `git clone <url> ~/Documents/agent-base` | Thư mục `scripts/` tồn tại |
| **2** | Khai báo `AGENT_BASE_DIR` | `export AGENT_BASE_DIR=...` | Biến trỏ đúng thư mục |
| **3** | Đồng bộ adapter & hook | `python3 scripts/sync-adapters.py` | Sinh đủ `.claude/settings.json`, rules, MCP |
| **4** | Xác thực tin cậy Stop Hook | `python3 scripts/verify-gate.py --trust --root <gốc>` | Dòng hash ghi vào `verify-gate-trust.tsv` |
| **5** | Cài thư viện `openpyxl` | `pip install openpyxl` | `import openpyxl` thành công |
| **6** | Cài `agy` và đăng nhập | `agy auth login` | `agy --version` phản hồi đúng |
| **7** | Cấp quyền Maven Wrapper | `chmod +x ./mvnw` | `./mvnw -v` in thông tin Maven |

---

## 2. Chi Tiết Từng Bước Thiết Lập

### Bước 1: Clone repository `agent-base`

Bộ khung `agent-base` chứa toàn bộ 20 vai trò agent, quy tắc làm việc chuẩn hóa, danh mục MCP và bộ script kiểm soát an toàn.

**Thao tác thực hiện:**
```bash
# Vị trí chuẩn khuyến nghị (mặc định):
git clone <url-agent-base> ~/Documents/agent-base
```

**Lệnh kiểm tra "đã đạt":**
```bash
test -f ~/Documents/agent-base/scripts/sync-adapters.py && echo "✅ ĐẠT: Đã có mã nguồn agent-base"
```
*Kết quả mong đợi:* In ra dòng chữ `✅ ĐẠT: Đã có mã nguồn agent-base`.

---

### Bước 2: Cấu hình biến môi trường `AGENT_BASE_DIR`

Toàn bộ các adapter và hook Stop của Claude Code được cấu hình để gọi script thông qua biến `${AGENT_BASE_DIR:-$HOME/Documents/agent-base}`. Nếu bạn clone `agent-base` vào một vị trí khác (ngoài `~/Documents/agent-base`), bạn bắt buộc phải khai báo biến môi trường này trong shell cá nhân.

**Thao tác thực hiện:**
Thêm dòng sau vào file cấu hình shell (`~/.zshrc` trên macOS hoặc `~/.bashrc` trên Linux):
```bash
# Chỉ cần thiết nếu agent-base KHÔNG nằm ở ~/Documents/agent-base
export AGENT_BASE_DIR="$HOME/duong-dan/toi/agent-base"
```
Sau đó nạp lại cấu hình:
```bash
source ~/.zshrc  # hoặc source ~/.bashrc
```

**Lệnh kiểm tra "đã đạt":**
```bash
TARGET_DIR="${AGENT_BASE_DIR:-$HOME/Documents/agent-base}"
test -d "$TARGET_DIR/scripts" && echo "✅ ĐẠT: AGENT_BASE_DIR hợp lệ tại $TARGET_DIR"
```
*Kết quả mong đợi:* In ra dòng xác nhận đường dẫn hợp lệ.

---

### Bước 3: Chạy đồng bộ adapter và cấu hình hệ sinh thái (`sync-adapters.py`)

Script `sync-adapters.py` là bộ chuyển đổi trung tâm. Script sẽ đọc từ các nguồn sự thật (`AGENTS.md`, `agents/roles/`, `mcp/`) để sinh ra cấu hình cho các công cụ AI:
- Sinh cấu hình vai trò cho Claude Code (`.claude/agents/`), Kilo Code (`.kilo/agents/`), Antigravity (`.agents/rules/`), Cursor và Qoder.
- Sinh cấu hình Stop Hook tự động trong `.claude/settings.json`.
- Xuất danh mục cấu hình máy chủ MCP tập trung ra các nền tảng IDE.

**Thao tác thực hiện:**
```bash
cd "${AGENT_BASE_DIR:-$HOME/Documents/agent-base}"
python3 scripts/sync-adapters.py
```

**Lệnh kiểm tra "đã đạt":**
```bash
cd "${AGENT_BASE_DIR:-$HOME/Documents/agent-base}"
python3 -c "
import json
data = json.load(open('.claude/settings.json'))
hooks = data.get('hooks', {}).get('Stop', [])
assert any('verify-gate.py' in str(h) for h in hooks), 'Thiếu hook Stop!'
print('✅ ĐẠT: Cấu hình Stop Hook đã được sinh chính xác.')
"
```
*Kết quả mong đợi:* In ra `✅ ĐẠT: Cấu hình Stop Hook đã được sinh chính xác.`

---

### Bước 4: Xác thực tin cậy Stop Hook trên máy mới (`verify-gate.py --trust`)

Đây là bước thiết lập an ninh tối quan trọng bắt buộc phải chạy trên mỗi máy mới.

**Giải thích vì sao phải chạy mỗi máy:**
1. **Chốt an toàn chống mã độc từ repo lạ:** Trong file `CLAUDE.md` của dự án, người dùng khai báo lệnh kiểm tra qua dòng chú thích:
   ```markdown
   <!-- agentbase:verify: python3 "${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/verify-gate.py" run --root . --changed-against develop -->
   ```
   Nếu Claude Code tự động chạy bất kỳ lệnh nào ghi trong `CLAUDE.md` mà không có sự đồng ý của con người, một repository lạ tải về từ Internet có thể chèn các câu lệnh phá hoại dữ liệu vào hook `Stop`.
2. **Cơ chế danh sách trắng (Whitelist Hash):** Lệnh `--trust` sẽ tính toán mã băm SHA256 của chính xác câu lệnh đó và lưu cặp `<đường-dẫn-workspace> \t <sha256>` vào file cục bộ an toàn trên máy tại `~/.agentbase/verify-gate-trust.tsv` (chỉ user hiện tại có quyền đọc `0600`).
3. **Cơ chế Fail-Open an toàn:** Khi Claude Code kích hoạt Stop Hook (`verify-gate.py hook`), script kiểm tra xem workspace hiện tại đã được ghi nhận trong file trust chưa:
   - **Chưa chạy `--trust`:** Script tự động cho qua (thoát mã `0`), không kiểm tra và không chặn để tránh làm kẹt agent ở các repo lạ hoặc các dự án chưa cấu hình `agent-base`.
   - **Đã chạy `--trust`:** Script thực thi đúng câu lệnh đã được tin cậy. Nếu phát hiện vi phạm luật cứng, lỗi test hoặc sai sót nghiệp vụ, script thoát mã `2` để chặn agent kết thúc lượt trả lời.

**Thao tác thực hiện:**
Chạy từ thư mục gốc của workspace dự án:
```bash
python3 "${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/verify-gate.py" --trust --root .
```

**Lệnh kiểm tra "đã đạt":**
```bash
TRUST_FILE="$HOME/.agentbase/verify-gate-trust.tsv"
test -f "$TRUST_FILE" && grep -q "$(pwd)" "$TRUST_FILE" && echo "✅ ĐẠT: Dự án đã được xác thực tin cậy tại $TRUST_FILE"
```
*Kết quả mong đợi:* In ra `✅ ĐẠT: Dự án đã được xác thực tin cậy...` kèm đường dẫn file trust.

---

### Bước 5: Cài đặt thư viện Python bảng tính `openpyxl`

Thư viện `openpyxl` phục vụ các kịch bản kiểm kê, trích xuất dữ liệu và hỗ trợ công cụ `xlsx-dien-mau.py`.

**Thao tác thực hiện:**
```bash
pip install openpyxl
```

**Lệnh kiểm tra "đã đạt":**
```bash
python3 -c "import openpyxl; print(f'✅ ĐẠT: openpyxl phiên bản {openpyxl.__version__}')"
```
*Kết quả mong đợi:* In ra phiên bản thư viện (ví dụ: `✅ ĐẠT: openpyxl phiên bản 3.1.5`).

---

### Bước 6: Cài đặt Antigravity CLI (`agy`) và xác thực đăng nhập

Antigravity CLI (`agy`) là công cụ dòng lệnh điều phối agent, quản lý phiên làm việc và thực thi các workflow tự động.

**Thao tác thực hiện:**
1. Cài đặt binary `agy` theo tài liệu hướng dẫn nội bộ.
2. Đăng nhập tài khoản làm việc:
   ```bash
   agy auth login
   ```

**Lệnh kiểm tra "đã đạt":**
```bash
which agy > /dev/null && agy --version && echo "✅ ĐẠT: agy CLI đã sẵn sàng"
```
*Kết quả mong đợi:* In ra phiên bản `agy` và thông báo sẵn sàng.

---

### Bước 7: Thiết lập quyền thực thi cho Maven Wrapper khi dùng `--test-cmd`

Khi dự án Java Spring Boot kích hoạt cổng kiểm soát bài test thông qua cờ `--test-cmd "./mvnw test -Dtest=..."`, script cổng `verify-gate.py` sẽ trực tiếp gọi file thực thi `./mvnw`. Trên máy mới clone từ Git, các file script shell có thể bị mất cờ quyền thực thi (`+x`).

**Thao tác thực hiện:**
Trong từng service Java (ví dụ `business/accounting-service`):
```bash
chmod +x ./mvnw
```

**Lệnh kiểm tra "đã đạt":**
```bash
test -x ./mvnw && ./mvnw -v | grep -E "Apache Maven|Java version" && echo "✅ ĐẠT: Maven Wrapper hoạt động bình thường"
```
*Kết quả mong đợi:* In ra thông tin phiên bản Apache Maven và Java JDK.

---

## 3. Lệnh Kiểm Tra Toàn Diện Sau Thiết Lập

Sau khi hoàn tất 7 bước trên, chạy câu lệnh tổng hợp một dòng dưới đây để xác nhận toàn bộ hệ thống đã sẵn sàng 100%:

```bash
python3 -c "
import os, sys
base = os.path.expanduser(os.environ.get('AGENT_BASE_DIR', '~/Documents/agent-base'))
assert os.path.isdir(os.path.join(base, 'scripts')), 'agent-base scripts không tồn tại'
import openpyxl
assert os.path.isfile(os.path.expanduser('~/.agentbase/verify-gate-trust.tsv')), 'Chưa có file verify trust'
print('🎉 CHÚC MỪNG: Môi trường máy mới đã được thiết lập hoàn hảo!')
"
```
