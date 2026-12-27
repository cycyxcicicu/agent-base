# Quy chuẩn điền đặc tả & kiểm thử lên Google Sheets (`workflow_wbs`)

Tài liệu thực chiến dùng chung cho mọi agent khi đồng bộ tài liệu của một tính năng/task (cấp 4 trên `WBS`) từ workspace lên file Google Sheets dùng chung `workflow_wbs`.

---

## 1. 5 Tab cần đồng bộ cho mỗi Use-Case / Cụm User Story

1. **`WBS`**: Điền tên tab đặc tả (`Use-CaseNN-<mã Cấp 4>`) vào cột `User-Story / Use-Case` của các dòng Cấp 4–5 liên quan và ghi chú trạng thái ngắn.
2. **`Use-CaseNN-<mã Cấp 4>`**: Nhân bản (`Duplicate`) từ tab mẫu `Use-Case-<usecase_id>` — giữ nguyên thứ tự 11 mục chuẩn + tiểu mục `3b`.
3. **`TDD-TestScenario-<mã Cấp 4>`**: Nhân bản từ `TDD-TestScenario`, mở rộng đủ các nhóm La Mã (`I..VI+`), khớp 1-1 `Test Case ID`.
4. **`TDD_TestCases-<mã Cấp 4>`**: Nhân bản từ `TDD_TestCases`, đủ 11 cột; Nhóm `III (Unit Test)` cột `Name` ghi tên `ClassName.methodName()` thật.
5. **`Function_RTM`**: **Chỉ điền 2 cột thuộc nhóm `Coding`** (`PS Reference` và `Code Reference`) cho đúng các dòng Cấp 4–5 của task mình; tuyệt đối không chạm các cột của BA/QA (`BRD`, `SRS`, `UI`, `SS`, `Testing`).

---

## 2. Quy tắc giữ nguyên định dạng mẫu (Format, Màu sắc, Viền, Căn lề)

- **Không tạo sheet trắng tự kẻ:** Luôn `Duplicate` từ tab mẫu có sẵn màu nền tiêu đề, màu chữ, phông chữ (`Calibri`/`Arial`), cỡ chữ và viền bảng chuẩn.
- **Chèn thêm dòng an toàn:** Khi mở rộng bảng (thêm `3b`, mở rộng `8a`, tách từng trường `8b`, thêm nhóm `V–VI` ở `TDD-TestScenario`/`TDD_TestCases`):
  1. Thực hiện `insertDimension(..., inheritFromBefore: true)` theo thứ tự **từ dưới lên trên** để các vị trí phía trên không bị dịch sai.
  2. Dùng `copyPaste` với `PASTE_FORMAT` từ đúng **dòng tiêu đề mẫu** cho tiêu đề bảng mới, và từ **dòng dữ liệu mẫu** cho các dòng dữ liệu mới (giữ nguyên màu nền, màu chữ, in đậm, cỡ chữ).
  3. Bật `wrapStrategy: "WRAP"`, `verticalAlignment: "TOP"` và kẻ lại viền mảnh (`#D9D9D9`) qua `updateBorders`.
- **Xóa màu chữ hướng dẫn mẫu:** Các ô template thường có chữ màu xám/xanh ví dụ — sau khi ghi dữ liệu thật, rà trực quan để chắc không còn sót chữ hướng dẫn hay màu chữ sai.
- **Chống mất cột khi ghi qua vùng gộp ngang (`gsheets mutate batch`):** Nếu một hàng có ô gộp ngang (ví dụ `D:G`), mảng `data` bắt buộc đệm `""` cho các ô bị gộp (`E, F, G`) rồi mới đặt giá trị cột kế tiếp (`H`), tránh dữ liệu bị nuốt vào ô ẩn.

---

## 3. Quy tắc nội dung từng mục trên `Use-CaseNN-<mã>`

| Mục | Quy chuẩn bắt buộc | Lỗi hay mắc cần tránh |
|---|---|---|
| **1a. Mô tả UC** | Khớp `WBS`; tác nhân ghi đúng `Tên đầy đủ (VIẾT TẮT)` theo tab `Actors_Peronas`. | Viết sai viết tắt vai trò (vd `NV` thay cho `STF`). |
| **1b. Sơ đồ** | **Nhúng ảnh PNG trực tiếp vào ô** (`C..H`, cao `~380px`, nền trắng) qua `Chèn → Hình ảnh → Chèn hình ảnh trong ô`. | Gắn link Google Drive ngoài hoặc ghi tên file local `*.png`. |
| **3. Acceptance Criteria** | Bảng 2 cột thuần tiếng Việt nghiệp vụ (`Khi … thì …`), không lẫn tên cột DB/enum/HTTP. | Trộn mã lỗi `409`, tên hàm/cột DB vào mô tả AC. |
| **3b. Quy tắc nghiệp vụ chung** | Đặt bảng `3b` ngay dưới Mục `3` (`Mã BR \| Tên quy tắc \| Nội dung chi tiết \| Nơi thi hành`) làm **một nguồn sự thật** cho toàn bộ `BR-01..BR-xx`. | Rải lặp toàn văn BR ở nhiều nơi, thiếu cột `Nơi thi hành`. |
| **4 & 5. DoR / DoD** | Chỉ trỏ tới **tên tab & số mục** ngay trong `workflow_wbs` (vd `Mục 1b`, `Mục 7`, `Mục 8b`, `TDD_TestCases-...`). | Ghi tên file/đường dẫn local (`api-integration.md`, `doc/design/img/...`). |
| **6. User Story Map** | Chỉ liệt kê tính năng thật của Release 1 (MVP); cột `Release 2` để `—` nếu chưa làm ở đợt này. | Tự bịa kế hoạch Release 2 chưa được chốt. |
| **7. Dữ liệu / ERD** | Liệt kê đủ **tất cả bảng và tất cả cột** tham gia đọc/ghi (giải thích mục đích dùng trên FE/BE). | Chỉ ghi vài trường đại diện mà bỏ sót cột quan trọng. |
| **8a. Giao diện người dùng** | • Cột `B`: tên màn hình (1 dòng = 1 trạng thái/màn hình chính).<br>• Cột `C` (`Thành phần`): **100% tiếng Việt nghiệp vụ UI**.<br>• Cột `D` (`Business rules`): **chỉ ghi danh sách mã `BR-xx`** (vd `BR-01, BR-02`).<br>• Cột `E:H`: **nhúng trực tiếp ảnh mockup PNG vào ô** (cao `~300px`). | • Lọt từ kỹ thuật (`?highlight`, `DRAFT`, `SUBMITTED`, `version`, `score`, `409`, `badge`, `URL`) vào cột `C` hoặc `D`.<br>• Lặp lại giải thích BR dài dòng ở cột `D`. |
| **8b. Mô tả service (API)** | Tách **1 dòng = 1 trường** cho cả Request Param & Response Field (dùng dot-notation `items[].rounds[].files[].assetId` cho trường con) khớp 100% DTO BE thật + full `RESPONSE SAMPLE`. | Gộp nhiều trường (`page / size`, `keyword / status`) vào 1 dòng hoặc bỏ sót trường con. |

---

## 4. Cổng kiểm chứng trước khi báo xong

1. **Kiểm tra dữ liệu JSON (`--json`):** Đọc lại các vùng vừa ghi bằng `gsheets readonly read ... --json`, xác nhận `len(row)` đủ số cột (không bị nuốt vào ô gộp ẩn).
2. **Kiểm tra 0 tham chiếu local:** Tìm trong sheet không còn chuỗi `.md`, `doc/design/`, `engineering-knowledge/`, `=HYPERLINK` tới Drive phụ.
3. **Kiểm tra trực quan (`take_screenshot`):** Mở trình duyệt kiểm tra ảnh nhúng trong `1b` và `8a` hiển thị rõ nét, tiêu đề giữ đúng màu nền/màu chữ mẫu, không bị cắt chữ hay tràn viền.
4. **Kiểm tra đủ 100% mã `BR-xx` trên 2 sheet test:** Đọc lại `TDD-TestScenario` (cột `F`) và `TDD_TestCases` (cột `K`), bảo đảm 100% dòng kịch bản/test case đều gắn mã `BR-xx` khớp với bảng `3b` trên `Use-CaseNN`.
