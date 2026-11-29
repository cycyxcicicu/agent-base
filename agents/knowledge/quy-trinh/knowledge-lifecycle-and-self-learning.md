# Vòng Đời Tri Thức & Tự Học Có Kiểm Soát (Knowledge Lifecycle & Self-Learning)

> **Loại: tham khảo.** Quy trình này định nghĩa cách một bài học phát sinh trong lúc làm việc được ghi nhận, sàng lọc chống rác và thăng cấp thành luật hoặc công cụ bền vững trong `agent-base`.

## 1. Bốn trạng thái của một mẩu tri thức

Mỗi kinh nghiệm, bẫy kỹ thuật hoặc chấn chỉnh từ người dùng đi qua 4 trạng thái tuần tự — **không nhảy cóc**:

```text
[1. Inbox] ──(writer gộp có kiểm)──> [2. Project Memory] ──(lặp >= 2 hoặc chạm lõi)──> [3. Core Knowledge / PRP]
                                                                                                   │
                                                                                   (luật mới thay thế)
                                                                                                   ▼
                                                                                          [4. Superseded]
```

| Trạng thái | Nơi lưu trữ | Ai được ghi | Mục đích & Giới hạn |
|---|---|---|---|
| **1. Inbox** | `docs/notes/inbox/learn_*.md` (hoặc `doc/notes/inbox/`) | Hook / `auto-learn-detect.py` / Dev khi gặp bẫy | Vùng đệm nháp. **Bắt buộc có bằng chứng** (diff thực, test output, hoặc lời uốn nắn có ngữ cảnh kỹ thuật). |
| **2. Project Memory** | `docs/PROJECT-NOTES.md` (`doc/notes/PROJECT-NOTES.md`) | Duy nhất vai `writer` | Tổng hợp tri thức đã xác minh của dự án hiện tại; dọn bớt trùng lặp từ inbox. |
| **3. Core Knowledge (PRP)** | `docs/proposals/PRP-<n>.md` → `agents/knowledge/**` hoặc `scripts/` | Đề xuất tự động ở `PENDING`; **chỉ người dùng** duyệt merge vào luật lõi/công cụ | Chuẩn hóa thành tài liệu nền, rule cứng hoặc CLI tool dùng chung giữa nhiều dự án. |
| **4. Superseded** | Đánh dấu `SUPERSEDED` hoặc chuyển vào `archive/` | `writer` / `lead` sau khi bản mới đã duyệt | Lưu vết lịch sử, **loại khỏi tìm kiếm Active** để tránh agent đọc nhầm hướng dẫn lỗi thời. |

---

## 2. Cơ chế chống rác & Khử trùng lặp (Deduplication)

Để ngăn hộp thư `inbox/` phình to bởi các ghi chú vụn hoặc lặp lại cùng một lỗi:

1. **Cổng bằng chứng bắt buộc (Evidence Gate):**
   - Tín hiệu uốn nắn (`"lần sau đừng"`, `"sai rồi"`, `"cứ phải nhắc"`, `"tại sao không dùng"`) hoặc kết quả verify phải đi kèm **bằng chứng cụ thể** (`evidence`, file diff, hoặc `.local/verify-test-run.json`).
   - Câu cảm thán xã giao hoặc quá ngắn thiếu nội dung kỹ thuật bị từ chối ghi ngay từ đầu.
2. **Khử trùng lặp Jaccard (`threshold >= 0.65`):**
   - Trước khi tạo file mới, `auto-learn-detect.py` tính độ tương đồng Jaccard theo tập token giữa bài học mới và:
     - Các file `learn_*.md` đang mở trong `inbox/`
     - Các mục trong `PROJECT-NOTES.md`
     - Tiêu đề/nội dung trong `agents/knowledge/knowledge-manifest.json`
   - Nếu trùng một file trong `inbox/` (`similarity >= 0.65`): **tăng bộ đếm `occurrences: n + 1`** trong YAML frontmatter của file cũ thay vì tạo file thứ hai.

---

## 3. Ngưỡng `occurrences >= 2`: Thăng cấp thành Tool hoặc Phiếu `PRP`

Một lỗi chỉ xảy ra một lần có thể là sơ suất cục bộ; lặp lại từ **lần thứ 2 trở lên** (`occurrences >= 2`) nghĩa là hệ thống thiếu rào chắn:

- **Ưu tiên Tool hóa (Deterministic Fix > Prompt Rule):** Nếu lỗi có thể kiểm bằng script tĩnh hoặc hook (ví dụ quên đăng ký file, sai format, dùng nhầm lệnh bị cấm), `verify-gate.py` và `auto-learn-detect.py --toolify` gợi ý đưa vào script kiểm tra tự động thay vì viết thêm câu nhắc trong prompt.
- **Đề xuất nâng cấp luật (`--promote-proposals`):** Khi bài học đạt `occurrences >= 2` **hoặc** chạm các vùng lõi (`AGENTS.md`, `quyen-theo-vai.json`, `agents/knowledge/`, `hard-rules`), hệ thống sinh phiếu `docs/proposals/PRP-<n>.md` ở trạng thái **`PENDING`** (kiểm không trùng phiếu cũ).
- **Quyền phê duyệt cuối:** Không agent nào được tự ý sửa `AGENTS.md` hoặc hợp nhất `PRP` từ `PENDING` sang `APPROVED` khi chưa có xác nhận rõ ràng của người dùng.

---

## 4. Vòng lặp vận hành chuẩn trong phiên làm việc

1. **Trong phiên (`UserPromptSubmit`):** `knowledge-hook.py` phát hiện câu uốn nắn có ngữ cảnh và ghi nhận nhẹ (non-blocking) qua `auto-learn-detect.py --from-prompt`.
2. **Sau khi test xanh (`verify-gate.py run`):** Cổng kiểm gọi nhẹ `auto-learn-detect.py --toolify --quiet` để soi các bài học đã chạm ngưỡng lặp và in một dòng gợi ý tool hóa nếu có.
3. **Tổng kết / Retro (`writer` + `lead`):** Định kỳ rà `inbox/`, gộp bài học đạt chuẩn vào `PROJECT-NOTES.md` và trình các `PRP` đang `PENDING` cho người dùng quyết định.
