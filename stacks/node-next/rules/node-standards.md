---
paths:
  - "**/*.ts"
  - "**/*.tsx"
  - "**/*.js"
  - "**/*.jsx"
---
- Tách bạch Server vs Client Component (nếu dùng App Router), không rò rỉ secret ra client bundle.
- Dùng kiểu dữ liệu rõ ràng (`tsc --noEmit`), validate payload tại biên API.
- Chạy typecheck, lint và unit/component test trước khi báo xong.
