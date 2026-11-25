#!/usr/bin/env python3
"""agy-queue: chia việc kiểm thử cho nhiều lượt agy chạy song song, có hàng đợi, thử lại và theo dõi.

Dùng cùng `agy-acp-bridge.py`. Hướng dẫn: docs/agy-queue.md. Cấu hình mẫu: examples/agy-queue.config.json.

  agy-queue.py plan   --config C --workdir W     # tính phần còn lại, sinh brief và queue-<lane>.txt
  agy-queue.py run    --config C --workdir W --lane A   # chạy hàng đợi của một lượt (chạy nền, mỗi lượt một tiến trình)
  agy-queue.py status --config C --workdir W     # số case đã chạy / còn lại theo đơn vị
  agy-queue.py watch  --config C --workdir W     # mỗi dòng in ra là một sự kiện (dùng với Monitor)
  agy-queue.py janitor --config C --workdir W    # dọn tab thừa của Chrome riêng mỗi 2 phút (chạy nền cùng các lượt)

Quy ước: "đơn vị" = một file case (vd một màn hình). Mỗi dòng case có cột mã (id_regex) ở cột 1 và cột tên
(không rỗng) ở cột 2; dòng bước có cột tên rỗng. Kết quả ghi `<result_dir>/<đơn vị>.<phần>.md`, mỗi case một
dòng bảng có cột trạng thái ở cột 2.
"""
import argparse, glob, json, os, re, subprocess, sys, time

BRIDGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agy-acp-bridge.py")
DEFAULTS = {
    "chunk": 12,                       # tối đa case mỗi phần (phiên agy tối đa ~60 phút)
    "part_prefix": "x",
    "statuses": ["Pass", "Fail", "Blocked", "Chờ duyệt ghi"],
    # dòng Blocked khớp mẫu này (thiếu công cụ trình duyệt, quota, mất kết nối) coi là chưa chạy
    "not_done_regex": "chrome|quota|devtools|kết nối|trình duyệt|không có công cụ|công cụ điều khiển|công cụ browser|mcp",
    "model": "claude-sonnet-5-5-medium",
    "retries": 12,
    "retry_sleep": 30,
    "timeout": 3300,
    "skip_ids_file": None,             # file md liệt kê mã case không chạy (vd case ghi dữ liệu)
    "extra_rules": [],
    "lanes": {},                       # {"A": "<thư mục --dir>", ...}; mỗi lượt một thư mục khác nhau (khóa theo --dir)
    "report_dir": None,
}


def load(path):
    cfg = dict(DEFAULTS)
    cfg.update(json.load(open(path)))
    for k in ("case_glob", "result_dir", "guide", "id_regex", "lanes"):
        if not cfg.get(k):
            sys.exit(f"thiếu khóa cấu hình: {k}")
    return cfg


def cols(line):
    return [x.strip() for x in line.split("|")]


def units(cfg):
    for path in sorted(glob.glob(cfg["case_glob"])):
        yield re.match(r"[^\W\d_]+-\d+|[^.]+", os.path.basename(path)).group(0), path


def case_ids(cfg, path):
    ids = []
    for line in open(path, encoding="utf-8"):
        c = cols(line)
        if len(c) > 3 and re.fullmatch(cfg["id_regex"], c[1]) and c[2] and c[1] not in ids:
            ids.append(c[1])
    return ids


def done_ids(cfg, unit):
    done, bad = set(), re.compile(cfg["not_done_regex"], re.I)
    for f in glob.glob(os.path.join(cfg["result_dir"], unit + ".*md")) + glob.glob(os.path.join(cfg["result_dir"], unit + ".md")):
        for line in open(f, encoding="utf-8"):
            c = cols(line)
            if len(c) > 4 and re.fullmatch(cfg["id_regex"], c[1]) and c[2] in cfg["statuses"]:
                if c[2] == "Blocked" and bad.search(line):
                    continue
                done.add(c[1])
    return done


def remaining(cfg):
    skip = set()
    if cfg["skip_ids_file"]:
        skip = set(re.findall(cfg["id_regex"], open(cfg["skip_ids_file"], encoding="utf-8").read()))
    out = {}
    for unit, path in units(cfg):
        ids = case_ids(cfg, path)
        d = done_ids(cfg, unit)
        out[unit] = (path, ids, [i for i in ids if i not in d and i not in skip])
    return out


def brief_text(cfg, unit, part, path, chunk, out):
    rules = "\n".join(f"- {r}" for r in cfg["extra_rules"])
    return f"""# Nhiệm vụ: chạy kiểm thử {unit}, phần {part}
Đọc kỹ `{cfg['guide']}`, rồi chạy ĐÚNG các case sau trong file `{path}`:
{', '.join(chunk)}

Ghi kết quả vào `{out}`. Ghi file sau mỗi 5 case. Mỗi case một dòng bảng, trạng thái ở cột 2: {' / '.join(cfg['statuses'])}.

Quy tắc bổ sung (bắt buộc):
- KHÔNG hỏi lại, KHÔNG nói "đang chờ". Công cụ trình duyệt không kết nối thì thử lại ngay, tối đa 6 lần.
- Chỉ mở MỘT tab cho lượt này, dùng lại cho mọi case, cuối lượt đóng đúng tab đã mở.
{rules}
"""


def cmd_plan(cfg, wd):
    os.makedirs(os.path.join(wd, "briefs"), exist_ok=True)
    parts = []
    for unit, (path, ids, todo) in remaining(cfg).items():
        print(f"{unit}: tổng {len(ids)}, còn {len(todo)}")
        for k in range(0, len(todo), cfg["chunk"]):
            parts.append((unit, f"{cfg['part_prefix']}{k // cfg['chunk'] + 1}", path, todo[k:k + cfg["chunk"]]))
    loads = {lane: 0 for lane in cfg["lanes"]}
    queues = {lane: [] for lane in cfg["lanes"]}
    for unit, part, path, chunk in sorted(parts, key=lambda p: -len(p[3])):  # cân tải tham lam
        lane = min(loads, key=loads.get)
        loads[lane] += len(chunk)
        queues[lane].append(f"{unit}:{part}")
        out = os.path.join(cfg["result_dir"], f"{unit}.{part}.md")
        open(os.path.join(wd, "briefs", f"{lane}-{unit}-{part}.md"), "w", encoding="utf-8").write(brief_text(cfg, unit, part, path, chunk, out))
    for lane, q in queues.items():
        open(os.path.join(wd, f"queue-{lane}.txt"), "w").write("".join(x + "\n" for x in q))
        print(f"lượt {lane}: {loads[lane]} case, {len(q)} phần")


def log(wd, lane, msg):
    with open(os.path.join(wd, f"lane-{lane}.log"), "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")


def _state_file(wd):
    return os.path.join(wd, "models-state.json")


def _load_state(wd):
    try:
        return json.load(open(_state_file(wd)))
    except (OSError, ValueError):
        return {}


def reset_seconds(txt):
    """Đọc 'Resets in 4h58m1s' từ báo cáo; không có thì mặc định 30 phút."""
    m = re.search(r"Resets in (?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?", txt)
    if m and any(m.groups()):
        d, h, mi, s = (int(x or 0) for x in m.groups())
        return d * 86400 + h * 3600 + mi * 60 + s
    return 1800


def cool_model(wd, model, secs):
    """Ghi mô hình hết hạn mức đến thời điểm nào; chung cho mọi lượt (file trong workdir)."""
    st = _load_state(wd)
    st[model] = max(st.get(model, 0), time.time() + secs)
    json.dump(st, open(_state_file(wd), "w"))


def pick_model(cfg, wd):
    """Mô hình đầu tiên (theo thứ tự ưu tiên trong cấu hình) chưa hết hạn mức; None + số giây đợi nếu hết cả."""
    models = cfg.get("models") or [cfg["model"]]
    st, now = _load_state(wd), time.time()
    for m in models:
        if st.get(m, 0) <= now:
            return m, 0
    return None, min(st.get(m, 0) for m in models) - now


def cmd_run(cfg_path, wd, lane):
    qf = os.path.join(wd, f"queue-{lane}.txt")
    while True:
        cfg = load(cfg_path)  # đọc lại cấu hình mỗi phần: đổi mô hình/giới hạn không cần dừng lượt
        lines = [x for x in open(qf).read().split("\n") if x]
        if not lines:
            log(wd, lane, "HET HANG DOI")
            return
        item = lines[0]
        open(qf, "w").write("".join(x + "\n" for x in lines[1:]))
        unit, part = item.split(":")
        out = os.path.join(cfg["result_dir"], f"{unit}.{part}.md")
        brief = os.path.join(wd, "briefs", f"{lane}-{unit}-{part}.md")
        if os.path.exists(out):
            log(wd, lane, f"bỏ qua {item} (đã có file)")
            continue
        attempt = 0
        while attempt < cfg["retries"]:
            cfg = load(cfg_path)
            model, wait = pick_model(cfg, wd)
            if model is None:  # mọi mô hình đang hết hạn mức: đợi giờ hồi sớm nhất
                log(wd, lane, f"CHO HAN MUC: mọi mô hình hết, đợi {int(wait / 60) + 1} phút")
                time.sleep(min(wait + 60, 900))
                continue
            attempt += 1
            log(wd, lane, f"{item} lần {attempt} ({model})")
            cmd = [sys.executable, BRIDGE, "run", "--dir", cfg["lanes"][lane], "--task-file", brief, "--model", model,
                   "--allow-write", cfg["result_dir"], "--timeout", str(cfg["timeout"])]
            if cfg["report_dir"]:
                cmd += ["--report-dir", cfg["report_dir"]]
            r = subprocess.run(cmd, capture_output=True, text=True)
            txt = r.stdout + r.stderr
            m = re.search(r"REPORT:\s*(\S+)", txt)  # thông báo quota nằm trong file báo cáo, không ở stdout
            if m and os.path.exists(m.group(1)):
                txt += open(m.group(1), encoding="utf-8", errors="replace").read()[-3000:]
            if re.search(r"Individual quota reached|RESOURCE_EXHAUSTED", txt):
                cool_model(wd, model, reset_seconds(txt))
                log(wd, lane, f"QUOTA {model}: đổi mô hình khác (hoặc đợi hồi)")
                if os.path.exists(out):  # đã ghi một phần: giữ lại, case chưa chạy sẽ được `plan` lại tính vào đợt sau
                    log(wd, lane, f"{item} dở dang do hết hạn mức; chạy lại `plan` khi xong hàng đợi để lấy phần còn lại")
                    break
                attempt -= 1  # hết hạn mức không tính là lần thử lỗi
                continue
            if re.search(r"No capacity available|UNAVAILABLE \(code 503\)", txt) and not os.path.exists(out):
                cool_model(wd, model, 600)  # máy chủ quá tải tạm thời: sang mô hình khác, quay lại sau 10 phút
                log(wd, lane, f"QUOTA {model} quá tải 503, tạm bỏ qua 10 phút")
                attempt -= 1
                continue
            if re.search(r"not recognized as a known model", txt):
                cool_model(wd, model, 3600)
                log(wd, lane, f"QUOTA mô hình {model} không có trong tài khoản này, bỏ qua 1 giờ")
                attempt -= 1
                continue
            if os.path.exists(out):
                break
            log(wd, lane, f"{item} KHONG CO FILE (mã thoát {r.returncode}), thử lại")
            time.sleep(cfg["retry_sleep"])
        else:
            log(wd, lane, f"LOI {item}: hết {cfg['retries']} lần vẫn không có file")


def _cdp(port, path):
    import urllib.request
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
        return r.read().decode("utf-8", "replace")


def close_extra_tabs(port, keep):
    """Đóng bớt tab trang của Chrome riêng, giữ `keep` tab gần dùng nhất (CDP /json xếp tab dùng gần nhất trước)."""
    try:
        pages = [t for t in json.loads(_cdp(port, "/json")) if t.get("type") == "page"]
    except (OSError, ValueError):
        return 0, 0
    closed = 0
    for t in pages[keep:]:
        try:
            _cdp(port, f"/json/close/{t['id']}")
            closed += 1
        except OSError:
            pass
    return closed, len(pages)


def cmd_janitor(cfg, wd):
    """Dọn tab thừa định kỳ để Chrome riêng không phình RAM khi chạy qua đêm; xong hàng đợi thì giữ 1 tab và thoát."""
    port, keep = cfg.get("chrome_port", 9333), cfg.get("max_tabs", 5)
    idle = 0
    while True:
        alive = subprocess.run(["pgrep", "-f", "agy-queue.py run"], capture_output=True).returncode == 0
        closed, total = close_extra_tabs(port, keep if alive else 1)
        if closed:
            log(wd, "janitor", f"đóng {closed}/{total} tab")
        idle = 0 if alive else idle + 1
        if idle >= 2:
            print("DON TAB XONG: hàng đợi đã hết, giữ lại 1 tab", flush=True)
            return
        time.sleep(120)


def cmd_status(cfg, wd):
    tot = 0
    for unit, (path, ids, todo) in remaining(cfg).items():
        print(f"{unit}: đã chạy {len(ids) - len(todo)}/{len(ids)}, còn {len(todo)}")
        tot += len(todo)
    print(f"Còn lại tổng: {tot}")


def cmd_watch(cfg, wd):
    seen_files, offs = set(glob.glob(os.path.join(cfg["result_dir"], "*.md"))), {}
    for lane in cfg["lanes"]:  # bắt đầu từ cuối log: chỉ báo sự kiện mới, không phát lại log cũ
        p = os.path.join(wd, f"lane-{lane}.log")
        if os.path.exists(p):
            offs[p] = os.path.getsize(p)
    while True:
        for f in glob.glob(os.path.join(cfg["result_dir"], "*.md")):
            if f not in seen_files:
                seen_files.add(f)
                print(f"file mới: {os.path.basename(f)}", flush=True)
        for lane in cfg["lanes"]:
            p = os.path.join(wd, f"lane-{lane}.log")
            if os.path.exists(p):
                with open(p, encoding="utf-8") as fh:
                    fh.seek(offs.get(p, 0))
                    for line in fh:
                        if re.search(r"KHONG CO FILE|LOI|HET HANG DOI|QUOTA", line):
                            print(f"[{lane}] {line.strip()}", flush=True)
                    offs[p] = fh.tell()
        time.sleep(60)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "run", "status", "watch", "janitor"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--workdir", required=True, help="thư mục tạm chứa brief, hàng đợi, log (ngoài repo)")
    ap.add_argument("--lane")
    a = ap.parse_args()
    cfg = load(a.config)
    os.makedirs(a.workdir, exist_ok=True)
    if a.cmd == "plan":
        cmd_plan(cfg, a.workdir)
    elif a.cmd == "run":
        if not a.lane or a.lane not in cfg["lanes"]:
            sys.exit("cần --lane khớp khóa trong cấu hình lanes")
        cmd_run(a.config, a.workdir, a.lane)
    elif a.cmd == "status":
        cmd_status(cfg, a.workdir)
    elif a.cmd == "janitor":
        cmd_janitor(cfg, a.workdir)
    else:
        cmd_watch(cfg, a.workdir)


if __name__ == "__main__":
    main()
