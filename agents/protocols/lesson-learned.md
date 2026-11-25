# Bài học sau mỗi lần làm (lesson learned)

Nguồn: quy trình công ty (`quy-trinh-cong-ty.md` mục 1 và 4). Bổ sung cho `handoff-note.md`: ghi chú bàn giao nói *điều agent sau cần biết về chỗ này*; bài học nói *điều cả đội nên làm khác lần sau*.

## Khi nào ghi

- Sau khi đóng một task có lỗi lọt, làm lại, hoặc chậm so với ước lượng.
- Sau mỗi lần phát hành (cùng lúc với `release-note.md`).
- Sau sự cố (kèm post-mortem của `sre`).

## Cách ghi

1. Trong ghi chú bàn giao `docs/notes/inbox/<Task>-<slug>-<agent>.md`, thêm mục `## Bài học` (bỏ trống nếu không có). Mỗi bài học ba dòng:
   - **Chuyện gì xảy ra:** sự việc, có số liệu nếu có.
   - **Nguyên nhân gốc:** không đổ lỗi cho người.
   - **Lần sau làm gì:** hành động cụ thể, kiểm chứng được.
2. `writer` gộp vào mục `## Bài học chung` của `docs/PROJECT-NOTES.md` sau mỗi lần merge (cơ chế hộp thư đến như `handoff-note.md`).
3. Bài học lặp lại từ hai lần trở lên thì đề xuất biến thành luật cứng (`hard-rules.md`) hoặc sửa protocol; đề xuất ghi vào `docs/proposals/` cho người dùng quyết.

## Quy tắc

Chỉ ghi điều có bằng chứng. Mỗi bài học phải có hành động. Không ghi chung chung kiểu "cần cẩn thận hơn".

## Chuẩn `/learn` 5 bước cho mọi phiên chat (Self-Toolization & Anti-Bloat)

Khi người dùng chạy `/learn` hoặc yêu cầu đúc kết cuối phiên, thực hiện đủ 5 bước trước khi sửa file hệ thống:
1. **Audit lỗ hổng & điểm mù:** Đối chiếu điểm bị người dùng sửa với tri thức/rule sẵn có — chỉ rõ vì sao có tri thức nhưng không tự áp dụng (sai đường dẫn gọi, tự suy diễn thiếu quyền, đọc bản mirror cũ, hay thiếu trigger).
2. **Chắt lọc sự thật có bằng chứng:** Chốt quy chuẩn/bẫy kỹ thuật kèm dẫn chứng (file, log, test xanh).
3. **Tool hóa thao tác lặp lại ($\ge 2$ lần):** Chuỗi lệnh dài, nạp auth/token hoặc script tạm lặp lại phải đóng gói thành 1 CLI tool chuẩn trong `scripts/` (`~/Documents/agent-base/scripts/`).
4. **Chống trùng lặp & Khai báo 3 tầng:** Kiểm tra cái đã có trước — ưu tiên **sửa trigger / rút gọn** thay vì nối đuôi gây phình `AGENTS.md`. Phân loại đúng chỗ: Rule (`AGENTS.md`), Runbook/Skill (`agents/knowledge/`), Tool (`scripts/`), Ngữ cảnh riêng (`PROJECT-NOTES.md`).
5. **Đề xuất trước khi sửa:** Trình bày bản đề xuất (Artifact `learning_proposal.md` hoặc diff) và chỉ ghi cấu hình sau khi người dùng duyệt, rồi chạy `refresh.py`.
