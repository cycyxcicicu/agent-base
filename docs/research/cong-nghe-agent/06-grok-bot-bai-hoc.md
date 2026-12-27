# Học gì từ cách Grok Bot được thiết kế

Nguồn: tài liệu chính thức [docs.grok.com](https://docs.grok.com/grok-bot/how-grok-bot-works.md) ([skill và routine](https://docs.grok.com/grok-bot/skills-routines-and-automations.md), [chủ động](https://docs.grok.com/grok-bot/initiative.md), [duyệt](https://docs.grok.com/grok-bot/approvals-security-and-privacy.md)). Đây là mô tả của hãng, chưa phải số đo.

| Grok Bot làm | Repo hiện tại | Nên học |
|---|---|---|
| **Trí nhớ tách 3 loại:** luật, sở thích, nhật ký việc có ngày. Mỗi Bot nhớ riêng, chỉ vài thông tin dùng chung | `PROJECT-NOTES.md`, `notes/inbox`, memory, sổ học tập trộn luật với chuyện đã làm | Tách luật lâu dài khỏi nhật ký; mỗi vai chỉ nạp phần của mình |
| Số liệu hay đổi thì **tra lại, không dựa trí nhớ** | Tài liệu ghi cứng id model đã lỗi thời (vừa sửa) | Không chép giá trị hay đổi vào tài liệu; trỏ tới nguồn |
| Quy trình: **làm một lần cho ổn → lưu thành skill → mới tự động hoá** | Nhiều skill lấy về mà chưa từng chạy thử | Skill mới chỉ nhận khi đã dùng được trên một việc thật |
| Một skill tốt ghi 6 mục: khi nào dùng, đầu vào và quyền, các bước, **cách kiểm kết quả**, trả về gì, **việc nào phải xin duyệt** | Nhiều skill thiếu cách kiểm và điểm dừng | Dùng 6 mục này làm khuôn và cổng kiểm skill |
| Việc định kỳ: chạy **Test** trước khi bật; nguồn lỗi thì báo lỗi, không dùng dữ liệu cũ | Hook và script tự chạy, ít khi thử trước | Script tự động phải có chế độ thử |
| **Duyệt theo từng hành động**, viết bằng lời thường (Hỏi trước / Tự cho phép); chỉ tin nhắn của người dùng mới là chỉ thị; thẻ duyệt của việc nền hết hạn sau 30 phút | Danh sách cấm dài theo chuỗi lệnh, hay chặn nhầm | Gom thành vài loại hành động rủi ro; phần còn lại cho chạy |
| Bot chính điều phối; chỉ **tách Bot khi việc có nguồn, luật hoặc lịch riêng** | 21 vai | Vai nào không có nguồn, luật riêng thì gộp |

Lưu ý: chính hãng nói kiểm duyệt tự động chỉ giảm rủi ro từ nội dung độc, không loại bỏ; và các Bot dùng chung máy, không cách ly nhau.
