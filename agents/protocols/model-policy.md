# Chính sách model: khi nào dùng model nào

Mỗi vai có một **tầng** (`model_tier` trong `agents/roles/*.md`). Tầng được ánh xạ sang model cụ thể ở **một chỗ duy nhất**: `agents/models.txt`. Nhờ vậy đổi model cho cả dự án là sửa một file, và mang bộ khung sang dự án khác không phải sửa từng vai.

Kilo cho ghim model riêng cho từng agent (`model: nhà-cung-cấp/model-id` trong file agent). `scripts/sync-adapters.ps1` sinh dòng đó khi tầng có giá trị. Tầng để trống thì vai dùng model bạn chọn trong giao diện.

## 1. Ba tầng

| Tầng | Dùng cho việc | Vai mặc định |
|---|---|---|
| **strong** | Suy luận sâu, sai một lần rất đắt hoặc khó thấy: chia việc, kiến trúc, bảo mật, duyệt code, đối chiếu tài liệu với code | lead, architect, security, reviewer, analyst |
| **standard** | Làm việc chính: viết code, migration, pipeline, nghiên cứu, nhập tài liệu, thiết kế, test, gộp ghi chú | dev, dba, devops, researcher, ba, designer, qa, writer |
| **fast** | Việc cơ học, đầu ra kiểm chứng được: chạy lệnh và báo kết quả | runner |

## 2. Khi nào nâng hoặc hạ tầng cho một việc

**Nâng lên strong** (đổi model trong giao diện, hoặc nhờ Lead giao cho vai tầng strong) khi:
- Việc cỡ **lớn**, hoặc đổi kiến trúc, đổi API, đổi cấu trúc dữ liệu.
- Đụng **bảo mật** (xác thực, phân quyền, khóa bí mật, đầu vào không tin cậy).
- Có **migration dữ liệu** hoặc deploy (khó hoàn tác).
- Agent **thất bại 2 lần liên tiếp** trên cùng một lỗi (dừng thử tiếp, nâng model hoặc đổi cách làm).
- Lỗi khó tái hiện, đa luồng, hiệu năng.

**Hạ xuống fast** khi việc cơ học và có cách kiểm chứng đầu ra: chạy test, format, đổi tên hàng loạt, tóm tắt kết quả chạy.

**Không hạ** cho: Reviewer, Security, Architect, Lead. Tiết kiệm ở đây thường tốn hơn về sau.

## 3. Quy tắc riêng

1. **Reviewer không yếu hơn Dev** của cùng task. Nên khác nhà cung cấp nếu có thể, để tránh cùng điểm mù (đây là khuyến nghị thực hành, tôi chưa đo được hiệu quả).
2. **Việc có tài liệu dài** (BA, Analyst): chọn model có ngữ cảnh đủ dài, kiểm tra trước khi giao. Ngữ cảnh không đủ thì tài liệu bị cắt mà không báo.
3. **Model miễn phí** (đuôi `:free` trong `kilo models`): không dùng cho mã hoặc tài liệu riêng tư, có khóa bí mật, hoặc dữ liệu khách hàng. Chưa xác minh chính sách dữ liệu của từng model miễn phí.
4. **Không đổi model giữa chừng một phiên** nếu tránh được: đổi xong agent mất một phần ngữ cảnh. Đổi ở ranh giới task.
5. **Ghi model đã dùng** vào "Nhật ký phiên" của task card khi việc quan trọng, để truy vết được khi kết quả có vấn đề.
6. **Xem lại định kỳ**: model đổi rất nhanh. `researcher` cập nhật `agents/knowledge/tech-radar.md` và đề xuất đổi ánh xạ ở `agents/models.txt` (người dùng duyệt).
7. **Nguồn chân lý theo công cụ**: Kilo lấy model từ `agents/models.txt`; Claude Code và Antigravity (agy) lấy từ `agents/model-theo-tang.json` (tầng -> model + effort). Agent khi gọi subagent **chỉ** dùng model có trong hai bảng này: cấm tự bịa tên model, gọi model trần của hãng, hay probe model ngoài danh mục. **Fable bị cấm** (mục `cam` của `agents/model-theo-tang.json`; hook giám sát giao việc chặn ở mọi chế độ, lý do `model-bi-cam`). Muốn đổi model cho một vai: sửa bảng tương ứng rồi chạy `python3 scripts/sync-adapters.py`; cổng `chinh-sach-check.py` kiểm bảng và frontmatter sinh ra.
8. **Chống kẹt `Compaction exhausted`**: Khi một subagent gặp lỗi tràn dung lượng ngữ cảnh (context limit/compaction exhausted sau 30-40 bước), **CẤM resume session cũ**. Lead coi việc đã hoàn thành nếu có note bàn giao và test pass, và phải mở phiên làm việc mới tinh (Fresh session) cho vai tiếp theo (Reviewer, Security), hoặc Lead trực tiếp đọc diff và chạy lệnh nghiệm thu.

## 4. Cài đặt

1. Xem model dùng được: `kilo models` (đường dẫn lệnh nằm trong thư mục extension Kilo cài trong Antigravity).
2. Điền `agents/models.txt` bằng id đúng như lệnh in ra.
3. Sinh lại: `powershell -File scripts/sync-adapters.ps1`.
4. Kiểm tra Kilo đọc đúng: `kilo agent list` (mỗi vai có trường model).

Claude Code: `scripts/sync-adapters.py` ghi `model:` (alias `sonnet`/`haiku`) và `effort:` vào frontmatter `.claude/agents/<vai>.md` theo `model_tier` của vai và bảng `agents/model-theo-tang.json`; vai không có tầng hoặc thiếu bảng thì giữ `model: inherit`. Alias `opus` không bao giờ được ghi sẵn: chỉ nâng theo điều kiện ở mục 9. Chính sách ép được ở Kilo và Claude Code; Antigravity chọn model trong giao diện hoặc qua id trong cột `agy` của bảng.

Người dùng tự đặt biến môi trường `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` làm lưới an toàn và mở phiên chính bằng `sonnet` hoặc `opusplan` (việc này không do agent làm).

## 5. Điều chưa xác minh

- Quyền dùng và chi phí của từng model trên tài khoản của bạn (Kilo CLI trên máy chưa lưu thông tin đăng nhập nào, tiện ích trong Antigravity có thể lưu riêng).
- Ghim model có được Kilo giữ nguyên khi agent được gọi làm subagent (`task`) hay không: cần thử trong giao diện.
- Chất lượng thực tế của từng model cho từng vai: cần đo trong giai đoạn 2 trước khi chốt ánh xạ.
- Trường `effort:` trong frontmatter subagent Claude Code có hiệu lực thật khi gọi Agent hay không: chưa kiểm bằng chạy thật.

## 9. Chọn model theo độ logic

Ba trục quyết định tầng cho một việc: (1) **mật độ phán đoán** (nhiều quyết định cần lý lẽ hay chỉ làm theo mẫu); (2) **kiểm chứng được** (máy hoặc test chỉ ra sai ngay hay sai âm thầm); (3) **hậu quả khi sai** (hoàn tác được hay không, ghi ra hệ thống ngoài hay không).

| Việc | Tầng | Model |
|---|---|---|
| Cơ học, máy kiểm được, hoàn tác được | fast | Haiku (hoặc agy Hydrogen low khi cần ngữ cảnh lớn) |
| Có phán đoán nhưng test kiểm được | standard | Sonnet effort medium |
| Nhiều phán đoán, sai khó thấy hoặc rất đắt | strong | Sonnet effort high; Opus chỉ khi đủ điều kiện nâng |

**Opus chỉ khi** (mục `claude_nang_opus.dieu_kien`): việc cỡ lớn/đổi kiến trúc/API chung/cấu trúc dữ liệu; bảo mật; migration/deploy khó hoàn tác; Sonnet thất bại 2 lần cùng lỗi. Dùng Opus thì ghi điều kiện nâng vào "Nhật ký phiên" của card (hook ghi log `nang-opus`).

**Ít logic nhưng ghi ra hệ thống ngoài hoặc không hoàn tác**: vẫn dùng model thấp, thêm cổng xác nhận của người; không nâng model để "chắc ăn".

Ví dụ TestLink: đọc/liệt kê, nhập test case từ XML/Excel, ghi kết quả đã có sẵn từ test máy -> fast (thao tác ghi cần người xác nhận). Thiết kế test case từ SRS, chạy test UI rồi phán Pass/Fail -> standard. Rà chất lượng bộ test -> standard đến strong.

**Giá** (USD/triệu token, đầu vào/đầu ra, do researcher tra 2026-11-30, nguồn trong `agents/model-theo-tang.json`, cần xem lại định kỳ): Haiku 5.5 0,10/0,50 (đến 100K prompt); Sonnet 5.5 2/10; Opus 5.5 4/20; agy Hydrogen 1,50/7,50; Neon 3/15. Cho việc cơ học, Haiku rẻ hơn mọi model agy. Giá trị của agy là hạn mức nhóm Gemini riêng, ngữ cảnh 1M và review chéo khác nhà cung cấp, không phải giá.

**Tiết kiệm token**: dùng agent MỚI thay vì resume agent đã nặng ngữ cảnh; KHÔNG chạy toàn bộ test suite của dự án sau mỗi vòng sửa. Chỉ chạy các module test liên quan tới file đã đổi (ví dụ `python3 -m unittest tests.test_a tests.test_b`). Toàn suite chỉ khi người dùng yêu cầu rõ hoặc do cổng `merge-gate`/CI chạy trước MR. Brief giao dev/qa phải liệt kê module test cần chạy và ghi rõ cấm chạy toàn suite. Khi báo kết quả nêu đã chạy những module nào; lỗi có sẵn từ main không cần chạy lại để xác nhận. Brief hẹp (đường dẫn, tiêu chí, đầu ra mong muốn); hạ effort trước khi đổi model; ghi model/effort đã dùng vào "Nhật ký phiên" của card.
