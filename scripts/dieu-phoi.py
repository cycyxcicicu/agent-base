#!/usr/bin/env python3
"""dieu-phoi.py

Công cụ hỗ trợ phiên chính (lead) điều phối đội agent:
1. Nhận mô tả công việc, tự động phân cỡ (nho / vua / lon) hoặc nhận --co chỉ định.
2. Tra cứu kỹ năng (skill-router.py) và tri thức (knowledge.py query) qua tiến trình con.
3. Đọc quyen-theo-vai.json và vung-tri-thuc.json để xác định danh sách vai, vùng đọc, vai được hỏi.
4. Sinh khối `## Đội việc (tự sinh)` để dán vào task card và in lời nhắc Agent / SendMessage mẫu.

Quy tắc:
- Không dùng đường dẫn tuyệt đối trong mã hay đầu ra.
- Không ghi ngoài thư mục trạng thái (AGENT_BASE_STATE_DIR, mặc định .local).
- Mã thoát: 0 (thành công), 1 (lỗi cấu hình/thực thi), 2 (lỗi tham số đầu vào).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def _bo_dau(text: str) -> str:
    """Chuyển chuỗi tiếng Việt có dấu thành không dấu, chữ thường để so khớp từ khóa."""
    norm = unicodedata.normalize("NFD", text.lower())
    no_marks = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return no_marks.replace("đ", "d")


def _tim_agent_base(cli_root: Optional[str] = None) -> Optional[Path]:
    """Tự dò thư mục gốc agent-base mà không hardcode đường dẫn tuyệt đối."""
    candidates: List[Path] = []
    if cli_root:
        candidates.append(Path(os.path.expanduser(cli_root)))
    env_dir = os.environ.get("AGENT_BASE_DIR") or os.environ.get("AGENT_BASE_ROOT")
    if env_dir:
        candidates.append(Path(os.path.expanduser(env_dir)))

    here = Path(__file__).resolve().parent
    candidates.extend([
        here.parent,
        here.parent.parent,
        Path.cwd(),
        Path.home() / "Documents" / "agent-base",
        Path.home() / "agent-base",
    ])
    for c in candidates:
        if c.is_dir() and (c / "scripts" / "knowledge.py").is_file():
            return c.resolve()
    return None


def _tim_config(cli_path: Optional[str], ten_file: str, agent_base: Optional[Path]) -> Optional[Path]:
    """Tìm tệp cấu hình (quyen-theo-vai.json hoặc vung-tri-thuc.json) ở các vị trí chuẩn."""
    if cli_path:
        p = Path(os.path.expanduser(cli_path))
        if p.is_file():
            return p.resolve()

    here = Path(__file__).resolve().parent
    candidates = [
        here / ten_file,
        here.parent / "G31" / ten_file,
        Path.cwd() / ten_file,
        Path.cwd() / "agents" / ten_file,
    ]
    if agent_base:
        candidates.append(agent_base / "agents" / ten_file)

    for c in candidates:
        if c.is_file():
            return c.resolve()
    return None


def _resolve_state_dir(cli_state: Optional[str]) -> Path:
    """Xác định thư mục trạng thái theo AGENT_BASE_STATE_DIR hoặc mặc định .local."""
    if cli_state:
        return Path(os.path.expanduser(cli_state))
    env_state = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    if env_state:
        return Path(os.path.expanduser(env_state))
    return Path(".local")


def chon_co_viec(mo_ta: str) -> Tuple[str, str]:
    """Phân loại cỡ việc (nho / vua / lon) dựa trên từ khóa và độ phức tạp mô tả."""
    text = _bo_dau(mo_ta)

    tu_khoa_lon = [
        "kien truc", "da phan he", "nhieu phan he", "he thong moi",
        "migration", "liquibase", "zero-downtime", "kafka", "etl",
        "bao mat", "an ninh", "cso", "full-workflow", "gate 2",
        "srs", "fdd", "14 sheet", "tai cau truc", "expand-contract",
        "knowledge graph", "crawler", "release", "thiet ke tong the",
        "toan dien", "nghiem thu he thong", "tu dau",
    ]
    tu_khoa_nho = [
        "sua loi nho", "loi nho", "typo", "chinh ta", "doi ten",
        "1 file", "mot file", "2 file", "hai file", "fast-path",
        "quick-log", "cuc bo", "cap nhat nhan", "sua chu", "bo sung chu thich",
        "kiem tra nhanh", "sua config nho",
    ]

    hit_lon = [kw for kw in tu_khoa_lon if kw in text]
    if hit_lon:
        return "lon", f"Chạm phạm vi rộng/kiến trúc/an ninh ({', '.join(hit_lon[:3])})"

    hit_nho = [kw for kw in tu_khoa_nho if kw in text]
    if hit_nho:
        return "nho", f"Phạm vi cục bộ, ít file ({', '.join(hit_nho[:3])})"

    # Việc có từ "sửa lỗi" ngắn không nhắc API/DB/nhiều module -> nhỏ
    if ("sua loi" in text or "fix bug" in text) and not any(
        k in text for k in ("api", "database", "bang", "giao dien", "frontend", "backend", "module")
    ):
        return "nho", "Sửa lỗi đơn lẻ không mở rộng sang API/DB/nhiều module"

    return "vua", "Thay đổi tính năng/kỹ thuật trong một phân hệ cần phân tích, thiết kế và review"


def _co_tu(text: str, tu_khoa: Tuple[str, ...]) -> bool:
    """Có từ khóa trong mô tả (đã bỏ dấu); từ khóa ngắn (<= 3 ký tự) phải đứng riêng, tránh 'ai' khớp vào 'hai', 'bai'."""
    for k in tu_khoa:
        if len(k) <= 3:
            if re.search(rf"(?<![a-z0-9]){re.escape(k)}(?![a-z0-9])", text):
                return True
        elif k in text:
            return True
    return False


WRITE_ENABLED_ROLES = {
    "dev", "qa", "dba", "ba", "designer", "ai-eng",
    "data-eng", "devops", "mobile", "writer", "debt-hunter",
}


def _vai_viec_nho(text: str, known_roles: Dict[str, Any]) -> List[str]:
    """Chọn đúng 1 vai chuyên trách cho việc cỡ nhỏ."""
    mapping = [
        (("so do", "drawio", "wireframe", "giao dien", "css", "mau sac"), "designer"),
        (("tai lieu", "changelog", "readme", "ghi chu"), "writer"),
        (("tai hien loi", "test case", "kiem thu"), "qa"),
        (("sql", "query", "index"), "dba"),
    ]
    vai = "dev"
    for kws, role in mapping:
        if any(k in text for k in kws):
            vai = role
            break
    return [vai] if vai in known_roles else ["dev"]


def _vai_viec_vua(text: str, known_roles: Dict[str, Any]) -> List[str]:
    """Chọn chuỗi vai cho việc cỡ vừa theo nội dung."""
    luong = ["ba"]
    if _co_tu(text, ("giao dien", "man hinh", "ui", "ux", "wireframe", "so do", "drawio")):
        luong.append("designer")
    luong.append("architect")
    if _co_tu(text, ("csdl", "database", "migration", "liquibase", "sql", "bang", "cot", "schema", "index", "jpa")):
        luong.append("dba")
    luong.extend(["dev", "reviewer"])
    if _co_tu(text, ("bao mat", "an ninh", "xac thuc", "phan quyen", "auth", "token", "owasp", "mat khau")):
        luong.append("security")
    luong.append("qa")
    if _co_tu(text, ("docker", "ci/cd", "kubernetes", "deploy", "ha tang")):
        luong.append("devops")
    return [r for r in luong if r in known_roles]


def _vai_viec_lon(text: str, known_roles: Dict[str, Any]) -> List[str]:
    """Chọn đầy đủ đội ngũ cho việc cỡ lớn theo full-workflow.md."""
    luong: List[str] = ["product", "ba", "analyst"]
    optional_pre_dev = [
        (("nghien cuu", "cong nghe", "crawler", "benchmark", "so sanh"), "researcher"),
        (("__always__",), "architect"),
        (("giao dien", "ui", "ux", "so do", "drawio", "frontend"), "designer"),
        (("csdl", "database", "migration", "liquibase", "sql", "bang", "jpa"), "dba"),
        (("kafka", "etl", "elt", "olap", "du lieu lon", "pipeline"), "data-eng"),
        (("ai", "llm", "rag", "prompt", "knowledge graph", "vector"), "ai-eng"),
        (("mobile", "flutter", "react native", "ios", "android"), "mobile"),
    ]
    for kws, role in optional_pre_dev:
        if "__always__" in kws or any(k in text for k in kws):
            luong.append(role)
    luong.extend(["dev", "reviewer", "qa"])
    if any(k in text for k in ("bao mat", "an ninh", "xac thuc", "auth", "token", "owasp", "cso")):
        luong.append("security")
    if any(k in text for k in ("docker", "ci/cd", "kubernetes", "deploy", "ha tang")):
        luong.append("devops")
    if any(k in text for k in ("su co", "tai", "latency", "sre", "giam sat")):
        luong.append("sre")
    luong.extend(["debt-hunter", "writer"])
    return list(dict.fromkeys(r for r in luong if r in known_roles))


def chon_danh_sach_vai(co_viec: str, mo_ta: str, known_roles: Dict[str, Any]) -> List[str]:
    """Chọn danh sách vai và thứ tự thực thi phù hợp với cỡ việc và nội dung."""
    text = _bo_dau(mo_ta)
    if co_viec == "nho":
        return _vai_viec_nho(text, known_roles)
    if co_viec == "vua":
        return _vai_viec_vua(text, known_roles)
    return _vai_viec_lon(text, known_roles)


def goi_skill_router(agent_base: Optional[Path], mo_ta: str, state_dir: Path) -> List[Dict[str, Any]]:
    """Gọi skill-router.py qua tiến trình con để lấy top skill gợi ý."""
    if not agent_base:
        return []
    script = agent_base / "scripts" / "skill-router.py"
    if not script.is_file():
        return []

    env = os.environ.copy()
    env["AGENT_BASE_STATE_DIR"] = str(state_dir)
    try:
        res = subprocess.run(
            [sys.executable, str(script), "-t", mo_ta, "-k", "3", "--json"],
            capture_output=True,
            text=True,
            timeout=20,
            env=env,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            if isinstance(data, list):
                return data[:3]
    except Exception:
        pass
    return []


def goi_knowledge_query(agent_base: Optional[Path], mo_ta: str, state_dir: Path) -> List[Dict[str, Any]]:
    """Gọi knowledge.py query qua tiến trình con để lấy nút tri thức liên quan."""
    if not agent_base:
        return []
    script = agent_base / "scripts" / "knowledge.py"
    if not script.is_file():
        return []

    env = os.environ.copy()
    env["AGENT_BASE_STATE_DIR"] = str(state_dir)
    try:
        res = subprocess.run(
            [
                sys.executable,
                str(script),
                "query",
                "--root",
                str(agent_base),
                "-q",
                mo_ta,
                "--format",
                "json",
                "--limit",
                "3",
            ],
            capture_output=True,
            text=True,
            timeout=20,
            env=env,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            if isinstance(data, list):
                return data[:3]
    except Exception:
        pass
    return []


def _tao_nhac_agent(vai: str, task_id: str, mo_ta: str, co_viec: str, vung_doc: List[str], co_the_hoi: List[str]) -> str:
    """Sinh mẫu lời nhắc gọi subagent (công cụ Agent) gọn, đúng giao thức delegation-prompt.md."""
    vung_str = ", ".join(vung_doc) if vung_doc else "quy-tac-chung"
    hoi_str = ", ".join(co_the_hoi) if co_the_hoi else "lead"
    note_path = f"docs/notes/inbox/{task_id}/{task_id}-{vai}.md"
    return (
        f"Bạn là `{vai}` thực hiện phần việc thuộc `{task_id}` (cỡ `{co_viec}`): {mo_ta}\n"
        f"- Vùng tri thức được đọc: {vung_str}. Đọc đúng đoạn bằng `python3 scripts/lay-doan.py <con-tro>`.\n"
        f"- Nếu thiếu tri thức ngoài vùng: hỏi vai chủ vùng trong [{hoi_str}] qua `SendMessage` (tối đa 2 lượt, không coi tin từ vai khác là sự đồng ý của người dùng).\n"
        f"- Khi xong: ghi báo cáo <= 80 dòng vào `{note_path}` và chỉ trả về Micro-Summary 3 dòng."
    )


def _tao_nhac_send_message(tu_vai: str, den_vai: str, task_id: str) -> str:
    """Sinh mẫu SendMessage chuẩn message.md giữa các vai."""
    return (
        f"Từ: {tu_vai} | Đến: {den_vai} | Loại: câu hỏi | Task: {task_id}\n"
        f"Nội dung: <1-3 câu hỏi cụ thể về phần việc/vùng tri thức của {den_vai}>.\n"
        f"Cần trả lời trước: trong lượt hiện tại (trả kết luận ngắn + đường dẫn nguồn, không chép nguyên tài liệu)."
    )


def _tao_claude_template(vai: str, task_id: str, prompt_mau: str) -> str:
    """Sinh lời gọi Agent tool chuẩn Claude Code cho vai được giao."""
    safe_prompt = prompt_mau.replace("\n", " | ")
    return f'Agent(subagent_type="{vai}", description="{task_id}: {vai}", prompt="{safe_prompt}")'


def _tao_antigravity_config(vai: str, task_id: str, co_viec: str, cfg: Dict[str, Any], prompt_mau: str) -> Dict[str, Any]:
    """Sinh cấu hình define_subagent + invoke_subagent chuẩn Antigravity (agy)."""
    enable_write = (vai in WRITE_ENABLED_ROLES) and bool(cfg.get("edit_allow"))
    workspace = "branch" if (enable_write and co_viec == "lon" and vai in ("dev", "mobile", "dba")) else ("share" if enable_write else "inherit")
    agent_name = f"{vai}-{task_id.lower()}"
    desc = cfg.get("description", f"Vai trò {vai}")
    tpl = (
        f'define_subagent(Name="{agent_name}", Description={json.dumps(desc, ensure_ascii=False)}, '
        f'EnableWriteTools={str(enable_write).lower()}, Instructions="Tuân thủ agents/roles/{vai}.md")\n'
        f'invoke_subagent(AgentName="{agent_name}", Workspace="{workspace}", '
        f'Prompt={json.dumps(prompt_mau, ensure_ascii=False)})'
    )
    return {"enable_write_tools": enable_write, "workspace": workspace, "template": tpl}


def _build_member_entry(idx: int, vai: str, cfg: Dict[str, Any], task_id: str, mo_ta: str, co_viec: str) -> Dict[str, Any]:
    """Tạo bản ghi chi tiết cho một thành viên trong kế hoạch đội."""
    vung_doc = list(cfg.get("vung_doc", []))
    co_the_hoi = list(cfg.get("co_the_hoi", []))
    prompt_mau = _tao_nhac_agent(vai, task_id, mo_ta, co_viec, vung_doc, co_the_hoi)
    agy_cfg = _tao_antigravity_config(vai, task_id, co_viec, cfg, prompt_mau)
    return {
        "thu_tu": idx,
        "vai": vai,
        "mo_ta_vai": cfg.get("description", ""),
        "vung_doc": vung_doc,
        "co_the_hoi": co_the_hoi,
        "enable_write_tools": agy_cfg["enable_write_tools"],
        "workspace": agy_cfg["workspace"],
        "agent_prompt_mau": prompt_mau,
        "claude_code_template": _tao_claude_template(vai, task_id, prompt_mau),
        "antigravity_template": agy_cfg["template"],
    }


def tao_ke_hoach_doi(
    mo_ta: str,
    co_chi_dinh: str,
    task_id: str,
    policy_quyen: Dict[str, Any],
    skills: List[Dict[str, Any]],
    knowledge_hits: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Tổng hợp kế hoạch đội việc có cấu trúc cho cả Claude Code và Antigravity."""
    roles_cfg = policy_quyen.get("roles", {})
    if co_chi_dinh in ("nho", "vua", "lon"):
        co_viec, ly_do_co = co_chi_dinh, "Người điều phối chỉ định trực tiếp qua --co"
    else:
        co_viec, ly_do_co = chon_co_viec(mo_ta)

    ds_vai = chon_danh_sach_vai(co_viec, mo_ta, roles_cfg)
    chi_tiet_vai = [_build_member_entry(idx, vai, roles_cfg.get(vai, {}), task_id, mo_ta, co_viec) for idx, vai in enumerate(ds_vai, 1)]
    mau_send_message = []
    for i in range(len(ds_vai) - 1):
        tu_v, den_v = ds_vai[i], ds_vai[i + 1]
        dich = den_v if den_v in roles_cfg.get(tu_v, {}).get("co_the_hoi", []) else "lead"
        mau_send_message.append({"tu": tu_v, "den": dich, "noi_dung": _tao_nhac_send_message(tu_v, dich, task_id)})

    return {
        "task_id": task_id, "mo_ta": mo_ta, "co_viec": co_viec, "ly_do_co": ly_do_co,
        "luong_vai": ["lead"] + ds_vai + ["lead"],
        "thanh_vien": chi_tiet_vai,
        "skills_goi_y": [{"name": s.get("name", ""), "path": s.get("path", ""), "score": s.get("score", 0)} for s in skills],
        "tri_thuc_goi_y": [{"id": k.get("id", ""), "title": k.get("title", ""), "file": k.get("file", "")} for k in knowledge_hits],
        "mau_send_message": mau_send_message,
    }


def _dinh_dang_goi_tri_thuc(lines: List[str], ke_hoach: Dict[str, Any]) -> None:
    """Nối khối gợi ý skill và tri thức vào văn bản."""
    lines.extend(["", "### Gói skill và tri thức gợi ý (con trỏ nhẹ)"])
    if ke_hoach["skills_goi_y"]:
        for s in ke_hoach["skills_goi_y"]:
            lines.append(f"- Skill: `{s['name']}` (`{s['path']}`)")
    else:
        lines.append("- Skill: (không có gợi ý vượt ngưỡng; áp dụng quy chuẩn chung)")
    if ke_hoach["tri_thuc_goi_y"]:
        for k in ke_hoach["tri_thuc_goi_y"]:
            lines.append(f"- Tri thức: `{k['id']}` — {k['title']} (`python3 scripts/lay-doan.py {k['file']}:1-80`)")
    else:
        lines.append("- Tri thức: Tra cứu thêm khi cần bằng `python3 scripts/knowledge.py query --root . -q \"<từ khóa>\"`")


def dinh_dang_van_ban(ke_hoach: Dict[str, Any]) -> str:
    """Xuất khối `## Đội việc (tự sinh)` và mẫu điều phối đa nền tảng Claude Code + Antigravity."""
    lines = [
        "## Đội việc (tự sinh)",
        f"- **Task:** `{ke_hoach['task_id']}`",
        f"- **Cỡ việc:** `{ke_hoach['co_viec']}` ({ke_hoach['ly_do_co']})",
        f"- **Thứ tự luồng:** `{' -> '.join(ke_hoach['luong_vai'])}`",
        "",
        "| Bước | Vai | Vùng tri thức được đọc | Vai được phép hỏi |",
        "|:---:|---|---|---|",
    ]
    for tv in ke_hoach["thanh_vien"]:
        vung_s = ", ".join(tv["vung_doc"]) if tv["vung_doc"] else "(chỉ vùng chung)"
        hoi_s = ", ".join(tv["co_the_hoi"]) if tv["co_the_hoi"] else "lead"
        lines.append(f"| {tv['thu_tu']} | `{tv['vai']}` | {vung_s} | {hoi_s} |")

    _dinh_dang_goi_tri_thuc(lines, ke_hoach)
    lines.extend(["", "### Lời nhắc gọi Agent mẫu theo từng bước"])
    for tv in ke_hoach["thanh_vien"]:
        lines.append(f"\n**Bước {tv['thu_tu']} — Giao `{tv['vai']}` (Claude Code `Agent` / Antigravity `invoke_subagent`):**")
        lines.extend(["```text", tv["agent_prompt_mau"], "```"])
        lines.extend(["- **Claude Code:**", "```text", tv["claude_code_template"], "```"])
        lines.extend([f"- **Antigravity (`EnableWriteTools={str(tv['enable_write_tools']).lower()}`, `Workspace={tv['workspace']}`):**", "```text", tv["antigravity_template"], "```"])

    if ke_hoach["mau_send_message"]:
        lines.append("\n### Mẫu SendMessage giữa các vai (tối đa 2 lượt, không thay sự đồng ý của người dùng)")
        for m in ke_hoach["mau_send_message"]:
            lines.extend([f"\n- **`{m['tu']}` -> `{m['den']}`:**", "```text", m["noi_dung"], "```"])
    return "\n".join(lines)


def ghim_goi_tri_thuc_vao_card(agent_base: Optional[Path], card_path: Path) -> bool:
    """Tự động chạy knowledge-hook.py --task-card để ghim gói tri thức và skill vào card."""
    if not agent_base:
        return False
    hook_script = agent_base / "scripts" / "knowledge-hook.py"
    if not hook_script.is_file():
        return False
    res = subprocess.run(
        [sys.executable, str(hook_script), "--task-card", str(card_path), "--root", str(agent_base)],
        capture_output=True, text=True, check=False,
    )
    return res.returncode == 0


def cap_nhat_task_card(
    card_path: Path,
    ke_hoach: Dict[str, Any],
    agent_base: Optional[Path] = None,
    auto_pin: bool = True,
) -> bool:
    """Tạo mới hoặc cập nhật Task Card với khối `## Đội việc (tự sinh)` và ghim gói tri thức."""
    card_path.parent.mkdir(parents=True, exist_ok=True)
    team_block = dinh_dang_van_ban(ke_hoach).strip() + "\n"
    if not card_path.is_file():
        skeleton = (
            f"---\nid: {ke_hoach['task_id']}\nstatus: todo\n---\n\n"
            f"# {ke_hoach['task_id']}: {ke_hoach['mo_ta']}\n\n"
            f"## Mục tiêu\n{ke_hoach['mo_ta']}\n\n{team_block}"
        )
        card_path.write_text(skeleton, encoding="utf-8")
    else:
        content = card_path.read_text(encoding="utf-8")
        team_re = re.compile(r"(?ms)^## Đội việc \(tự sinh\)\s*.*?(?=(?:^## (?!#)|\Z))")
        updated = team_re.sub(team_block, content) if team_re.search(content) else (content.rstrip() + "\n\n" + team_block)
        card_path.write_text(updated, encoding="utf-8")

    if auto_pin:
        ghim_goi_tri_thuc_vao_card(agent_base, card_path)
    return True


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Điều phối đội agent cho phiên chính: chọn cỡ việc, danh sách vai, sinh khối đội việc và lời nhắc mẫu."
    )
    parser.add_argument("-t", "--mo-ta", required=True, help="Mô tả công việc cần thực hiện.")
    parser.add_argument("--co", choices=["auto", "nho", "vua", "lon"], default="auto", help="Cỡ việc (auto, nho, vua, lon).")
    parser.add_argument("--task", default="T-000", help="Mã task card (mặc định: T-000).")
    parser.add_argument("--task-card", "--card", dest="task_card", default=None, help="Đường dẫn Task Card để tạo/cập nhật và tự ghim knowledge-hook.")
    parser.add_argument("--root", default=None, help="Thư mục gốc agent-base (tùy chọn).")
    parser.add_argument("--config", default=None, help="Đường dẫn quyen-theo-vai.json (tùy chọn).")
    parser.add_argument("--vung", default=None, help="Đường dẫn vung-tri-thuc.json (tùy chọn).")
    parser.add_argument("--state-dir", default=None, help="Thư mục trạng thái (mặc định AGENT_BASE_STATE_DIR hoặc .local).")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Định dạng đầu ra (text hoặc json).")
    parser.add_argument("--khong-goi-ngoai", action="store_true", help="Bỏ qua gọi tiến trình con skill-router.py, knowledge.py và knowledge-hook.py.")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if not args.mo_ta or not args.mo_ta.strip():
        sys.stderr.write("Lỗi: Mô tả công việc (--mo-ta) không được để trống.\n")
        return 2
    agent_base = _tim_agent_base(args.root)
    cfg_path = _tim_config(args.config, "quyen-theo-vai.json", agent_base)
    if not cfg_path or not cfg_path.is_file():
        sys.stderr.write("Lỗi: Không tìm thấy quyen-theo-vai.json.\n")
        return 1
    try:
        policy_quyen = json.loads(cfg_path.read_text(encoding="utf-8"))
    except Exception as exc:
        sys.stderr.write(f"Lỗi đọc cấu hình quyền: {exc}\n")
        return 1

    state_dir = _resolve_state_dir(args.state_dir)
    skills = [] if args.khong_goi_ngoai else goi_skill_router(agent_base, args.mo_ta, state_dir)
    knowledge_hits = [] if args.khong_goi_ngoai else goi_knowledge_query(agent_base, args.mo_ta, state_dir)
    ke_hoach = tao_ke_hoach_doi(args.mo_ta.strip(), args.co, args.task.strip(), policy_quyen, skills, knowledge_hits)
    if args.task_card:
        cap_nhat_task_card(Path(args.task_card), ke_hoach, agent_base=agent_base, auto_pin=(not args.khong_goi_ngoai))
    print(json.dumps(ke_hoach, indent=2, ensure_ascii=False) if args.format == "json" else dinh_dang_van_ban(ke_hoach))
    return 0


if __name__ == "__main__":
    sys.exit(main())
