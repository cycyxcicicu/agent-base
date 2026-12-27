# Giao thức ủy thác cho Antigravity qua agy-bridge (agy-delegation)

Khuôn mẫu prompt: xem [delegation-prompt.md](file:///Users/ducnvh/Documents/agent-base/agents/protocols/delegation-prompt.md). Tầng model: xem [model-policy.md](file:///Users/ducnvh/Documents/agent-base/agents/protocols/model-policy.md). `model-policy.md` ánh xạ tầng strong/standard/fast sang model của Kilo qua `agents/models.txt`; mục 3 dưới đây chọn model của `agy` và độc lập với bảng đó. Hai bên khớp ở ba nguyên tắc: nâng tầng sau 2 lần thất bại, không hạ tầng cho review/bảo mật, reviewer không yếu hơn người viết.

## 1. Vai trò
| Bên | Làm | Không làm |
|---|---|---|
| AI chỉ đạo (Claude, Codex, Gemini...) | Hiểu yêu cầu, viết brief ngắn ra file, chọn model, chạy MỘT lệnh bridge, đọc 3 dòng kết quả, chạy cổng kiểm bằng máy, báo người dùng ngắn gọn | Không tự viết tài liệu/mã/sơ đồ dài, không đọc log dài, không đổi luật khi agy đang chạy, không dọn/xóa/commit khi người dùng chưa nói rõ |
| `agy` | Làm việc nặng (tài liệu, plan, sơ đồ, code, test) trong worktree riêng, dùng cấu hình dự án sẵn có | Không push, không ghi ngoài `--allow-write`, không đọc file bí mật theo tên |
| Người dùng | Quyết định, duyệt, đổi tài khoản `agy` khi hết quota | |

## 2. Vòng làm việc (6 bước)
1. Brief: viết `brief.md` từ `agents/templates/agy-brief/{code,doc,plan,diagram,review}.md`.
2. Chọn model theo mục 3 và ghi `--model` rõ.
3. Chạy một lệnh, chạy nền, luôn có `--worktree`:
`python3 ~/Documents/agent-base/scripts/agy-acp-bridge.py run --dir <repo> --task-file <brief.md> --worktree [--seed <file>...] --allow-write <đường dẫn chính xác>... [--apply] --model <m>`
4. Đọc 3 dòng stdout: `STATUS` (`ok|warn|fail|quota`, kèm `DOI-TAI-KHOAN-AGY` khi hết quota), `FILES` (số file đổi, `VIOLATION`, `wt=`, `applied=`), `REPORT` (đường dẫn báo cáo).
5. Kiểm bằng máy (mục 6). Không tin lời agy tự báo "xong".
6. Báo người dùng: kết quả thật, phần chưa kiểm chứng, bước tiếp. Không commit trừ khi người dùng yêu cầu.
- **Mã thoát**: `0` ok/warn; `2` agy thất bại; `3` vi phạm ghi ngoài phạm vi; `4` xung đột lock; `5` xung đột apply; `6` lỗi worktree; `7` hết quota.
- **Phải dừng và báo ngay**: mã 7 (bảo người dùng đổi tài khoản), `VIOLATION` hoặc mã 3/5/6 (báo nguyên văn, không tự sửa). Riêng mã 3 hoặc `STATUS: fail`: trước khi báo, tìm lý do theo mục 8 (có thể là báo sai); không được ghi nhận "fail" rồi bỏ qua mà không tìm nguyên nhân.
- Một lượt giao việc chạy xong rồi mới đổi luật hay chạy lượt khác; không dừng/chạy lại giữa chừng.

## 3. Chọn model theo độ khó
Hạn mức của `agy` không phải tiêu chí chọn model.
| Loại việc | Model |
|---|---|
| Đơn giản, rõ ràng (sửa chữ, đổi tên, tài liệu ngắn) | tầng `fast` |
| Viết mã, test, sơ đồ, plan nhiều ràng buộc | tầng `standard` |
| Khó về an ninh/logic, review | tầng `strong`, suy luận cao ngay từ đầu |

Id model của từng tầng nằm ở khoá `agy` trong `agents/model-theo-tang.json`; đối chiếu với `agy models` trước khi ghi `--model` tay.
- Review luôn dùng phiên mới và model khác model đã viết.
- Thất bại hai lần ở một tầng: nâng tầng, không thử lại cùng model.
- **Chưa kiểm chứng**: chưa đo chất lượng giữa các model. Xem danh sách thật bằng `agy models`.

## 4. Quyền của agy
Mặc định cho phép; chỉ chặn nhóm nguy hiểm. Agy không bị dừng giữa phiên vì thiếu quyền: lệnh bị chặn được báo lại kèm lý do để agy tự đổi cách (tối đa 3 lần), STATUS `warn`.
| Nhóm | Quy tắc |
|---|---|
| Đọc, phân tích, build, test | Cho phép mặc định |
| Git đọc | Cho phép đủ: `log show diff blame reflog rev-parse ls-files cat-file`, kể cả `HEAD~3`, `REV:path` |
| Git cục bộ | Cho phép: `add <path>`, `commit`, `branch`, `merge`, `tag`, `cherry-pick`, `revert`. Với `--worktree` còn `checkout`, `switch`, `stash`, `restore`, `reset`, `rebase`, `add -A`. Không `--worktree`: chặn `reset --hard`, `clean`, `stash`, `restore .`, `checkout .`, `add -A`, đổi nhánh, `rebase` (tránh xóa thay đổi dở của phiên khác) |
| Git lấy về | Cho phép: `fetch`, `ls-remote`, `remote -v`, `pull --ff-only` (`pull` trần chỉ với `--worktree`) |
| Chặn mọi chế độ | `git push`, `git config` ghi, đổi remote, `--no-verify`, lệnh git nhắm repo ngoài thư mục làm việc; `rm -r`, `sudo`, `curl`, `wget`, cài gói, `docker`; đọc `.env*`, `*.pem`, `*.key`, `id_rsa*`, `*credentials*` theo tên |
| Ghi file | Chỉ trong `--allow-write` (đường dẫn chính xác, cấm glob) |
| Commit của agy | Không còn là vi phạm; bridge ghi số commit và SHA vào báo cáo. Message commit chỉ mô tả thay đổi, không ghi thông tin AI |

**Giới hạn đã biết (đọc trước khi tin):** chính sách lệnh là best-effort. Bốn vòng review độc lập đều tìm ra cách lách mới (glob, biến, nháy, cờ dính). Lớp chắc chắn là: worktree riêng, `--sandbox` (chặn ghi ngoài workspace), kiểm HEAD/lịch sử, phát hiện `VIOLATION`, và `--apply` chỉ chép file trong `--allow-write`. Đọc bí mật bằng glob/biến không bị chặn.

## 5. Quản lý phiên
| Tình huống | Làm gì |
|---|---|
| Task mới, khác chủ đề | Phiên mới |
| Sửa nhỏ tiếp cho task vừa xong | `--session <id>`, tối đa 2–3 lượt |
| Review | Luôn phiên mới, model khác phiên viết |
| Quá 3 lượt hoặc nghỉ lâu | Phiên mới, đưa tóm tắt từ file báo cáo (lượt n tốn xấp xỉ n × 24k token) |
| `quota` (mã 7) | Đổi tài khoản `agy`, chạy lại phiên mới |

## 6. Cổng kiểm bằng máy
| Loại việc | Cổng |
|---|---|
| Code | `git -C <repo> diff --stat` và test đơn vị có lọc |
| Tài liệu | `doc-preflight.py`, `verify-gate.py` |
| Sơ đồ | `ve-so-do.py <spec> --check-only`, mở xem ảnh PNG |
| Review | Phiên `agy` MỚI, model khác phiên viết |

## 7. Điều cấm tuyệt đối
- `git push`; cờ `--dangerously-skip-permissions`; đọc/in/commit file bí mật; ghi ngoài `--allow-write`.
- AI chỉ đạo không tự commit/push/xóa worktree/nhánh khi người dùng chưa nói rõ.
- Chính sách mục 4 đã nằm trong `scripts/agy-acp-bridge.py` (kiểm 2026-11-15: 139 test OK, bảng 26 lệnh cho phép và 40 lệnh chặn đúng). Chưa sửa: khi mọi lệnh bị từ chối, STATUS vẫn có thể là `ok` thay vì `warn`; luôn đọc `denied=` và `FILES`.
- Dọn worktree `~/Documents/worktrees/agy/<repo>-<slug>-<ts>` và nhánh `agy/*` sau mỗi lượt đã kiểm và đã `--apply`, khi người dùng cho phép dọn. Bridge không tự xóa.

## 7a. Gọi agy như một agent
`agy` được khai báo là executor (agent bọc, không phải vai) ở `agents/executors/agy.md`, quyền khai ở mục `executors` của `agents/quyen-theo-vai.json`, subagent sinh ra ở `.claude/agents/agy.md` (Haiku, chỉ chạy lệnh giao việc, không sửa file, không web). Bảng model `agy` trong `agents/model-theo-tang.json` do `scripts/agy-giao.py` đọc, thay cho việc tự nhớ id ở mục 3.
1. Người giao viết brief như mục 2, rồi gọi `Agent(subagent_type="agy", prompt=<brief + tham số>)`. Hook giao việc (`kiem-giao-viec.py`) chỉ cho `lead`, `architect`, `reviewer` giao `agy`; các vai khác phải nhờ `@lead`.
2. Agent bọc chạy MỘT lệnh: `python3 scripts/agy-giao.py --vai <vai>|--tier strong|standard|fast --task-file <brief> --dir <repo> [--allow-write <đường dẫn>]... [--worktree] [--seed <file>]... [--apply]`. Model chọn theo `model_tier` của vai hoặc tầng chỉ định; id sai mẫu `gemini-*|claude-*|gpt-*`, chứa model bị cấm, hoặc vai `dba`, `devops`, `sre`, `security` bị từ chối (mã thoát 1). Có `--vai` thì nội dung `.agents/agents/<vai>.md` được chèn vào đầu brief (qua file tạm, xoá sau khi chạy); vai `researcher` kèm luật cấm đưa thông tin dự án vào truy vấn web. `--dry-run` chỉ in kế hoạch, không chạy cầu nối.
3. Kết quả: các dòng `EVENT HH:MM:SS ...` ở mốc, ba dòng `STATUS`/`FILES`/`REPORT` và mã thoát giữ nguyên của cầu nối, thêm `MODEL: yeu_cau=<id> thuc_te=<id|khong-doc-duoc>`. Báo cáo `.md` của cầu nối được nối thêm mục model yêu cầu/thực tế, `agy --version`, token cầu nối và token trong `.db`.
4. Model thực tế đọc từ `~/.gemini/antigravity-cli/conversations/<session>.db` chỉ đọc (bảng `gen_metadata`, trường 1.19). Không đọc được thì ghi `khong-doc-duoc`, lượt không bị fail.
- **Giới hạn:** chưa theo dõi trực tiếp lúc chạy (cầu nối chỉ in ba dòng khi xong, nên `EVENT` chỉ có mốc bắt đầu/kết thúc); token trong `.db` (trường 1.4.2/1.4.3/1.4.5) là suy luận chưa có tài liệu xác nhận và có thể lệch số của cầu nối; định dạng `.db` là nội bộ của agy và đổi theo phiên bản.
- **Chỉ giao việc ít rủi ro:** tài liệu, phân tích, review chéo/nháp, việc nhánh lá trong worktree riêng. Không giao việc lõi, migration, bảo mật, file chính sách. Mọi cổng kiểm ở mục 6 vẫn bắt buộc.

## 8. Bẫy đã gặp
**`STATUS: fail` mã 3 (VIOLATION) mà agy vẫn làm xong việc.**
- **Triệu chứng:** báo cáo ở mục "Vi phạm" liệt kê các file agy không được giao (`pom.xml`, DAO, `target/`...), "Danh sách file thay đổi" lên hàng trăm file, nhưng agy chỉ đổi đúng file trong `--allow-write`.
- **Nguyên nhân (tìm ra 18/11/2026, UC-03):** chạy tại chỗ (không `--worktree`) trên cây làm việc đã sửa dở. `get_all_changed_files` trong `scripts/agy-bridge.py` chạy `git diff <HEAD đầu>` so cả cây làm việc, nên mọi file đã sửa dở từ trước bị tính là agy sửa. Đã vá cùng ngày: khi có baseline trạng thái chưa commit, chỉ lấy `initial_head..HEAD` cộng phần chênh so với baseline. Test: `tests/test_agy_bridge.py`, lớp `TestAgyBridgeDirtyTreeChangedFiles`. Lượt chạy bằng bản bridge trước ngày vá vẫn có thể báo sai.
- **Cách kiểm thật, không tin cả "fail" lẫn "xong":** chụp thư mục nguồn trước khi chạy (lệnh `rm -rf` bị chặn nên dùng tên thư mục mới), sau đó `diff -rq` với bản chụp để biết file nào thật sự đổi; đối chiếu danh sách đó với `--allow-write`. Chỉ khi có file ngoài phạm vi thật thì mới báo vi phạm. Sau đó tự chạy biên dịch, định dạng và test có lọc.
- **Nguyên nhân thứ hai (18/11/2026, sau khi đã vá nguyên nhân trên):** mã 3 vẫn xuất hiện, nhưng mục "Vi phạm" chỉ còn các file dưới `target/`. Đó là kết quả biên dịch do agy chạy `./mvnw` tại chỗ; `is_ignored_cache_file` chủ ý chỉ bỏ qua `__pycache__`. Cách xử lý: với việc có chạy Maven, thêm thư mục `<repo>/target` vào `--allow-write` (bridge chấp nhận đường dẫn thư mục). Để kiểm: lọc mục "Vi phạm" của báo cáo, nếu mọi dòng đều dưới `target/` thì không phải vi phạm thật.
- **Nguyên nhân thứ ba (18/11/2026):** mục "Vi phạm" chỉ còn `logs/app.log`. Đó là log của chính dịch vụ người dùng đang chạy trong worktree đó (`./manage.sh` chạy dịch vụ từ worktree), không phải agy ghi. Chạy agy trong lúc dịch vụ đang chạy ở cùng thư mục thì nên thêm `<repo>/logs` vào `--allow-write`, hoặc bỏ qua dòng này khi đã đối chiếu. Cách kiểm chung: chụp thư mục nguồn trước, `diff -rq` sau, rồi so với `--allow-write`.
- **Hết hạn mức mà bridge vẫn báo `STATUS: ok` (18/11/2026):** dấu hiệu là `tokens=0`, `FILES: 0 changed`, và phần "Phản hồi của Agent" trong báo cáo ghi `Individual quota reached ... Resets in ...`. Lượt đó KHÔNG làm gì. Cách xử lý: chạy `agy models` xem nhóm model còn lại; hạn mức tách theo nhóm (Gemini riêng, Claude/GPT riêng), giao lại đúng brief với một model nhóm khác (ví dụ `claude-sonnet-5-5-high`), hoặc chờ hết thời gian ghi trong thông báo. Luôn đối chiếu `FILES` và `diff -rq` với bản chụp trước khi coi là "xong".
- **Khuyến nghị:** vẫn ưu tiên `--worktree` như mục 2. Chạy tại chỗ chỉ khi việc nhỏ, cần `node_modules` hoặc seed quá nhiều file, và phải chụp bản trước như trên.
