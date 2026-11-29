---
name: testlink-happycase-gdt
description: Viết test case, happy case, happy path, business flow và file XML import TestLink cho tester dùng giao diện. Dùng khi viết kịch bản kiểm thử, test case, TestLink, Mantis, test plan.
---

# Happy case và TestLink

Nguồn công ty: nút tri thức `Design:cong-ty-kiem-thu-tdd-atdd` (slide kiểm thử TDD/ATDD). Chạy `python3 ~/Documents/agent-base/scripts/knowledge.py query -q "happy path happy case" --role qa` rồi đọc mục cần.

## Thuật ngữ (theo slide công ty)
Business flow (mọi nhánh) → Happy path (một đường thuận lợi nhất) → Happy case (happy path viết thành kịch bản chạy được). Happy path có thể thất bại khi chạy nhưng vẫn là Happy path. Nhiều happy case thì mỗi case phải phân biệt được bằng tiêu đề và dữ liệu.

## Viết test case
- Chỉ dùng chữ hiển thị trên giao diện (tên nút, badge, toast, tiêu đề cột). Cấm tên field backend, enum, API. Đọc thẳng file component UI để lấy chữ thật.
- Tiêu đề tự giải thích, không viết "hiển thị đúng 4 ô chỉ số" mà nêu rõ 4 ô.
- Bước làm được bằng tay. Dùng tổng số hệ thống đã hiển thị thay vì bắt đếm tay.
- Nút đổi nhãn theo trạng thái là MỘT nút nhãn động.
- Luồng tích hợp bên thứ ba: có bước kiểm đối tượng đã xuất hiện bên ngoài, không chỉ tin toast.
- Đối chiếu AC/BR để đủ case nhưng không chép thuật ngữ không có trên UI.

## XML TestLink
- Mỗi bước đánh số là một `<step>` riêng, mỗi step có `<expectedresults>` riêng.
- `internalid=""` luôn tạo case MỚI: nhắc xóa test suite cũ trước khi import lại.
- Xác nhận bản dữ liệu mới nhất với người dùng trước khi sinh XML. Parse lại để kiểm well-formed.
- Có mã task trong tiêu đề hoặc keyword để gắn TestLink. Mã case trong sheet `TDD_TestCases` của SRS_FDD (`HP_xx`, `EC_xx`, `UT_xx`) ghi vào keyword để truy vết.

Khung XML (đủ thẻ, mỗi bước một `<step>`):
```xml
<testsuite name="<tên suite>">
  <testcase internalid="" name="<tiêu đề tự giải thích>">
    <externalid>TC-01</externalid><version>1</version>
    <summary>...</summary><preconditions>...</preconditions>
    <execution_type>1</execution_type><importance>2</importance>
    <steps>
      <step><step_number>1</step_number><actions>...</actions>
        <expectedresults>...</expectedresults><execution_type>1</execution_type></step>
    </steps>
  </testcase>
</testsuite>
```
(`importance`: 1 thấp, 2 trung bình, 3 cao; `execution_type` 1 = thủ công.)
