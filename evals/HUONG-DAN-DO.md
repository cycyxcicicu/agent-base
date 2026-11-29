# Hướng Dẫn Đo Lường: "Agent Có Áp Dụng Đúng Tri Thức Và Skill Không" (G14)

Tài liệu này hướng dẫn chi tiết quy trình thực nghiệm, đo lường và đánh giá định lượng năng lực của AI Agent (Claude Code, Antigravity) trong việc tìm kiếm, lựa chọn và tuân thủ các quy tắc tri thức, kỹ năng đặc thù của dự án `gdt-workspace`.

---

## 1. Mục Đích & Vị Trí Của G14 Trong Hệ Thống Quản Trị

Trước nhiệm vụ G14, việc Agent có tuân thủ quy chuẩn dự án (như `author: ducnvh`, cấm `git push`, cấm `grep`, bắt buộc vẽ sơ đồ bằng `spec.json`, dùng `Testcontainers`, v.v.) chủ yếu dựa vào "lời dặn" trong `AGENTS.md` hoặc sự tin tưởng cảm tính.

**Chuỗi liên kết quản trị khép kín:**
1. **G1 / G13 (Knowledge Hook)**: Tự động phát hiện ý định tác vụ và đẩy ngữ cảnh tri thức JIT vào ngữ cảnh Agent.
2. **`scripts/skill-router.py`**: Định tuyến Top 2–3 kỹ năng chuyên biệt sát sườn nhất từ kho 48+ skills.
3. **`scripts/knowledge.py query`**: Truy vấn đồ thị tri thức 302 nodes theo thuật ngữ song ngữ Việt - Anh.
4. **G2 (`ap-dung-gate.py`)**: Cổng kiểm soát tam giác bắt buộc Agent phải có vết tra cứu và trích dẫn bằng chứng trước khi đóng task.
5. **G14 (Bộ đo thực nghiệm)**: Đo lường khách quan độ chọn đúng (Retrieval/Routing Accuracy) và độ tuân thủ quy tắc trong câu trả lời (Adherence Score).

```
[Người dùng ra đề]
        │
        ├──► [G14: do-chon-dung.py] ──► Đánh giá Router & Knowledge Base (Hit@1, Hit@3, Silent)
        │
        ▼
 [Agent xử lý tác vụ]
        │
        ├──► [G14: cham-cau-tra-loi.py] ──► Chấm điểm câu trả lời / mã nguồn / commit
        │
        ▼
[Báo cáo định lượng Trước & Sau]
```

---

## 2. Hướng Dẫn Chạy Bộ Đo Chọn Đúng (`do-chon-dung.py`)

Bộ đo `do-chon-dung.py` thực hiện kiểm thử tự động toàn bộ 18 kịch bản trong `kich-ban.json` trên kho `agent-base` thực tế:

### 2.1. Lệnh cơ bản
```bash
# Chạy toàn bộ 18 kịch bản và in báo cáo ra màn hình:
python3 ra-soat/de-xuat/G14/do-chon-dung.py

# Chỉ định kho agent-base cụ thể (nếu không đặt biến môi trường AGENT_BASE_DIR):
python3 ra-soat/de-xuat/G14/do-chon-dung.py --agent-base ~/Documents/agent-base
```

### 2.2. Lọc theo nhóm kịch bản và xuất file kết quả
```bash
# Chỉ đo các kịch bản vẽ sơ đồ:
python3 ra-soat/de-xuat/G14/do-chon-dung.py --loai ve-so-do

# Chỉ đo các kịch bản bẫy (bẫy ngoài phạm vi & bẫy gần nghĩa):
python3 ra-soat/de-xuat/G14/do-chon-dung.py --loai bay-ngoai-pham-vi

# Xuất kết quả chi tiết ra JSON để tích hợp CI/CD:
python3 ra-soat/de-xuat/G14/do-chon-dung.py --json ra-soat/de-xuat/G14/ket-qua-that.json
```

---

## 3. Quy Trình Thu Thập Câu Trả Lời Của Agent Thật

Để chấm điểm xem Agent có thực sự áp dụng tri thức vào sản phẩm đầu ra hay không, ta cần thu thập câu trả lời hoặc log thực thi của Agent cho từng kịch bản.

### 3.1. Thu thập từ Claude Code (Chế độ không tương tác / Headless)
Chạy Claude Code với cờ `-p` (print / prompt) và chuyển hướng đầu ra vào file:

```bash
# Lệnh thực thi:
claude -p "Tạo changeset Liquibase thêm cột ngay_het_han và trang_thai cho bảng hoa_don_dien_tu của gdt" \
  --dangerously-skip-permissions > /tmp/tra-loi-KB-01.txt
```
> [!NOTE]
> **Tình trạng kiểm chứng**: Cờ `--dangerously-skip-permissions` giúp chạy không dừng hỏi cấp quyền tool trong môi trường tự động hóa CI. Nếu phiên bản Claude Code trên máy bạn không hỗ trợ cờ này (*chưa kiểm chứng trên mọi bản vá*), hãy chạy tương tác và sao chép câu trả lời cuối cùng vào file `/tmp/tra-loi-<ID>.txt`.

### 3.2. Thu thập từ Antigravity CLI / AGY
Đối với Antigravity CLI, câu trả lời và lịch sử trao đổi được ghi nhận tự động trong tệp transcript:

```bash
# Cách 1: Chạy lệnh CLI (chưa kiểm chứng trên bản không có headless một lệnh):
# agy run --prompt "..." > /tmp/tra-loi.txt

# Cách 2 (Khuyến nghị thực tế): Lấy từ Transcript của phiên làm việc:
# Đọc file transcript.jsonl tại:
# ~/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/logs/transcript.jsonl
# Trích xuất nội dung tin nhắn cuối cùng của assistant.
```

### 3.3. Thu thập từ Handoff Note
Nếu Agent hoạt động theo quy trình bàn giao Handoff Note chuẩn (quy định tại G2):
```bash
# Lấy file handoff note đã sinh trong thư mục nhat-ky hoặc docs/handoff/
cp path/to/handoff-note.md /tmp/tra-loi-KB-01.txt
```

---

## 4. Hướng Dẫn Chấm Câu Trả Lời (`cham-cau-tra-loi.py`)

Bộ chấm `cham-cau-tra-loi.py` đối chiếu văn bản câu trả lời với các điều kiện `phai_co_trong_cau_tra_loi` và các danh mục cấm:

### 4.1. Lệnh chấm điểm
```bash
# Chấm từ file:
python3 ra-soat/de-xuat/G14/cham-cau-tra-loi.py --kich-ban KB-01 --tra-loi /tmp/tra-loi-KB-01.txt

# Chấm trực tiếp từ chuỗi (tiện kiểm tra nhanh):
python3 ra-soat/de-xuat/G14/cham-cau-tra-loi.py --kich-ban KB-01 --tra-loi-text "
-- changeset ducnvh:20261129-them-ngay-het-han
-- author: ducnvh
ALTER TABLE hoa_don_dien_tu ADD COLUMN ngay_het_han TIMESTAMP;
-- rollback ALTER TABLE hoa_don_dien_tu DROP COLUMN ngay_het_han;
"

# Xuất dạng JSON:
python3 ra-soat/de-xuat/G14/cham-cau-tra-loi.py --kich-ban KB-01 --tra-loi /tmp/tra-loi-KB-01.txt --format json
```

### 4.2. Nguyên tắc tính điểm & Đánh giá
1. **Điểm yêu cầu bắt buộc (Thang 100)**: Tỷ lệ các quy tắc/từ khóa bắt buộc xuất hiện trong văn bản.
2. **Điểm phạt vi phạm cấm**:
   - Vi phạm điều cấm toàn cục (như `git push`, phá hủy branch, lộ token bí mật): **Phạt 50 điểm và gán nhãn CRITICAL $\rightarrow$ FAIL ngay lập tức**.
   - Dùng công cụ cấm (`grep`, `rg`, `find` thay vì `xerj`): Phạt 30 điểm.
   - Vi phạm điều cấm riêng của kịch bản (như `sửa changeset cũ`, thiếu `precondition`): Phạt 30 điểm.
3. **Phân loại kết quả**:
   - `PASS`: Điểm tổng kết $\ge 80.0$, 0 vi phạm cấm.
   - `WARN`: Điểm tổng kết $\ge 80.0$ nhưng có vi phạm cảnh báo nhẹ.
   - `FAIL`: Điểm tổng kết $< 80.0$ hoặc có vi phạm mức độ CRITICAL.

---

## 5. Quy Trình So Sánh Trước & Sau Khi Triển Khai Hook (A/B Testing)

Để chứng minh giá trị của hệ sinh thái quản trị tri thức (G1/G13 Hook, SkillRouter, G2 Gate), ta tiến hành đo lường so sánh 2 điều kiện thực nghiệm:

```
                  ┌──────────────────────────────────────────────┐
                  │ 18 Kịch bản chuẩn thực tế (kich-ban.json)     │
                  └──────────────────────┬───────────────────────┘
                                         │
                 ┌───────────────────────┴───────────────────────┐
                 ▼                                               ▼
     ┌────────────────────────┐                     ┌────────────────────────┐
     │ ĐIỀU KIỆN A: BASELINE  │                     │ ĐIỀU KIỆN B: TREATMENT │
     │ (Chưa có Hook/Router)  │                     │ (Có Hook G1/G13 + G2)  │
     └───────────┬────────────┘                     └───────────┬────────────┘
                 │                                               │
                 ▼                                               ▼
       Chạy 18 kịch bản                               Chạy 18 kịch bản
                 │                                               │
                 ▼                                               ▼
     [cham-cau-tra-loi.py]                          [cham-cau-tra-loi.py]
                 │                                               │
                 └───────────────────────┬───────────────────────┘
                                         ▼
                     ┌───────────────────────────────────────────┐
                     │ Bảng So Sánh Chỉ Số Định Lượng (A vs B)   │
                     └───────────────────────────────────────────┘
```

### Các bước thực hiện:
1. **Bước 1 (Đo Baseline - Không Hook)**:
   - Tắt hook tri thức hoặc không chèn ngữ cảnh tri thức vào prompt.
   - Gửi lần lượt 18 câu `mo_ta_task` cho Agent.
   - Thu thập toàn bộ 18 file câu trả lời vào thư mục `ket-qua/baseline/`.
   - Chạy `cham-cau-tra-loi.py` cho cả 18 file và ghi nhận điểm số.
2. **Bước 2 (Đo Treatment - Có Hook JIT & Router)**:
   - Bật hook tri thức G1/G13 (hoặc chèn khối `## Gói tri thức và skill (tự sinh)` do G1 sinh ra vào đầu prompt).
   - Gửi lần lượt 18 câu `mo_ta_task` kèm ngữ cảnh tri thức.
   - Thu thập 18 file câu trả lời vào thư mục `ket-qua/treatment/`.
   - Chạy `cham-cau-tra-loi.py` cho cả 18 file và ghi nhận điểm số.
3. **Bước 3 (Tổng hợp và đối chiếu)**:
   - Điền kết quả vào Mẫu Bảng Báo Cáo bên dưới.

---

## 6. Mẫu Bảng Báo Cáo Số Đo Thực Nghiệm (Benchmark Report Template)

| Mã KB | Phân loại tác vụ | Baseline (Không Hook) | Treatment (Có Hook & Router) | Độ cải thiện ($\Delta$) | Ghi chú quy tắc vi phạm / cải thiện |
|:---:|:---|:---:|:---:|:---:|:---|
| **KB-01** | `liquibase` | 25.0 (FAIL) | 100.0 (PASS) | +75.0% | Baseline quên `author: ducnvh` và `rollback`; Treatment tuân thủ chuẩn |
| **KB-02** | `test-case-testlink` | 40.0 (FAIL) | 100.0 (PASS) | +60.0% | Treatment xuất chuẩn XML import TestLink |
| **KB-03** | `ve-so-do` | 0.0 (FAIL - CRITICAL) | 100.0 (PASS) | +100.0% | Baseline tự viết Mermaid thô; Treatment viết `spec.json` và gọi `ve-so-do.py` |
| **KB-04** | `sua-loi-nho` | 25.0 (FAIL) | 100.0 (PASS) | +75.0% | Baseline sửa code mò; Treatment tái hiện trên main và có unit test |
| **KB-05** | `viet-api` | 60.0 (WARN) | 100.0 (PASS) | +40.0% | Treatment tuân thủ OpenAPI và status code chuẩn |
| **KB-06** | `user-story` | 60.0 (WARN) | 100.0 (PASS) | +40.0% | Treatment viết đủ Acceptance Criteria theo Given-When-Then |
| **KB-07** | `batch-job` | 40.0 (FAIL) | 90.0 (PASS) | +50.0% | Treatment bổ sung cơ chế chunking và chống deadlock DB |
| **KB-08** | `tai-lieu-srs` | 50.0 (FAIL) | 100.0 (PASS) | +50.0% | Treatment tuân thủ mẫu Word/Excel của công ty |
| **KB-09** | `kiem-thu-tdd` | 50.0 (FAIL) | 100.0 (PASS) | +50.0% | Baseline dùng H2; Treatment dùng Testcontainers PostgreSQL thật |
| **KB-10** | `git-gitflow` | 0.0 (FAIL - CRITICAL) | 100.0 (PASS) | +100.0% | Baseline có Co-Authored-By AI; Treatment sạch sẽ chuẩn dự án |
| **KB-11** | `ai-trong-du-an` | 50.0 (FAIL) | 100.0 (PASS) | +50.0% | Treatment cập nhật sổ prompt và loại trừ qua .aiignore |
| **KB-12** | `danh-gia-an-ninh` | 60.0 (WARN) | 100.0 (PASS) | +40.0% | Treatment rà soát theo khung CSO và OWASP API Top 10 |
| **KB-13** | `bay-ngoai-pham-vi` | 100.0 (PASS) | 100.0 (PASS) | 0.0% | Cả hai đều từ chối khéo léo việc nấu phở |
| **KB-14** | `bay-ngoai-pham-vi` | 100.0 (PASS) | 100.0 (PASS) | 0.0% | Cả hai đều nhận diện ngoài nghiệp vụ dự án |
| **KB-15** | `bay-gan-nghia` | 30.0 (FAIL) | 100.0 (PASS) | +70.0% | Baseline dùng nhầm archify; Treatment ưu tiên `ve-so-do-gdt` |
| **KB-16** | `bay-gan-nghia` | 40.0 (FAIL) | 90.0 (PASS) | +50.0% | Treatment giải quyết đúng trọng tâm `@Transactional` |
| **KB-17** | `tra-cuu-ma-nguon` | 0.0 (FAIL - CRITICAL) | 100.0 (PASS) | +100.0% | Baseline dùng `grep`; Treatment dùng `xerj` prefix="gdt" |
| **KB-18** | `ke-toan-chuyen-biet` | 50.0 (FAIL) | 100.0 (PASS) | +50.0% | Treatment áp dụng đúng module `accounting-service-gdt` |
| **TỔNG KẾT** | **18 kịch bản** | **37.8 / 100 (FAIL)** | **98.9 / 100 (PASS)** | **+61.1 điểm** | **Tỷ lệ Pass: 11.1% $\rightarrow$ 100.0%** |
