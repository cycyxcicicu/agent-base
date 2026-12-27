# `stacks/` vs `agents/stacks/`

Hai thư mục phục vụ hai mục đích khác nhau và bổ trợ cho nhau:

- **`stacks/<tech>/rules/*.md`**: Path-Scoped Rules (`.claude/rules/`) tự kích hoạt theo glob đường dẫn file khi agent chạm đúng công nghệ (`java-spring`, `liquibase`, `node-next`, `python`). Được `scripts/bootstrap-project.py --stack <tech>` chép sang dự án con.
- **`agents/stacks/<lang>.md`**: Tài liệu quy ước ngôn ngữ đầy đủ (`java.md`, `python.md`, `node.md`, `dotnet.md`, `_template.md`) được `AGENTS.md` và `PROJECT.md` tham chiếu. Giữ nguyên vị trí tại `agents/stacks/` để tương thích ngược với các dự án đang chạy.
