#!/usr/bin/env python3
"""scripts/agy-giao.py

Lệnh giao việc cho `agy` dành cho agent bọc `agy` (agents/executors/agy.md). Lớp mỏng quanh scripts/agy-acp-bridge.py:
  1. Chọn model agy từ agents/model-theo-tang.json (khóa "agy") theo tầng của vai (--vai) hoặc tầng chỉ định (--tier).
     Từ chối id sai mẫu `gemini-*|claude-*|gpt-*`, id chứa model bị cấm (khóa "cam"), và vai thuộc nhóm lõi (TRUNK_CAM).
  2. Chạy cầu nối bằng Popen, in lại từng dòng ngay (có xả) để Monitor đọc; thêm các dòng `EVENT HH:MM:SS ...` ở mốc.
  3. Sau khi xong: đọc `~/.gemini/antigravity-cli/conversations/<session>.db` CHỈ ĐỌC để lấy tên model thực tế
     (protobuf cột gen_metadata.data, trường 1.19), nối mục model/token vào báo cáo .md của cầu nối và in `MODEL: ...`.
     Không đọc được thì ghi "khong-doc-duoc", không làm hỏng lượt. Không bao giờ in/lưu nội dung hội thoại.
Giữ nguyên ba dòng STATUS/FILES/REPORT và mã thoát của cầu nối. Định dạng .db là nội bộ của agy, có thể đổi theo phiên bản.
Số token trong .db (trường 1.4.2/1.4.3/1.4.5) là suy luận chưa có tài liệu xác nhận: chỉ ghi "tham khảo".
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_theo_tang import tai_bang, tier_cua_vai  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BRIDGE = Path(__file__).resolve().parent / "agy-acp-bridge.py"
DB_DIR = Path.home() / ".gemini" / "antigravity-cli" / "conversations"
TIERS = ("strong", "standard", "fast")
TRUNK_CAM = frozenset({"dba", "devops", "sre", "security"})  # nhóm lõi: không giao agy
RANG_BUOC_VAI = {
    "researcher": "Khi tìm kiếm trên web: KHÔNG đưa tên dự án, tên người, email, mã nguồn, đường dẫn nội bộ "
                  "hay dữ liệu lấy từ repo vào truy vấn hoặc URL. Chỉ ghi vào file trong --allow-write.",
}
MODEL_RE = re.compile(r"^(gemini|claude|gpt)-[A-Za-z0-9][A-Za-z0-9._-]*$")
TEN_MODEL_RE = re.compile(r"^[A-Za-z0-9._-]{3,80}$")
SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{1,80}$")
KHONG_DOC_DUOC = "khong-doc-duoc"


class GiaoLoi(Exception):
    """Lỗi cấu hình/đầu vào trước khi chạy cầu nối."""


VAI_RE = re.compile(r"^[a-z0-9-]+$")
GLOB_CHARS = "*?["
TEN_BI_MAT = (".env*", "*.pem", "*.key", "id_rsa*", "*credentials*")
THU_MUC_BRIEF = (("docs", "notes", "inbox"), ("doc", "notes", "inbox"))
_DEFAULT_PROTECTED = (  # chỉ dùng khi không đọc được agents/quyen-theo-vai.json (đồng bộ ep-quyen-theo-vai.py)
    "AGENTS.md", "CLAUDE.md", "CODEX.md", "GEMINI.md", "agents/quyen-theo-vai.json", "agents/vung-tri-thuc.json",
    ".claude/settings.json", ".agents/hooks.json", "scripts/ep-quyen-theo-vai.py", "scripts/kiem-vung-tri-thuc.py",
    "scripts/chan-khi-chua-doc-goi.py", "scripts/security-hook.py", ".claude/settings.local.json",
    "scripts/bash_ghi_file.py", "scripts/nhat_ky_vai.py", "scripts/kiem-giao-viec.py",
)


def chuan_hoa_vai(vai: str) -> str:
    """Cắt khoảng trắng, chữ thường; chỉ nhận [a-z0-9-] (từ chối '../x', 'a/b'). Dùng cho mọi so khớp TRUNK_CAM."""
    v = (vai or "").strip().lower()
    if not VAI_RE.match(v):
        raise GiaoLoi(f"--vai {vai!r} sai mẫu [a-z0-9-]")
    return v


def chon_model(root: Path, vai: str | None = None, tier: str | None = None) -> tuple[str, str]:
    """Trả (tầng, id model agy). Từ chối vai lõi, tầng lạ, id sai mẫu hoặc bị cấm."""
    if vai is not None:
        vai = chuan_hoa_vai(vai)
        if vai in TRUNK_CAM:
            raise GiaoLoi(f"vai '{vai}' thuộc nhóm lõi {sorted(TRUNK_CAM)}: không giao việc cho agy")
        tier = tier_cua_vai(root, vai)
        if tier is None:
            raise GiaoLoi(f"không đọc được model_tier của vai '{vai}'")
    if tier not in TIERS:
        raise GiaoLoi(f"cần --vai hoặc --tier thuộc {list(TIERS)}, đang là {tier!r}")
    bang = tai_bang(root)
    muc = bang.get("agy", {}).get(tier) if isinstance(bang.get("agy"), dict) else None
    model = str(muc.get("model", "")) if isinstance(muc, dict) else ""
    if not MODEL_RE.match(model):
        raise GiaoLoi(f"id model agy tầng '{tier}' thiếu hoặc sai mẫu gemini-*|claude-*|gpt-*: {model!r}")
    cam = {str(x).strip().lower() for x in bang.get("cam", []) if str(x).strip()} | {"fable"}
    if any(c in model.lower() for c in cam):
        raise GiaoLoi(f"model '{model}' chứa tên bị cấm")
    return tier, model


# ---------- kiểm tham số trước khi chuyển cho cầu nối ----------

def _file_chinh_sach(root: Path) -> frozenset[str]:
    """policy_protected_paths trong agents/quyen-theo-vai.json (global_defaults), thiếu/hỏng -> hằng mặc định. Casefold."""
    try:
        gd = json.loads((root / "agents" / "quyen-theo-vai.json").read_text(encoding="utf-8")).get("global_defaults", {})
        paths = [p for p in gd.get("policy_protected_paths", []) if isinstance(p, str)]
    except (OSError, ValueError, AttributeError):
        paths = []
    return frozenset(p.casefold() for p in (paths or _DEFAULT_PROTECTED))


def _la_ten_bi_mat(path: Path) -> bool:
    return any(fnmatch.fnmatch(path.name.casefold(), m) for m in TEN_BI_MAT)


def _trong(con: Path, cha: Path) -> bool:
    return con == cha or cha in con.parents


def kiem_allow_write(base: Path, root: Path, items: list[str]) -> list[str]:
    """Mỗi --allow-write: không glob, nằm trong --dir (sau realpath, xử lý '..'), không phải file chính sách/bí mật
    (so cả theo --dir lẫn theo ROOT repo). Trả về danh sách đường dẫn đã resolve."""
    chinh_sach = _file_chinh_sach(root)
    tuyet_doi = {str((root / p).resolve()).casefold() for p in chinh_sach}
    ket_qua: list[str] = []
    for p in items:
        if any(c in p for c in GLOB_CHARS):
            raise GiaoLoi(f"--allow-write {p!r}: cấm glob, phải là đường dẫn cụ thể")
        dich = (base / p).resolve()
        if not _trong(dich, base) or dich == base:
            raise GiaoLoi(f"--allow-write {p!r}: phải nằm trong --dir {base}")
        if _la_ten_bi_mat(dich):
            raise GiaoLoi(f"--allow-write {p!r}: tên file bí mật")
        if dich.relative_to(base).as_posix().casefold() in chinh_sach or str(dich).casefold() in tuyet_doi:
            raise GiaoLoi(f"--allow-write {p!r}: file chính sách, không giao cho agy")
        ket_qua.append(str(dich))
    return ket_qua


def kiem_task_file(base: Path, root: Path, task_file: str) -> str:
    """--task-file: .md tồn tại, nằm trong --dir hoặc dưới docs/notes/inbox của agent-base, không phải tên bí mật."""
    f = (base / task_file).resolve()
    if f.suffix.lower() != ".md" or not f.is_file():
        raise GiaoLoi(f"--task-file {task_file!r}: phải là file .md tồn tại")
    if _la_ten_bi_mat(f):
        raise GiaoLoi(f"--task-file {task_file!r}: tên file bí mật")
    cho_phep = [base] + [root.resolve().joinpath(*p) for p in THU_MUC_BRIEF]
    if not any(_trong(f, d) for d in cho_phep):
        raise GiaoLoi(f"--task-file {task_file!r}: phải nằm trong --dir hoặc docs/notes/inbox")
    return str(f)


def kiem_tham_so(args: argparse.Namespace, root: Path) -> None:
    """Từ chối sớm (mã thoát 1, không chạy cầu nối). --dir cần tồn tại, KHÔNG bắt buộc là repo hiện tại.
    Ghi đè args.dir/task_file/allow_write bằng đường dẫn đã resolve để cầu nối dùng đúng thứ đã kiểm (chống TOCTOU)."""
    base = Path(args.dir).expanduser().resolve()
    if not base.is_dir():
        raise GiaoLoi(f"--dir {args.dir!r}: phải là thư mục tồn tại")
    args.task_file = kiem_task_file(base, root, args.task_file)
    if args.allow_write:
        args.allow_write = kiem_allow_write(base, root, args.allow_write)
    args.dir = str(base)


# ---------- gắn vai vào brief ----------

def noi_dung_vai(root: Path, vai: str) -> str:
    """Phần thân .agents/agents/<vai>.md (bỏ frontmatter) kèm ràng buộc riêng của vai."""
    f = root / ".agents" / "agents" / f"{vai}.md"
    if not f.is_file():
        raise GiaoLoi(f"không có định nghĩa vai {vai!r} cho agy: {f}")
    than = re.sub(r"\A---\n.*?\n---\n", "", f.read_text(encoding="utf-8"), flags=re.S).strip()
    rang_buoc = RANG_BUOC_VAI.get(vai)
    them = f"\n\n## Ràng buộc khi nhận việc từ agy-giao\n{rang_buoc}" if rang_buoc else ""
    return f"# Vai của bạn trong lượt này: {vai}\nLàm đúng vai dưới đây.\n\n{than}{them}"


def brief_kem_vai(task_file: str, phan_vai: str) -> str:
    """Ghi brief đã gắn vai thành file tạm cạnh brief gốc (cầu nối cần brief nằm trong repo khi dùng worktree)."""
    goc = Path(task_file)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=goc.parent, prefix=f"{goc.stem}.vai-",
                                     suffix=".md", delete=False) as f:
        f.write(f"{phan_vai}\n\n---\n\n# Việc được giao\n\n{goc.read_text(encoding='utf-8')}")
    return f.name


# ---------- bộ giải protobuf tối thiểu (varint + length-delimited) ----------

def _doc_varint(buf: bytes, i: int) -> tuple[int, int]:
    gia_tri, dich = 0, 0
    while i < len(buf) and dich < 70:
        b = buf[i]
        i += 1
        gia_tri |= (b & 0x7F) << dich
        if not b & 0x80:
            return gia_tri, i
        dich += 7
    raise ValueError("varint hỏng")


_WIRE_CO_DINH = {1: 8, 5: 4}  # wire type -> số byte


def _doc_truong(buf: bytes, i: int) -> tuple[int, int, object, int]:
    """Đọc một trường tại vị trí i -> (số trường, wire type, giá trị, vị trí kế). Hỏng -> ValueError."""
    khoa, i = _doc_varint(buf, i)
    so, wt = khoa >> 3, khoa & 7
    if wt == 0:
        gia_tri, i = _doc_varint(buf, i)
        return so, wt, gia_tri, i
    if wt == 2:
        n, i = _doc_varint(buf, i)
    elif wt in _WIRE_CO_DINH:
        n = _WIRE_CO_DINH[wt]
    else:
        raise ValueError("wire type lạ")
    if i + n > len(buf):
        raise ValueError("trường vượt buffer")
    return so, wt, buf[i:i + n], i + n


def giai_protobuf(buf: bytes) -> list[tuple[int, int, object]]:
    """[(số trường, wire type, giá trị)]. Buffer hỏng/wire type lạ -> trả phần đã giải (không ném lỗi)."""
    out: list[tuple[int, int, object]] = []
    i = 0
    while i < len(buf):
        try:
            so, wt, gia_tri, i = _doc_truong(buf, i)
        except ValueError:
            break
        out.append((so, wt, gia_tri))
    return out


def _con(buf: bytes, so: int) -> list[bytes]:
    return [v for n, wt, v in giai_protobuf(buf) if n == so and wt == 2 and isinstance(v, bytes)]


def _ten_model(buf: bytes) -> str | None:
    """Tên model hợp lệ ở trường 19 của message 1 (lấy giá trị cuối), nếu có."""
    ten = None
    for raw in _con(buf, 19):
        s = raw.decode("utf-8", errors="replace")
        ten = s if TEN_MODEL_RE.match(s) else ten
    return ten


def _usage(buf: bytes) -> dict[int, int]:
    """Cộng các số ở 1.4.2/1.4.3/1.4.5 (suy luận, chỉ tham khảo)."""
    usage: dict[int, int] = {}
    for m4 in _con(buf, 4):
        for so, wt, v in giai_protobuf(m4):
            if so in (2, 3, 5) and wt == 0:
                usage[so] = usage.get(so, 0) + int(v)
    return usage


def trich_gen_metadata(buf: bytes) -> dict:
    """{'model': tên ở 1.19 hoặc None, 'usage': {2|3|5: số} ở 1.4.x}. Không đụng vào các trường nội dung."""
    model, usage = None, {}
    for m1 in _con(buf, 1):
        model = _ten_model(m1) or model
        for k, v in _usage(m1).items():
            usage[k] = usage.get(k, 0) + v
    return {"model": model, "usage": usage}


# ---------- đọc .db phiên (chỉ đọc) ----------

def duong_dan_db(session_id: str, thu_muc: Path | None = None) -> Path | None:
    """Đường dẫn .db của phiên; id lạ (có dấu '/', '..') -> None để không đọc ngoài thư mục phiên."""
    if not SESSION_RE.match(session_id or ""):
        return None
    return (thu_muc or DB_DIR) / f"{session_id}.db"


def mo_db_chi_doc(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{quote(str(path))}?mode=ro&immutable=1", uri=True)


def doc_db_phien(path: Path | None) -> dict | None:
    """{'models': [...], 'usage': {2,3,5: tổng}} hoặc None khi không đọc được. Chỉ lấy tên model và số."""
    if path is None or not path.is_file():
        return None
    try:
        con = mo_db_chi_doc(path)
        try:
            blobs = [bytes(d) for (d,) in con.execute("SELECT data FROM gen_metadata") if isinstance(d, (bytes, bytearray))]
        finally:
            con.close()
    except (sqlite3.Error, OSError, ValueError):
        return None
    models: list[str] = []
    usage: dict[int, int] = {}
    for info in map(trich_gen_metadata, blobs):
        models += [info["model"]] if info["model"] and info["model"] not in models else []
        for k, v in info["usage"].items():
            usage[k] = usage.get(k, 0) + v
    return {"models": models, "usage": usage} if models else None


def doc_phien_ban_agy() -> str:
    """Kết quả `agy --version` (không tốn hạn mức); lỗi -> khong-doc-duoc."""
    try:
        res = subprocess.run([os.environ.get("AGY_BIN", "agy"), "--version"], capture_output=True, text=True,
                             timeout=10, check=False)
        return (res.stdout.strip().splitlines() or [KHONG_DOC_DUOC])[0][:80]
    except (OSError, subprocess.SubprocessError):
        return KHONG_DOC_DUOC


# ---------- chạy cầu nối ----------

def _event(msg: str) -> None:
    print(f"EVENT {datetime.now().strftime('%H:%M:%S')} {msg}", flush=True)


def dung_argv_cau_noi(args: argparse.Namespace, model: str) -> list[str]:
    argv = ["run", "--dir", args.dir, "--task-file", args.task_file, "--model", model, "--timeout", str(args.timeout)]
    for p in args.allow_write or []:
        argv += ["--allow-write", p]
    for p in args.seed or []:
        argv += ["--seed", p]
    if args.worktree:
        argv.append("--worktree")
    if args.apply:
        argv.append("--apply")
    return argv


def _chay_cau_noi(argv: list[str]) -> tuple[int, list[str]]:
    dong: list[str] = []
    with subprocess.Popen([sys.executable, str(BRIDGE), *argv], stdout=subprocess.PIPE, text=True,
                          encoding="utf-8", errors="replace", bufsize=1) as proc:
        for line in proc.stdout:
            line = line.rstrip("\n")
            dong.append(line)
            print(line, flush=True)
    return proc.returncode, dong


def _tim(dong: list[str], mau: str) -> str:
    for x in dong:
        m = re.search(mau, x)
        if m:
            return m.group(1)
    return ""


def _ghi_vao_bao_cao(report: Path, yeu_cau: str, thuc_te: str, db: dict | None, tokens_cau_noi: str) -> None:
    """Chỉ nối thêm cuối file báo cáo của cầu nối; không ghi nội dung hội thoại."""
    usage = (db or {}).get("usage") or {}
    token_db = ", ".join(f"1.4.{k}={v}" for k, v in sorted(usage.items())) or KHONG_DOC_DUOC
    muc = [
        "", "## Model và token (agy-giao.py)",
        f"- Model yêu cầu: {yeu_cau}",
        f"- Model thực tế: {thuc_te}",
        f"- agy --version: {doc_phien_ban_agy()}",
        f"- Token theo cầu nối: {tokens_cau_noi or KHONG_DOC_DUOC}",
        f"- Token từ .db (tham khảo, trường chưa có tài liệu xác nhận, có thể lệch cầu nối): {token_db}",
        "",
    ]
    with report.open("a", encoding="utf-8") as f:
        f.write("\n".join(muc))


def _parse(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Giao việc cho agy qua agy-acp-bridge, chọn model theo tầng.")
    ap.add_argument("--vai", default=None, help="Vai đang hưởng việc agy (chọn tầng từ model_tier của vai; "
                    "chuẩn hóa chữ thường, chỉ a-z0-9-; vai lõi bị từ chối; nội dung vai được chèn vào brief)")
    ap.add_argument("--tier", default=None, choices=TIERS,
                    help="Tầng chỉ định khi không có --vai. LƯU Ý: --tier không có danh tính vai nên KHÔNG kiểm nhóm "
                    "lõi (Trunk); người gọi chịu trách nhiệm không giao việc Trunk")
    ap.add_argument("--task-file", required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--allow-write", action="append", default=None)
    ap.add_argument("--seed", action="append", default=None)
    ap.add_argument("--timeout", type=float, default=1800.0)
    ap.add_argument("--worktree", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="Chỉ in kế hoạch, không chạy cầu nối")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse(argv)
    try:
        tier, model = chon_model(ROOT, vai=args.vai, tier=args.tier)
        kiem_tham_so(args, ROOT)
        phan_vai = noi_dung_vai(ROOT, chuan_hoa_vai(args.vai)) if args.vai else None
    except GiaoLoi as exc:
        print(f"[agy-giao] TỪ CHỐI: {exc}", file=sys.stderr)
        return 1
    cau_noi = dung_argv_cau_noi(args, model)
    if args.dry_run:
        print(json.dumps({"tier": tier, "model": model, "vai": args.vai and chuan_hoa_vai(args.vai),
                          "argv": [sys.executable, str(BRIDGE), *cau_noi]}, ensure_ascii=False), flush=True)
        return 0
    _event(f"bat-dau tier={tier} model={model}")
    tam = None
    if phan_vai:
        tam = brief_kem_vai(args.task_file, phan_vai)
        cau_noi[cau_noi.index("--task-file") + 1] = tam
    try:
        ma, dong = _chay_cau_noi(cau_noi)
    finally:
        if tam:
            Path(tam).unlink(missing_ok=True)
    session = _tim(dong, r"session=(\S+)")
    db = doc_db_phien(duong_dan_db(session, DB_DIR))
    thuc_te = ",".join(db["models"]) if db else KHONG_DOC_DUOC
    report = Path(_tim(dong, r"^REPORT: (.+)$") or "-")
    if report.suffix == ".md" and report.is_file():
        try:
            _ghi_vao_bao_cao(report, model, thuc_te, db, _tim(dong, r"tokens=(\d+)"))
        except OSError:
            pass
    _event(f"ket-thuc ma-thoat={ma}")
    print(f"MODEL: yeu_cau={model} thuc_te={thuc_te}", flush=True)
    return ma


if __name__ == "__main__":
    sys.exit(main())
