---
id: Design:cong-ty-mau-srs-fdd-v3-actors-peronas
kind: Design
title: Sheet Actors_Peronas trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet Actors_Peronas srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet Actors_Peronas của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet Actors_Peronas

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Actors_Peronas phần 1/1
- Quy tắc thiết lập danh mục tác nhân và chân dung người dùng (Actors & Personas): Toàn bộ các tác nhân hệ thống (Actors) và nhân vật đại diện người dùng điển hình (Personas) trong tài liệu SRS/FDD phải được tập trung định nghĩa tại sheet `Actors_Peronas` để thống nhất tên gọi, vai trò và phạm vi trách nhiệm xuyên suốt dự án — (sheet Actors_Peronas, ô A1:AE9).
- Tiêu chuẩn cấu trúc hồ sơ Persona/Actor dạng khối thẻ ngang (Horizontal Profile Cards): Mỗi tác nhân hoặc chân dung người dùng được thiết kế thành một khối thẻ chuẩn hóa gồm 3 phần thông tin chính theo hàng:
  + Vùng hiển thị ảnh đại diện (`Avatar`) — (sheet Actors_Peronas, ô A2).
  + Tên định danh của vai trò hoặc nhân vật (`Name`) — (sheet Actors_Peronas, ô A4, C4, H4, M4, R4, W4, AB4).
  + Mô tả chi tiết vai trò và các đặc điểm hành vi (`Description`) — (sheet Actors_Peronas, ô A6, C6, H6, M6, R6, W6, AB6).
- Quy tắc phân nhóm đối tượng người dùng trong hệ thống: Tài liệu mẫu phân định rõ 2 nhóm đối tượng:
  + Nhóm vai trò quản trị và vận hành hệ thống (System & Operational Roles): `Admin` (quản trị viên), `Payment Manager` (quản lý thanh toán/giao dịch) — (sheet Actors_Peronas, ô C4, H4).
  + Nhóm phân cấp người dùng cuối theo gói dịch vụ (Tier-based End Users): `Basic User` (người dùng gói cơ bản), `Standard User` (người dùng gói tiêu chuẩn), `Free User ` (người dùng gói miễn phí) — (sheet Actors_Peronas, ô M4, R4, W4).
  + Nhóm nhân vật đại diện cụ thể (User Persona): Đặt tên cụ thể (`Cosmo Spencer`) đại diện cho một đối tượng người dùng cụ thể với mục tiêu, hoàn cảnh và hành vi điển hình — (sheet Actors_Peronas, ô AB4).
- Quy chuẩn định dạng văn bản mô tả chân dung (`Description`): Nội dung mô tả chuẩn gồm 2 phần: đoạn văn xuôi mô tả tổng quát bối cảnh/vai trò của persona, theo sau là danh sách các gạch đầu dòng ký tự chấm tròn (`•`) liệt kê cụ thể các đặc điểm, quyền hạn, nhiệm vụ hoặc mục tiêu cốt lõi của tác nhân — (sheet Actors_Peronas, ô C6, H6, M6, R6, W6, AB6).
- Quy trình hỗ trợ trực quan hóa bằng avatar mẫu: Sheet bố trí nhãn `Copy Avatar From Here →` tại ô A9 để hướng dẫn người soạn tài liệu lấy các hình ảnh biểu tượng/avatar mẫu có sẵn và sao chép vào ô `Avatar` tương ứng của từng Actor/Persona — (sheet Actors_Peronas, ô A9).

### hình của sheet Actors_Peronas (1-1)
- Quy tắc chuẩn hóa hồ sơ Persona: Đặc tả người dùng đại diện không được dừng lại ở tên vai trò tác nhân (Actor) đơn thuần mà bắt buộc phải mô tả đầy đủ 3 nhóm thông tin: Nhân khẩu học, Đặc tính/Tiểu sử nhận diện, và Bốn chiều tâm lý - trải nghiệm — (sheet Actors_Peronas, Hình 1-1).
- Tiêu chuẩn nhân khẩu học tối thiểu gồm 4 trường thông tin bắt buộc: Tên (`Name`), Tuổi (`Age`), Nghề nghiệp (`Work`), và Địa điểm (`Location`) — (sheet Actors_Peronas, Hình 1-1).
- Tiêu chuẩn phân tích tâm lý người dùng áp dụng mô hình ma trận 4 góc phần tư (2x2 Matrix) gồm: Động lực (`Motivations`), Mục tiêu (`Goals`), Khó khăn/Nỗi đau (`Frustrations`), và Mối quan tâm (`Interests`) làm căn cứ thiết kế tính năng và trải nghiệm người dùng (UX) — (sheet Actors_Peronas, Hình 1-1).
- Persona phải có câu trích dẫn tiêu biểu (`Quotes`) cùng các tính từ mô tả (`Adjectives`, `Descriptors`) nhằm giúp đội ngũ phát triển nắm bắt được tính cách, giọng điệu và góc nhìn của nhóm người dùng đích — (sheet Actors_Peronas, Hình 1-1).

## Biểu mẫu, cột, trường, ID

### sheet Actors_Peronas phần 1/1
Cấu trúc các trường thông tin trong biểu mẫu hồ sơ `Actors_Peronas`:

| Trường thông tin | Vị trí hàng | Kiểu ô / Loại dữ liệu | Ràng buộc / Validation | Ví dụ giá trị thực tế | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Avatar` | Hàng 2 (Cột C, H, M, R, W, AB) | Khối ô gộp nhúng hình ảnh (Image container) | Không có validation | Đối tượng đồ họa / ảnh đại diện | Hình ảnh trực quan hóa nhận diện vai trò / persona |
| `Name` | Hàng 4 (Cột C, H, M, R, W, AB) | Ô nhập văn bản (Text) | Không có dropdown | `Admin`, `Payment Manager`, `Basic User`, `Standard User`, `Free User `, `Cosmo Spencer` | Tên gọi chuẩn của vai trò hoặc chân dung người dùng |
| `Description` | Hàng 6 (Cột C, H, M, R, W, AB) | Ô nhập văn bản nhiều dòng (Multiline Text kèm bullets) | Không có validation | Đoạn văn mô tả tổng quan kèm 4 gạch đầu dòng bullet points | Mô tả chi tiết quyền hạn, trách nhiệm, hành vi, mục tiêu |
| `Copy Avatar From Here →` | Hàng 9 (Cột A) | Ô nhãn chỉ dẫn (Instruction Label) | Không có | `Copy Avatar From Here →` | Chỉ dẫn vị trí kho avatar mẫu để người dùng copy |

- **Bố cục khối cột**: Mỗi hồ sơ chiếm một khoảng 5 cột liên tiếp:
  + Khối 1: Cột C–G (C4: `Admin`, C6: Description)
  + Khối 2: Cột H–L (H4: `Payment Manager`, H6: Description)
  + Khối 3: Cột M–Q (M4: `Basic User`, M6: Description)
  + Khối 4: Cột R–V (R4: `Standard User`, R6: Description)
  + Khối 5: Cột W–AA (W4: `Free User `, W6: Description)
  + Khối 6: Cột AB–AE (AB4: `Cosmo Spencer`, AB6: Description)
- **ID**: Biểu mẫu không sử dụng trường mã định danh riêng biệt (như `ACT_001`, `PER_001`) mà sử dụng trực tiếp giá trị chuỗi văn bản tại trường `Name` làm khóa định danh đối tượng.
- **Dropdown / Validation**: Toàn bộ sheet không có cấu hình Data Validation hay danh sách dropdown.
- **Công thức**: Không có công thức tính toán Excel, toàn bộ là giá trị nhập văn bản hoặc đối tượng đồ họa.

### hình của sheet Actors_Peronas (1-1)
Bảng cấu trúc các trường trên biểu mẫu Persona Card:
| Tên trường / Nhãn | Kiểu hiển thị / Nhập liệu | Vị trí trên biểu mẫu | Ý nghĩa nghiệp vụ / Hướng dẫn điền |
| :--- | :--- | :--- | :--- |
| `Name` | Text input (dòng chấm chấm) | Phía trên bên phải Avatar | Họ tên đại diện cho nhóm người dùng mục tiêu |
| `Age` | Text / Number input (dòng chấm chấm) | Dưới trường `Name` | Độ tuổi hoặc khoảng độ tuổi tiêu biểu |
| `Work` | Text input (dòng chấm chấm) | Dưới trường `Age` | Nghề nghiệp, chức danh, lĩnh vực công tác |
| `Location` | Text input (dòng chấm chấm) | Dưới trường `Work` | Nơi sinh sống, môi trường làm việc, khu vực địa lý |
| `Bio` | Text Area (khung viền nét đứt) | Dưới phần nhân khẩu học, cạnh Avatar | Tóm tắt tiểu sử, câu chuyện cá nhân, bối cảnh sử dụng phần mềm |
| `Adjectives` | Text / Tag list (chữ xanh nhạt) | Góc dưới bên trái, dưới khung `Bio` | Các tính từ mô tả tính cách, thái độ của Persona |
| `Descriptors` | Text / Tag list (chữ xanh nhạt) | Đi kèm trường `Adjectives` | Từ khóa định danh vai trò hoặc phong cách của Persona |
| `Quotes` | Text / Quote (chữ xanh nhạt) | Dưới `Adjectives` / `Descriptors` | Câu nói cửa miệng phản ánh tư duy cốt lõi của người dùng |
| `Motivations` | Text Area / List (khung viền nét đứt) | Lưới 2x2: Hàng 1, Cột 1 | Động lực bên trong thôi thúc người dùng sử dụng hệ thống |
| `Goals` | Text Area / List (khung viền nét đứt) | Lưới 2x2: Hàng 1, Cột 2 | Kết quả kỳ vọng hoặc nhiệm vụ cần hoàn thành |
| `Frustrations` | Text Area / List (khung viền nét đứt) | Lưới 2x2: Hàng 2, Cột 1 | Điểm nghẽn, sự bất tiện, nỗi bức xúc hiện hữu cần loại bỏ |
| `Interests` | Text Area / List (khung viền nét đứt) | Lưới 2x2: Hàng 2, Cột 2 | Mối quan tâm, thói quen sinh hoạt và giải trí |

## Liên kết

### sheet Actors_Peronas phần 1/1
- **Liên kết với các sheet Use Case và User Story**: Tên các tác nhân định nghĩa tại hàng `Name` (`Admin`, `Payment Manager`, `Basic User`, `Standard User`, `Free User`, `Cosmo Spencer`) là giá trị tham chiếu bắt buộc cho các cột `Actor`, `User`, `Role` trong các sheet đặc tả Use Case, User Story, và Functional Requirements của tài liệu SRS_FDD.
- **Chỉ là khung mẫu (đã đối chiếu nguồn):** danh mục 6 tác nhân ở hàng 4 là khung để dự án điền chân dung người dùng thực tế; mô tả hiện có ở hàng 6 là văn bản giữ chỗ Lorem ipsum, chưa gắn với dịch vụ kỹ thuật cụ thể. Nguồn không nói sheet này nối với ma trận phân quyền hay sơ đồ swimlane (hai dòng liên kết từng ghi ở đây là suy diễn, đã bỏ).
- **Vị trí trong tài liệu SRS/FDD**: Sheet `Actors_Peronas` là thành phần trong mẫu tài liệu `SRS_FDD_Template-v3.0.xlsx` dùng để quản lý hồ sơ tác nhân và chân dung người dùng.

### hình của sheet Actors_Peronas (1-1)
- **Sheet `Actors_Peronas`**: Là hình ảnh mẫu biểu (Canvas Template) quy định chuẩn trình bày cho danh sách các Actor và hồ sơ Persona tương ứng trong sheet này.
- **Sheet `UseCases_UserStories`**: Các Persona này đóng vai trò là chủ thể ("As a [Persona]...") trong các User Stories và là tác nhân (Actors) kích hoạt các Use Case; các tính năng được xây dựng nhằm phục vụ trực tiếp `Goals` và xóa bỏ `Frustrations` của Persona.
- **Sheet `Functions_Services_Detail_Desig`**: Thiết kế màn hình giao diện (UI) và luồng xử lý chi tiết (Flow) phải hướng đến đối tượng sử dụng thực tế đã được mô tả thông qua các trường `Bio`, `Motivations`, `Frustrations`.

## Chỗ chưa rõ

### sheet Actors_Peronas phần 1/1
- **Chỗ không xem được hình**:
  + Sheet chứa `ảnh 1` theo thông số metadata của file trích xuất (`ảnh 1`), có thể là ảnh avatar mẫu hoặc thư viện icon cạnh ô A9 (`Copy Avatar From Here →`), nhưng file văn bản trích xuất `c036.md` không có tệp hình ảnh đính kèm nên không xem được hình ảnh cụ thể của `ảnh 1`.
- **Chỗ chưa kiểm chứng**:
  + **Lỗi chính tả tên sheet**: Tên sheet được đặt nguyên văn là `Actors_Peronas` (thiếu chữ "s" so với từ đúng chuẩn tiếng Anh là `Personas`). Chưa kiểm chứng đây là lỗi đánh máy của tác giả template hay có chủ đích riêng.
  + **Khoảng trắng thừa trong tên vai trò**: Giá trị tại ô W4 là `"Free User "` có một ký tự dấu cách (space) ở cuối chuỗi. Chưa kiểm chứng đây là do gõ thừa phím cách hay định dạng có chủ đích.
  + **Dữ liệu mô tả là văn bản giữ chỗ (Placeholder)**: Cả 6 ô mô tả `Description` (C6, H6, M6, R6, W6, AB6) đều chứa văn bản giữ chỗ Latinh (`Lorem ipsum...`), chưa có nội dung mô tả nghiệp vụ thực tế cho từng vai trò cụ thể.
  + **Đối tượng Cosmo Spencer**: Trong 6 đối tượng mẫu, 5 đối tượng đầu là vai trò chức năng/hệ thống tổng quát (`Admin`, `Payment Manager`, `Basic User`, `Standard User`, `Free User`), còn đối tượng thứ 6 là tên một người dùng hư cấu cụ thể (`Cosmo Spencer`). Chưa kiểm chứng đây là ví dụ minh họa cách viết Persona hay là một vai trò đặc biệt trong hệ thống mẫu.
  + **Phạm vi vùng bảng tính**: Metadata ghi nhận vùng bảng tính lên tới `A1:AE1003` với 26 ô gộp, nhưng dữ liệu thực tế chỉ xuất hiện từ hàng 1 đến hàng 9 (16 ô có giá trị), phần còn lại để trống làm không gian mở rộng thêm các Actor/Persona khác.

### hình của sheet Actors_Peronas (1-1)
- **Chỗ không xem được hình**: Không có. Hình `Actors_Peronas_01.png` đã được mở và đọc đầy đủ chi tiết.
- **Chỗ chưa kiểm chứng / Lưu ý về lỗi chính tả gốc**:
  - Tên sheet trong file Excel gốc viết là `Actors_Peronas` (thiếu ký tự `s` so với từ `Personas`).
  - Hình minh họa là khung biểu mẫu thiết kế trống (Design Canvas Template), không chứa dữ liệu cụ thể của một dự án hay người dùng thật nào.
