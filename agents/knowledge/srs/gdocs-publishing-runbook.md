> **Loại: tham khảo (Runbook).**
> Nguồn: Đúc kết thực chiến khi cập nhật tài liệu SRS/UC lên Google Docs qua CLI `gdocs` (19/11/2026).

# Chuẩn cập nhật tài liệu phân tích (SRS / UC) lên Google Docs bằng `gdocs`

> **Công cụ đóng gói sẵn (ƯU TIÊN DÙNG NGAY):** `python3 ~/Documents/agent-base/scripts/gdoc-tool.py` (tự nạp & auto-refresh token từ `plugin_data/gdrive/token.json`, hỗ trợ `docs.google.com` URL hoặc ID):
> - `inspect <DOC_URL_OR_ID> [-q "<lọc>"]`: liệt kê Heading và `inlineObjectId` (`kix.*`) của từng ảnh kèm caption.
> - `read-section <DOC_URL_OR_ID> -q "<tiêu đề>"`: đọc nhanh nội dung & ảnh của 1 phân mục mà không dump toàn bộ file.
> - `replace-image <DOC_URL_OR_ID> --image-id <kix.*> --file <PNG>`: thay ảnh mockup trực tiếp trên Google Doc không làm vỡ layout.

## 1. Kiểm tra trước khi ghi (Pre-flight — Style phụ thuộc vào tài liệu đích)
1. **Đọc đúng style & cấp Heading của chính tài liệu đích:** Font chữ, cỡ chữ, màu sắc, giãn dòng và kiểu bảng **không cố định một mẫu cứng** mà luôn phụ thuộc vào tài liệu Google Doc đang ghi lên. Không đoán cấp Heading từ `readonly pull` (vì `pull` có thể lệch 1 cấp Markdown so với Google Docs API). Luôn chạy `gdocs readonly structure` và `dump-body` trên một mục lân cận trong Doc đích để xác định chính xác:
   - Cấp `HEADING_3` / `HEADING_4` / `HEADING_5` thật.
   - `textStyle` thực tế của Doc đích: nếu Doc dùng Named Style mặc định (`textStyle: {}`) thì **không dùng `set-default-style`** để kế thừa nguyên bản; nếu Doc dùng font/cỡ chữ riêng (vd `Times New Roman 12pt`, `Arial`...) thì áp dụng khớp đúng font/cỡ chữ đó cho phần mới chèn (không tự ý ép `Roboto` hay font khác).
   - `tableCellStyle` thực tế của Doc đích (viền, màu nền header, căn lề, in đậm tiêu đề) để bảng mới hòa nhập đồng nhất với các bảng sẵn có.
2. **Bảo vệ comment và ảnh cũ:** Kiểm tra `list-comments` trước khi sửa; dùng `mutate batch --after "<Heading A>" --before "<Heading B>" --tab <TAB_ID>` để thay phẫu thuật đúng phân mục cần sửa, không dùng `--replace-all` trên Doc dùng chung.

## 2. Quy tắc soạn `mutate batch` sạch style
1. **Không dùng `rich-text` cho đoạn văn thường khi chèn sau Heading:** `rich-text` không đặt `namedStyleType: "NORMAL_TEXT"`, dễ kế thừa `HEADING_*` của tiêu đề phía trên và đẩy nội dung vào Mục lục. Dùng `append` (tự gán `NORMAL_TEXT`).
2. **Hậu kiểm bắt buộc sau `mutate batch` có `insert-table`:**
   - Chạy `dump-body` kiểm tra vùng vừa cập nhật.
   - Đặt `bold: false` cho toàn bộ dòng dữ liệu `rows[1:]` của các bảng mới chèn (vì Google Docs kế thừa `bold: true` nếu đoạn ngay trước bảng in đậm), chỉ giữ `rows[0]` in đậm.
   - Đặt `namedStyleType: "NORMAL_TEXT"` cho mọi đoạn `\n` đệm trước bảng bị kế thừa `HEADING_*`.

## 3. Quy tắc tách ảnh Mockup & chèn ảnh bằng `insert-image-from-file`
1. **Mỗi màn hình mockup = 1 ảnh rời:** Không chèn 1 ảnh ghép lưới nhiều màn hình (chữ nhỏ, khó đọc). Khi xuất từ `.drawio`, giữ kích thước ảnh tổng dưới 4000px mỗi chiều (tránh `tile memory limits exceeded`; lưu ý draw.io v27.0.2+ đánh số trang `-p` bắt đầu từ `1`), sau đó cắt riêng từng màn hình và chèn kèm chú thích riêng (`Hình x.y.za`, `b`, ...).
2. **Tránh lỗi CLI & quota:** Không truyền `--alt-title` / `--alt-description` nếu Doc trả lỗi `suggestion mode is not available`. Khi chèn nhiều ảnh liên tiếp (> 5 ảnh), luôn bọc vòng lặp retry để xử lý `403 RATE_LIMIT_EXCEEDED` của Drive API.

## 4. Chuẩn văn phong BA & Đặc tả API mẫu trên Google Docs
1. **User Story & Business Rules:** Thuần ngôn ngữ nghiệp vụ và giao diện; A/C dạng danh sách đánh số `1. 2. 3.` dưới dòng `Tiêu chí chấp nhận (A/C):` in đậm; BR viết thành câu quy tắc hoàn chỉnh. Lược bỏ dòng `Tham chiếu kỹ thuật`, tên class/hàm nội bộ, ngày sửa dev và thẻ `[CHỜ CHỐT]`/`[CHƯA LÀM]`.
2. **Đặc tả API mẫu (chuẩn Open Platform):** Trình bày đồng nhất cho từng API gồm: (a) Thông tin giao diện (`Test address`, `Official address`, `Method`, `Data type`, `Response type`); (b) Bảng tham số 5 cột (`Tên trường | Kiểu dữ liệu | Bắt buộc | Ví dụ | Mô tả`) cho Headers, Request/Service parameter và Response/data; (c) Khối `Request example` & `Response example` xuống dòng rõ ràng, thụt lề JSON 2 dấu cách, font monospace (`Courier New` 9.5pt, nền `#f8f9fa`), không dồn thành 1 dòng.

## 5. Quy chuẩn nhúng ERD và Bảng dữ liệu chi tiết trên Google Docs
1. **Sơ đồ ERD bắt buộc dạng hình vuông (tỷ lệ 1:1):** 
   - Không xuất ảnh ERD trải dài theo chiều ngang. Thiết kế spec JSON chia thành 2 cột cân xứng để tạo ảnh tỷ lệ 1:1 (~1700x1700px).
   - Kích thước nhúng lên tài liệu: `width: 420pt, height: 420pt` căn giữa trang tính, chống tràn lề và không bị che khuất viền tài liệu.
2. **Bảng giải thích trường dữ liệu chuẩn 6 cột:**
   - Dưới sơ đồ ERD bắt buộc có bảng giải thích cấu trúc các bảng theo đúng 6 cột: `No | Cột / Field | Kiểu dữ liệu | Giải thích | Dùng làm gì | Ghi chú / Index`.
   - Header bảng: Nền Navy (`#0F4761`), chữ trắng in đậm (`bold: true`).
   - Nội dung bảng (`rows[1:]`): Chữ thường (`bold: false`), font chữ đồng bộ với tài liệu (`Times New Roman` hoặc font mặc định của doc).

## 6. Quy chuẩn trình bày Business Rules (BR)
1. **Cấu trúc mỗi quy tắc:** Trình bày trên một đoạn duy nhất có dấu chấm tròn (`bullet: True`):
   `• BRxx - [Tên quy tắc]: [Nội dung quy tắc súc tích hoàn chỉnh]`
2. **Đồng nhất thuộc tính in đậm (100% Bold):** Toàn bộ các quy tắc trong mục Business Rules phải được áp dụng `bold: true` đồng bộ từ đầu đến cuối danh sách. Tuyệt đối không để mục in đậm mục chữ thường gây lôm côm.
3. **Không chèn Markdown thô qua API:** Cấm truyền chuỗi `##`, `*`, `|---|---|` vào `insertText`. Luôn dùng API native của Google Docs (`updateParagraphStyle`, `updateTextStyle`, `insertTable`, `insertInlineImage`) để đảm bảo thẩm mỹ và màu sắc chuẩn nhận diện tài liệu.

## 7. Cơ chế xử lý Token Google Drive / Docs API trên macOS (Python)
1. **Đường dẫn token:** `/Users/ducnvh/.gemini/antigravity/plugin_data/gdrive/token.json` với cấu trúc `data['token']['access_token']`.
2. **Làm mới token tự động:** Khi gặp lỗi HTTP 401 Unauthorized, gọi lệnh `/Users/ducnvh/.gemini/config/plugins/gdrive/skills/gdrive/scripts/gdrive readonly ls --max 1` để plugin tự động refresh token mới có hạn 1 giờ.
3. **Bỏ qua xác thực SSL cục bộ:** Trên macOS với script Python độc lập, luôn khởi tạo `ssl._create_unverified_context()` khi mở URL qua `urllib.request.urlopen`.

