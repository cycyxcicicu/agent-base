# Luồng Làm Việc Chuẩn: Từ Nhận Task Đến Báo Xong

Quy trình 5 bước bắt buộc dành cho agent trong hệ sinh thái `agent-base`. Toàn bộ các chốt chặn đều được kiểm chứng tự động bằng máy (The Iron Law of Verification), không dựa vào suy đoán hay lời khai suông.

---

## Pha 1: Nhận Task & Chọn Kỹ Năng (Skill Routing)

1. Nhận yêu cầu hoặc đọc Task Card (`tasks/.../T-xxx.md`).
2. Chạy bộ định tuyến kỹ năng để chọn top 2–3 skill phù hợp nhất:
   ```bash
   python3 scripts/skill-router.py -t "<mục tiêu hoặc mô tả task>"
   ```
   *(Hệ thống tự động ưu tiên các skill nghiệp vụ đuôi `-gdt` như `accounting-service-gdt`, `liquibase-gdt`, `ve-so-do-gdt`, `testlink-happycase-gdt` khi khớp từ khóa).*
3. Đọc file `SKILL.md` tương ứng và tuân thủ checklist quy tắc bắt buộc.

---

## Pha 2: Tra Tri Thức & Khóa Bộ Test (Test Lock)

1. Tra cứu quy định nghiệp vụ và bài học liên quan:
   ```bash
   python3 scripts/knowledge.py query -q "<từ khóa>" --role <vai-trò>
   ```
2. Nếu có Task Card, ghim gói tri thức và kỹ năng vào card:
   ```bash
   python3 scripts/knowledge-hook.py --task-card tasks/T-xxx.md
   ```
3. **Đóng băng toàn bộ bài test cũ** trước khi sửa mã nguồn:
   ```bash
   python3 scripts/test-lock.py lock --root .
   ```
   *Lệnh này ghi nhận vân tay SHA256 và số assertion của mọi file test vào `.local/test-lock.json`.*

---

## Pha 3: Lập Trình & Kiểm Thử Nội Bộ (TDD)

1. Lập trình theo TDD: viết test trước, viết code sau, refactor gọn gàng.
2. Được phép thêm file test mới. **Tuyệt đối cấm**:
   - Sửa đổi hoặc giảm số lượng assertion trong file test cũ.
   - Chèn assert vô nghĩa (`assert True`, `assertTrue(true)`).
   - Đánh dấu trốn test (`@Disabled`, `@skip`) hoặc để hàm test rỗng.
   - Nuốt ngoại lệ bằng khối `catch` rỗng.

---

## Pha 4: Chạy Cổng Kiểm Soát Máy Thực Thi (Verify Gate)

Chạy cổng kiểm soát toàn diện. Chính cổng sẽ trực tiếp chạy lệnh test của bạn, đo mã thoát và băm SHA256 đầu ra thật:

```bash
# Trong từng repo / service cụ thể:
python3 scripts/verify-gate.py run --root . --changed-against develop --card tasks/T-xxx.md --test-cmd "<lệnh-test-thật>"

# Ví dụ cho service Java:
python3 scripts/verify-gate.py run --root . --changed-against develop --card tasks/T-12.md --test-cmd "./mvnw test -Dtest=OrderServiceTest"

# Nếu đứng ở thư mục gốc workspace multi-repo:
python3 scripts/verify-repos.py
```

*Cổng `verify-gate` tự động chạy:*
- `hard-check.py`: Quét luật cấm kiến trúc từ `HARD-RULES.json`.
- `glossary-check.py`: Kiểm tra thuật ngữ chuẩn hóa.
- `test-integrity-check.py`: Bắt assert vô nghĩa, rỗng thân test, test bị xóa so với nhánh gốc.
- `task-gate.py`: Kiểm tra phạm vi sửa đổi theo `scope_edit` trong Task Card.
- `test-run`: Chạy lệnh trong `--test-cmd`, ghi kết quả và mã băm SHA256 vào `.local/verify-test-run.json`.

---

## Pha 5: Đối Chiếu Khách Quan & Viết Handoff Note

1. Kiểm tra đối chiếu độ toàn vẹn test cũ:
   ```bash
   python3 scripts/test-lock.py check --root .
   ```
2. Soạn Handoff Note tại `docs/notes/inbox/T-xxx-<slug>-<role>.md` theo mẫu chuẩn `agents/protocols/handoff-note.md`.
3. **Trích dẫn bằng chứng bắt buộc:**
   - Đọc `.local/verify-test-run.json`, trích dẫn nguyên văn mã băm `output_sha256` và số test pass/fail vào Handoff Note.
   - Liệt kê đúng danh sách file đã sửa từ `git status --porcelain`.
4. Chạy cổng thẩm định lời khai để chống báo cáo sai sự thật:
   ```bash
   python3 scripts/claim-verify.py --handoff docs/notes/inbox/T-xxx-<slug>-<role>.md --repo .
   ```
5. Chạy cổng kiểm chứng thực tế áp dụng tri thức:
   ```bash
   python3 scripts/ap-dung-gate.py --handoff docs/notes/inbox/T-xxx-<slug>-<role>.md --card tasks/T-xxx.md
   ```
6. Báo cáo hoàn thành. Khi phiên dừng, Stop Hook của Claude Code sẽ tự động kích hoạt `verify-gate.py hook` để chốt chặn an toàn lần cuối.
