---
id: Design:cong-ty-prompt-engineering
kind: Design
title: Kỹ thuật Prompt Engineering và Quy chuẩn Câu lệnh AI Công ty
owner_role: ai-eng
keywords: prompt-engineering zero-shot few-shot chain-of-thought rise-framework prompt engineering few-shot meta prompting react reflexion rag
summary: Tổng hợp 19 kỹ thuật Prompt Engineering, 5 frameworks và quy chuẩn AI từ tài liệu chuẩn công ty.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-ai-in-sdlc
  - type: related_to
    target: Design:cong-ty-ai-trong-du-an
---

> **Loại: tham khảo.**

Tài liệu này tổng hợp 19 kỹ thuật Prompt Engineering, khung câu lệnh và quy chuẩn AI từ tài liệu chuẩn công ty (`prompt-engineering.md`).

---

## 1. Danh mục 19 Kỹ thuật Prompt Engineering

### 1. Zero-Shot Prompting
- **Định nghĩa:** Đưa yêu cầu trực tiếp cho mô hình mà không kèm ví dụ mẫu nào.
- **Khi nào dùng:** Tác vụ đơn giản, quen thuộc hoặc khảo sát phản ứng ban đầu của mô hình.
- **Lưu ý:** Dễ sai với bài toán đa bước; phụ thuộc năng lực gốc mô hình.
- **Ví dụ (dòng 15-28):** `Phân loại: "Dịch vụ ở mức chấp nhận được" -> Nhãn: Trung tính.`

### 2. Few-Shot Prompting
- **Định nghĩa:** Cung cấp vài cặp ví dụ mẫu (input - output) để định hướng cấu trúc và cách trả lời.
- **Khi nào dùng:** Cần chuẩn hóa format đầu ra (JSON, schema), phân loại khó hoặc từ ngữ đặc thù.
- **Lưu ý:** Ví dụ cần chuẩn xác; quá nhiều mẫu gây tốn token và loãng ngữ cảnh.
- **Ví dụ (dòng 57-75):** `"Apple ra iPhone 15 tại California." -> Apple (Org), iPhone 15 (Product), California (Loc)`

### 3. Nested trong Generative AI (Prompts / Loops / Models / Reasoning)
- **Định nghĩa:** Lồng ghép prompt, vòng lặp, mô hình hoặc chuỗi suy luận vào nhau để giải bài toán đa tầng.
- **Khi nào dùng:** Tác vụ đa giai đoạn cần kiểm duyệt lặp lại hoặc phối hợp mô hình lớn - nhỏ.
- **Lưu ý:** Cần kiểm soát chi phí token, độ trễ và tránh vòng lặp vô tận.
- **Ví dụ (dòng 173-195):** `Prompt 1 tóm tắt 3 ý chính -> Prompt 2 lồng 3 ý này để viết email gửi ban giám đốc.`

### 4. Chain-of-Thought (CoT) Prompting
- **Định nghĩa:** Hướng dẫn mô hình sinh chuỗi suy luận từng bước trước khi xuất kết quả cuối cùng.
- **Khi nào dùng:** Bài toán tính toán toán học, lập luận logic đa bước hoặc xử lý quy trình phức tạp.
- **Lưu ý:** CoT không sửa được lỗi kiến thức gốc; làm tăng token và độ trễ.
- **Ví dụ (dòng 305-325):** `Có 23 quả táo, dùng 20 quả, mua thêm 6 quả. Suy luận: 23 - 20 = 3; 3 + 6 = 9. Đáp số: 9.`

### 5. Meta Prompting
- **Định nghĩa:** Dùng chính LLM để thiết kế, đánh giá hoặc tự sinh prompt cho tác vụ khác.
- **Khi nào dùng:** Tự động hóa sinh prompt hàng loạt, chuẩn hóa system prompt hoặc tối ưu câu lệnh.
- **Lưu ý:** Cần tiêu chí, vai trò và ràng buộc rõ ràng để tránh AI suy diễn sai.
- **Ví dụ (dòng 610-630):** `Đóng vai chuyên gia Prompt, tạo system prompt phân tích log lỗi Spring Boot xuất bảng Markdown.`

### 6. Self-Consistency (Tính Tự Nhất Quán)
- **Định nghĩa:** Sinh nhiều chuỗi suy luận CoT độc lập rồi chọn kết quả có số phiếu bầu đa số.
- **Khi nào dùng:** Bài toán logic hoặc toán học phức tạp mà CoT đơn lẻ vẫn có tỷ lệ sai sót.
- **Lưu ý:** Chi phí token và thời gian thực thi tăng tỷ lệ thuận với số mẫu cần sinh.
- **Ví dụ (dòng 835-865):** `Sinh 5 mẫu CoT độc lập: 4 mẫu ra 18, 1 mẫu ra 20 -> Chọn đáp số 18 theo đa số.`

### 7. Generated Knowledge Prompting (GKP)
- **Định nghĩa:** Yêu cầu mô hình tự sinh tri thức liên quan trước, rồi dùng tri thức đó giải câu hỏi chính.
- **Khi nào dùng:** Tác vụ suy luận ngữ cảnh cần kiến thức rộng mà không kết nối cơ sở tri thức ngoài.
- **Lưu ý:** Dễ bị ảo giác dây chuyền nếu tri thức tự sinh ban đầu sai sự thật.
- **Ví dụ (dòng 1055-1080):** `Bước 1: Nêu 3 đặc tính định vị của dơi. Bước 2: Dựa vào đó giải thích cách dơi săn mồi ban đêm.`

### 8. Prompt Chaining (Chuỗi Lời Nhắc)
- **Định nghĩa:** Chia bài toán thành chuỗi prompt liên tiếp, đầu ra bước trước làm đầu vào bước sau.
- **Khi nào dùng:** Quy trình nghiệp vụ nhiều chặng (trích xuất -> tra chính sách -> soạn phản hồi).
- **Lưu ý:** Cần kiểm tra hợp lệ dữ liệu ở từng chặng để tránh tích tụ sai số.
- **Ví dụ (dòng 1230-1260):** `Bước 1 trích khiếu nại thành JSON -> Bước 2 tra cứu chính sách -> Bước 3 soạn email gửi khách.`

### 9. Tree of Thoughts (ToT)
- **Định nghĩa:** Khám phá không gian lời giải theo cấu trúc cây suy luận, tự đánh giá và quay lui (backtracking).
- **Khi nào dùng:** Bài toán lập kế hoạch chiến lược, tối ưu tìm kiếm hoặc giải đố nhiều nhánh (Game 24).
- **Lưu ý:** Chi phí tính toán rất lớn và cần bộ heuristic đánh giá trạng thái tin cậy.
- **Ví dụ (dòng 1525-1555):** `Game 24 với 4, 9, 10, 13: Duyệt các nhánh, tỉa nhánh cụt, quay lui và chọn: (10 - 4) * (13 - 9) = 24.`

### 10. Retrieval-Augmented Generation (RAG)
- **Định nghĩa:** Truy xuất dữ liệu từ cơ sở tri thức ngoài nạp vào context LLM để sinh câu trả lời chuẩn xác.
- **Khi nào dùng:** Hỏi đáp trên dữ liệu nội bộ doanh nghiệp, tài liệu riêng hoặc dữ liệu thời gian thực.
- **Lưu ý:** Phụ thuộc vào chất lượng tìm kiếm (chunking, embedding, reranking) và giới hạn context.
- **Ví dụ (dòng 1715-1745):** `Context [Qdrant]: "Nhân viên có 14 ngày phép/năm." -> Hỏi: Tôi có mấy ngày phép? -> Đáp: 14 ngày.`

### 11. Automatic Reasoning and Tool-use (ART)
- **Định nghĩa:** Tự chọn bài toán mẫu từ thư viện tác vụ và dừng đúng lúc gọi công cụ ngoài hỗ trợ giải toán.
- **Khi nào dùng:** Tác vụ kết hợp suy luận ngôn ngữ với công cụ chuyên biệt (máy tính số, search API).
- **Lưu ý:** Cần thư viện tác vụ mẫu chất lượng cao và giao diện gọi công cụ ổn định.
- **Ví dụ (dòng 1855-1885):** `ART chọn mẫu từ thư viện, suy luận đến bước tính toán thì gọi máy tính ngoài lấy đáp số rồi hoàn tất.`

### 12. Automatic Prompt Engineer (APE)
- **Định nghĩa:** Thuật toán tự sinh nhiều prompt ứng viên, đánh giá trên tập kiểm thử và chọn prompt tốt nhất.
- **Khi nào dùng:** Tối ưu hóa prompt hệ thống production quy mô lớn để tăng độ chính xác và giảm token.
- **Lưu ý:** Cần tập test case kiểm định đủ tiêu biểu và tốn chi phí gọi LLM ban đầu để benchmark.
- **Ví dụ (dòng 2050-2080):** `Sinh 10 prompt phân loại sắc thái -> Test trên 100 mẫu -> Chọn prompt đạt 96% độ chính xác.`

### 13. Active-Prompt
- **Định nghĩa:** Đo độ bất định (uncertainty) của mô hình trên tập câu hỏi và nhờ người dán nhãn mẫu khó nhất làm few-shot CoT.
- **Khi nào dùng:** Tối ưu hóa công sức chuyên gia gán nhãn cho các bài toán suy luận có độ phân hóa cao.
- **Lưu ý:** Cần sự tham gia của con người (Human-in-the-loop) để gán nhãn chính xác các ca bất định.
- **Ví dụ (dòng 2345-2375):** `Từ 1.000 câu hỏi, lọc 20 câu bất định cao nhất nhờ chuyên gia giải chi tiết, nạp làm Few-Shot.`

### 14. Directional Stimulus Prompting (DSP)
- **Định nghĩa:** Dùng mô hình chính sách nhỏ (policy model) sinh tín hiệu định hướng dẫn dắt LLM lớn sinh kết quả.
- **Khi nào dùng:** Tóm tắt hoặc xử lý văn bản theo góc nhìn cụ thể (tài chính, thời gian, nhân vật).
- **Lưu ý:** Cần huấn luyện hoặc tinh chỉnh policy model để sinh tín hiệu định hướng đáng tin cậy.
- **Ví dụ (dòng 2485-2515):** `Bài viết + Gợi ý [Doanh thu, Lịch mở bán] -> LLM tóm tắt tập trung đúng vào góc độ kinh doanh.`

### 15. Program-Aided Language Models (PAL)
- **Định nghĩa:** LLM đọc đề bài và sinh mã Python biểu diễn logic suy luận, rồi ủy thác bộ thông dịch thực thi kết quả.
- **Khi nào dùng:** Bài toán tính toán đại số phức tạp, xử lý dữ liệu thuật toán hoặc logic lặp lớn.
- **Lưu ý:** Cần môi trường sandbox an toàn chạy mã; đề phòng lỗi cú pháp hoặc thiếu thư viện.
- **Ví dụ (dòng 2680-2710):** `LLM sinh mã: total = 15 + 15*2; result = total / 3 -> Python interpreter thực thi trả về: 15.0.`

### 16. ReAct Prompting (Reasoning + Acting)
- **Định nghĩa:** Phối hợp xen kẽ giữa suy luận (Thought), gọi công cụ (Action) và nhận phản hồi môi trường (Observation).
- **Khi nào dùng:** Xây dựng AI Agent tự trị cần tương tác liên tục với môi trường ngoài (search web, API, DB).
- **Lưu ý:** Cần cơ chế phát hiện và ngắt vòng lặp khi môi trường trả về kết quả lỗi hoặc không khớp.
- **Ví dụ (dòng 2865-2895):** `Thought: Tìm đạo diễn Inception -> Action: Search["Inception director"] -> Observation: Christopher Nolan -> Kết luận: Christopher Nolan.`

### 17. Reflexion
- **Định nghĩa:** Khung làm việc cho agent tự suy ngẫm ngôn ngữ (verbal self-reflection) từ thất bại để tự sửa sai lần thử sau.
- **Khi nào dùng:** Tác vụ ra quyết định tuần tự, sửa lỗi mã nguồn (code debugging) hoặc bài toán thử-sai.
- **Lưu ý:** Cần bộ đánh giá khách quan để xác định thất bại; tránh trường hợp tự suy ngẫm sai lệch hơn.
- *Ghi chú tài liệu:* Tài liệu gốc nhắc 3 sơ đồ Reflexion nhưng **thiếu file/link ảnh** (dòng 3410, 3430, 3492).
- **Ví dụ (dòng 3445-3480):** `Lần 1 test lỗi mảng -> Suy ngẫm: "Duyệt quá độ dài mảng, cần dùng i < length" -> Lần 2 sửa vòng lặp -> Test PASS.`

### 18. Multimodal CoT Prompting
- **Định nghĩa:** Áp dụng chuỗi suy luận từng bước kết hợp đồng thời nhiều phương thức dữ liệu (ảnh, biểu đồ, văn bản).
- **Khi nào dùng:** Phân tích biểu đồ kỹ thuật, ảnh y tế kèm bệnh án, giải toán hình học hoặc rà soát UI.
- **Lưu ý:** Tốn nhiều token vision; mô hình có thể gặp ảo giác thị giác với các chi tiết quá nhỏ.
- **Ví dụ (dòng 3605-3635):** `Đầu vào: [Biểu đồ doanh thu 4 quý] -> Suy luận: Q1=10, Q2=12, Q3=18 (+50%), Q4=20 -> Quý 3 tăng mạnh nhất (+50%).`

### 19. GraphPrompt
- **Định nghĩa:** Khung prompt cho mô hình học sâu đồ thị (GNN), thống nhất tác vụ đồ thị bằng sub-graph mẫu và hàm prompt đồ thị.
- **Khi nào dùng:** Phân loại nút (node classification), dự đoán liên kết (link prediction) trên đồ thị tri thức, mạng xã hội.
- **Lưu ý:** Đây là lý thuyết ML/GNN chuyên sâu, không phải kỹ thuật viết prompt văn bản thông thường cho LLM.
- **Ví dụ (dòng 3725-3738):** `Biểu diễn liên kết người dùng thành đồ thị con mẫu, so khớp với đồ thị mẫu của nhãn "Đồng nghiệp".`

---

## 2. Frameworks Cấu Trúc Câu Lệnh và Phân Vai

### Các Frameworks Thiết Kế Prompt (Phần II, dòng 3743-3790)
1. **T-A-G:** Task (Nhiệm vụ) -> Action (Hành động) -> Goal (Mục tiêu).
2. **C-A-R-E:** Context (Bối cảnh) -> Action (Hành động) -> Result (Kết quả) -> Example (Ví dụ).
3. **R-A-C-E:** Role (Vai trò) -> Action (Hành động) -> Context (Bối cảnh) -> Expectation (Kỳ vọng).
4. **R-I-S-E:** Role (Vai trò) -> Input (Đầu vào) -> Steps (Các bước) -> Expectation (Kỳ vọng). *Tài liệu ghi chú framework này rất hợp với dự án AI Agent.*
5. **C-O-S-T:** Context (Bối cảnh) -> Objective (Mục tiêu) -> Style (Phong cách) -> Tone (Giọng điệu).

### Hệ Thống Roles (Phần II, dòng 3815-3870)
- **Developer / System Role:** Định nghĩa vai trò chuyên gia, chỉ dẫn cốt lõi, quy tắc an toàn, ràng buộc nghiệp vụ và yêu cầu CoT. Với mô hình mới (o1, GPT-4o), toàn bộ chỉ dẫn quan trọng đưa vào Developer role.
- **User Role:** Truyền dữ liệu đầu vào hoặc yêu cầu từ người dùng; bắt buộc bọc trong dấu phân tách (`"""` hoặc `---`).
- **Assistant Role:** Lưu lịch sử trả lời của mô hình; dùng trong Few-Shot hoặc duy trì ngữ cảnh đàm thoại.

---

## 3. Dùng Trong Dự Án Này

Quy chuẩn và chỉ dẫn thực hành tài liệu công ty quy định cho dự án AI Agent và sinh nội dung (Phần II & III, dòng 3776-4000):

1. **Khung câu lệnh R-I-S-E:** Bắt buộc dùng framework R-I-S-E (Role, Input, Steps, Expectation) cho AI Agent trong dự án (dòng 3776, 3806).
2. **Tách biệt Role và dữ liệu:** Toàn bộ chỉ dẫn, vai trò và ràng buộc kỹ thuật phải đặt ở Developer/System role. User role chỉ nhận dữ liệu thực tế và bắt buộc bọc trong dấu phân tách `"""` hoặc `---` nhằm phòng chống prompt injection (dòng 3849-3862).
3. **Ép CoT cho luồng nghiệp vụ:** Yêu cầu logic nghiệp vụ phức tạp phải ép mô hình suy luận từng bước (Chain-of-Thought) để giảm thiểu sai sót (dòng 3800, 3810).
4. **Few-Shot chuẩn hóa JSON lưu Vector DB:** Khi cần trích xuất dữ liệu lưu Qdrant hoặc ChromaDB, bắt buộc cung cấp 2-3 cặp ví dụ mẫu để đảm bảo đầu ra chuẩn JSON, không thừa ký tự phụ (dòng 3795-3796).
5. **Quy trình 4 bước chuẩn bị kịch bản (Scripting Flow):**
   - *Bước 1 (Phân tích):* Đọc hiểu yêu cầu từ User.
   - *Bước 2 (Đối chiếu Checklist 7 yếu tố):* Kiểm tra xem đủ 7 thông tin: Goal, Format, Style, Audience, Platform, Assets, Tone (dòng 3908-3925).
   - *Bước 3 (Yêu cầu bổ sung):* Nếu thiếu bất kỳ yếu tố nào, dừng lại và hỏi người dùng, tuyệt đối không tự bịa thông tin (dòng 3928-3932).
   - *Bước 4 (Xuất kịch bản):* Chỉ sinh kịch bản chi tiết khi đã đáp ứng đầy đủ 7 yếu tố trên (dòng 3935).
6. **Bộ quy tắc an toàn (Rules & Constraints):** Cấm tuyệt đối tên nhân vật nổi tiếng, chính khách, nhân vật lịch sử; nội dung liên quan chính trị, bạo lực, tình dục, ma túy, tội phạm (dòng 3938-3942). Tự động lọc hoặc thay thế từ ngữ thô tục bằng từ lịch sự tương đương (dòng 3945-3947).
7. **Định dạng Strict JSON:** Đầu ra agent phải tuân thủ schema JSON nghiêm ngặt: `is_enough` (boolean), `script` (string|null, kịch bản khi đủ dữ kiện), `required_data` (array, danh sách trường còn thiếu cần bổ sung) (dòng 3950-3977).

---

## 4. Chỗ Chưa Rõ

Các điểm thiếu hụt, mâu thuẫn hoặc chưa hoàn thiện trong tài liệu gốc:

1. **Tài liệu đứt đoạn ở cuối:** Tệp dừng đột ngột ở dòng 4000 giữa khối JSON ví dụ Few-Shot (`"field_name": "Đối tượng khán giả",`); mất kịch bản hoàn chỉnh và nội dung sau đó.
2. **Thiếu file ảnh:** Mục 17 (Reflexion) nhắc 3 sơ đồ kiến trúc nhưng thiếu file/link ảnh (dòng 3410, 3430, 3492).
3. **Lỗi mã hóa ký tự (mojibake):** Toàn bộ biểu tượng cảm xúc (emoji) trong tài liệu gốc bị lỗi font/mã hóa khi xuất từ Google Docs (`ðŸ”¹`, `ðŸ“Œ`, `ðŸ’¡`, `ðŸš€`...).
4. **Nhập nhằng thuật ngữ System Role và Developer Role:** Dùng đan xen mà không làm rõ phạm vi áp dụng cho từng nền tảng LLM cụ thể (OpenAI API vs các nền tảng khác).
5. **Kỹ thuật GraphPrompt thiếu tính thực hành:** Mục GraphPrompt (dòng 3715) trình bày lý thuyết GNN thuần túy, không có ví dụ prompt văn bản mẫu và không gắn kết với quy trình kỹ thuật prompt của công ty.
