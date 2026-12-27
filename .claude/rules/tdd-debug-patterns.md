---
paths:
  - "src/**"
  - "scripts/**"
  - "agent_core/**"
  - "tests/**"
  - "**/*.java"
  - "**/*.py"
  - "**/*.ts"
  - "**/*.tsx"
---
# Quy chuẩn Research-First, TDD, Debug lỗi gốc & Pattern chuẩn

1. **Research-First (khi thiết kế quy trình mới hoặc gặp công nghệ lạ):**
   - Giao `researcher` hoặc tra `xerj-hub` / nguồn chính chủ trước khi chốt giải pháp; ghi brief có nguồn vào `docs/research/`, không tự chế quy trình theo cảm tính.
2. **TDD Test-First (tính năng mới, API, DB, logic nghiệp vụ):**
   - Liệt kê và viết đủ **4 nhóm test case** trước khi viết code sản phẩm:
     1. *Happy path* (luồng chính đúng kỳ vọng).
     2. *Ca biên (Boundary)*: rỗng, `0`, giá trị tối đa, `null`, dữ liệu trùng.
     3. *Ca lỗi / Ngoại lệ (Error & Auth)*: đầu vào sai, thiếu quyền, lỗi phụ thuộc ngoài.
     4. *Bất biến / Hồi quy (Invariant)*: idempotency, không phá hành vi cũ, concurrency/race (nếu có).
   - Chạy test thấy **RED** đúng lý do thiếu logic → viết code tối giản để **GREEN** → refactor sạch. Cấm mock rỗng chỉ test happy-path.
   - Skill liên quan: `springboot-tdd`, `test-value`.
3. **Debug lỗi gốc (`systematic-debugging`):**
   - Viết 1 regression test tái hiện lỗi (**Red**) → đọc stacktrace/log thật, cô lập 1 biến, truy *5 Whys* (cấm vá triệu chứng) → sửa đúng gốc (**Green**).
   - Sai cùng lỗi $\ge 2$ lần liên tiếp → dừng ngay, chạy `task-checkpoint.py rollback` + `harness-reflect.py` rút bài học trước khi thử lại.
4. **Design Check 5 dòng & Pattern chuẩn (trước khi code tính năng mới/vừa):**
   - Chốt rõ pattern sẽ dùng (`Deep Module`, `Guard Clause`, `Strategy/Factory`, `DTO tách Entity`, `@Transactional(readOnly=true)`, `Expand-Contract`, `Idempotency`) và lý do; tránh over-engineering cho bài toán đơn giản.
   - Giữ hàm $\le 45$ dòng, lồng $\le 3$ tầng, không N+1 query, không magic string. Skill liên quan: `codebase-design`, `springboot-patterns`, `jpa-patterns`, `api-design`.
