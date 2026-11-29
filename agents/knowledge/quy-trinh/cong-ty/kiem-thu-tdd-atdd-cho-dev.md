---
id: Design:cong-ty-kiem-thu-tdd-atdd
kind: Design
title: Quy trình kiểm thử phần mềm TDD và ATDD cho Dev (slide công ty)
owner_role: qa
keywords: quy trình kiểm thử happy path happy case business flow testlink mantis keyword mã task failed blocked severity full happy path mock data tdd atdd
summary: Quy trình 7 bước từ nhận task đến đóng lỗi, phân biệt Business flow, Happy path, Happy case, cách dùng TestLink và Mantis, mức nghiêm trọng của lỗi, mẫu Full Happy Path kèm mock data.
version: 1
relations:
  - type: related_to
    target: Design:story-ac-test-cau-noi
  - type: related_to
    target: Design:istqb-test-engineering-playbook
  - type: related_to
    target: Design:chuan-form-happy-path-va-test-plan-excel
---

# Quy trình kiểm thử phần mềm TDD và ATDD cho Dev (slide công ty)

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/S07/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: quy-trinh-kiem-thu-phan-mem.pptx

## 1. Quy tắc, quy trình, tiêu chuẩn

### quy-trinh-kiem-thu-phan-mem.pptx slide 1-8
- Quy trình kiểm thử 7 bước từ nhận task đến đóng lỗi — "1 Nhận task, đọc đặc tả; 2 Xác định happy path, viết happy case; 3 Code; 4 Chạy happy case trên môi trường dev; 5 Ghi kết quả và ghi lỗi; 6 Test đầy đủ: luồng chính · giá trị biên · dữ liệu sai · tích hợp · hồi quy; 7 Fix → ghi rõ bản fix nằm ở đâu → retest → đóng lỗi" — (slide 4)
- Phân công trách nhiệm theo vai trò: Đọc đặc tả do BA > QA > dev phụ trách; Xác định happy path/viết happy case do Người làm feature phụ trách, QA rà lại; Lập trình và chạy happy case trên môi trường dev do Dev phụ trách; Ghi lỗi do Người phát hiện phụ trách; Test đầy đủ do QA phụ trách; Fix lỗi và ghi rõ thông tin bản build do Dev phụ trách; Retest và đóng lỗi do QA phụ trách — "Các bước theo vai trò" — (slide 5)
- Quy tắc cập nhật ma trận truy vết yêu cầu (RTM) khi đóng lỗi — "Retest và đóng lỗi / QA / Mantis + TestLink + Cập nhật RTM" — (slide 5)
- Quy tắc ghi rõ thông tin bản build khi sửa lỗi — "Fix lỗi và ghi rõ thông tin bản build / Dev / Mantis" — (slide 5)
- Trình tự chuyển hóa từ đặc tả sang test case: Business flow (đủ mọi nhánh) → Happy path (chọn 1 nhánh) → Happy case (viết thành kịch bản) → Bộ case đầy đủ (phủ các nhánh còn lại) — "Từ đặc tả đến một test case chạy được" — (slide 7)
- Tiêu chuẩn ưu tiên thực thi Happy case trước: Happy path là luồng chính; happy path hỏng thì phần lớn các test case còn lại không chạy được; happy case gãy làm cả nhóm test case phụ thuộc phải dừng — "Vì sao happy case cần chạy trước?" — (slide 7)
- Nguyên lý chi phí phát hiện lỗi: Sửa lỗi khi đang lập trình (Code) tối ưu thời gian và chi phí hơn; lỗi phát hiện càng muộn càng đắt — "Cùng một lỗi, phát hiện càng muộn càng đắt - vì càng muộn thì càng nhiều thứ đã xây chồng lên nó: code đã viết, case khác đã dựa vào, dữ liệu thật đã sinh ra, khách hàng đã nhìn thấy." — (slide 7)
- Quy tắc phân định cấp độ kịch bản kiểm thử: có rẽ nhánh ("nếu... thì...") là Business flow; đi một hướng thẳng không nhánh là Happy path; có điều kiện, dữ liệu, số bước, kết quả mong đợi là Happy case — "Cách kiểm tra bạn đang ở mức nào" — (slide 8)

### quy-trinh-kiem-thu-phan-mem.pptx slide 9-16
- Quy tắc phân tầng kiểm thử theo mô hình chữ V: Dev phụ trách Unit test/Function test (căn cứ Detail Design Solution) và Integration test (căn cứ Component Design); kiểm thử bảo mật và hiệu năng căn cứ SRS — "Mô hình chữ V: test case ở tầng nào? / Dev cần viết test case cho những loại kiểm thử nào?" — (slide 9)
- Phân định trách nhiệm giữa QA và Dev: Hộp đen do QA phụ trách ("Đã làm đúng yêu cầu chưa?"), Hộp trắng do Dev phụ trách ("Có làm gì ngoài yêu cầu không?") — "Kiểm thử hộp đen - hộp trắng" — (slide 12)
- Đo lường độ bao phủ: Hộp đen đo bằng số nhánh nghiệp vụ bao phủ; Hộp trắng đo bằng Coverage (% số nhánh trong code đã chạy qua) — (slide 12)
- 4 điều kiện tiên quyết của Happy path: (1) Dữ liệu luôn hợp lệ, (2) Người dùng luôn đủ quyền, (3) Hệ thống luôn ổn định, (4) Người dùng không đổi ý — "Điều kiện tiên quyết để có một happy path" — (slide 11)
- 5 yếu tố cấu thành Business flow: (1) Điểm bắt đầu, (2) Hành động, (3) Điểm quyết định, (4) Nhánh, (5) Điểm kết thúc — "5 yếu tố cấu thành Business flow" — (slide 10)
- Áp dụng 4 kỹ thuật hộp đen ISTQB để phủ các nhánh sau Happy path: Phân vùng tương đương (Equivalence Partitioning), Phân tích giá trị biên (Boundary Value Analysis), Bảng quyết định (Decision Table), Chuyển trạng thái (State Transition) — "Sau happy path thì viết tiếp case gì?" — (slide 13)
- 4 thành phần bắt buộc của một Happy case: Điều kiện, Dữ liệu test, Các bước thực hiện, Kết quả mong đợi — "Thành phần cơ bản của một happy case" — (slide 14)
- 5 tiêu chuẩn vàng khi viết test case: (1) Một bước - một hành động (không gom nhiều thao tác vào một bước); (2) Ghi rõ đối tượng và dữ liệu cụ thể (không ghi chung chung "nhập thông tin"); (3) Tránh viết câu nghi vấn (viết câu khẳng định kết quả); (4) Kết quả quan sát được (mô tả chính xác những gì nhìn thấy trên màn hình); (5) Chỉ có duy nhất một kết quả mong đợi (không dùng "hoặc") — "Quy tắc viết test case" — (slide 15)
- Tiêu chuẩn an toàn thông tin khi xử lý lỗi đăng nhập: Không tiết lộ email có tồn tại hay không, trả về thông báo lỗi giống nhau, mã HTTP giống nhau và thời gian phản hồi chênh lệch không đáng kể (< 300ms) — (slide 13, slide 16: TC_ACC-199)
- Tiêu chuẩn kiểm thử an toàn XSS: Chuỗi thử không kích hoạt alert script và nếu hiển thị lại trên giao diện phải ở dạng text thuần, không được thực thi — (slide 16: TC_ACC-200)

### quy-trinh-kiem-thu-phan-mem.pptx slide 17-24
- Quy tắc phân định công cụ: TestLink quản lý test case và kết quả thực thi; Mantis quản lý lỗi và vòng đời lỗi — "TestLink & Mantis" — (slide 17)
- Quy trình 6 bước cơ bản trên TestLink: (1) Tạo Test Suite, (2) Tạo Test Case + Steps và bắt buộc gắn Keyword = mã task, (3) Đưa case vào Build, (4) Phân công kiểm thử, (5) Execute chạy và chấm trạng thái, (6) Ghi Notes khi Failed/Blocked — "TestLink - các bước cơ bản" — (slide 18)
- Quy tắc gán Keyword truy vết: Bắt buộc gắn Keyword = mã task ngay khi tạo Test Case để phục vụ xuất báo cáo theo task — "⚠️ gắn Keyword = mã task ngay tại đây" — (slide 18, 22)
- Tiêu chuẩn phân biệt Failed vs Blocked: Failed khi lỗi nằm trong phạm vi test case đang kiểm thử; Blocked khi test case không kiểm thử được do yếu tố bên ngoài chặn — "Phân biệt Failed và Blocked" — (slide 19)
- Tiêu chuẩn ghi nhận Notes khi test không đạt: Khi kết quả là Failed hoặc Blocked, bắt buộc phải điền ô Notes (Failed phải ghi mã bug; Blocked phải ghi rõ đang chờ gì) để lưu bối cảnh và bằng chứng kiểm thử — "Nếu kết quả là Failed / Blocked thì bắt buộc phải điền Notes..." — (slide 19, 20)
- Tiêu chuẩn phân loại mức độ nghiêm trọng của lỗi (Severity):
  - Crash: Không có cách nào thay thế — hệ thống sập/treo/mất dữ liệu/chức năng chính tê liệt — (slide 21)
  - Major: Có cách làm thay nhưng rất bất tiện — sai nghiệp vụ chức năng chính — (slide 21)
  - Mid: Có cách làm thay dễ dàng — chức năng phụ sai hoặc ca hiếm — (slide 21)
  - Minor: Không cản trở — lỗi chính tả/giao diện/hiển thị — (slide 21)
- Quy chuẩn cấu trúc báo cáo kiểm thử: Báo cáo theo task lấy qua lọc Keyword; Báo cáo theo tuần lấy qua General Test Plan Metrics (Build đặt tên theo cú pháp `S03-W2`); Báo cáo theo sprint lấy qua Query Metrics (mỗi Test Plan tương ứng một Sprint) — "Test Reports" — (slide 22)
- Quy trình đồng bộ lỗi từ TestLink sang Mantis: Tạo bug trực tiếp từ bảng Latest execution của Test Case bị Failed bằng nút Create Issue → Lưu link liên kết ngược — (slide 23)
- 4 quy tắc vàng về vòng đời bug trên Mantis:
  1. Mỗi bug trên Mantis phải liên kết với 1 test-case cụ thể bị false — (slide 24)
  2. Các bug thuộc cùng 1 test-case thì chỉ reopen, không được tạo bug mới — (slide 24)
  3. Quyền đóng lỗi: Chỉ QA mới close bugs — (slide 24)
  4. Trách nhiệm của Dev: Dev chỉ resolve bug, không được tự ý close bug — (slide 24)

### quy-trinh-kiem-thu-phan-mem.pptx slide 25-32
- Tiêu chuẩn mô tả lỗi trên Mantis: Summary phải nêu rõ "Làm gì? → xảy ra gì?"; Description ghi rõ "Kết quả mong đợi và Kết quả thực tế"; Steps to Reproduce phải kèm dữ liệu test; đính kèm ảnh/video qua Add Note — (slide 25)
- 3 nguyên lý cốt lõi của kiểm thử thủ công và công cụ: (1) Happy path thông thì mọi thứ khác mới test được; (2) Flow → Path → Case, viết một lần dùng lại nhiều lần; (3) Case ở TestLink, lỗi ở Mantis, nối nhau bằng mã — "Tổng kết Manual Testing & Test Tools" — (slide 27)
- 2 nguyên tắc vàng khi phát triển và kiểm thử hệ thống AI:
  1. *Keep Human in Loop*: Bắt buộc yêu cầu người dùng xác nhận tại các điểm chốt (xác nhận loại nội dung, submit form, xác nhận kịch bản) — (slide 29, 30)
  2. *Tự kiểm tra (AI-evaluates-AI)*: Các tác vụ do AI sinh ra phải được một AI khác kiểm tra/đánh giá (chấm điểm, chọn bản tốt nhất giữa các kịch bản) trước khi báo cho người dùng — (slide 29, 31)
- Tiêu chuẩn Definition of Ready (DoR) cho bài toán AI: Chỉ bắt đầu code khi đã đủ 4 yếu tố: UI/UX Design (wireframe), Technical Docs (API các Node), Prompt Engineering (System Prompt đã test nghiệm thu) và Dependencies (LLM & AgentStates sẵn sàng) — (slide 30: DoR)
- Tiêu chuẩn Definition of Done (DoD): User story chỉ xong khi đạt cả 5 tiêu chí: Code Quality (Review không còn lỗi Critical/Major), Testing (vượt Unit Test từng Node & Integration Test 4 transactions), Acceptance (QA/PO sign-off Staging), Performance (< 5s phản hồi cho phân loại), Documentation (cập nhật API & vận hành) — (slide 30: DoD)
- Cơ chế chịu lỗi và phục hồi của Agent (Error Handling & Resiliency):
  - LLM parse fail: Fallback thông báo thân thiện + retry 1 lần — (slide 30 Use Case)
  - Network error: Retry 3 lần kèm thuật toán backoff — (slide 30 Use Case)
  - Session timeout (>5 phút): Tự khôi phục trạng thái từ memory, tiếp tục chạy từ `current_step` — (slide 30 Use Case)
  - Chống spam loop: Nếu vòng lặp hội thoại >10 turn thì ngắt luồng và báo liên hệ support — (slide 30 Use Case)
- Quy tắc điều phối Multi-Agent: Router Agent (RA) phân luồng câu hỏi; chat thông thường tự trả lời; tác vụ chuyên sâu chuyển giao cho Agent chuyên dụng (VCA tạo video, UGA hướng dẫn người dùng); kết quả trả về bọc trong JSON chuẩn gửi về FE — (slide 31: Service 1)
- Quy tắc phản hồi tự động đánh giá (Feedback loop): 1-3 sao tự động kích hoạt Dislike; 4-5 sao tự động kích hoạt Like; bấm Like tự động cho 5 sao nếu chưa có điểm; bấm Dislike tự động chọn 3 sao nếu chưa có điểm — (slide 31: s031_image28)

### quy-trinh-kiem-thu-phan-mem.pptx slide 33-36: Full Happy Path & Mock data
- Quy trình kiểm thử Full Happy Path của Agentic AI Orchestrator gồm 10 bước tuần tự: (1) Yêu cầu tạo content -> (2) Mô tả của user đủ tốt? -> (3) Custom form hỏi lại !!! -> (4) Viết Kịch bản 01 -> (5) chưa đủ tốt, yêu cầu làm lại! -> (6) Viết kịch bản 02 -> (7) Chấm điểm, chọn bản tốt nhất -> (8) form để xác nhận kịch bản -> (9) Tạo prompts (Image. Video) -> (10) Tạo prompts mới thay thế — `(slide 35)`.
- Tiêu chuẩn Mock Data cho kiểm thử Happy Path: Toàn bộ các trạng thái đầu vào, phản hồi form động, cổng phê duyệt và kết quả sinh prompt của Orchestrator phải được chuẩn hóa thành bộ dữ liệu JSON mock data đặt trong `tests/mock_data/` — `(slide 33, slide 35, s035_image39.png)`.
- Quy tắc cấu trúc dữ liệu Custom Form phục vụ thu thập yêu cầu người dùng: Form động phải bao gồm đầy đủ metadata (`id`, `title`, `description`, `user_id`, `session_id`, `orchestrator_id`, `current_step`, `next_step`), danh sách `fields` có kiểu (`type`), cờ bắt buộc (`required`), nhãn hiển thị (`label`), gợi ý (`placeholder`), danh sách lựa chọn (`options`) và giá trị người dùng nhập (`user_input`) — `(slide 33)`.
- Tiêu chuẩn đánh giá kịch bản tự động (Script Evaluation Criteria): Kịch bản được sinh ra phải đạt thang điểm chấm (`score`), có phân tích điểm mạnh (`strengths`), điểm yếu (`weaknesses`), đóng góp cải tiến (`eedback_for_improvement` [sic]), phiên bản (`version`) và cờ chọn bản tối ưu (`is_best_version`) — `(slide 34)`.
- Tiêu chuẩn cấu trúc nội dung một cảnh kịch bản (Scene specification): Mỗi phân cảnh (`scene`) bắt buộc phải xác định số thứ tự cảnh (`scene_number`), thời lượng tính bằng giây (`duration`), mô tả hình ảnh (`visual`), âm thanh/lời thoại (`audio`) và tông giọng cảm xúc (`tone`) — `(slide 34)`.
- Tiêu chuẩn cấu trúc cấu thành kịch bản video: Kịch bản phải có cấu trúc rõ ràng với đầy đủ ba phần Hook, Content và CTA — `(slide 34)`.
- Tiêu chuẩn kiểm thử độc lập các Node thực thi (Independent Worker Nodes Testing): Mỗi node xử lý nghiệp vụ (như `ChangePromptForIMGorVideo`, `DynamicFormGenerator`, `ScriptDrafting`, `FinalPublisher`) phải được kiểm thử tự động bất đồng bộ (`async`), nạp tài nguyên qua `_ensure_resources()`, nhận vào `state` và cập nhật các trường `current_step`, `next_step`, `last_output` — `(slide 35, s035_image42.png)`.
- Tiêu chuẩn lưu vết nhật ký kiểm thử (Execution Tracing & Logs): Nhật ký kiểm thử luồng Happy Path phải truy vết đầy đủ các sự kiện: khởi tạo các node, cấu hình bộ kiểm tra điểm nhớ (`checkpointer`), router thực thi theo mã định danh thông điệp (`message_id`), xác thực form, chuyển trạng thái logic nghiệp vụ, khôi phục ngữ cảnh bộ nhớ (`MemoryHandler` kết nối Qdrant/MongoDB) và nạp system prompt cho router — `(slide 35, s035_image40.png)`.

## 2. Biểu mẫu, cột, trường, ID

### quy-trinh-kiem-thu-phan-mem.pptx slide 1-8
- Bảng quy trình các bước từ nhận task đến đóng lỗi (slide 4):
  - Cột: `Bước`, `Nội dung`, `Ghi`
- Bảng các bước theo vai trò (slide 5):
  - Cột: `Bước`, `Phụ trách`, `Lưu`
- Bảng phân biệt cấp độ luồng và kịch bản (slide 8):
  - Cột: `Khái niệm`, `Ví dụ`
- Danh mục tài liệu/công cụ lưu trữ:
  - Tài liệu đặc tả và thiết kế: Solution design, FDD, SRS, Component Design, Detail Design Solution (slide 4, 5)
  - Bảng hỏi đáp yêu cầu: Q&A file/ sheet (slide 5)
  - Hệ thống quản lý kiểm thử TestLink: lưu Happy case, Unit test cases, mock/sample data, Test Scenario, script testing, Test report, kết quả chạy Happy case, kết quả test đầy đủ (slide 4, 5)
  - Hệ thống theo dõi lỗi Mantis: lưu Bugs trên tài liệu, lỗi phát hiện, thông tin bản build sửa lỗi, kết quả retest và đóng lỗi (slide 4, 5)
  - Ma trận truy vết: RTM (Requirements Traceability Matrix) (slide 5)

### quy-trinh-kiem-thu-phan-mem.pptx slide 9-16
- Bảng phân tầng kiểm thử (slide 9):
  - Cột: `Loại kiểm thử`, `Từng hàm/service/module...`, `Tài liệu căn cứ`
- Bảng so sánh kiểm thử Hộp đen - Hộp trắng (slide 12):
  - Cột: `Tiêu chí`, `Hộp đen (Blackbox)`, `Hộp trắng (White-box)`
- Bảng 4 kỹ thuật ISTQB & ví dụ đăng nhập (slide 13):
  - Bảng kỹ thuật: `Kỹ thuật`, `Ý tưởng`, `Áp dụng cho form đăng nhập`
  - Bảng ví dụ test case: `#`, `Loại`, `Test case`, `Kỹ thuật`
- Bảng thành phần cơ bản của test case (slide 14):
  - Cột: `Phần`, `Trả lời cho câu hỏi`, `Lưu ý`
- Bảng quy tắc viết test case (slide 15):
  - Cột: `✗` (Viết sai), `✓` (Viết đúng)
- Biểu mẫu Test Case trên giao diện TestLink (slide 16, ảnh s016):
  - Trường thông tin header: Mã test case và tên test case (`TC_ACC-<ID> : <Tên case> - Version <N>`)
  - Trường mô tả tổng quan: `Summary`
  - Trường điều kiện tiên quyết: `Preconditions` (bao gồm Điều kiện môi trường/trạng thái và Dữ liệu test)
  - Bảng kịch bản thực hiện (Steps):
    - Cột `Step actions` (Các bước thực hiện)
    - Cột `Expected Results` (Kết quả mong đợi)
    - Cột `Execution` (Loại thực thi: Manual)
  - Các ID test case cụ thể trong tài liệu:
    - `TC_ACC-197`: Đăng nhập thành công - Version 1
    - `TC_ACC-198`: Khoá tài khoản sau 5 lần nhập sai mật khẩu - Version 1
    - `TC_ACC-199`: Thông báo lỗi không được tiết lộ thông tin - Version 1
    - `TC_ACC-200`: Chặn tấn công XSS - Version 1

### quy-trinh-kiem-thu-phan-mem.pptx slide 17-24
- Bảng phân định công cụ (slide 17): `Hệ thống`, `Đường dẫn`, `Chức năng`, `Mục đích`
- Bảng quy trình TestLink (slide 18): `Bước`, `Thao tác / Đường đi`
- Bảng trạng thái thực thi test (slide 19): `Trạng thái`, `Định nghĩa`, `Yêu cầu Notes`
- Bảng thao tác lưu kết quả test (slide 20): `Icon`, `Ý nghĩa`
- Bảng phân loại mức độ nghiêm trọng (slide 21): `Mức độ`, `Mô tả`, `Mức độ cản trở`
- Bảng ánh xạ báo cáo kiểm thử (slide 22): `Báo cáo`, `Ánh xạ`, `Lấy ở đâu?`
- Biểu mẫu Excel "Báo cáo kiểm thử" (slide 22, s022_image18.png):
  - Các cột dữ liệu:
    - `STT`: Số thứ tự (ô nhập số nguyên: 1 đến 9)
    - `Mã Module`: Tên phân hệ kiểm thử (Canvas screen Functions, Text, Assistant, Image, Video, Voiceover, Sound Effects, Music, Luồng tạo Video)
    - `Pass`: Số lượng case đạt (ô nhập số)
    - `Fail`: Số lượng case lỗi (ô nhập số)
    - `Block`: Số lượng case bị chặn (ô nhập số)
    - `Not Run`: Số lượng case chưa chạy (ô nhập số)
    - `Tổng số test case`: Tổng số lượng case của module (ô số hoặc công thức tổng hàng ngang)
  - Các ô tổng hợp và tỷ lệ cuối bảng:
    - Dòng `Tổng`: Tổng Pass (47), Tổng Fail (27), Tổng Block (43), Tổng Not Run (328), Tổng số test case (510)
    - `Tỷ lệ kiểm thử`: 53.24 %
    - `Tỷ lệ Pass`: 33.81 %
- Biểu mẫu tích hợp lỗi TestLink - Mantis (slide 23):
  - Bảng `Latest execution`
  - Thao tác `Create Issue`
  - Bảng form `Create issue` và nút `Save`
- Các trạng thái bug Mantis (slide 24): `New`, `Feedback`, `Acknowledged`, `Confirmed`, `Assigned`, `Resolved`, `Closed`, `Reopen`

### quy-trinh-kiem-thu-phan-mem.pptx slide 25-32
- Bảng các trường thông tin Mantis (slide 25): `Trường`, `Ý nghĩa` (`Summary`, `Description`, `Steps to Reproduce`, `Severity`, `Priority`, `Add Note`)
- Bảng Use Case `Tạo kịch bản để xây dựng nội dung` (slide 30, s030_image23.png):
  - Các trường: `TT`, `Tên Use-Case`, `Mô tả`, `Tên tác nhân chính`, `Tên tác nhân phụ`, `Tiền điều kiện`, `Luồng chính (hoặc Sequence Diagram)`, `Luồng thay thế`, `Luồng ngoại lệ`, `Điều kiện sau khi hoàn thành`
- Bảng User Story `US_01` (slide 30, s030_image30.png):
  - Các trường: `User Story ID`, `Title`, `As a`, `I want to`, `So that`, `Story Points`
- Bảng User Story Map (slide 30, s030_image21.png):
  - Cột: `Hoạt động (Activity)`, `Nhận diện ý định`, `Thu thập chi tiết`, `Xác thực dữ liệu`, `Sinh kịch bản`
  - Hàng: `Nhiệm vụ (Tasks)`, `Phát hành (Release 1 - MVP)`, `Phát hành (Release 2)`
- Bảng AC / DoR / DoD (slide 30, s030_image22.png)
- Bảng đặc tả API `/chat/send` (slide 31, s031_image43.png):
  - Cột Request: `No`, `Param`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`
  - Cột Response: `No`, `Item New`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`
- Biểu mẫu Custom Form `Chat.CustomForm.RequiredFields.Title` (slide 32, s032_image41.png):
  - `Định dạng *` (Dropdown: Video ngắn)
  - `Phong cách *` (Dropdown: Cổ điển)
  - `Đối tượng *` (Input text: Người trung niên, yêu thích nhạc Trịnh)
  - `Nền tảng *` (Input text: Facebook, YouTube)
  - `Giọng điệu *` (Dropdown: Trung lập)
  - `Tư liệu` (Textarea: Link sản phẩm, mô tả, ảnh minh họa)
  - Nút bấm: `Gửi`

### quy-trinh-kiem-thu-phan-mem.pptx slide 33-36: Full Happy Path & Mock data
### 1. Biểu mẫu Custom Form `inputForm_ContentCreatorOrchestrator_Requirement_Analyzer_Conditonal_Check_20260423035528` (Slide 33)
#### Bảng các trường cấp cao nhất (Top-level Fields):
| Tên trường | Kiểu dữ liệu | Loại ô | Ý nghĩa / Mô tả | Giá trị thực tế trong tài liệu |
| :--- | :--- | :--- | :--- | :--- |
| `id` | String | Hệ thống sinh | Mã định danh duy nhất của form yêu cầu | `"inputForm_ContentCreatorOrchestrator_Requirement_Analyzer_Conditonal_Check_20260423035528"` |
| `title` | String | Khóa i18n | Khóa tiêu đề hiển thị trên UI form | `"Chat.CustomForm.RequiredFields.Title"` |
| `description` | String | Văn bản | Mô tả hướng dẫn người dùng điền form | `"Vui lòng hoàn thành biểu mẫu dưới đây để tôi có thể hỗ trợ bạn tốt nhất."` |
| `user_id` | String (Email) | Hệ thống sinh | Định danh tài khoản người dùng yêu cầu | `"nvphong.halo1262000@gmail.com"` |
| `session_id` | String | Hệ thống sinh | Mã phiên làm việc của người dùng với Orchestrator | `"20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"` |
| `orchestrator_id` | String | Hệ thống gán | Tên Orchestrator điều phối chính | `"ContentCreatorOrchestrator"` |
| `current_step` | String | Trạng thái | Bước hiện tại trong máy trạng thái (State Machine) | `"Dynamic_Form_Generator"` |
| `next_step` | String | Trạng thái | Bước tiếp theo dự kiến sau khi hoàn tất form | `"Script_Drafting"` |
| `fields` | Array | Danh sách | Danh sách các trường dữ liệu người dùng cần cung cấp | Mảng đối tượng trường (xem chi tiết bảng dưới) |
| `actions` | Object / Null | Tùy chọn | Hành động liên kết trên form | `null` |

#### Bảng chi tiết các trường con trong mảng `fields`:
| Tên trường con | Kiểu dữ liệu | Loại ô | Ý nghĩa / Quy tắc | Ví dụ giá trị thực tế |
| :--- | :--- | :--- | :--- | :--- |
| `id` | String | Định danh trường | Mã duy nhất của trường con | `"field_mục_đích_1ba5e16e"`, `"field_định_dạng_cdee5439"` |
| `label` | String | Nhãn hiển thị | Tên nhãn hiển thị trên giao diện | `"Mục đích"`, `"Định dạng"` |
| `type` | String | Kiểu trường UI | Định dạng điều khiển nhập liệu | `"select"`, `"text"` |
| `placeholder` | String | Gợi ý | Nội dung placeholder hiển thị khi chưa chọn/nhập | `"Giải trí"`, `"Video ngắn"` |
| `required` | Boolean | Ràng buộc | Cờ bắt buộc người dùng phải điền (true/false) | `true` |
| `group_id` | String / Null | Phân nhóm | Mã nhóm gom cụm trường liên quan | `null`, `group_id` |
| `readonly` | Boolean | Phân quyền | Cờ chỉ đọc không cho chỉnh sửa | `false` |
| `options` | Array | Dropdown | Danh sách tùy chọn cho trường kiểu `select` (mỗi option có `label` và `value`) | `[{"label": "Quảng cáo", "value": "Quảng cáo"}, {"label": "Giáo dục", "value": "Giáo dục"}, {"label": "Giải trí", "value": "Giải trí"}]` |
| `value` | Null / String | Giá trị mặc định | Giá trị thiết lập sẵn ban đầu | `null` |
| `user_input` | String | Ô nhập thực tế | Nội dung do người dùng thực sự nhập hoặc chọn | `" Quảng cáo và truyền thông cho sự kiện âm nhạc sắp tới; Đây là buổi nhạc các tình khúc của Nhạc sỹ Trịnh Công Sơn ."`, `"Video ngắn (Short-form video) thời lượng 60 giây."` |

---

### 2. Cấu trúc dữ liệu Kịch bản chi tiết (Slide 34)
| Tên trường | Kiểu dữ liệu | Loại ô / Ý nghĩa | Giá trị thực tế trong tài liệu |
| :--- | :--- | :--- | :--- |
| `title` | String | Tiêu đề kịch bản | `"Tình Khúc Trịnh Công Sơn - Đêm Nhạc Bolero tại Hà Nội"` |
| `total_duration` | Integer | Tổng thời lượng (tính bằng giây) | `60` |
| `scenes` | Array | Danh sách các cảnh kịch bản chi tiết | Mảng các cảnh (mỗi cảnh gồm: `scene_number`, `duration`, `visual`, `audio`, `tone`) |
| `scene_number` | Integer | Số thứ tự cảnh | `1` |
| `duration` | Integer | Thời lượng của cảnh (giây) | `10` |
| `visual` | String | Mô tả hình ảnh cảnh quay | `"Toàn cảnh mặt tiền Phòng trà Trịnh Ca vào buổi tối, ánh đèn lung linh, dòng chữ \"Tình Khúc Trịnh Công Sơn\" nổi bật. Khung cảnh yên bình, người qua lại với nụ cười rạng rỡ."` |
| `audio` | String | Mô tả âm thanh / lời bình | `"Nhạc nền trầm lắng bắt đầu với giai điệu quen thuộc của một bài hát Trịnh Công Sơn."` |
| `tone` | String | Tông giọng / sắc thái | `"Ấn tượng, lôi cuốn"` |
| `score` | Float | Điểm số đánh giá chất lượng kịch bản | `9.0` |
| `strengths` | Array[String] | Danh sách các điểm mạnh được công nhận | Mảng 5 chuỗi đánh giá (bám sát mục đích, phân bổ thời lượng, giàu tính hình ảnh, đúng tông giọng, cấu trúc Hook-Content-CTA) |
| `weaknesses` | Array[String] | Danh sách các điểm yếu cần cải thiện | `["Một số cảnh có thể bổ sung thêm hiệu ứng chuyển cảnh để tạo sự liền mạch hơn."]` |
| `eedback_for_improvement` | String | Gợi ý phản hồi cải tiến kịch bản [nguyên văn viết thiếu chữ 'f'] | `"Để tăng tính liền mạch, có thể thêm các hiệu ứng chuyển cảnh nhẹ nhàng giữa các cảnh để tạo cảm giác mơ màng hơn."` |
| `version` | Integer | Số thứ tự phiên bản kịch bản | `1` |
| `is_best_version` | Boolean | Cờ đánh dấu bản kịch bản tốt nhất | `true` |

---

### 3. Danh mục tệp Mock Data tương ứng với các bước trong Happy Path (s035_image39.png)
| STT | Tên tệp Mock Data (trong `tests/mock_data/`) | Tương ứng bước trong Happy Path (Slide 35) | Mục đích / Vai trò dữ liệu |
| :---: | :--- | :--- | :--- |
| 1 | `script_generator_01_custom_form_requires_to_user.json` | Bước 3: Custom form hỏi lại !!! | Mẫu form rỗng gửi yêu cầu thông tin đến người dùng |
| 2 | `script_generator_02_custom_form_user_inputed.json` | Bước 3 -> Bước 4: Sau khi user điền form | Dữ liệu form hoàn chỉnh người dùng đã nhập liệu (Slide 33) |
| 3 | `script_generator_02_script_approval_gate_result.json` | Cổng phê duyệt giữa Bước 2, Bước 3 và Bước 4 | Kết quả kiểm tra điều kiện phê duyệt rẽ nhánh |
| 4 | `script_generator_03_script_with_scenes.json` | Bước 4, Bước 6, Bước 7: Kịch bản kèm các cảnh | Toàn bộ kịch bản chi tiết gồm danh sách các cảnh (Slide 34) |
| 5 | `script_generator_04_script_confirm_form.json` | Bước 8: form để xác nhận kịch bản | Form giao diện hiển thị cho người dùng xác nhận kịch bản |
| 6 | `script_generator_05_final_publisher_output.json` | Sau bước xác nhận kịch bản | Kết quả trích xuất kịch bản hoàn chỉnh để xuất bản |
| 7 | `script_generator_06_change_prompts_for_img_video.json` | Bước 9: Tạo prompts (Image. Video) | Prompts sinh hình ảnh và video từ các cảnh kịch bản |
| 8 | `script_generator_07_01_change_prompts_user_input.json` | Bước 10: Tạo prompts mới thay thế | Phản hồi điều chỉnh của người dùng đối với prompt ảnh/video |
| 9 | `script_generator_07_02_change_prompts_output.json` | Sau Bước 10: Prompts mới sau thay thế | Kết quả tạo mới/thay thế các prompt sau khi nhận góp ý |

---

### 4. Các trường dữ liệu trong đối tượng kiểm thử `TextInputField` (s035_image42.png)
| Tên tham số | Kiểu dữ liệu | Ý nghĩa | Giá trị thực tế trong mã kiểm thử |
| :--- | :--- | :--- | :--- |
| `group_id` | Variable | Mã nhóm gom trường | Biến `group_id` |
| `name` | String | Tên định danh thuộc tính | `'video_prompt_user_input_1'` |
| `input_name` | String | Tên định danh trường nhập | `'video_prompt_user_input_1'` |
| `label` | String | Nhãn hiển thị | `'Scene'` |
| `required` | Boolean | Ràng buộc bắt buộc | `True` |
| `type` | String | Kiểu trường nhập liệu | `"text"` |
| `placeholder` | String | Văn bản gợi ý | `'Video cần thêm một số nét hoài cổ, sâu lắng, nhẹ nhàng và...'` |
| `user_input` | String | Giá trị người dùng nhập | `'Video cần thêm một số nét hoài cổ, sâu lắng, nhẹ nhàng và'` |

## 3. Liên kết với phần, sheet, mục khác

### quy-trinh-kiem-thu-phan-mem.pptx slide 1-8
- Liên kết với phần tiếp theo S07-c002 (slide 9-16): tiếp tục chi tiết hóa mục "Cách tạo happy case" và hướng dẫn công cụ TestLink & Mantis.
- Liên kết với các công cụ quản lý dự án và chất lượng phần mềm: TestLink (quản lý test case, test execution, test report) và Mantis (quản lý bug / issue tracking).
- Liên kết với các tạo phẩm kỹ thuật: FDD, SRS, Component Design, Detail Design Solution, Q&A sheet, RTM (Requirements Traceability Matrix).

### quy-trinh-kiem-thu-phan-mem.pptx slide 9-16
- Liên kết với phần trước S07-c001 (slide 1-8): cụ thể hóa khái niệm Happy path, Business flow và vị trí của các loại kiểm thử trong quy trình tổng thể.
- Liên kết với phần tiếp theo S07-c003 (slide 17-24): kết nối test case trên TestLink với cấu trúc quản lý kiểm thử (Test Plan, Test Build) và hệ thống Mantis.
- Liên kết với các tiêu chuẩn quốc tế: ISTQB (4 kỹ thuật thiết kế test case hộp đen), RAMS (Reliability, Availability, Maintainability, Safety).

### quy-trinh-kiem-thu-phan-mem.pptx slide 17-24
- Liên kết với S07-c002: cụ thể hóa các Test Case đã viết trên TestLink (như `TC_ACC-197` đến `TC_ACC-200`) vào Test Plan, Build, phân công và thực thi (Execute).
- Liên kết với S07-c004 (slide 25-32): tiếp nối phần Demo thực tế và chuyển sang mục "Unit Testing & Auto-Test".
- Liên kết hệ thống:
  - Hệ thống TestLink nội bộ: `testlink.gdttech.net`
  - Hệ thống Mantis Bug Tracker nội bộ: `mantis.gdttech.net`
- Liên kết giữa TestLink và Mantis: thông qua bảng `Latest execution`, chức năng `Create Issue` tự động tạo liên kết giữa Test Case bị Failed và Issue trên Mantis.

### quy-trinh-kiem-thu-phan-mem.pptx slide 25-32
- Liên kết với S07-c001 và S07-c002: khép lại chu trình kiểm thử thủ công và chuyển sang kỹ thuật Unit Testing & Automation Test cho kiến trúc hệ thống AI hiện đại.
- Liên kết với S07-c003: hoàn thiện các trường dữ liệu trên Mantis (`Summary`, `Description`, `Steps to Reproduce`, `Severity`, `Priority`, `Add Note`) tương ứng với vòng đời bug.
- Liên kết kho mã nguồn và dữ liệu kiểm thử thực tế:
  - Endpoint kiểm thử: `http://localhost:8000/chat/send`
  - File mock data: `tests/mock_data/script_generator_02_custom_form_user_inputed.json`

### quy-trinh-kiem-thu-phan-mem.pptx slide 33-36: Full Happy Path & Mock data
- **Liên kết trong tài liệu S07:** Slide 35 mang tiêu đề mục `5.4 Full Happy Path & Mock data`, là phần tổng kết thực thi nối tiếp các mục kiểm thử thành phần trước đó trong quy trình kiểm thử phần mềm (mục 5.1, 5.2, 5.3 thuộc các phần c001–c004 của S07).
- **Liên kết giữa các bước Happy Path và tệp Mock Data:**
  - Bước 1 và 2 dẫn đến Bước 3 được kiểm thử bằng `script_generator_01_custom_form_requires_to_user.json` và `script_generator_02_custom_form_user_inputed.json`.
  - Cổng rẽ nhánh kiểm tra điều kiện gắn với `script_generator_02_script_approval_gate_result.json`.
  - Bước 4 và 6 dẫn đến Bước 7 gắn với `script_generator_03_script_with_scenes.json`.
  - Bước 8 xác nhận kịch bản liên kết với `script_generator_04_script_confirm_form.json` và `script_generator_05_final_publisher_output.json`.
  - Bước 9 và 10 về tinh chỉnh prompt liên kết với `script_generator_06_change_prompts_for_img_video.json`, `script_generator_07_01_change_prompts_user_input.json`, và `script_generator_07_02_change_prompts_output.json`.
- **Liên kết giữa mã kiểm thử và nhật ký thực thi:** File test `test_from_chat_to_playwright_independent_worker_nodes.py` (s035_image42.png) kiểm thử trực tiếp node `ChangePromptForIMGorVideo`, trùng khớp với việc khởi tạo node tại dòng 683 trong file nhật ký `ai-agent.log.2026-08-22` (s035_image40.png).
- **Liên kết hạ tầng lưu trữ và bộ nhớ ngoài:** Luồng kiểm thử liên kết với hệ thống Vector Database Qdrant (lưu collection `user_chat_memory`) và cơ sở dữ liệu MongoDB phục vụ ghi nhận lịch sử và bộ nhớ hội thoại.

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- Quy trình kiểm thử phần mềm
- TDD & ATDD cho Devs
- Agenda
- Tổng quan
- Happy case
- Happy path
- Business flow
- TestLink
- Mantis
- Demo
- Unit Testing & Auto-Test
- Nhận task, đọc đặc tả
- Solution design
- FDD/ SRS/ Component Design/ Detail Design Solution
- Code, Lập trình
- Unit Testing (test cases, mock/ sample data)
- Test Scenario, script testing
- Test report
- Môi trường dev
- Luồng chính · giá trị biên · dữ liệu sai · tích hợp · hồi quy
- Fix, retest, đóng lỗi
- BA, QA, dev
- Q&A file/ sheet
- Bugs trên tài liệu
- Người làm feature
- QA rà lại
- Detail design solution
- Unit test cases & Scenario
- Người phát hiện
- Thông tin bản build
- Cập nhật RTM
- Kịch bản kiểm thử
- Mô hình chữ V
- Unit test/ Function test
- Kiểm thử tích hợp
- Kiểm thử bảo mật
- Kiểm thử hiệu năng
- Detail Design Solution
- Component Design
- SRS
- XSS, SQL injection
- TDD
- Safety product backlog, Funct. product backlog
- Sprint backlog, Sprint plan
- Functional and RAMS validation
- RAMS V & V
- Increment
- Điểm bắt đầu, Hành động, Điểm quyết định, Nhánh, Điểm kết thúc
- Hộp đen (Blackbox), Hộp trắng (White-box)
- Test chức năng, Test cấu trúc
- Coverage
- ISTQB
- Phân vùng tương đương (Equivalence Partitioning)
- Giá trị biên (Boundary Value Analysis)
- Bảng quyết định (Decision Table)
- Chuyển trạng thái (State Transition)
- Điều kiện, Dữ liệu test, Các bước thực hiện, Kết quả mong đợi
- Một bước - một hành động
- Ghi rõ đối tượng và dữ liệu
- Tránh viết câu nghi vấn
- Kết quả quan sát được
- Chỉ có duy nhất một kết quả mong đợi
- TC_ACC-197, TC_ACC-198, TC_ACC-199, TC_ACC-200
- Preconditions, Summary, Step actions, Expected Results, Execution, Manual
- /dashboard, /login
- TestLink (<testlink.gdttech.net>)
- Mantis (<mantis.gdttech.net>)
- Test Specification, Test Suite, Test Case, Steps, Create step
- Keyword = mã task
- Add / Remove Test Cases, Add selected
- Desktop, Assign Test case Execute
- Test Execution, Execute Tests
- Notes
- Passed, Failed, Blocked
- Move to Next Test Case
- Crash (Nghiêm trọng), Major (Lớn), Mid (Trung bình), Minor (Nhỏ)
- Test Reports
- General Test Plan Metrics
- Query Metrics
- Test Plan = một sprint
- Build theo tuần (ví dụ: S03-W2)
- Báo cáo kiểm thử
- Canvas screen Functions, Text, Assistant, Image, Video, Voiceover, Sound Effects, Music, Luồng tạo Video
- Latest execution, Create Issue, Save
- Vòng đời của lỗi
- New, Feedback, Acknowledged, Confirmed, Assigned, Resolved, Closed, Reopen
- QA close bugs, Dev resolve bug
- Reopen bug
- Mantis, Summary, Description, Steps to Reproduce, Severity, Priority, Add Note
- TestLink (<testlink.gdttech.net>), Mantis (<mantis.gdttech.net>)
- Flow → Path → Case
- Unit - Test, Solution Design, Test Flow, Happy Cases, Function Testing & Mock Data, Full Happy Path & Mock data
- Keep Human in Loop, Tự kiểm tra
- Use-Case, US_01, Story Points
- User, ChatBot, AI-Agent, ChatAPI, Node-CheckContentType, Node-NeededForm, Node-ValidateDataFromForm, Node-BuildPlaywrightForming, AgentState, ChatBotAI
- S.S.C.B: Subject, Style, Context, Background
- is_enough, missing_info
- Dynamic Form, Playwright
- Acceptance Criteria (AC), Definition of Ready (DoR), Definition of Done (DoD)
- MongoDB, chat_search_index, chat_topics, chat_message, chat_session, UserProfile, AggregatedContext, AgentState
- Redis (short-term memory), Qdrant (long-term memory)
- LangGraph Studio, Requirement_Analyzer, Dynamic_Form_Generator, Script_Drafting, Approval_Gate, Confirm_Form_Generator, Final_Publisher, Change_Prompt_For_IMG_or_Video
- Router Agent (RA), Video Creator Agent (VCA), User Guide Agent (UGA)
- /chat/send, /chat/history, /chat/search, /chat/interaction/context, /chat/interaction/feedback, /chat/upload, real-time and Notification
- user_question, 'tests/mock_data/script_generator_02_custom_form_user_inputed.json'
- Chat.CustomForm.RequiredFields.Title
- Quy trình & Luồng kiểm thử:** Happy Path, Full Happy Path, Mock data, Mock - Data, Full Logs for Happy Path to check.
- Các bước nghiệp vụ:** Yêu cầu tạo content, Mô tả của user đủ tốt?, Custom form hỏi lại !!!, Viết Kịch bản 01, chưa đủ tốt, yêu cầu làm lại!, Viết kịch bản 02, Chấm điểm, chọn bản tốt nhất, form để xác nhận kịch bản, Tạo prompts (Image. Video), Tạo prompts mới thay thế.
- Thành phần kiến trúc & Orchestrator:** ContentCreatorOrchestrator, Requirement_Analyzer_Conditonal_Check, Dynamic_Form_Generator, Script_Drafting, ScriptDrafting node, DynamicFormGenerator node, FinalPublisher node, ChangePromptForIMGorVideo node, router_node, router_node.execute, RetrieveMemoryNode.
- Biểu mẫu & Đối tượng form:** inputForm, Chat.CustomForm.RequiredFields.Title, Dynamic Form Generator, custom_form, TextInputField, img_user_comment, video_user_comment, model_dump_json.
- Kịch bản & Cấu trúc video:** Hook, Content, CTA, total_duration, scenes, scene_number, duration, visual, audio, tone, score, strengths, weaknesses, eedback_for_improvement [sic], version, is_best_version.
- Bộ nhớ & Cơ sở dữ liệu:** MemoryHandler, RetrieveMemoryNode, retrieve_memory_nomal_chat, ChatMemoryService, Qdrant, collection, user_chat_memory, CollectionDescription, MongoDB client.
- Điều phối & Kiểm thử:** checkpointer, need_to_add_new_message, message_id, Router_prompt, Playwright, pytest, test_from_chat_to_playwright_orchestrators, test_from_chat_to_playwright_independent_worker_nodes.py, _ensure_resources, __call__, last_user_question, last_output.
- Đội ngũ:** Team QA & MaiHa.

## 5. Chỗ chưa rõ, chưa kiểm chứng

### quy-trinh-kiem-thu-phan-mem.pptx slide 1-8
- Không có ảnh đi kèm trong slide 1-8.
- Ký hiệu `BA > QA > dev` ở slide 5 chưa có chú giải cụ thể về thứ tự ưu tiên hay quy trình chuyển giao tài liệu giữa các vai trò (chưa kiểm chứng).
- Cột "Ghi" (slide 4) và "Lưu" (slide 5) liệt kê các đầu mục tài liệu/công cụ song song nhưng chưa nêu rõ định dạng file cụ thể hay đường dẫn lưu trữ chuẩn nội bộ.

### quy-trinh-kiem-thu-phan-mem.pptx slide 9-16
- Đã mở xem đầy đủ tất cả 13 hình ảnh đính kèm trong phạm vi slide 9-16.
- Tại slide 10 mục nội dung email cảnh báo ghi: `...quá 5. ần. tài khoản...` (nguyên văn có lỗi chính tả dấu chấm giữa "5." và "ần", chữ thường đầu câu).
- Tại bảng slide 12 dòng Đo độ đầy đủ ghi nguyên văn: `Do độ đầy đủ bằng` và `Coverage - % số nhanh trong code đã chạy qua` (từ "nhanh" thay vì "nhánh").
- Ký hiệu "De-team" trong sơ đồ s009_image15 (V-Model) là từ viết tắt của Development team (chưa kiểm chứng nội bộ).
- Khái niệm RAMS trong sơ đồ Scrum s009_image33 là viết tắt của Reliability, Availability, Maintainability, Safety theo chuẩn kỹ thuật công nghiệp, tài liệu slide không giải thích thêm chi tiết.

### quy-trinh-kiem-thu-phan-mem.pptx slide 17-24
- Đã mở xem đầy đủ tất cả 11 hình ảnh trong phạm vi slide 17-24.
- Trong bảng Excel mẫu ở slide 22 (ảnh `s022_image18.png`):
  - Tại dòng STT 4 (`Image`), các giá trị `Pass`, `Fail`, `Block`, `Not Run` đều bằng `0`, nhưng cột `Tổng số test case` lại ghi `64`. Tổng các cột chi tiết (47 + 27 + 43 + 328 = 445) lệch 65 case so với ô Tổng số test case (510). Điều này cho thấy bảng mẫu có thể đang nhập liệu dang dở hoặc chưa cộng dồn Not Run cho dòng Image (chưa kiểm chứng nguồn gốc dữ liệu thật).
  - Công thức tính `Tỷ lệ kiểm thử: 53.24 %` và `Tỷ lệ Pass: 33.81 %` trong file Excel mẫu chưa được giải thích công thức toán học tường minh trong slide.
- Slide 24 ghi: "Mỗi bug trong Mantis cần liên kết với 1 test-case cụ thể bị false." (từ "false" ở đây theo ngữ cảnh tài liệu là test case bị Failed).

### quy-trinh-kiem-thu-phan-mem.pptx slide 25-32
- Đã mở xem đầy đủ toàn bộ 16 hình ảnh trong phạm vi slide 25-32.
- Trong bảng đặc tả API `/chat/send` (s031_image43.png): cột `Duplicate` để trống không có giải thích định nghĩa; trường `llm_mode` ghi chú là chưa xây dựng cơ chế trên UI nên tạm thời bỏ qua.
- Trong Use Case luồng chính (s030_image23.png): quy ước viết tắt "S.S.C.B" được chú thích là "Subject, Style, Context, Background" (chưa kiểm chứng xem còn thuộc tính nào khác không).
- Đường dẫn file mock data `tests/mock_data/script_generator_02_custom_form_user_inputed.json` là đường dẫn tương đối trong repo mã nguồn dự án AI Storyboard, tài liệu không kèm nội dung JSON bên trong.

### quy-trinh-kiem-thu-phan-mem.pptx slide 33-36: Full Happy Path & Mock data
- **Không xem được hình:** Không có (cả 3 tệp hình ảnh `s035_image39.png`, `s035_image40.png`, `s035_image42.png` đều đã được mở xem và trích xuất chi tiết).
- **Chỗ chưa rõ, chưa kiểm chứng đáng chú ý:**
  - Trên Slide 33: Mảng `fields` của JSON custom form bị cắt lửng bằng dấu `….` sau trường thứ hai (`field_định_dạng_cdee5439`), tài liệu không cung cấp đầy đủ các trường còn lại của biểu mẫu (chưa kiểm chứng số lượng trường thực tế).
  - Trên Slide 34: Mảng `scenes` của JSON kịch bản bị cắt lửng bằng dấu `...` sau `scene_number: 1`, tài liệu không thể hiện các cảnh tiếp theo từ cảnh 2 đến hết kịch bản (chưa kiểm chứng toàn bộ các cảnh).
  - Trên Slide 34: Trường phản hồi cải thiện bị lỗi chính tả nguyên văn trong tài liệu gốc là `"eedback_for_improvement"` (thiếu chữ "f" đầu tiên).
  - Trên Slide 35 (hình `s035_image40.png`): Các dòng nhật ký ở lề phải bị cắt ngắn bởi giao diện hiển thị (kết thúc bằng dấu `...` ở các dòng 684, 689, 692, 693, 694, 695, 697, 698, 700), nên một số tham số chuỗi chi tiết không hiển thị trọn vẹn.
  - Trên Slide 35 (hình `s035_image42.png`): Các câu lệnh kiểm tra xác nhận (`assert`) ở dòng 443–445 đang bị đánh dấu ghi chú (`#`) và bị cắt lửng ở đuôi câu (`...CHANGE_PROM...`, `...ORCHES...`), chưa kiểm chứng được liệu đây là mã kiểm thử đang phát triển dở dang hay cố tình bỏ assert để lấy log kiểm tra.
  - Về mốc thời gian: Các tệp nhật ký và ID phiên làm việc ghi nhận mốc thời gian năm `2026` (`20260311...`, `2026-08-22`), đây là dữ liệu giả lập (mock data / synthetic test data) trong môi trường thử nghiệm của dự án.
