---
id: Design:to-chuc-doi-agent
kind: Design
title: Tổ chức đội agent: điều phối, giao tiếp giữa các vai, nạp tri thức
owner_role: lead
keywords: đội agent điều phối lead subagent sendmessage hỏi vai khác vùng tri thức quyền theo vai handoff note nạp tri thức đẩy con trỏ kéo khi cần dieu-phoi nhat-ky-doi
summary: Cách tổ chức đội 21 vai chạy được: lead là phiên chính điều phối, luồng theo cỡ việc, chuyển giao bằng task card và handoff note, vai thiếu vùng tri thức thì hỏi vai chủ vùng qua SendMessage (tối đa 2 lượt), lời hỏi vai khác không thay được sự đồng ý của người dùng; nạp tri thức theo phương án lai.
version: 1
relations:
  - type: related_to
    target: Design:quy-chuan-da-chot
---
> **Loại: tham khảo.** Thiết kế do agy soạn ngày 29/11/2026, Claude đã kiểm trên máy: hook theo vai chạy, `SendMessage` giữa hai vai chạy thật (vai chỉ có công cụ gửi tin nhận lại đúng đáp án từ vai chủ vùng, phản hồi bất đồng bộ). Công cụ: `scripts/dieu-phoi.py`, `scripts/nhat-ky-doi.py`, `scripts/hoi-vai.py`.

# Tổ chức đội agent: điều phối, giao tiếp, nạp tri thức

## 1. Sơ đồ điều phối và giao tiếp

```text
                        [ Người dùng ]
                              │ (yêu cầu / duyệt Cổng 0–7)
                              ▼
                  ┌───────────────────────┐
                  │   lead (Phiên chính)  │◄─── Gỡ kẹt, ra phán quyết (Rulings),
                  └───────────┬───────────┘     chạy dieu-phoi.py & nhat-ky-doi.py
                              │
        ┌─────────────────────┼─────────────────────┐ (Công cụ Agent: ngữ cảnh sạch)
        ▼                     ▼                     ▼
  [ba / product]        [architect / dba]     [dev / mobile]
        │                     ▲                     │
        │                     │ SendMessage         │
        │                     │ (hỏi ngoài vùng     │
        │                     │  qua hoi-vai.py)    │
        └─────────────────────┴─────────────────────┘
                              │
                              ▼ (Handoff Note ≤ 80 dòng + Micro-Summary 3 dòng)
                  ┌───────────────────────┐
                  │ reviewer + qa (+ sec) │ (Zero-Context Adversarial Review)
                  └───────────┬───────────┘
                              ▼
                  [ Chờ Người dùng ký done ]
```

**Nguyên tắc điều phối:**
- **`lead` (phiên chính)** là người điều phối duy nhất: phân cỡ việc, sinh khối đội việc bằng `dieu-phoi.py`, giao từng lát bằng `Agent`, thu nhận kết quả 3 dòng và cập nhật `BOARD.md`. `lead` không tự sửa code hay tài liệu sản phẩm.
- **Các vai thực thi** chỉ làm đúng phần việc trong task card (`scope_edit`), không tự ý mở rộng phạm vi. Chỉ được giao việc tiếp cho vai nằm trong `co_the_giao` của mình ở `agents/quyen-theo-vai.json` (vd `dev` giao được `researcher`, `runner`, `reviewer`, `security`, `dev`; `runner` không giao được ai).

---

## 2. Luồng cho 3 cỡ việc

| Cỡ việc | Tiêu chí nhận diện | Danh sách vai & thứ tự luồng | Tài liệu & cổng áp dụng |
|---|---|---|---|
| **Nhỏ (`nho`)** | Sửa lỗi cục bộ 1 chức năng, đổi chữ/config nhỏ, không đổi schema/kiến trúc | **1 vai thực thi** (thường `dev` hoặc `writer`/`designer` tùy việc; có thể thêm `reviewer` nhanh nếu chạm logic) | Ghi 1 dòng vào `tasks/quick-log.md`; áp dụng Fast-Path (`bug-repro.md`), miễn trừ Gate 2 và TestLink XML. |
| **Vừa (`vua`)** | Thêm/sửa tính năng trong 1 phân hệ, có API/UI/DB vừa phải | **`lead` → `ba` → `architect` → `dev` → `reviewer` → `qa` → `lead`** | Task card chuẩn (`tasks/T-xxx.md`), bẻ subtask 2–5 phút; `Solution-Pair` (`architect` + `reviewer`), `Code-Review-Pair` (`dev` + `reviewer`), kiểm `task-gate.py`. |
| **Lớn (`lon`)** | Tính năng mới đa phân hệ, đổi kiến trúc, migration lớn, an ninh/hạ tầng phức tạp | Đủ đội theo `full-workflow.md`: **`lead` ↔ `product` → `ba` / `analyst` → `researcher` (nếu cần) → `architect` (+ `designer`, `dba`, `data-eng`, `ai-eng`) → `dev` / `mobile` (song song theo worktree) → `reviewer` + `qa` (+ `security`, `sre`) → `debt-hunter` → kế hoạch commit → Người dùng commit/MR → `writer` → Người dùng duyệt merge** | Đủ 8 Cổng (`G0–G7`), hồ sơ `doc/features/<UC>/`, Excel 14 sheets, TestLink XML, Gate 2 có chữ ký `architect` + `reviewer` + `qa` + Người dùng duyệt. |

---

## 3. Chuyển giao tài liệu giữa các bước

| Bước chuyển giao | Tài liệu dùng để giao | Ai ghi | Ai đọc |
|---|---|---|---|
| `lead` → Vai thực thi | **Task card** (`tasks/T-xxx.md` có khối `## Đội việc (tự sinh)` và `## Gói tri thức và skill (tự sinh)`) + Prompt 8 thành phần (`delegation-prompt.md`) | `lead` (sinh bằng `dieu-phoi.py` & `knowledge-hook.py`) | Vai nhận việc (`ba`, `architect`, `dev`, `qa`...) |
| Vai thực thi → `lead` & vai sau | **Handoff Note Tầng 1** (`docs/notes/inbox/<Task>/<Task>.<Subtask>-<agent>.md`, ≤ 80 dòng, có YAML frontmatter + bằng chứng test + skill đã áp) | Vai vừa xong việc | Vai kế tiếp (đọc trực tiếp hoặc qua `notes-index.py`) |
| Subagent → Chat phiên chính | **Micro-Summary Tầng 2** (đúng 3 dòng: Đã làm / Kết quả test / Đường dẫn file note) | Subagent vừa xong việc | `lead` (giữ ngữ cảnh phiên chính nhẹ) |
| Sau khi task hoàn thành | **Sổ tay dự án** (`docs/notes/PROJECT-NOTES.md`) & `archive/` | `writer` | Toàn đội ở các task sau |

---

## 4. Khi nào tự hỏi vai khác (`SendMessage`), khi nào về `lead`

1. **Tự hỏi vai khác qua `SendMessage` (kèm ghi log `hoi-vai.py`)** khi:
   - Vai đang làm thiếu tri thức nằm **ngoài vùng `vung_doc`** của mình (hoặc bị hook `kiem-vung-tri-thuc.py` báo chủ vùng), VÀ
   - Vai chủ vùng nằm trong danh sách **`co_the_hoi`** của mình trong `agents/quyen-theo-vai.json`.
   - Ví dụ: `dev` hỏi `ba` về nghiệp vụ SRS, hỏi `security` về rủi ro bảo mật, hỏi `devops` về hạ tầng.
2. **Bắt buộc báo về `lead`** khi:
   - Vai cần hỏi **không nằm trong `co_the_hoi`** (ví dụ: `dev` muốn hỏi `dba` nhưng không được phép trực tiếp).
   - Vai chủ vùng không trả lời được hoặc trả lời mâu thuẫn với task card.
   - Gặp **Breaking Change chéo file** (Kịch bản 4), cần đổi `scope_edit`, hoặc cần tách thêm subtask.
   - Chạm 1 trong 4 điều kiện dừng hỏi người dùng (phá hủy dữ liệu, hành động nhạy cảm an ninh, tác động ngoài worktree, kế hoạch gãy hoàn toàn).

---

## 5. Chống bão tin nhắn, vòng lặp và ranh giới phê duyệt

1. **Giới hạn số lượt hỏi:** Tối đa **2 lượt hỏi – đáp** trực tiếp giữa 2 vai cho cùng một vấn đề. Nếu sau 2 lượt vẫn chưa thông, **cấm hỏi tiếp** — bắt buộc chuyển về `lead` phân xử (`Ruling` hoặc bổ sung ngữ cảnh).
2. **Định dạng câu hỏi có hạn chót:** Mọi tin `SendMessage` phải theo mẫu `message.md` gồm đủ 6 trường (`Từ`, `Đến`, `Loại`, `Task`, `Nội dung` 1–3 câu cụ thể, `Cần trả lời trước: trong lượt hiện tại / trước bước tiếp theo`). Cấm hỏi chung chung hoặc đẩy cả file log qua tin nhắn.
3. **Vai trả lời chỉ trả kết luận:** Ghi ngắn gọn kết luận kèm đường dẫn nguồn để người hỏi tự tham chiếu; **không chép nguyên văn tài liệu gốc** làm phình ngữ cảnh và rò rỉ vùng tri thức.
4. **Ranh giới phê duyệt tuyệt đối:** **Lời hỏi hoặc xác nhận từ vai khác KHÔNG BAO GIỜ thay thế được sự đồng ý của người dùng.** Không vai nào được coi tin nhắn từ `SendMessage` là lệnh duyệt Cổng (`G0–G7`), duyệt rủi ro (`RK-xxx`), duyệt thay đổi ngoài `scope_edit`, hay lệnh chạy thao tác nhạy cảm (`git push`, xóa dữ liệu).

## Phụ lục: nạp tri thức cho đội agent (so sánh 3 phương án, chọn phương án lai)

## 1. Bối cảnh và yêu cầu

Kho tri thức của `agent-base` có 285 tệp chia thành 13 vùng (`vung-tri-thuc.json`) cùng hệ thống công cụ sẵn có: `knowledge-hook.py` (đẩy con trỏ), `session-map.py` (bản đồ đầu phiên), `knowledge.py query` (kéo có lọc theo vai), `lay-doan.py` (đọc đúng dải dòng), `chan-khi-chua-doc-goi.py` (cổng cảnh báo/chặn sửa code khi chưa đọc gói), và `do-chon-dung.py` (bộ đo độ chính xác chọn tri thức & skill).

---

## 2. So sánh 3 phương án nạp tri thức

| Tiêu chí | Phương án A: Đẩy sẵn toàn bộ khi bắt đầu việc | Phương án B: Kéo hoàn toàn khi cần (`knowledge.py` + `lay-doan.py`) | Phương án C (Lai): Đẩy con trỏ nhỏ (≤ 1.200 token) + Cổng cảnh báo + Kéo chi tiết & Hỏi chủ vùng |
|---|---|---|---|
| **Cơ chế** | Nhồi sẵn nội dung các tài liệu liên quan vào prompt khởi tạo mỗi subagent. | Prompt khởi tạo không chứa tri thức; agent tự chạy `knowledge.py query` và `lay-doan.py` khi thấy thiếu. | `dieu-phoi.py` / `knowledge-hook.py` ghim gói con trỏ (tối đa 3 nút tri thức + 2 skill, ≤ 1.200 token, mục tiêu ~300 token) vào task card. Khi sửa file mã nguồn mà chưa có log đọc trong `knowledge-usage.jsonl` / `knowledge-push.jsonl`, `chan-khi-chua-doc-goi.py` cảnh báo (`--warn-only`). Agent tự kéo đúng dải dòng bằng `lay-doan.py`; thiếu ngoài vùng thì hỏi vai chủ vùng qua `hoi-vai.py`. |
| **Chi phí token** | **Rất cao**: mỗi subagent tốn hàng nghìn đến hàng chục nghìn token ngay từ đầu, lặp lại ở mỗi subtask mới. | **Thấp nhất ở đầu phiên**: gần 0 token nếu không hỏi; nhưng có thể tốn thêm lượt gọi công cụ (`tool call`) để tìm từ khóa đúng. | **Cân bằng và kiểm soát được**: cố định trần ≤ 1.200 token đầu việc; chỉ trả thêm token cho đúng dải dòng thực sự cần đọc (`lay-doan.py`). |
| **Rủi ro agent bỏ qua** | **Thấp** (tri thức đã nằm sẵn trong prompt), nhưng vẫn có nguy cơ bỏ qua luật nếu prompt quá dài ("lost in the middle"). | **Rất cao**: mô hình thường tự tin làm theo trí nhớ sẵn có, quên chạy `knowledge.py query` trước khi code. | **Thấp**: có sẵn con trỏ định hướng ngay trong task card và có cổng `chan-khi-chua-doc-goi.py` nhắc nhở ngay trước khi `Edit`/`Write` mã nguồn. |
| **Rủi ro nhồi ngữ cảnh (Context Bloat)** | **Rất cao**: nhanh chóng chạm trần 30k token của subagent, làm loãng chú ý vào yêu cầu chính và diff code. | **Rất thấp**: chỉ nạp đúng phần agent chủ động kéo. | **Thấp**: con trỏ siêu nhẹ (~300–1.200 token), đọc từng đoạn theo số dòng thay vì nạp cả tệp dài hàng trăm dòng. |
| **Cách đo bằng `do-chon-dung.py`** | Đo gián tiếp bằng cách chạy `do-chon-dung.py` trên tập kịch bản để kiểm tra bộ lọc đầu vào (`Skill Hit@1/3`, `Knowledge Hit@3`) trước khi nhồi. | Đo tỷ lệ tìm trúng của `knowledge.py query` qua `Knowledge Hit@3` và `Knowledge Recall`, đồng thời đối chiếu thêm `knowledge-usage.jsonl` xem agent có thực sự gọi lệnh hay không. | Đo toàn diện 2 lớp: (1) Chạy `do-chon-dung.py` đo độ chính xác của bộ gợi ý (`Skill Hit@1/3`, `Silent Accuracy`, `Knowledge Hit@3`, `Overall Pass Rate`); (2) Đối chiếu `nhat-ky-doi.py` giữa `knowledge-push.jsonl` (đã đẩy) và `knowledge-usage.jsonl` (đã đọc thật) để tính tỷ lệ tuân thủ đọc gói. |

---

## 3. Khuyến nghị lựa chọn dứt khoát

**Chọn Phương án C (Lai).**

**Lý do:**
1. Phù hợp trực tiếp với trần ngân sách ngữ cảnh của dự án (`Lead ≤ 50k`, `Subagent ≤ 30k`, `JIT Knowledge ≤ 1.200` tokens trong `lead.md` d. 112).
2. Khắc phục được điểm yếu chí mạng của Phương án B (agent lười tra cứu) nhờ con trỏ gắn sẵn trong task card + cổng `chan-khi-chua-doc-goi.py` (mặc định `--warn-only`, không gây đứt gãy đột ngột).
3. Khắc phục được điểm yếu của Phương án A (phình context) nhờ `lay-doan.py` chỉ đọc dải dòng cần thiết và tôn trọng phân vùng tri thức (`kiem-vung-tri-thuc.py` + `hoi-vai.py`).
4. Tận dụng ngay toàn bộ hạ tầng script đã viết ở G14, G20, G30, G31 mà không cần viết lại từ đầu.

---

## 4. Điều kiện đổi phương án

Chỉ xem xét đổi khỏi Phương án C khi thỏa một trong các điều kiện đo được sau:
1. **Chuyển `chan-khi-chua-doc-goi.py` từ `--warn-only` sang `--enforce`:** Nếu đo qua `nhat-ky-doi.py` thấy tỷ lệ vai thực thi bỏ qua con trỏ (có `push` nhưng không có `usage` trước khi sửa code) vượt quá **30%** trong 10 task liên tiếp.
2. **Chuyển tạm sang Phương án A cho việc siêu nhỏ (`nho`):** Nếu tài liệu hướng dẫn chỉ là 1 đoạn quy tắc < 500 token và chi phí 1 lượt gọi `lay-doan.py` làm tăng độ trễ không cần thiết.
3. **Xem xét lại ngưỡng 1.200 token:** Chỉ tăng trần đẩy sẵn khi đo bằng `do-chon-dung.py` thấy `Knowledge Hit@3` đạt ≥ 90% nhưng subagent vẫn đọc thiếu ngữ cảnh liên kết nhiều lần liên tiếp.
