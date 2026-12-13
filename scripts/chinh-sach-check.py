#!/usr/bin/env python3
"""
scripts/chinh-sach-check.py
Cổng đối chiếu nhất quán chính sách quyền theo vai (chạy trong verify-gate.py).

Kiểm (FAIL làm cổng đỏ, WARN chỉ báo):
 1. agents/quyen-theo-vai.json có đủ 21 vai, mỗi vai có `co_the_giao` và `co_the_hoi` là danh sách.
 2. Mọi vai nêu trong `co_the_giao` / `co_the_hoi` đều tồn tại (`"*"` chỉ hợp lệ trong co_the_giao).
 3. Vai ngoài WEB_EXCEPTIONS (researcher) có `web: deny` và không có WebFetch/WebSearch trong `tools`.
 4. `policy_protected_paths` ⊆ `edit_deny` của dev, bằng `_DEFAULT_POLICY_PROTECTED` trong
    scripts/ep-quyen-theo-vai.py, và các file đều tồn tại (OPTIONAL_PROTECTED được phép vắng).
 5. Mọi vùng trong `vung_doc` của các vai đều có trong agents/vung-tri-thuc.json.
 6. Các file sinh tự động (gồm .claude/agents/*.md) khớp nguồn: `sync-adapters.py --check` (bỏ bằng --skip-sync).
 7. WARN: `web:` trong frontmatter agents/roles/<vai>.md lệch với JSON (dev không được sửa agents/roles/**).
 8. agents/model-theo-tang.json: đủ 3 tầng cho claude và agy, alias claude ∈ {sonnet, opus, haiku}, effort hợp lệ,
    không có model "fable", mọi vai có model_tier hợp lệ, .claude/agents/<vai>.md khớp ánh xạ; WARN khi
    `ngay_kiem_tra` quá 30 ngày.
 9. `executors` (agent bọc không phải vai, vd agy): không trùng tên vai, có agents/executors/<tên>.md, edit_allow rỗng,
    web deny, agy chỉ chạy lệnh *agy-giao.py* và model_tier fast, .claude/agents/<tên>.md khớp tầng; id model agy khớp
    `gemini-*|claude-*|gpt-*` và không chứa mục trong `cam`; `agy` là đích hợp lệ trong co_the_giao (không tính vào 21 vai).
Dự án downstream (không có scripts/ep-quyen-theo-vai.py lẫn agent_core/) và không có agents/quyen-theo-vai.json thì bỏ qua,
thoát 0; kho trung tâm thiếu file này thì FAIL.
Con số 21 vai (EXPECTED_ROLES) là CỐ ĐỊNH CÓ CHỦ ĐÍCH: thêm hoặc bớt vai phải sửa hằng số này cùng lúc.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_theo_tang import agy_model_tier, dong_model_effort  # noqa: E402

TIERS = ("strong", "standard", "fast")
ALIAS_CLAUDE = frozenset({"sonnet", "opus", "haiku"})
EFFORTS = frozenset({"low", "medium", "high", "xhigh", "max"})
EXPECTED_ROLES = 21
WEB_EXCEPTIONS = frozenset({"researcher"})
WEB_TOOLS = ("WebFetch", "WebSearch")
OPTIONAL_PROTECTED = frozenset({".claude/settings.local.json"})  # file cục bộ, có thể chưa tồn tại
EXECUTOR_BASH = {"agy": "agy-giao.py"}  # executor -> lệnh duy nhất được phép chạy
EXECUTOR_TIER = {"agy": "fast"}  # executor -> tầng model bắt buộc
MODEL_AGY_RE = re.compile(r"^(gemini|claude|gpt)-[A-Za-z0-9][A-Za-z0-9._-]*$")


def _load_json(path: Path, problems: list[str], label: str) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        problems.append(f"FAIL {label}: không đọc được {path.name} ({type(exc).__name__})")
        return None
    if not isinstance(data, dict):
        problems.append(f"FAIL {label}: {path.name} phải là đối tượng JSON, đang là {type(data).__name__}")
        return None
    return data


def is_hub(root: Path) -> bool:
    """Kho trung tâm có scripts/ep-quyen-theo-vai.py hoặc agent_core/; downstream thì không."""
    return (root / "scripts" / "ep-quyen-theo-vai.py").is_file() or (root / "agent_core").is_dir()


def _executors(policy: dict) -> dict:
    ex = policy.get("executors")
    return ex if isinstance(ex, dict) else {}


def check_roles(policy: dict) -> list[str]:
    """Mục 1-3: số vai (executor tính riêng), co_the_giao/co_the_hoi, web."""
    out: list[str] = []
    roles = policy.get("roles") if isinstance(policy.get("roles"), dict) else {}
    dich = {**_executors(policy), **roles}  # đích hợp lệ = vai + executor (agy)
    if len(roles) != EXPECTED_ROLES:
        out.append(f"FAIL roles: có {len(roles)} vai, cần {EXPECTED_ROLES} (executor như agy khai ở `executors`, không tính)")
    for name, cfg in roles.items():
        for key in ("co_the_giao", "co_the_hoi"):
            lst = cfg.get(key)
            if not isinstance(lst, list):
                out.append(f"FAIL {name}: thiếu hoặc sai kiểu `{key}`")
                continue
            for target in lst:
                if target == "*" and key == "co_the_giao":
                    continue
                if target not in dich:
                    out.append(f"FAIL {name}.{key}: vai '{target}' không tồn tại")
        if name in WEB_EXCEPTIONS:
            continue
        if cfg.get("web") != "deny":
            out.append(f"FAIL {name}: web='{cfg.get('web')}', chỉ {sorted(WEB_EXCEPTIONS)} được khác deny")
        bad = [t for t in WEB_TOOLS if t in cfg.get("tools", [])]
        if bad:
            out.append(f"FAIL {name}: tools còn {bad}, chỉ {sorted(WEB_EXCEPTIONS)} được dùng web")
    return out


def _tier_executor(root: Path, name: str) -> str | None:
    try:
        head = (root / "agents" / "executors" / f"{name}.md").read_text(encoding="utf-8").split("\n---", 1)[0]
    except OSError:
        return None
    m = re.search(r"^model_tier:\s*(\S+)", head, re.MULTILINE)
    return m.group(1) if m else None


def _check_executor_quyen(name: str, cfg: dict) -> list[str]:
    out: list[str] = []
    for key in ("co_the_giao", "co_the_hoi", "bash_allow"):
        if not isinstance(cfg.get(key), list):
            out.append(f"FAIL executor {name}: thiếu hoặc sai kiểu `{key}`")
    if cfg.get("edit_allow") != []:
        out.append(f"FAIL executor {name}: edit_allow phải rỗng (executor không sửa file)")
    if cfg.get("web") != "deny" or any(t in cfg.get("tools", []) for t in WEB_TOOLS):
        out.append(f"FAIL executor {name}: web phải là deny và tools không có {list(WEB_TOOLS)}")
    chuoi = EXECUTOR_BASH.get(name)
    allow = cfg.get("bash_allow") if isinstance(cfg.get("bash_allow"), list) else []
    if chuoi and (not allow or any(chuoi not in str(p) for p in allow)):
        out.append(f"FAIL executor {name}: bash_allow chỉ được khớp lệnh giao việc *{chuoi}*, đang là {allow}")
    return out


def check_executors(policy: dict, root: Path) -> list[str]:
    """Mục 9: executor (agent bọc không phải vai, vd agy): tách khỏi 21 vai, có định nghĩa, quyền hẹp, file sinh khớp tầng."""
    out: list[str] = []
    roles = policy.get("roles") if isinstance(policy.get("roles"), dict) else {}
    for name, cfg in _executors(policy).items():
        if name in roles:
            out.append(f"FAIL executor '{name}' trùng tên vai")
            continue
        if not isinstance(cfg, dict):
            out.append(f"FAIL executor '{name}': phải là đối tượng JSON")
            continue
        out += _check_executor_quyen(name, cfg)
        tier = _tier_executor(root, name)
        if tier is None:
            out.append(f"FAIL executor '{name}': thiếu agents/executors/{name}.md hoặc model_tier")
            continue
        if name in EXECUTOR_TIER and tier != EXECUTOR_TIER[name]:
            out.append(f"FAIL agents/executors/{name}.md: model_tier '{tier}', cần '{EXECUTOR_TIER[name]}' (agent bọc rẻ)")
        sinh = root / ".claude" / "agents" / f"{name}.md"
        if sinh.is_file():
            dong = [x for x in sinh.read_text(encoding="utf-8").split("\n---", 2)[0].splitlines()
                    if x.startswith(("model:", "effort:"))]
            muon = dong_model_effort(root, tier)
            if dong != muon:
                out.append(f"FAIL .claude/agents/{name}.md: {dong} lệch ánh xạ tầng '{tier}' {muon}")
    return out


def _default_protected(root: Path) -> tuple[list[str] | None, str]:
    script = root / "scripts" / "ep-quyen-theo-vai.py"
    if not script.is_file():
        return None, "WARN không có scripts/ep-quyen-theo-vai.py để đối chiếu _DEFAULT_POLICY_PROTECTED"
    try:
        spec = importlib.util.spec_from_file_location("ep_quyen_check", script)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return list(mod._DEFAULT_POLICY_PROTECTED), ""
    except Exception as exc:  # noqa: BLE001 - lỗi nạp script phải báo, không làm sập cổng
        return None, f"FAIL không nạp được ep-quyen-theo-vai.py ({type(exc).__name__}: {exc})"


def check_protected(policy: dict, root: Path) -> list[str]:
    """Mục 4: file chính sách được khóa nhất quán."""
    out: list[str] = []
    gd = policy.get("global_defaults", {})
    protected = gd.get("policy_protected_paths")
    if not isinstance(protected, list) or not protected:
        return ["FAIL global_defaults.policy_protected_paths thiếu hoặc rỗng"]
    deny = set(policy.get("roles", {}).get("dev", {}).get("edit_deny", []))
    for path in protected:
        if path not in deny:
            out.append(f"FAIL dev.edit_deny thiếu file chính sách '{path}'")
        if path not in OPTIONAL_PROTECTED and not (root / path).is_file():
            out.append(f"FAIL file chính sách '{path}' không tồn tại")
    default, msg = _default_protected(root)
    if default is None:
        out.append(msg)
    elif set(default) != set(protected):
        only_json = sorted(set(protected) - set(default))
        only_code = sorted(set(default) - set(protected))
        out.append(f"FAIL policy_protected_paths lệch _DEFAULT_POLICY_PROTECTED (chỉ JSON: {only_json}; chỉ code: {only_code})")
    return out + check_agy_fallback(protected, root)


def check_agy_fallback(protected: list[str], root: Path) -> list[str]:
    """_LOCK_FALLBACK_PATHS (bản sao cứng trong hook Antigravity) phải bằng policy_protected_paths."""
    script = root / "scripts" / "chuyen-hook-theo-cong-cu.py"
    if not script.is_file():
        return []
    try:
        spec = importlib.util.spec_from_file_location("chuyen_hook_check", script)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fallback = set(mod._LOCK_FALLBACK_PATHS)
    except Exception as exc:  # noqa: BLE001
        return [f"FAIL không đọc được _LOCK_FALLBACK_PATHS ({type(exc).__name__}: {exc})"]
    if fallback == set(protected):
        return []
    return [f"FAIL _LOCK_FALLBACK_PATHS lệch policy_protected_paths (chỉ hook: {sorted(fallback - set(protected))}; "
            f"chỉ JSON: {sorted(set(protected) - fallback)})"]


def check_zones(policy: dict, vung: dict) -> list[str]:
    """Mục 5: vùng tri thức được vai tham chiếu phải tồn tại."""
    zones = vung.get("vung_tri_thuc")
    ids = {z.get("id") for z in zones if isinstance(z, dict)} if isinstance(zones, list) else set()
    out = []
    for name, cfg in policy.get("roles", {}).items():
        for zone in cfg.get("vung_doc", []):
            if zone not in ids:
                out.append(f"FAIL {name}.vung_doc: vùng '{zone}' không có trong vung-tri-thuc.json")
    return out


def check_sync(root: Path) -> list[str]:
    """Mục 6: dùng sync-adapters --check cho file sinh tự động (.claude/agents/*.md, settings...)."""
    script = root / "scripts" / "sync-adapters.py"
    if not script.is_file():
        return ["WARN không có scripts/sync-adapters.py, bỏ qua đối chiếu file sinh"]
    res = subprocess.run([sys.executable, str(script), "--check"], cwd=str(root), text=True,
                         capture_output=True, encoding="utf-8")
    if res.returncode == 0:
        return []
    tail = " | ".join(x for x in (res.stdout + res.stderr).splitlines() if x.strip())[-300:]
    return [f"FAIL file sinh tự động lệch nguồn: {tail} (chạy python3 scripts/sync-adapters.py)"]


def check_roles_md_web(policy: dict, root: Path) -> list[str]:
    """Mục 7: WARN khi `web:` trong agents/roles/<vai>.md lệch JSON."""
    out = []
    for name, cfg in policy.get("roles", {}).items():
        md = root / "agents" / "roles" / f"{name}.md"
        if not md.is_file():
            continue
        head = md.read_text(encoding="utf-8").split("\n---", 1)[0]
        m = re.search(r"^web:\s*(\S+)", head, re.MULTILINE)
        if m and m.group(1) != cfg.get("web"):
            out.append(f"WARN agents/roles/{name}.md ghi web: {m.group(1)} nhưng JSON là {cfg.get('web')} (cần người sửa roles/)")
    return out


def _check_bang(bang: dict) -> list[str]:
    """Mục 8a: cấu trúc bảng tầng (đủ 3 tầng, alias/effort hợp lệ, không có model bị cấm)."""
    out: list[str] = []
    cam_raw = bang.get("cam", [])
    cam = {str(x).lower() for x in (cam_raw if isinstance(cam_raw, list) else [])} | {"fable"}
    for nhom, hop_le in (("claude", ALIAS_CLAUDE), ("agy", None)):
        if not isinstance(bang.get(nhom), dict):
            out.append(f"FAIL model-theo-tang.{nhom}: phải là đối tượng JSON, đang là {type(bang.get(nhom)).__name__}")
            continue
        for tier in TIERS:
            muc = bang[nhom].get(tier)
            if not isinstance(muc, dict) or not muc.get("model") or not muc.get("effort"):
                out.append(f"FAIL model-theo-tang.{nhom}: thiếu tầng '{tier}' (cần model và effort)")
                continue
            model = str(muc["model"])
            if hop_le and model not in hop_le:
                out.append(f"FAIL model-theo-tang.{nhom}.{tier}: alias '{model}' ngoài {sorted(hop_le)}")
            if muc["effort"] not in EFFORTS:
                out.append(f"FAIL model-theo-tang.{nhom}.{tier}: effort '{muc['effort']}' ngoài {sorted(EFFORTS)}")
            if nhom == "agy" and not MODEL_AGY_RE.match(model):
                out.append(f"FAIL model-theo-tang.{nhom}.{tier}: id '{model}' ngoài mẫu gemini-*|claude-*|gpt-*")
            if any(c in model.lower() for c in cam):
                out.append(f"FAIL model-theo-tang.{nhom}.{tier}: model '{model}' bị cấm (fable)")
    opus = bang.get("claude_nang_opus")
    if not isinstance(opus, dict):
        out.append(f"FAIL model-theo-tang.claude_nang_opus: phải là đối tượng JSON, đang là {type(opus).__name__}")
    elif opus.get("model") != "opus" or any(c in str(opus.get("model", "")).lower() for c in cam):
        out.append("FAIL model-theo-tang.claude_nang_opus.model phải là 'opus'")
    return out


def _check_ngay(bang: dict) -> list[str]:
    try:
        tuoi = (date.today() - date.fromisoformat(str(bang.get("ngay_kiem_tra")))).days
    except ValueError:
        return ["FAIL model-theo-tang.ngay_kiem_tra thiếu hoặc không phải YYYY-MM-DD"]
    if tuoi > 30:
        return [f"WARN model-theo-tang.ngay_kiem_tra đã {tuoi} ngày (>30): tra lại giá/model theo nguồn rồi cập nhật"]
    return []


def _check_vai_tang(bang: dict, root: Path) -> list[str]:
    """Mục 8b: mỗi vai có model_tier hợp lệ; .claude/agents/<vai>.md khớp ánh xạ."""
    out: list[str] = []
    for md in sorted((root / "agents" / "roles").glob("*.md")):
        head = md.read_text(encoding="utf-8").split("\n---", 1)[0]
        m = re.search(r"^model_tier:\s*(\S+)", head, re.MULTILINE)
        tier = m.group(1) if m else None
        if tier not in TIERS:
            out.append(f"FAIL agents/roles/{md.name}: model_tier '{tier}' ngoài {list(TIERS)}")
            continue
        sinh = root / ".claude" / "agents" / md.name
        if not sinh.is_file():
            continue
        dong = [x for x in sinh.read_text(encoding="utf-8").split("\n---", 2)[0].splitlines()
                if x.startswith(("model:", "effort:"))]
        muon = dong_model_effort(root, tier)
        if dong != muon:
            out.append(f"FAIL .claude/agents/{md.name}: {dong} lệch ánh xạ tầng '{tier}' {muon}")
    return out


def check_model_tang(root: Path) -> list[str]:
    """Mục 8: agents/model-theo-tang.json (thiếu: kho trung tâm FAIL, downstream WARN và giữ `model: inherit`)."""
    tep = root / "agents" / "model-theo-tang.json"
    if not tep.is_file():
        if is_hub(root):
            return ["FAIL thiếu agents/model-theo-tang.json trong kho trung tâm: mọi vai sẽ âm thầm về model: inherit"]
        return ["WARN không có agents/model-theo-tang.json: subagent giữ model: inherit"]
    problems: list[str] = []
    bang = _load_json(tep, problems, "model-theo-tang")
    if bang is None:
        return problems
    cau_truc = _check_bang(bang)
    if cau_truc:
        return cau_truc + _check_ngay(bang)
    return _check_ngay(bang) + _check_vai_tang(bang, root)


def _check_one_agy_agent(name: str, cfg: dict, tier: str | None, root: Path) -> list[str]:
    """Kiểm một cặp .agents/agents/<vai>.md và .agents/role-hooks/<vai>.json."""
    out: list[str] = []
    ag_md = root / ".agents" / "agents" / f"{name}.md"
    if not ag_md.is_file():
        return [f"FAIL thiếu .agents/agents/{name}.md"]
    head = ag_md.read_text(encoding="utf-8").split("\n---", 1)[0]
    if name == "lead" and ("mainAgent: true" not in head or "subagent: false" not in head):
        out.append("FAIL .agents/agents/lead.md phải có mainAgent: true và subagent: false")
    if name != "lead" and "subagent: true" not in head:
        out.append(f"FAIL .agents/agents/{name}.md thiếu subagent: true")
    want_model = f"model: {agy_model_tier(tier)}"
    if want_model not in head:
        out.append(f"FAIL .agents/agents/{name}.md thiếu '{want_model}' theo tầng '{tier}'")
    if name not in WEB_EXCEPTIONS and "- search_web" in head:
        out.append(f"FAIL .agents/agents/{name}.md không được cấp search_web")
    if not cfg.get("edit_allow") and ("- edit_file" in head or "- write_file" in head):
        out.append(f"FAIL .agents/agents/{name}.md vai chỉ đọc không được cấp edit_file/write_file")
    hook_p = root / ".agents" / "role-hooks" / f"{name}.json"
    if not hook_p.is_file():
        return out + [f"FAIL thiếu .agents/role-hooks/{name}.json"]
    htxt = hook_p.read_text(encoding="utf-8", errors="replace")
    if f"--role {name}" not in htxt or "kiem-giao-viec-agy.py" not in htxt:
        out.append(f"FAIL .agents/role-hooks/{name}.json thiếu --role {name} hoặc kiem-giao-viec-agy.py")
    return out


def check_agy_agents(policy: dict, root: Path, skip_sync: bool = False) -> list[str]:
    """Mục 10: kiểm đủ 21 .agents/agents/*.md, .agents/role-hooks/*.json, quyền và tầng model AGY."""
    if not (root / ".agents" / "agents").is_dir():
        if skip_sync or not is_hub(root):
            return []
        return ["FAIL thiếu .agents/agents/ (chạy python3 scripts/sync-adapters.py)"]
    out: list[str] = []
    for name, cfg in sorted((policy.get("roles") or {}).items()):
        md = root / "agents" / "roles" / f"{name}.md"
        tier = None
        if md.is_file():
            m = re.search(r"^model_tier:\s*(\S+)", md.read_text(encoding="utf-8").split("\n---", 1)[0], re.MULTILINE)
            tier = m.group(1) if m else None
        out.extend(_check_one_agy_agent(name, cfg, tier, root))
    return out


def check_tool_catalog(root: Path, skip_sync: bool = False) -> list[str]:
    """Mục 11: kiểm agents/tool-catalog.json không trùng id và mọi script đều tồn tại."""
    cat_path = root / "agents" / "tool-catalog.json"
    if not cat_path.is_file():
        return [] if (skip_sync or not is_hub(root)) else ["FAIL thiếu agents/tool-catalog.json trong kho trung tâm"]
    out: list[str] = []
    data = _load_json(cat_path, out, "tool-catalog")
    if data is None:
        return out
    tools = data.get("tools")
    if not isinstance(tools, list):
        return ["FAIL tool-catalog.tools phải là danh sách"]
    seen: set[str] = set()
    for item in tools:
        if not isinstance(item, dict) or not item.get("id") or not item.get("script"):
            out.append("FAIL tool-catalog có mục thiếu id hoặc script")
            continue
        tid, script = str(item["id"]), str(item["script"])
        if tid in seen:
            out.append(f"FAIL tool-catalog trùng id '{tid}'")
        seen.add(tid)
        if not (root / script).is_file():
            out.append(f"FAIL tool-catalog '{tid}': không thấy '{script}'")
    return out


def run_checks(root: Path, skip_sync: bool = False) -> list[str]:
    cfg_path = root / "agents" / "quyen-theo-vai.json"
    if not cfg_path.is_file():
        return ["FAIL thiếu agents/quyen-theo-vai.json trong kho trung tâm"] if is_hub(root) else []
    problems: list[str] = []
    policy = _load_json(cfg_path, problems, "policy")
    vung = _load_json(root / "agents" / "vung-tri-thuc.json", problems, "vung")
    if policy is None:
        return problems
    problems += check_roles(policy) + check_protected(policy, root) + check_executors(policy, root)
    if vung is not None:
        problems += check_zones(policy, vung)
    if not skip_sync:
        problems += check_sync(root)
    problems += check_roles_md_web(policy, root) + check_model_tang(root)
    problems += check_agy_agents(policy, root, skip_sync) + check_tool_catalog(root, skip_sync)
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="Đối chiếu nhất quán chính sách quyền theo vai.")
    ap.add_argument("--root", default=".")
    ap.add_argument("--skip-sync", action="store_true", help="Bỏ bước sync-adapters --check")
    ap.add_argument("--changed-against", default=None, help="Bỏ qua (tương thích verify-gate)")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not (root / "agents" / "quyen-theo-vai.json").is_file() and not is_hub(root):
        print("[chinh-sach-check] dự án downstream không có agents/quyen-theo-vai.json, bỏ qua.")
        return 0
    problems = run_checks(root, args.skip_sync)
    for line in problems:
        print(f"[chinh-sach-check] {line}")
    fails = [p for p in problems if p.startswith("FAIL")]
    print(f"[chinh-sach-check] {'FAIL' if fails else 'PASS'}: {len(fails)} lỗi, {len(problems) - len(fails)} cảnh báo.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
