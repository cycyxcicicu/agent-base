# Rà lỗ hổng nghiệp vụ

Đọc file này ở Bước 4, sau khi đã sinh sơ đồ. `review_bpmn.py` chỉ kiểm cú pháp,
luật BPMN và bố cục. Một sơ đồ đạt hết các kiểm tra đó vẫn có thể làm quy trình
treo, dừng sớm hoặc bỏ rơi một trường hợp.

## Cách rà

1. Đi từ start event, theo **từng nhánh** đến khi gặp end event. Đọc spec JSON,
   không chỉ nhìn ảnh.
2. Ở mỗi nhánh, đặt một tình huống cụ thể: "Ứng viên không trả lời thì sao?".
3. Đối chiếu với mô tả của người dùng và 10 câu hỏi bên dưới.

## Danh sách kiểm

| # | Câu hỏi | Dấu hiệu trên sơ đồ | Hướng xử lý thường dùng |
|---|---|---|---|
| 1 | Bước chờ bên ngoài có lối ra khi không ai trả lời không? | Task "Nhận…", "Chờ…" hoặc message catch event không kèm timer | Event-based gateway, hoặc timer boundary event |
| 2 | Loại một đối tượng có làm dừng cả quy trình không? | Nhánh từ chối đi thẳng ra end event trong khi còn hồ sơ, đơn, dòng hàng khác | Quay về gateway "Còn … không?" |
| 3 | Các nhánh giống nhau có được xử lý giống nhau không? | Nhánh từ chối này quay lại, nhánh từ chối kia kết thúc | Thống nhất đích đến, hoặc ghi rõ lý do khác nhau |
| 4 | Bị từ chối sau khi đã cam kết thì còn lại gì? | Vòng điều chỉnh đi qua lại cổng duyệt, từ chối là hủy hết | Tách lần đầu với lần điều chỉnh, giữ phương án cũ |
| 5 | Vòng lặp có điểm dừng không? | Luồng quay lại mà không có số lần tối đa hoặc hạn chót; bộ đếm không được đặt lại | Thêm gateway kiểm số lần, hoặc timer |
| 6 | Số lượng nhiều hơn một thì sao? | Quy trình kết thúc sau đối tượng đầu tiên dù yêu cầu có nhiều | Multi-instance, hoặc gateway "Đủ số lượng chưa?" |
| 7 | Bước sau có đủ đầu vào từ bước trước không? | Việc chuẩn bị chạy trước khi chốt ngày, thanh toán trước khi xác nhận | Đổi thứ tự |
| 8 | Ai đó hủy hoặc rút giữa chừng thì sao? | Không có đường nào cho khách hủy đơn, người nộp rút hồ sơ | Event sub-process hoặc boundary event; thu hồi việc đã làm |
| 9 | Lỗi hệ thống hoặc lỗi đối tác được xử lý thế nào? | Service task gọi thanh toán, ngân hàng, API chỉ có nhánh thành công | Error boundary event |
| 10 | Mỗi kết cục có ai được báo và ai chịu trách nhiệm không? | End event đến mà bên liên quan không nhận thông báo; người tạo tự duyệt | Thêm message flow hoặc bước duyệt của vai trò khác |

## Phân mức

- **Nghiêm trọng:** quy trình treo, dừng sớm, mất đối tượng, hoặc sai tiền và cam kết.
- **Nên xem:** chạy được nhưng thiếu ngoại lệ, dễ gây tranh cãi khi vận hành.

Cách vẽ chỉ để dễ đọc hơn (ví dụ thêm XOR merge) không phải lỗ hổng. Chỉ nhắc
khi người dùng hỏi về ký hiệu.

## Cách trình bày cho người dùng

Xếp mục nghiêm trọng lên trước, tối đa khoảng 5 mục; còn lại thì nói số lượng.
Mỗi mục gồm bốn ý, viết bằng lời nghiệp vụ và gọi đúng tên task trên sơ đồ:

1. **Chỗ nào** trên sơ đồ.
2. **Tình huống** làm lộ lỗ hổng và hậu quả.
3. **Đề xuất** sửa.
4. **Câu cần hỏi stakeholder**, nếu cách sửa phụ thuộc vào chính sách công ty.

Ví dụ:

> **1. Chờ phản hồi Offer (nghiêm trọng).** Ứng viên không trả lời thì quy trình
> đứng mãi ở "Nhận phản hồi Offer". Tôi đề xuất thêm timer quá hạn, hết hạn thì
> chuyển sang ứng viên tiếp theo. Công ty cho ứng viên mấy ngày để trả lời?

Quy tắc:

- **Không tự bịa chính sách** (số ngày, số vòng, hạn mức). Hãy hỏi.
- **Không tự sửa sơ đồ** theo đề xuất khi người dùng chưa chọn.
- Chỉ nêu lỗ hổng chỉ ra được tình huống cụ thể. Không có thì nói là chưa thấy,
  đừng kê cho đủ số mục.
- Chỗ người dùng đã xác nhận là ngoài phạm vi thì không nhắc lại.
