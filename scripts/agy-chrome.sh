#!/bin/bash
# Mở Chrome riêng cho agy test: cổng gỡ lỗi cố định + hồ sơ riêng (giữ đăng nhập lâu dài).
# Dùng với chrome-devtools-mcp --browserUrl=http://127.0.0.1:9222 để agy nối không bị hỏi quyền.
# Chrome mới không cho bật cổng gỡ lỗi trên hồ sơ mặc định, nên bắt buộc hồ sơ riêng.
# Lần đầu: đăng nhập hệ thống trong cửa sổ này (người dùng tự nhập mật khẩu). Các lần sau đăng nhập còn nguyên.
PORT=${AGY_CHROME_PORT:-9333}  # không dùng 9222: Chrome thường có thể giữ cổng đó khi bật gỡ lỗi từ xa
PROFILE=${AGY_CHROME_PROFILE:-$HOME/.chrome-agy-test}
APP=${AGY_CHROME_APP:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
URL=${1:-http://localhost:16091}
if curl -s -m 2 "http://127.0.0.1:$PORT/json/version" | grep -q '"Browser"'; then
  echo "Chrome agy đã chạy ở cổng $PORT"
  exit 0
fi
if lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "Cổng $PORT đang bị tiến trình khác giữ, đặt AGY_CHROME_PORT khác" >&2
  exit 1
fi
mkdir -p "$PROFILE"
nohup "$APP" --remote-debugging-port="$PORT" --user-data-dir="$PROFILE" --no-first-run --no-default-browser-check "$URL" >/dev/null 2>&1 &
echo "Đã mở Chrome agy (cổng $PORT, hồ sơ $PROFILE). Đăng nhập nếu cần."
