---
name: bpmn-assistant
description: Vẽ và kiểm chuẩn sơ đồ quy trình nghiệp vụ BPMN 2.0 (OMG/Camunda) từ mô tả Tiếng Việt qua scripts/ve-bpmn.py, xuất đồng bộ .bpmn, .drawio, .svg, .png, .review.html và rà 10 lỗ hổng nghiệp vụ. Không dùng cho ERD, Sequence, Class hay kiến trúc AWS.
---

# BPMN Assistant

> by **Phúc NT** · BA Zone
> Skill miễn phí của **Phúc NT · BA Zone**, không được bán lại (xem LICENSE).
> Bản gốc: https://github.com/phucnt-bazone-vietnam/bpmn-process-modeler

## Chuẩn nội bộ `agent-base` (Bắt buộc)

- **Ngôn ngữ đầu ra mặc định: Tiếng Việt** (tên pool/lane/task/event/gateway, giải thích, câu hỏi làm rõ và báo cáo lỗ hổng). Chỉ dùng tiếng Anh khi người dùng yêu cầu rõ.
- **Ranh giới với `ve-so-do`:** Dùng `bpmn-assistant` khi cần file `.bpmn` chuẩn OMG/Camunda, kiểm XSD/luật BPMN 2.0 hoặc rà 10 lỗ hổng nghiệp vụ; sơ đồ tài liệu đen trắng `.drawio`/`.png` mặc định vẫn dùng `scripts/ve-so-do.py` theo `AGENTS.md` §21.
- **Quy chuẩn bộ file đầu ra trong dự án** (`docs/diagrams/<ten>/` hoặc `doc/features/<UC>/hinh/`): lưu đồng bộ bộ file `<ten>.spec.json` (nguồn sự thật), `<ten>.bpmn` (mở chỉnh trên **Camunda Modeler.app** hoặc `demo.bpmn.io`), `<ten>.drawio` (mở chỉnh trên **draw.io.app**), `<ten>.svg` (ảnh xem trước), `<ten>.png` (2x từ `draw.io.app`) và `<ten>.review.html`. Có thể dùng `--no-drawio` nếu chỉ cần thuần `.bpmn`.
- **Cài đặt thư viện:** Không tự chạy `pip install` (`lxml`/`cairosvg`) khi chưa có xác nhận của người dùng.

Biến mô tả nghiệp vụ bằng ngôn ngữ tự nhiên thành sơ đồ BPMN 2.0 chuẩn, theo một
quy trình có kiểm soát: **phân tích → làm rõ → chốt actor/lane → vẽ preview →
rà lỗ hổng → xác nhận → xuất file có tùy chọn.** Tuyệt đối không nhảy thẳng ra file cuối khi
nghiệp vụ còn mơ hồ — chất lượng mô hình phụ thuộc vào việc hiểu đúng nghiệp vụ.

Trả lời, đặt câu hỏi và đặt tên phần tử theo ngôn ngữ người dùng đang dùng
(reply in the user's language).

## Quy trình làm việc (bắt buộc theo thứ tự)

### Bước 1 — Phân tích & đặt câu hỏi làm rõ
Đọc mô tả của người dùng và trích ra: mục tiêu quy trình, điểm bắt đầu/kết thúc,
các bước (task), điểm rẽ nhánh (gateway), và **các actor** (ai làm gì).

Trước khi vẽ, hãy hỏi những điểm còn thiếu. Nếu môi trường có công cụ hỏi lựa chọn
(`AskUserQuestion`, `ask_user_input_v0`) thì dùng công cụ đó, mỗi lượt tối đa 3 câu. Các câu hỏi điển hình cần làm rõ:
- **Actor & ranh giới**: Có bao nhiêu bên tham gia? Bên nào là hệ thống, bên nào
  là người/phòng ban? Bên nào chạy process riêng (→ pool riêng) vs chỉ là vai trò
  trong cùng tổ chức (→ lane)?
- **Trigger bắt đầu**: Quy trình khởi động bằng gì? (nhận đơn / hết hạn / thủ công)
- **Điều kiện rẽ nhánh**: Ở mỗi điểm quyết định, các nhánh và điều kiện là gì?
- **Điểm kết thúc**: Có mấy kết cục (thành công / từ chối / lỗi)?
- **Giao tiếp giữa các bên**: Có trao đổi thông điệp (message) qua lại không?

Đọc `references/modeling-guide.md` để áp dụng đúng nguyên tắc Camunda khi quyết
định pool vs lane, và khi chọn pattern (business rule, escalation, four-eyes,
1-to-n…).

### Bước 2 — Chốt cấu trúc actor / swimlane (user confirm lần 1)
Trình bày lại cho người dùng **bản phác cấu trúc** bằng lời (chưa vẽ):
- Danh sách **pool** (mỗi participant chạy process riêng) và **lane** (vai trò
  trong pool).
- Danh sách bước chính theo thứ tự, gateway, và message flow giữa các pool.

Nêu rõ giả định đã đặt. Hỏi người dùng xác nhận hoặc chỉnh trước khi vẽ. Đây là
lần confirm thứ nhất — **không vẽ khi chưa chốt actor/lane.**

### Bước 3 — Vẽ preview trên canvas (SVG inline)
Sau khi user chốt cấu trúc, dựng file spec JSON (đúng `references/spec-schema.md`)
và sinh **SVG preview** để hiển thị ngay trong khung chat:

```bash
cd <skill-dir>
python3 scripts/build_bpmn.py <work>/spec.json <work>/preview.svg --format svg
```

`<work>` là một thư mục tạm ghi được. Hiển thị SVG cho người dùng xem bố cục. Nếu
khung chat không hiện được SVG thì render sang PNG:
```bash
python3 -c "import cairosvg; cairosvg.svg2png(url='<work>/preview.svg', write_to='<work>/preview.png', output_width=1100)"
```
Nếu chưa có `cairosvg`, hỏi người dùng trước khi cài (`pip install cairosvg`), hoặc
đưa thẳng file SVG để họ mở bằng trình duyệt.

Chọn SVG-preview-trước-rồi-mới-xuất-file vì nó cho vòng phản hồi nhanh nhất:
người dùng thấy tức thì trong chat, sửa nhanh, không phải mở app ngoài. Chỉ khi
họ ưng bố cục mới sinh XML nặng.

Giải thích ngắn gọn sơ đồ, chỉ ra pool/lane/gateway, rồi làm tiếp Bước 4 trong
cùng lượt trả lời.

### Bước 4 — Rà lỗ hổng nghiệp vụ & tư vấn (bắt buộc, user confirm lần 2)
Đọc `references/gap-review.md`, đi lại từng nhánh của sơ đồ vừa sinh và tìm chỗ
quy trình có thể treo, dừng sớm hoặc bỏ sót trường hợp. Báo cho người dùng ngay
dưới preview: chỗ nào, tình huống nào, đề xuất sửa và câu cần hỏi stakeholder.
Không tìm thấy thì nói là chưa thấy, không kê cho đủ.

Sau đó **hỏi xác nhận lần 2**: "Bạn muốn sửa mục nào, hay giữ nguyên và xuất
file?" Người dùng chọn mục nào thì sửa spec, sinh lại preview và rà lại những
nhánh vừa đổi. Người dùng quyết định giữ nguyên thì xuất file, không nhắc lại.

### Bước 5 — Xuất file với tùy chọn (sau khi user xác nhận)
Khi người dùng đồng ý với preview, hỏi các **tùy chọn xuất** (nếu họ chưa nói rõ):

1. **Định dạng**: mặc định xuất **đồng thời `.bpmn` + `.drawio` + `.svg` + `.review.html`** (để người dùng mở sửa ngay trên `draw.io` hoặc `demo.bpmn.io`/Camunda Modeler, và nhúng `.svg` nền trắng vào tài liệu/Google Sheets), trừ khi người dùng chỉ định chỉ xuất 1 định dạng.
2. **Chuẩn XML**: OMG chuẩn hay Camunda 8 (thêm namespace Zeebe, chưa gồm cấu hình để deploy).
   → Mặc định hỏi lúc xuất; nếu người dùng không quan tâm, chọn OMG.
3. **Hướng sơ đồ**: ngang (mặc định) / dọc.
4. **Ngôn ngữ label**: giữ tiếng Việt / dịch sang tiếng Anh.
5. **Message flow giữa pool**: có sinh / bỏ qua.

Sinh đủ bộ file bằng **1 lệnh chuẩn `scripts/ve-bpmn.py`** (mặc định xuất đồng bộ `.bpmn`, `.drawio`, `.svg`, `.review.html` và `.png` qua `draw.io.app`, tự kiểm luật + bố cục):
```bash
python3 scripts/ve-bpmn.py --mau > <work>/<ten>.spec.json      # lấy khuôn JSON nếu cần
python3 scripts/ve-bpmn.py <work>/<ten>.spec.json --check-only  # kiểm nhanh
python3 scripts/ve-bpmn.py <work>/<ten>.spec.json               # xuất đủ bộ file
```
Nếu cần thêm tùy chọn (`--flavor camunda`, `--orientation vertical`, `--no-message-flows`, `--download-xsd`) truyền thẳng cho `scripts/ve-bpmn.py`.
Nếu người dùng chọn dịch ngôn ngữ, cập nhật các trường `name` trong spec trước
khi sinh (dịch trong spec, không hard-code trong script).

**Bắt buộc:** xác nhận dòng kết quả `KIỂM: đạt (errors=0, ..., layout=0)` từ `scripts/ve-bpmn.py`.
Kiểm XSD (`--download-xsd`) cần `lxml` (hỏi người dùng trước khi cài) và mạng để tải bộ XSD lần đầu.
Nếu `errors` lớn hơn 0 hoặc `xsd=invalid`, sửa spec rồi sinh lại.
Nếu ghi `xsd=skipped`, nói rõ với người dùng là chưa kiểm XSD, không được khẳng định
file đã đúng chuẩn OMG.
Rồi giao file cho người dùng (dùng `present_files` nếu có). Nhắc họ mở `.bpmn` bằng
https://demo.bpmn.io hoặc Camunda Modeler, và mở `.drawio` bằng draw.io.

Khi giao file, nhắc một câu ngắn rằng BPMN khó và đây là bản nháp cần rà lại. Nếu
người dùng thấy skill làm sai, mời họ góp ý tại
https://github.com/phucnt-bazone-vietnam/bpmn-process-modeler/issues (không gửi
kèm dữ liệu mật).

Nếu còn lỗ hổng nghiêm trọng người dùng chưa xử lý, ghi một dòng liệt kê chúng
khi giao file, để họ mang đi hỏi stakeholder.

## Khi người dùng đưa sơ đồ có sẵn để review
Nếu người dùng gửi file `.bpmn`, ảnh hoặc spec và nhờ rà soát, không cần đi lại
từ Bước 1:
1. Có file `.bpmn` thì chạy `scripts/review_bpmn.py` để kiểm chuẩn và bố cục. Chỉ
   có ảnh thì nói rõ là chưa kiểm được XSD và luật BPMN.
2. Rà lỗ hổng nghiệp vụ theo `references/gap-review.md`.
3. Hỏi người dùng muốn sửa mục nào trước khi đổi sơ đồ.

## Quy tắc chất lượng (áp dụng xuyên suốt)
- Mọi phần tử đều có **label**. Task = *đối tượng + động từ*; Event = *đối tượng
  + động từ quá khứ*; XOR gateway = *câu hỏi*.
- **Sequence flow** chỉ trong một pool; **message flow** mới được cắt ngang pool.
- Split gateway ghép với join gateway **cùng loại** (đối xứng).
- Tách pool khi các bên chạy process riêng hoặc khác tần suất.
- **Text không được đè lên ký hiệu.** Đường nối hạn chế đè lên nhau và không đi
  xuyên qua ký hiệu. Sau khi sinh file, nếu `review_bpmn.py` báo `layout` lớn hơn 0
  thì đổi thứ tự node hoặc lane rồi sinh lại; nếu vẫn còn, báo cho người dùng biết.
- Tránh flow cắt nhau; task cùng kích thước.
Chi tiết ở `references/modeling-guide.md`.

## Tài nguyên
- `scripts/review_bpmn.py`: kiểm XSD và luật BPMN 2.0, sinh trang HTML xem sơ đồ.
- `scripts/build_bpmn.py` — sinh BPMN 2.0 XML + DI (layout tự động), hỗ trợ
  `--flavor omg|camunda`, `--orientation`, `--format bpmn|drawio|svg`,
  `--no-message-flows`.
- `references/spec-schema.md` — hợp đồng JSON spec đầu vào của script.
- `references/modeling-guide.md` — nguyên tắc pool/lane, naming, pattern & style
  theo Camunda.
- `references/gap-review.md`: danh sách kiểm lỗ hổng nghiệp vụ và cách tư vấn.

## Ví dụ kích hoạt
- "Vẽ giúp mình quy trình xử lý đơn hàng có bộ phận kho và kế toán" → hỏi làm rõ
  actor → chốt 1 pool 2 lane (kho, kế toán) → preview → rà lỗ hổng → xuất .bpmn.
- "Model luồng phê duyệt nghỉ phép, nhân viên gửi, quản lý duyệt" → 2 vai trò
  cùng công ty → 1 pool 2 lane, hoặc 2 pool nếu có hệ thống HR riêng → preview.
- "Xuất cái sơ đồ vừa vẽ ra file draw.io hướng dọc" → chạy lại với
  `--format drawio --orientation vertical`.
