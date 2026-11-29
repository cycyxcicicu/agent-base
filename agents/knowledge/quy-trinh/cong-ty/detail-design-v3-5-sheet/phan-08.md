---
id: Design:cong-ty-detail-design-v35-phan-08
kind: Design
title: Phần phan-08 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-08 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-08 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-08

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 127-132
- Quy cách cấu hình máy chủ xác thực tập trung — Máy chủ SSO / AAS đề xuất cấu hình: Host name `CSDLQG-SSO-AAS`, HĐH `Windows Server 2016`, CPU `8 Core`, RAM `16 GB`, Hard Disk `C: 40 GB` và `D: 60 GB` — (tr.127).
- Quy chuẩn phân bổ nhóm đĩa ASM cho CSDL Oracle RAC — SAN CSDL phải phân tách rõ 3 nhóm đĩa ASM: `DATA` (chứa data files, temp files, redo logs, undo; tạo lập ban đầu 1x200 GB, sau 5 năm 3x200 GB), `FRA` (chứa Archive logs; tạo lập 1x100 GB, sau 5 năm 3x100 GB), `OCR` (chứa Cluster Voting Disk; tạo lập 3x20 GB, sau 5 năm giữ nguyên 3x20 GB), cả 3 map đồng thời tới cả hai nút DB-01 và DB-02 — (tr.127).
- Chu kỳ và cơ chế sao lưu CSDL định kỳ — CSDL phải thực hiện sao lưu hàng ngày đối với các thay đổi (Incremental backup Level 1), mỗi tuần thực hiện sao lưu toàn bộ một lần (Full backup Level 0), và lưu trữ bản sao lưu tối thiểu trong 01 tháng — (tr.128).
- Công thức tính dung lượng lưu trữ sao lưu dữ liệu tối thiểu 01 tháng — Dung lượng cần để backup trong 1 tháng được tính theo công thức: `(A × 4) + (B × 24) = C GB`, trong đó A là dung lượng backup full (level 0), B là dung lượng backup thay đổi (level 1) tính theo tỷ lệ b% tài sản tăng trưởng trong năm — (tr.128).
- Quy chuẩn phân rã kiến trúc phân lớp từ nghiệp vụ xuống kỹ thuật — Thiết kế kiến trúc chi tiết phải phân rã nhất quán qua 4 lát cắt: Tổng thể (Layer 0) → Nhóm nghiệp vụ (Layer 01) → Chức năng use case (Layer 02) → Tương tác Client-Server (Layer 03) → Thành phần ứng dụng phần mềm (Layer 04 Application Components) — (tr.129).
- Tiêu chuẩn phân tách trách nhiệm tương tác Client - Backend trong thanh toán — Phía Client chỉ giữ vai trò thu nhận thông tin (quét mã, nhập OTP, xác nhận PIN), Backend giữ vai trò giải mã, sinh OTP, xác thực với ngân hàng và trả trạng thái giao dịch — (tr.129).
- Kiến trúc xác thực bảo mật chuẩn Spring Security & OAuth2 — Hệ thống phân quyền và xác thực phải tách biệt rõ ràng giữa hai vùng cấu hình `AuthenticationServer-Configuration` (quản lý token, client, cấp quyền) và `ResourceServer-Configuration` (bảo vệ endpoint, kiểm tra tài nguyên), cùng bộ lọc CORS `SimpleCORSFilter` đứng trước chuỗi lọc Spring Security — (tr.131).
- Trình tự 14 bước cấu hình và luồng xác thực Spring Security — Bắt buộc tuân thủ đúng thứ tự từ đăng ký Bean `UserDetailsService` (00), `PasswordEncoder` (01), nạp vào `WebSecurityConfig` (02), mở `authenticationManagerBean` (03), cấu hình endpoints (04), cấu hình token converter (05), cấu hình clients (06), cấu hình oauthServer (07), cấu hình ResourceServer (08-09), cấu hình HttpSecurity & WebSecurity (10-11), cho tới đón nhận Login request qua `SimpleCORSFilter` (12) và nạp người dùng qua `loadUserByUsername` (13) — (tr.131).
- 12 nguyên tắc chuẩn bảo mật API — Mọi API phải tuân thủ 12 nguyên tắc: HTTPS, OAuth2, WebAuthn, Phân cấp API Key, Phân quyền chặt chẽ, Rate Limiting, Đánh phiên bản v1/v2, Danh sách cho phép (Allowlist), Đối chiếu rủi ro OWASP, Sử dụng API Gateway, Xử lý lỗi không lộ stack trace, Xác thực dữ liệu đầu vào (Input validation) — (tr.132).
- Quy trình xác thực API qua chữ ký số HMAC — Client phải tổng hợp 6 yếu tố (`public app ID`, `request URI`, `request content`, `HTTP method`, `request timestamp`, `nonce`) kết hợp với `API key` bí mật để sinh chữ ký `hmac A`, Web Server tự sinh `hmac B` và so khớp trước khi trả tài nguyên — (tr.132).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 133-138
- Quy tắc ánh xạ kiến trúc sang mã: Thiết kế chi tiết thành phần nghiệp vụ (Business Service trong Application Components) phải được phân rã cụ thể thành cấu trúc gói dịch vụ (Service Structure) gồm controller, service, dao, model, config, exception, validation và log — "6. Service Structure" — (tr.133).
- Tiêu chuẩn phân tách tầng dữ liệu và nghiệp vụ: Tầng Controller gọi Service qua interface, tầng Service gọi Dao qua interface, hiện thực hóa bằng các lớp Impl — "AppUserController -> AppUserService -> AppUserServiceImpl -> AppUserDao -> AppUserDaoImpl" — (tr.133).
- Tiêu chuẩn ghi nhật ký hướng khía cạnh (AOP Logging): Áp dụng Aspect-Oriented Programming để ghi log riêng cho tầng DAO (`DaoLoggingAspect`) và tầng Service/Controller (`ServiceAndControllerLogging`) bằng cách can thiệp qua pointcut — "DaoLoggingAspect, ServiceAndControllerLogging" — (tr.133).
- Tiêu chuẩn quản lý ngoại lệ tập trung: Các lỗi kiểm tra hợp lệ và lỗi nghiệp vụ được bắt và xử lý tập trung qua Exception Handler (`AppUserExceptionController`, `ValidationExceptionHandler`) — "AppUserExceptionController, ValidationExceptionHandler" — (tr.133).
- 5 phương pháp tối ưu hiệu năng API: Cải thiện hiệu năng API bắt buộc cân nhắc 5 kỹ thuật cốt lõi: Phân trang (Pagination), Xử lý bất đồng bộ (Asynchronous Processing), Bộ đệm (Caching), Quản lý hồ bơi kết nối (Connection Pooling), và Cân bằng tải (Load Balancing) — "5 METHODS TO IMPROVE API PERFORMANCE" — (tr.134).
- Tiêu chuẩn phân trang: Chỉ lấy lượng dữ liệu cần thiết để giảm kích thước phản hồi và tăng tốc độ tải — "Fetch only necessary data, reducing response size. Faster loading times for paginated content." — (tr.134).
- Tiêu chuẩn xử lý bất đồng bộ: Sử dụng hàng đợi thông điệp để xử lý đồng thời nhiều tác vụ nặng, giữ giao diện người dùng không bị chặn — "Allows the system to handle multiple tasks concurrently. Users can continue interacting while tasks are processed." — (tr.134).
- Tiêu chuẩn sử dụng bộ nhớ đệm: Dữ liệu đệm phục vụ yêu cầu trực tiếp mà không cần chạm máy chủ/DB, cập nhật cache sau khi đọc từ DB — "Cached data serves requests without hitting the server. Instant access to frequently requested data." — (tr.134).
- Tiêu chuẩn quản lý kết nối cơ sở dữ liệu: Tái sử dụng các kết nối sẵn có để giảm chi phí khởi tạo và chịu tải đồng thời cao hơn — "Reuses existing database connections, reducing overhead. Supports a larger number of concurrent database connections." — (tr.134).
- Tiêu chuẩn cân bằng tải: Phân phối yêu cầu tới nhiều máy chủ để đảm bảo tính liên tục của dịch vụ kể cả khi một số máy chủ gặp sự cố — "Distributes incoming requests across multiple servers. Ensures continuous service even if some servers fail." — (tr.134).
- 9 nguyên tắc vàng cho Microservice: Thiết kế microservice phải tuân thủ: cơ sở dữ liệu độc lập cho từng service, độ chín mã nguồn đồng đều, pipeline đóng gói/build riêng, nguyên tắc trách nhiệm đơn lẻ, đóng gói trong container, thiết kế máy chủ phi trạng thái, thiết kế hướng miền nghiệp vụ (DDD), chia nhỏ giao diện (micro frontend), và điều phối dịch vụ tập trung — "Microservice Best Practices" — (tr.134).
- Quy trình phân loại và lựa chọn Design Pattern: Nhận diện bản chất bài toán trước: Khởi tạo đối tượng -> Creational (Abstract Factory, Builder, Factory, Prototype, Singleton); Lắp ráp cấu trúc -> Structural (Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy); Tương tác và trách nhiệm đối tượng -> Behavioral (Chain of Responsibility, Command, Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, Visitor) — "Essentials Design Patterns" — (tr.135).
- Tiêu chuẩn 20 khái niệm thiết kế hệ thống: Thiết kế hệ thống toàn diện phải bao quát 20 khía cạnh từ phân biệt yêu cầu, nền tảng kiến trúc, lược đồ dữ liệu, bảo mật, tính bền vững mã, tiêu chuẩn kiểm thử, mở rộng, độ tin cậy, tối ưu thời gian hoạt động, quản lý chi phí đến CI/CD — "Top 20 Core Concepts of SYSTEM DESIGN" — (tr.136).
- Tiêu chuẩn viết tắt thiết kế hệ thống: Hệ thống phân tán phải đối chiếu theo định lý CAP (Consistency, Availability, Partition Tolerance), mô hình nhất quán BASE (Basically Available, Soft State, Eventual Consistency) đối lập ACID, nguyên lý thiết kế SOLID, và nguyên lý tối giản KISS — "System Design Acronyms" — (tr.136).
- Quy tắc thiết kế KISS: Ưu tiên xây dựng tính năng đáp ứng chính xác nhu cầu cốt lõi của người dùng một cách đơn giản nhất, tránh ôm đồm phức tạp hóa theo các ý tưởng quá mức của các bên liên quan — "USERS NEEDS vs STAKEHOLDERS IDEAS" — (tr.136).
- Nguyên tắc Trách nhiệm đơn lẻ (SRP): Mỗi lớp chỉ có một trách nhiệm duy nhất để tránh khó hiểu và phức tạp — "một class với trách nhiệm duy nhất, nếu như một class có quá nhiều chắc năng thì nó sẽ trở nên khó hiểu" — (tr.137).
- Nguyên tắc Đóng/Mở (OCP): Không sửa đổi lớp có sẵn mà mở rộng bằng kế thừa, giúp giảm tải kiểm thử hồi quy cho các lớp cũ — "không được sửa đổi một class có sẵn tuy nhiên có thể mở rộng bằng việc kế thừa. Điều này giúp chúng ta có thể tạo ra nhiều class mà hoàn toàn không cần test lại các class cũ, chỉ tập trung test các class mới cùng các tính năng mới." — (tr.137).
- Nguyên tắc Thay thế Liskov (LSP): Các đối tượng lớp con có thể thay thế hoàn toàn cho đối tượng lớp cha mà không làm hỏng tính đúng đắn — "các đối tượng kiểu class con hoàn toàn có thể thay đổi những đối tượng class cha mà không gây ra lỗi gì." — (tr.137).
- Nguyên tắc Phân tách Giao diện (ISP): Chia nhỏ giao diện thành các phần độc lập, gọn nhẹ để dễ quản lý và linh hoạt — "huyến khích việc phân chia các giao diện của một hệ thống thành các phần nhỏ hơn và độc lập với nhau. Mục tiêu chính của nguyên lý phân chia giao diện là tạo ra các giao diện nhỏ gọn, dễ quản lý và linh hoạt." — (tr.137).
- Nguyên tắc Đảo ngược phụ thuộc (DIP): Module cấp cao không phụ thuộc module cấp thấp mà cả hai phụ thuộc abstraction; abstraction không phụ thuộc chi tiết — "Các module cấp cao thì không nên phụ thuộc vào những nhóm modules cấp thấp, và hơn hết cả 2 nên phụ thuộc vào abstraction. Abstraction thì không nên phụ thuộc vào những chi tiết mà nên ngược lại" — (tr.137).
- Tiêu chuẩn thiết kế màn hình Wireframe chi tiết: Phải thể hiện đầy đủ trạng thái tương tác từ màn hình danh sách (Home Page) sang màn hình chi tiết (Article detail), bao gồm breadcrumb điều hướng, sidebar bộ lọc, thanh công cụ tương tác, luồng bình luận đa cấp (reply thread) và hộp nhập bình luận — "Home Page & Article detail" — (tr.138).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 139-140
- Quy trình tuần tự hóa thao tác tương tác qua Message Broker: Khi người dùng thực hiện thao tác tương tác (Like/Dislike), Controller không chỉ cập nhật trực tiếp thực thể dữ liệu (`Article Like`) mà bắt buộc phải bắn sự kiện bất đồng bộ (`UpdateEvent`) sang `MesssageBroker Listener` trước khi phản hồi thành công về giao diện — "Like diagram & dislike diagram" — (tr.139).
- Tiêu chuẩn phản hồi giao diện người dùng: Tầng View sau khi nhận tín hiệu thành công (`Like Successfully` hoặc `Dislike successfully`) từ Controller phải thực hiện bước cập nhật lại chỉ số hiển thị (`Update like info`) tới người dùng cuối — "Update like info" — (tr.139).
- Tiêu chuẩn thiết kế mô hình thực thể quan hệ mạng xã hội/nội dung:
  - Phải tách biệt rõ bảng chứa đối tượng nội dung (`Article`), danh mục (`Category`), nguồn (`Source`) với bảng chứa tương tác người dùng (`LikeArticle`, `LikeComment`, `Comment`) — "ERD" — (tr.139).
  - Bình luận phân cấp đa tầng (nested comments) phải được thiết kế dưới dạng quan hệ đệ quy (self-referencing 1-n) trên chính bảng `Comment` — "Comment 1 --- n Comment" — (tr.139).
  - Tách riêng lượt thích bài viết (`LikeArticle`) và lượt thích bình luận (`LikeComment`) để tối ưu hóa hiệu năng truy vấn và bảo toàn toàn vẹn dữ liệu — "LikeArticle, LikeComment" — (tr.139).
- Tiêu chuẩn phân quyền ma trận (Authorization Matrix): Phân quyền người dùng phải thông qua nhóm người dùng (`UserGroup`) và ánh xạ quyền (`Authorization`) tới từng cấp độ tài nguyên: Danh mục (`Category`), Nguồn bài viết (`Source`), và Bài viết chi tiết (`Article`) — "Authorization & UserGroup" — (tr.139).
- Tiêu chuẩn quản lý giao dịch cơ sở dữ liệu theo nguyên lý ACID: Mọi thiết kế lưu trữ và xử lý giao dịch dữ liệu quan hệ phải đảm bảo đầy đủ 4 tiêu chí: Tính nguyên tử (All or nothing), Tính nhất quán (Bảo toàn mối liên kết và quy tắc toàn vẹn), Tính cô lập (Các giao dịch đồng thời không can nhiễu nhau), và Tính bền vững (Dữ liệu tồn tại vĩnh viễn và sao lưu chống sự cố) — "ACID" — (tr.140).

---

## Biểu mẫu, cột, trường, ID

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 127-132
### 1. Bảng đặc tả cấu hình máy chủ SSO / AAS (tr.127)
- Cột: `STT`, `Thuộc tính / Thành phần`, `Giá trị cấu hình`
- Các trường định danh:
  - `Host name`: `CSDLQG-SSO-AAS`
  - `HĐH`: `Windows Server 2016`
  - `CPU`: `8 Core`
  - `RAM`: `16 GB`
  - `Hard Disk`: Phân vùng `C: 40 GB`, Phân vùng `D: 60 GB`

### 2. Bảng đặc tả cấu hình phân vùng lưu trữ SAN CSDL (ASM Disk Group) (tr.127)
- Cột: `STT`, `ASM Disk Group`, `Dung lượng cần tạo lập hệ thống (GB)`, `Dung lượng cần thiết sau 05 năm (GB)`, `Map tới máy chủ`, `Ghi chú`
- Các trường và giá trị định danh:
  - Nhóm 1: `DATA` | Tạo lập: `1 x 200` | Sau 5 năm: `3 x 200` | Máy chủ: `DB-01`, `DB-02` | Mục đích: `Database data files, temp files, redo logs, undo`
  - Nhóm 2: `FRA` | Tạo lập: `1 x 100` | Sau 5 năm: `3 x 100` | Máy chủ: `DB-01`, `DB-02` | Mục đích: `Archive logs`
  - Nhóm 3: `OCR` | Tạo lập: `3 x 20` | Sau 5 năm: `3 x 20` | Máy chủ: `DB-01`, `DB-02` | Mục đích: `Cluster Voting Disk`

### 3. Biểu mẫu tính dung lượng sao lưu CSDL (tr.128)
- Tham số đầu vào:
  - `A`: Dung lượng tối thiểu sao lưu full (level 0) (Đơn vị: GB).
  - `b`: Tỷ lệ % tài sản/dữ liệu tăng trưởng trong 1 năm (Đơn vị: %).
  - `B`: Dung lượng sao lưu thay đổi (level 1) (Đơn vị: GB).
- Tham số tính toán:
  - `C`: Tổng dung lượng backup trong tối thiểu 1 tháng ($C = 4A + 24B$) (Đơn vị: GB).

### 4. Danh mục Class, Interface, Method cấu hình Xác thực (Spring Security / OAuth2) (tr.131)
- **WebSecurityConfig**:
  - `+globalUserDetails()`
  - `-passwordEncoder()`
  - `+authenticationManagerBean()`
  - `+configure(HttpSecurity http)`
  - `+configure(WebSecurity web)`
- **AppPasswordEncoder**:
  - `+passwordEncoder()`
- **AppUserDetailsService**:
  - Thuộc tính: `-restCall`, `-userDetails`
  - Phương thức: `+loadUserByUsername(String username)`, `+buildUserForAuthentication()`, `+getUserAuthority()`, `+UserAuthentication()`
- **CallRestTemplate**:
  - Thuộc tính: `-resourceBundle`, `-resTemplate`, `-USER_MANAGER`, `-ROLE_MANAGER`, `-callServiceUrl`
  - Phương thức: `+getAllRecords()`, `+getRecordById()`, `+postForSave()`, `+deleteObject()`, `+postForEntity()`
- **AuthorizationServerConfiguration**:
  - Thuộc tính: `-resourceId`, `-accessTokenValiditySeconds`, `-authenticationManager`
  - Phương thức: `+configure(AuthorizationServerEndpointsConfigurer endpoints)`, `+accessTokenConverter()`, `+configure(ClientDetailsServiceConfigurer clients)`, `+configure(AuthorizationServerSecurityConfigurer oauthServer)`
- **ResourceServerConfiguration**:
  - Thuộc tính: `-resourceId`, `-ROOT_PATTERN`
  - Phương thức: `+configure(final ResourceServerSecurityConfigurer resources)`, `+configure(HttpSecurity http)`
- **SimpleCORSFilter**:
  - `+doFilter()`, `+init()`, `+destroy()`

### 5. Cấu trúc các trường sinh chữ ký HMAC (`hmac signature generation algorithm`) (tr.132)
- Trường dữ liệu công khai:
  - `public app ID`: Mã định danh ứng dụng gọi API.
  - `request URI`: Đường dẫn URI của endpoint được gọi.
  - `request content`: Nội dung payload của yêu cầu.
  - `HTTP method`: Phương thức HTTP (`GET`, `POST`, `PUT`, `DELETE`).
  - `request timestamp`: Dấu thời gian tại thời điểm tạo yêu cầu.
  - `nonce`: Chuỗi ngẫu nhiên duy nhất chống tấn công phát lại (Replay attack).
- Trường dữ liệu bí mật:
  - `API key (private key)`: Khóa bí mật chia sẻ giữa Client và Server.
- Giá trị đầu ra:
  - `HMAC signature`: Chữ ký số mã băm bảo mật.

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 133-138
### 1. Cấu trúc trường và phương thức của các Class/Interface trong Service Structure (tr.133)
- **Application**:
  - Phương thức: `main(): void`
- **Annotation Validates** (javax.validation):
  - Kiểm tra hợp lệ dữ liệu trường (annotation validation)
- **ValidatingService**:
  - Phương thức: `validateAppUserName(): void`
- **AppUserNotFoundException**:
  - Lớp ngoại lệ khi không tìm thấy người dùng
- **AppUserExceptionController**:
  - Thuộc tính: `-ValidationMessage`
  - Phương thức: `+notFoundException()`
- **ValidationExceptionHandler**:
  - Thuộc tính: `-valMes`
  - Phương thức: `+handleMethodArgumentNotValid()`
- **User** (model):
  - Thực thể người dùng
- **AppUserDao** & **AppUserDaoImpl**:
  - Thuộc tính: `-sessionFactory`
  - Phương thức:
    - `+getAll()`
    - `+getUserByPermissionID()`
    - `+getUserByID()`
- **AppUserService** & **AppUserServiceImpl**:
  - Thuộc tính: `-userDao`
  - Phương thức:
    - `+getAll()`
    - `+getUserByPermissionID()`
    - `+getUserByID()`
- **AppUserController**:
  - Thuộc tính: `-userService`
  - Phương thức:
    - `+getUserById()`
- **HibernateConf**:
  - Thuộc tính: `-environment`
  - Phương thức:
    - `+getSessionFactory()`
    - `+dataSource()`
    - `+hibernateProperties()`
    - `+getTransactionManager()`
- **DaoLoggingAspect**:
  - Thuộc tính: `-sessionFactory`, `-LOGGER`
  - Phương thức:
    - `+getPrimaryField()`
    - `+getTableMapping()`
    - `+getOldEntity()`
    - `+changeData()`
    - `+beforSave()`
    - `+afterSave()`
    - `+afterThrowException()`
- **ServiceAndControllerLogging**:
  - Thuộc tính: `-LOGGER`
  - Phương thức:
    - `+AnnotationPointcut()`
    - `+PackagePointcut()`
    - `+controllerLogAround()`

### 2. Các trường dữ liệu và phần tử giao diện Wireframe (tr.138)
- **Home Page**:
  - Header: Icon địa cầu kèm số thông báo (`15`), `Username`, Ô tìm kiếm (`Search [Q]`).
  - Sidebar: `Article Categories` với các hộp kiểm `Category 1`, `Category 2`, `Category 3` (Checked), `Category 4`, liên kết `Show all`.
  - Khối thẻ bài viết:
    - Tên danh mục (`Category`)
    - Tiêu đề bài viết (`[Article Title] - Title of hottest article`)
    - Ngày giờ đăng bài: Định dạng `dd/mm/yyyy hh:mm GMT + 7`
    - Ảnh tóm tắt (`Article image`)
    - Nội dung tóm tắt bài viết (`Article summary content`)
    - Chỉ số số lượt thích (`100`), số lượt bình luận (`30`)
    - Nút hành động: `Like`, `Comment`
  - Khối xem trước bình luận (trong thẻ bài viết):
    - Mã/Tên người bình luận: `User - 01`
    - Nội dung: `Newest/ hottest comment`
    - Nút hành động: `Like/ dislike`, `Comment`
- **Article detail**:
  - Breadcrumb: `Home Page` > `Category` > `Article short title`
  - Floating action bar: Nút thích (`5`), nút bình luận, nút thêm (`(+)`)
  - Vùng bài viết chi tiết:
    - Tiêu đề đầy đủ (`Article Full Title`)
    - Ngày giờ đăng (`dd/mm/yyyy hh:mm GMT + 7`)
    - Tóm tắt (`Article summary content`)
    - Nội dung chi tiết (`Detail content`)
    - Ảnh minh họa (khung tranh bo góc cam)
    - Tác giả (`Author: ...................`)
    - Nguồn bài viết (`Source: http://www.article.source.`)
    - Nút `Like`
  - Vùng bình luận (Comment thread):
    - Bình luận gốc: Tên `User 01`, nội dung `Comment...`, lượt thích (`10`), nút `Like/ dislike`, nút `Reply`, ngày giờ `dd/mm/yyyy hh:mm GMT +7`.
    - Phản hồi lồng cấp (Nested reply): Tên `User 02`, nội dung `@User 01 reply...`, lượt thích (`10`), nút `Like/ dislike`, nút `Reply`, ngày giờ `dd/mm/yyyy hh:mm GMT +7`, icon thao tác `Edit`, `Delete`.
    - Ô nhập bình luận mới: Tên `Username`, ô nhập văn bản `Insert comment...`.

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 139-140
### 1. Các thành phần và thông điệp trong Sequence Diagram (tr.139)
- **Tác nhân và Lifeline**:
  - `User` (Actor)
  - `HomePage View` (Boundary)
  - `Like Controller` (Control - trong ảnh ghi `Like Contholler`)
  - `MesssageBroker Listener` (Queue / Listener - trong ảnh ghi `MesssageBroker Listérner`)
  - `Article Like` (Entity / Service)
- **Danh sách thông điệp Like diagram**:
  - `Like` (User -> HomePage View)
  - `Like` (HomePage View -> Like Controller)
  - `update` (Like Controller -> Article Like)
  - `Update successfully` (Article Like --> Like Controller)
  - `UpdateEvent` (Like Controller -> MesssageBroker Listener)
  - `GetSuccessfully` (MesssageBroker Listener --> Like Controller)
  - `Like Successfully` (Like Controller --> HomePage View)
  - `Update like info` (HomePage View --> User)
- **Danh sách thông điệp dislike diagram**:
  - `Dislike` (User -> HomePage View)
  - `Dislike` (HomePage View -> Like Controller)
  - `update` (Like Controller -> Article Like)
  - `Update successfully` (Article Like --> Like Controller)
  - `UpdateEvent` (Like Controller -> MesssageBroker Listener)
  - `GetSuccessfully` (MesssageBroker Listener --> Like Controller)
  - `Dislike successfully` (Like Controller --> HomePage View)
  - `Update like info` (HomePage View --> User)

### 2. Các thực thể và trường khóa suy xuất trong ERD (tr.139)
- **Category**: Thực thể danh mục (Khóa chính đại diện: Category ID; liên kết tới Article, Authorization).
- **Source**: Thực thể nguồn bài viết (Khóa chính đại diện: Source ID; liên kết tới Article, Authorization).
- **Article**: Thực thể bài viết (Khóa chính đại diện: Article ID; Khóa ngoại: Category ID, Source ID, User ID; liên kết tới Comment, LikeArticle, Authorization).
- **Comment**: Thực thể bình luận (Khóa chính đại diện: Comment ID; Khóa ngoại: Article ID, User ID, Parent Comment ID [tự tham chiếu]; liên kết tới LikeComment).
- **LikeArticle**: Thực thể lượt thích bài viết (Khóa ngoại: Article ID, User ID).
- **LikeComment**: Thực thể lượt thích bình luận (Khóa ngoại: Comment ID, User ID).
- **User**: Thực thể người dùng (Khóa chính đại diện: User ID; Khóa ngoại: UserGroup ID; liên kết tới Article, Comment, LikeArticle, LikeComment).
- **UserGroup**: Thực thể nhóm người dùng (Khóa chính đại diện: UserGroup ID; liên kết tới User, Authorization).
- **Authorization**: Thực thể phân quyền truy cập (Khóa ngoại: UserGroup ID, Category ID, Source ID, Article ID).

### 3. Các thành phần mô hình ACID (tr.140)
- **Atomicity**: Thao tác ghi tuần tự (`write 1`, `write 2`, `write 3`, `write 4`) trong một `Transaction`, kết quả `commit all or nothing`.
- **Consistency**: Trạng thái trước giao dịch (`consistent state A`), bộ điều chuyển (`Transactions`), trạng thái đích (`consistent state B`).
- **Isolation**: Các giao dịch đồng thời độc lập (`Transaction A` với `write 1, 2`; `Transaction B` với `write 3, 4`), cơ chế cách ly (`isolated`).
- **Durability**: Giao dịch đã xác nhận (`1. commit`), hệ thống lưu trữ (`DB`), cơ chế bản sao phân tán (`2. replicated` tới `replica a`, `replica b`).

---

## Liên kết

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 127-132
- **Liên kết nội bộ tài liệu S04**:
  - Bảng cấu hình máy chủ SSO/AAS và cấu hình SAN CSDL (tr.127) hiện thực hóa các nguyên tắc tính toán ở trang 125 và 126 (phần c021).
  - Cơ chế tính toán sao lưu định kỳ (tr.128) hoàn thiện mục `Backup dữ liệu` đã nêu trong khung cấu trúc System sizing ở trang 124 (phần c021).
  - Phân rã kiến trúc từ `Layer 01` đến `Layer 04 Application Components` (tr.129, tr.130) đóng vai trò bản đồ định vị cho thiết kế chi tiết `5. Xác thực` (tr.131) và `6. Service Structure` (ở trang 133 của phần c023).
  - Kiến trúc xác thực Spring Security (tr.131) kết nối trực tiếp với các quy tắc thiết kế Secure Web API ở trang 132 và các mẫu thiết kế hướng đối tượng / Design Patterns ở phần c023 (trang 133-135).
- **Liên kết với chuẩn công nghệ bên ngoài**:
  - ByteByteGo: Nguồn đồ họa tham chiếu "12 Tips for API Security" và "How to Design Secure Web API?" (tr.132).
  - Spring Security Framework: Chuẩn kiến trúc xác thực và ủy quyền trên nền tảng Java Spring Boot / Spring Security 5 kết hợp OAuth2.

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 133-138
- **Liên kết nội tại tài liệu S04**:
  - `4. Application Components` (trang trước) liên kết trực tiếp với `6. Service Structure` (tr.133) qua khối `Business Service`.
  - Màn hình Wireframe `Home Page` liên kết với `Article detail` qua hành động nhấp chọn thẻ bài viết (tr.138).
  - Khái niệm ACID trong bảng so sánh BASE (tr.136) dẫn trực tiếp sang nội dung chi tiết về ACID ở trang tiếp theo (tr.140 của phần c024).
  - Sơ đồ tương tác bài viết (Like, Comment, Category) trong Wireframe (tr.138) là cơ sở thiết kế cho Sequence Diagram (Like/Dislike diagram) và ERD ở trang 139 (phần c024).
- **Liên kết nguồn tham khảo bên ngoài**:
  - `blog.amigoscode.com`: Nguồn sơ đồ 5 phương pháp tối ưu hiệu năng API (tr.134).
  - `blog.bytebytego.com`: Nguồn sơ đồ 9 thực hành Microservice và từ viết tắt thiết kế hệ thống CAP/BASE/SOLID/KISS (tr.134, tr.136).
  - `DesignGurus.io`: Nguồn sơ đồ Essentials Design Patterns (tr.135).
  - `tutort academy` (Manu Agrawal): Nguồn 20 khái niệm cốt lõi thiết kế hệ thống (tr.136).
  - `@mayank ahuja`: Nguồn sơ đồ Software Design Principles (tr.137).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 139-140
- **Liên kết nội bộ tài liệu S04**:
  - Giao diện `Home Page` và `Article detail` ở trang 138 (phần c023) là nguồn gốc trực tiếp sinh ra các tương tác người dùng `Like` và `Dislike` được mô hình hóa trong hai Sequence Diagram ở trang 139 (phần c024).
  - Các phần tử dữ liệu hiển thị trên Wireframe ở trang 138 (`Article Title`, `Category`, `Author`, `Source`, `Comment`, `Like`, `User 01`, `User 02`) được ánh xạ đầy đủ và trực tiếp vào 9 thực thể trong sơ đồ `ERD` ở trang 139.
  - Khái niệm đối chiếu `ACID` (RDBMS golden standard) so với `BASE` ở trang 136 (phần c023) được định nghĩa và phân tích bản chất chi tiết tại trang 140.

---

## Chỗ chưa rõ

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 127-132
- **Lỗi chính tả và thiếu sót thông tin trong tài liệu gốc**:
  - Trang 127: Dòng ghi chú của Bảng cấu hình SAN viết: `Database data files, temp files, redo logs, undo` nhưng cột Map tới máy chủ chỉ ghi tên logic `DB-01`, `DB-02` mà không ghi rõ IP cụ thể trên bảng (mặc dù mục lục có mục `IP máy chủ`).
  - Trang 128: Trong câu `Dung lượng thiểu cần để thực hiện backup full (level 0)`, tài liệu viết thiếu chữ "tối" (đúng phải là "Dung lượng tối thiểu").
  - Trang 128: Trong công thức `b % tài sản tăng trưởng trong 1 năm tạm tính`, từ "tài sản" có thể là lỗi sao chép ngữ cảnh nghiệp vụ Quản lý tài sản (QLTS), về kỹ thuật định cỡ CSDL ngữ cảnh chuẩn phải là "dữ liệu" hoặc "dung lượng".
  - Trang 128: Các biến `A`, `b`, `B`, `C` trong slide chỉ là công thức ký hiệu mẫu (`~ A GB`, `b %`, `~ B GB`), chưa có giá trị số cụ thể cho một hệ thống thực tế.
  - Trang 131: Trong class `DaoLoggingAspect` (nêu tại Service Structure kết nối từ trang 130 sang 133) có hàm ghi tên `+beforSave()` viết thiếu chữ cái 'e'.
  - Trang 132: Slide 132 không có tiêu đề slide dạng chữ text ở header, toàn bộ nội dung là ảnh chụp từ nguồn ByteByteGo.
- **Kiểm chứng hình ảnh**: Đã mở và kiểm tra toàn bộ 6 ảnh (`tr127.jpg` đến `tr132.jpg`). Mọi sơ đồ phân lớp, sơ đồ lớp UML, sơ đồ luồng dữ liệu và chữ trong infographic bảo mật đều được đọc trực tiếp và trích xuất đầy đủ, không có hình nào không xem được.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 133-138
- **Lỗi chính tả nguyên văn trong tài liệu gốc**:
  - Trang 133: Trong class `DaoLoggingAspect`, phương thức ghi là `+beforSave()` (thiếu chữ 'e', đúng chuẩn tiếng Anh là `beforeSave`).
  - Trang 136: Tại mục 12 (`Performance Enhancements`), ba gạch đầu dòng liệt kê trong hình ảnh bị in lặp lại y hệt nội dung của mục 13 (`Cost Management`): `Hardware TCO assessment`, `Licensing fee evaluation`, `Scalability cost forecasting`.
  - Trang 137: Tại nguyên lý S, tài liệu viết: "nếu như một class có quá nhiều chắc năng" (lỗi chính tả tiếng Việt: "chắc năng" thay vì "chức năng").
  - Trang 137: Tại nguyên lý L, tài liệu dịch Liskov Substitution Principle thành "Nguyên tắc phân vùng Liskov" (thay vì "Nguyên tắc thay thế Liskov").
  - Trang 137: Tại nguyên lý I, tài liệu viết thiếu chữ cái đầu câu: "huyến khích việc phân chia..." (thiếu chữ 'K', đúng là "Khuyến khích").
- **Kiểm chứng hình ảnh**: Tất cả 6 ảnh (`tr133.jpg` đến `tr138.jpg`) đã được mở và đọc toàn bộ chi tiết, không có ảnh nào không xem được.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 139-140
- **Lỗi chính tả nguyên văn trong tài liệu gốc**:
  - Trang 139: Trên cả hai Sequence Diagram (Like diagram và dislike diagram), tên lifeline của Controller bị gõ sai chính tả thành `Like Contholler` (thay vì `Like Controller`).
  - Trang 139: Tên lifeline của Message Broker Listener bị gõ sai và có dấu lạ: `MesssageBroker Listérner` (thừa chữ s trong Message và có dấu sắc trên chữ e trong Listener).
  - Trang 140: Trong phần định nghĩa chữ viết tắt ACID, văn bản bị dính chữ: "viết tắt của bốn từAtomicity" (thiếu dấu cách giữa "từ" và "Atomicity").
  - Trang 140: Trong đoạn văn giải thích về Atomicity, văn bản bị lỗi font chữ/khoảng trắng dính từ: "có thểhiểu", "vềdữliệu", "sẽkhông", "bất kỳsựthay đổi", "nếu có sựcốtiến trình".
- **Kiểm chứng hình ảnh**: Cả 2 ảnh (`tr139.jpg` và `tr140.jpg`) đã được mở và đọc toàn bộ chi tiết sơ đồ, thực thể, nhãn và văn bản, không có ảnh nào không xem được.
