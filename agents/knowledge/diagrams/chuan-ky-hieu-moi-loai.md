# Chuẩn ký hiệu và đặt tên cho mọi loại sơ đồ

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc mẫu công ty (`quy-trinh-ve-so-do-bang-json.md` mục 4) thì theo các nơi đó.

Tra ngày 30/12/2026, xem lại 30/03/2027. **[C]** chuẩn, đã đọc nguồn. **[C2]** nguồn thứ cấp hoặc đoạn trích. **[TL]** thông lệ. **[?]** chưa kiểm chứng. Ý không gắn nhãn là [TL]. UML dựa trên uml-diagrams.org, chưa đối chiếu văn bản OMG. Khóa nguồn `S:x` ở cuối file.

## Cách dùng (bắt buộc khi phân tích và vẽ)

1. Chọn loại theo **Hỏi** (câu hỏi sơ đồ trả lời).
2. Thu đủ **Phân tích** (đầu vào) từ code, cấu hình, tài liệu. Thiếu thì hỏi, không đoán.
3. Vẽ theo **Hình**, **Đường**, **Tên**.
4. Soát **Lỗi** trước khi nộp. Không nói một quy tắc [TL] hoặc [?] là chuẩn.

Quy tắc chung [TL]: việc làm = động từ + đối tượng; vật, người, nơi chứa = danh từ; trạng thái, sự kiện đã xảy ra = tình trạng. UML không bắt buộc điều này.

Gọi từ giao diện qua gateway: `Frontend → API Gateway → OrderService`, phản hồi đi ngược đúng đường. Sơ đồ tổng quan được lược gateway nếu ghi rõ. BPMN tránh tên dịch vụ kỹ thuật [C] (S:CAM).

## A. UML

### 1. Use case
- Hỏi: ai dùng hệ thống để được gì. Phân tích: ranh giới, tác nhân, mục tiêu.
- Hình [C]: elip, người que hoặc «actor», khung subject.
- Đường [C]: tác nhân với UC liền; «include» đứt đầu mở, gốc → phần được gộp; «extend» đứt đầu mở, phần mở rộng → gốc; kế thừa liền tam giác rỗng về cha.
- Tên: `Lọc đơn hàng` (sai `Màn hình lọc`); tác nhân là vai, không phải tên người.
- Lỗi: `extend` ngược; coi use case là bước xử lý. Nguồn: S:INC, S:EXT.

### 2. Activity
- Hỏi: thứ tự, rẽ nhánh, song song. Phân tích: sự kiện bắt đầu, hành động, điều kiện, đường lỗi, ai làm.
- Hình [C]: hành động bo góc; bắt đầu chấm đặc; activity final vòng có chấm; flow final vòng X; decision/merge thoi; fork/join thanh; làn.
- Đường [C]: liền, đầu mở, guard `[ ]`.
- Tên: `Kiểm tra tồn kho` (sai `Tồn kho`).
- Lỗi [C]: dùng merge để đồng bộ song song; lẫn flow final với activity final. "Một điểm kết thúc", "nét đứt khi sang làn" là luật công ty, không phải UML. Nguồn: `assets/uml/activity-diagram/`.

### 3. Sequence
- Hỏi: ai gọi ai theo thời gian, một kịch bản. Phân tích: bên tham gia, lời gọi, trả về, đồng bộ hay không, lỗi, transaction, lấy từ code hoặc log.
- Hình [C]: lifeline, execution bar, X hủy, khung `alt`/`opt`/`loop`/`break`/`ref`.
- Đường [C]: sync liền đầu đặc; async liền đầu mở; reply đứt đầu mở; create đứt đầu mở; lost message kết ở chấm đen.
- Tên: `:OrderService` (sai `Xử lý đơn`); thông điệp `createOrder(req)` hoặc `POST /orders`; reply ghi dữ liệu.
- Lỗi: reply nét liền; gửi hàng đợi vẽ đầu đặc; bỏ gateway, broker có thật. Nguồn: S:MSG.

### 4. Communication
- Hỏi: đối tượng liên kết thế nào khi cộng tác. Phân tích: bên tham gia, liên kết, thứ tự lồng.
- Hình, đường [C]: khối không đường đời; liên kết liền; số `1`, `1.1`; `2a`/`2b` song song; `[guard]`; `*` lặp.
- Lỗi: đánh số phẳng; cần `alt` phức tạp thì chuyển sang sequence. Nguồn: `assets/uml/communication-diagram/`.

### 5. Class
- Hỏi: có kiểu nào, liên hệ cấu trúc ra sao. Phân tích: mức domain hay cài đặt, danh từ nghiệp vụ, trách nhiệm, bội số.
- Hình [C]: hộp ba ngăn, «interface», abstract in nghiêng, static gạch chân.
- Đường [C]: association liền (**mặc định không mũi tên**, mũi tên chỉ khi nói navigability); aggregation thoi rỗng, composition thoi đặc, đặt ở phía chứa; generalization liền tam giác rỗng; realization đứt tam giác rỗng; dependency đứt đầu mở, bên dùng → bên cung cấp.
- Tên: danh từ viết hoa đầu [C], số ít [TL]; hàm là động từ.
- Lỗi: lẫn aggregation với composition; mũi tên kế thừa ngược. Nguồn: S:CLS, S:AGG, S:COMP, S:REAL.

### 6. Object
- Hỏi: tại một thời điểm có đối tượng nào, giá trị gì. Phân tích: chọn thời điểm, dữ liệu mẫu, không dùng dữ liệu cá nhân thật.
- Hình [C]: `ten : Lớp` gạch chân, slot `thuộc tính = giá trị`; link liền.
- Lỗi: vẽ hàm, vẽ bội số. Nguồn: S:OBJ.

### 7. Composite structure
- Hỏi: bên trong một classifier có part, port nào.
- Hình, đường [C]: part viền liền (đứt nếu không sở hữu), port ô vuông trên biên, connector liền, ball-and-socket.
- Tên: `engine : Engine`. Lỗi: vẽ connector thành dependency. Nguồn: S:PART, S:PORT.

### 8. Component
- Hỏi: khối thay thế được nào, cung cấp và cần gì. Phân tích: module thật, giao diện.
- Hình [C]: «component», lollipop (cung cấp), socket (cần), port.
- Đường [C]: liền tới giao diện; dependency đứt đầu mở, bên dùng → bên được dùng.
- Tên: danh từ. Lỗi: đảo ball với socket; trộn máy chủ vào. Nguồn: `assets/uml/component-diagram/`.

### 9. Deployment
- Hỏi: artifact chạy ở nút nào. Phân tích: môi trường, máy, runtime, artifact, cổng, giao thức.
- Hình [C]: nút khối 3D, «device», execution environment, «artifact».
- Đường [C]: communication path liền; «deploy» là dependency; «manifest» đứt đầu mở.
- Lỗi: đặt thẳng component lên nút (UML 2.x triển khai artifact). Nguồn: S:DEP.

### 10. Package
- Hỏi: gói nào phụ thuộc gói nào. Phân tích: cây thư mục, câu import thật.
- Đường [C]: dependency đứt đầu mở; «import» từ gói nhập → gói được nhập; «merge» từ gói nhận → gói được gộp.
- Lỗi: đảo chiều, bỏ sót vòng. Nguồn: S:PIMP, S:PMERGE.

### 11. Profile
- Hỏi: stereotype nào mở rộng UML.
- Đường [C]: extension liền, tam giác **đặc** về metaclass; «apply» đứt đầu mở.
- Lỗi: dùng mũi tên kế thừa. Nguồn: S:PEXT.

### 12. State machine
- Hỏi: một đối tượng có trạng thái nào, gì làm đổi. Phân tích: đúng một đối tượng, trạng thái, sự kiện, guard, hiệu ứng, chuyển bị cấm.
- Hình [C]: trạng thái bo góc (entry/do/exit), initial, final, choice, fork/join, history, terminate.
- Đường [C]: `sự kiện [guard] / hiệu ứng`.
- Tên: `Đang giao` (sai `Giao hàng`).
- Lỗi [C]: initial có guard hoặc trigger (trừ sự kiện tạo đối tượng); choice không nhánh nào đúng. Nguồn: `assets/uml/state-machine-diagram/`.

### 13. Protocol state machine
- Hỏi: thao tác nào hợp lệ ở trạng thái nào.
- Hình, đường [C]: ghi {protocol}; `[tiền điều kiện] thao_tác() / [hậu điều kiện]`; không entry/exit/do, không history, không hiệu ứng.
- Lỗi: ghi hành động sau `/`. Nguồn: S:PSM.

### 14. Timing
- Hỏi: trạng thái đổi theo thời gian, giới hạn nào. Phân tích: đơn vị, giới hạn đo được.
- Hình [C]: đường đời ngang, thước thời gian, ràng buộc `{1s..6s}`. Lỗi: thiếu đơn vị. Nguồn: `assets/uml/timing-diagram/`.

### 15. Interaction overview
- Hỏi: các tương tác nối theo luồng nào.
- Hình, đường [C]: khung `ref` hoặc interaction, initial/final/decision/merge/fork/join, control flow; rẽ và gộp lồng đúng cặp.
- Lỗi: trộn action. Nguồn: `assets/uml/interaction-overview-diagram/`.

### 16. Information flow
- Hỏi: thông tin gì đi đâu, chưa nói cách và thứ tự [C].
- Đường [C]: đứt đầu mở «flow», nguồn → đích. Tên: danh từ.
- Lỗi: đọc như trình tự. Nguồn: S:IFLOW.

### 17. Manifestation
- Hỏi: artifact nào hiện thực phần tử nào. Đường [C]: đứt đầu mở «manifest», artifact → phần tử. Không phải loại sơ đồ chính thức [C].

### 18. Model
- Hỏi: hệ thống nhìn từ góc hoặc tầng nào. Hình [C]: package có tam giác nhỏ hoặc «model», nối bằng dependency. Nguồn: S:MODEL.

## B. Ngoài UML

### 19. BPMN
- Hỏi: quy trình xuyên vai, tổ chức. Phân tích: pool, lane, sự kiện đầu cuối, task, gateway, message, ngoại lệ.
- Hình: sự kiện tròn, task bo góc, gateway thoi; boundary event không ngắt viền đứt [C].
- Đường [C2]: sequence flow liền đầu đặc, chỉ trong một pool; message flow đứt, chỉ giữa hai pool.
- Tên [C] (S:CAM): task động từ + đối tượng (`Kiểm tra hóa đơn`, sai `Xử lý hóa đơn`); event là trạng thái (`Hóa đơn bị từ chối`); gateway XOR là câu hỏi, nhánh là câu trả lời; không đặt tên gateway song song và gateway gộp; lane là vai hoặc hệ thống.
- Lỗi: sequence flow xuyên pool; dùng tên lớp, hàm; gateway làm việc của task.

### 20. Swimlane flowchart
- Hỏi: ai làm bước nào, bàn giao đâu. Phân tích: vai, bước, quyết định, bàn giao, lỗi.
- Hình: terminator, chữ nhật, thoi, làn; mũi tên, nhãn nhánh. Tên: `Duyệt đơn`, làn là danh từ.
- Lỗi: nhánh không nhãn; lẫn làn vai với làn lớp. ISO 5807 [C2].

### 21. DFD
- Hỏi: dữ liệu vào, biến đổi, lưu ở đâu; không diễn tả thứ tự. Phân tích: thực thể ngoài, tiến trình, kho, dòng; vẽ context rồi phân rã.
- Hình: Yourdon và Gane-Sarson khác nhau [?]; chọn một.
- Đường [C2]: nhãn là tên dữ liệu; thực thể ngoài và kho không nối thẳng.
- Tên [C2]: tiến trình `Tính phí`, dòng và kho là danh từ.
- Lỗi [C2]: tiến trình chỉ vào không ra, chỉ ra không vào, ra nhiều hơn vào cho phép. Nguồn: S:DFD.

### 22. ERD
- Hỏi: thực thể, quan hệ, bội số. Phân tích: khóa, min và max, mức khái niệm hay vật lý; có schema thì đọc schema.
- Crow's foot [C2]: ký hiệu sát thực thể là max, phía trong là min; vòng = 0, vạch = 1, chân quạ = nhiều.
- Chen [C2]: thực thể chữ nhật, quan hệ thoi, thuộc tính elip, thực thể yếu viền đôi, đa trị elip đôi, dẫn xuất elip đứt.
- Tên: bản vật lý dùng tên thật `order_item`.
- Lỗi: thiếu min; nhiều-nhiều ở mức vật lý không có bảng nối. Nguồn: S:CROW.

### 23. WBS
- Hỏi: toàn bộ phạm vi gồm sản phẩm bàn giao nào. Phân tích: phạm vi đã duyệt, tiêu chí nghiệm thu.
- Hình: cây, đường là "cha gồm con", không phải trình tự. Quy tắc [C2]: theo sản phẩm bàn giao, luật 100%.
- Tên: `Màn hình lọc đơn` (sai `Làm màn hình`); PMI có cả WBS theo giai đoạn nên "chỉ danh từ" là [TL].
- Lỗi: biến thành Gantt. Nguồn: S:PMI.

### 24. Cây chức năng
- Hỏi: chức năng chia cấp ra sao. Phân tích: chức năng gốc, use case.
- Hình: cây cha → con. Tên: `Quản lý người dùng` (sai `Người dùng`). Lỗi: trộn màn hình, phòng ban. Nguồn: S:IDEF0 (IDEF0 bắt buộc động từ nhưng không phải cây) [C2].

### 25. User story map
- Hỏi: hành trình và đợt phát hành gồm gì. Phân tích: người dùng, hoạt động, task, mục tiêu đợt.
- Hình [C]: lưới thẻ, hoạt động ở trên, task ở dưới; không mũi tên. Trái sang phải theo dòng kể, trên xuống theo ưu tiên [C2].
- Tên: động từ (`gửi tin`, `đọc tin`) [C]. Lỗi: thành backlog phẳng. Nguồn: S:PATTON.

### 26. Site map
- Hỏi: có trang nào, nhóm ra sao. Phân tích: kiểm kê nội dung. Đường là phân cấp, không phải điều hướng [C2]. Tên danh từ. Lỗi: lẫn user flow.

### 27. Screen flow
- Hỏi: qua màn nào để xong việc. Phân tích: mục tiêu, điểm vào, quyền, trạng thái lỗi và rỗng.
- Hình: wireframe nối kiểu lưu đồ (wireflow) [C]. Đường: một chiều từ chỗ bấm tới màn kế, ghi hành động (`Bấm "Đặt hàng"`).
- Tên: màn là danh từ. Lỗi: thiếu đường quay lại, đường lỗi. Nguồn: S:WIREFLOW.

### 28. Wireframe, mockup
- Hỏi: màn có gì, ưu tiên gì; wireframe ít chi tiết, mockup gần thật [C2]. Phân tích: nội dung, hành động chính, dữ liệu, trạng thái.
- Tên: nút là động từ (`Lưu`), trường là danh từ. Lỗi: chữ giả, không chú hành vi.

### 29. Persona card
- Hỏi: thiết kế cho ai [C]. Phân tích: dữ liệu phỏng vấn, khảo sát.
- Hình: thẻ mục tiêu, khó khăn, bối cảnh. Không dùng tên khách thật. Lỗi: bịa không có dữ liệu. Nguồn: S:PERSONA.

### 30. C4
- Hỏi: kiến trúc ở mức context, container, component hay code. Phân tích: chọn mức, người dùng, hệ ngoài, công nghệ, giao thức.
- Hình: C4 không quy định [C]; phần tử ghi loại, mô tả, công nghệ; có tiêu đề và chú giải [C].
- Đường [C]: một chiều, nhãn khớp chiều, giữa container ghi giao thức: `Gửi yêu cầu tạo đơn [JSON/HTTPS]` (sai `Uses`).
- Lỗi: trộn mức; đường hai đầu. Nguồn: S:C4. Tiêu đề trên hình theo C4 khác mẫu công ty (đặt ở văn bản).

### 31. Network
- Hỏi: thiết bị, vùng mạng nối ra sao. Phân tích: VLAN, subnet, firewall, cân bằng tải, cổng.
- Hình: UML không có ký hiệu mạng riêng [C]; dùng nút và icon hãng. Đường ghi giao thức, cổng.
- Tên danh từ (`fw-dmz-01`). Lỗi: thiếu ranh giới tin cậy; lộ IP, mật khẩu thật.

### 32. Kiến trúc đám mây
- Hỏi: dịch vụ nào, vùng nào, gọi sao. Phân tích: account, region, VPC, subnet, dịch vụ, luồng.
- Hình: icon hãng; Azure cấm cắt, lật, xoay, bóp méo icon [C], AWS tương tự [C2].
- Đường [C] (S:AZWAF): luôn có chiều, tránh hai đầu, từ bên khởi xướng tới bên phụ thuộc.
- Lỗi: icon không có chữ. Nguồn: S:AZICON, S:AWS.

### 33. Cây yêu cầu
- Hỏi: yêu cầu tách thế nào, thỏa và kiểm bằng gì. Phân tích: yêu cầu có mã, nguồn, test.
- Đường [C2]: containment vòng chữ thập phía cha; «deriveReqt», «satisfy», «verify», «refine» nét đứt; chiều từng loại [?].
- Tên: `R-12 Trả kết quả lọc trong 2 giây` (sai `R-12 Nhanh`). Lỗi: trộn giải pháp; yêu cầu không test được. Nguồn: S:SYSML.

### 34. MVVM, phân tầng
- Hỏi: tầng nào biết tầng nào. Phân tích: tầng, lớp, chiều import thật.
- Đường [C]: View biết ViewModel, ViewModel biết Model, Model không biết hai tầng kia. Chú giải rõ mũi tên là phụ thuộc hay dữ liệu.
- Lỗi: Model gọi View. Nguồn: S:MVVM, S:FOWLER.

## Chưa xác minh

Chưa đọc được nội dung: PDF BPMN 2.0.2, ISO 5807, PMI Practice Standard, đặc tả SysML, bài gốc của Chen. DFD, ERD, WBS, site map, cây yêu cầu dựa nhiều vào nguồn thứ cấp.

## Nguồn

U = `https://www.uml-diagrams.org`

- S:INC U/use-case-include.html · S:EXT U/use-case-extend.html · S:MSG U/interaction-message.html
- S:CLS U/class.html · S:AGG U/aggregation.html · S:COMP U/composition.html · S:REAL U/realization.html · S:OBJ U/object.html
- S:PART U/composite-structure-diagrams/part.html · S:PORT U/port.html · S:DEP U/deployment-diagrams.html
- S:PIMP U/package-import.html · S:PMERGE U/package-merge.html · S:PEXT U/profile-extension.html
- S:PSM U/protocol-state-machine-diagrams.html · S:IFLOW U/information-flow-elements.html · S:MODEL U/package-diagrams/model.html
- S:CAM https://docs.camunda.io/docs/components/best-practices/modeling/naming-bpmn-elements/
- S:DFD https://allannait.github.io/anap1525/dfd/rules.html · https://www.ibm.com/think/topics/data-flow-diagram
- S:CROW https://opendsa-server.cs.vt.edu/ODSA/Books/Database/html/ERDNotations.html
- S:PMI https://www.pmi.org/blog/work-breakdown-structure · S:IDEF0 https://en.wikipedia.org/wiki/IDEF0
- S:PATTON https://www.jpattonassociates.com/the-new-backlog/
- S:WIREFLOW https://www.nngroup.com/articles/wireflows/ · S:PERSONA https://www.nngroup.com/articles/persona/
- S:C4 https://c4model.com/diagrams/notation
- S:AZICON https://learn.microsoft.com/en-us/azure/architecture/icons/ · S:AZWAF https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-diagrams
- S:AWS https://aws.amazon.com/architecture/icons
- S:SYSML https://en.wikipedia.org/wiki/Requirement_diagram
- S:MVVM https://learn.microsoft.com/en-us/dotnet/architecture/maui/mvvm · S:FOWLER https://martinfowler.com/bliki/PresentationDomainDataLayering.html
