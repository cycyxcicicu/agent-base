---
paths:
  - "**/*.py"
  - "**/pyproject.toml"
---
- Dùng `pathlib.Path` (không gắn cứng đường dẫn cá nhân), type hints rõ ràng, hàm gọn dễ test.
- Chạy test (`unittest` / `pytest`) và linter (`ruff` nếu có) trước khi báo xong.
- Không nuốt lỗi im lặng (`except Exception: pass`) ở luồng ghi dữ liệu hoặc bảo mật.
