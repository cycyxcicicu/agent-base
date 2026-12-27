#!/usr/bin/env python3
"""CLI linter kiểm chuẩn TestLink XML và JSON payload trước khi đẩy MCP/Import.

Kiểm tra 10 quy chuẩn:
  1. Tên suite và test case <= 100 ký tự.
  2. Khớp tên suite gốc theo bảng Planning (--plan-map) nếu truyền vào.
  3. Không chứa token kỹ thuật cấm ([Hộp Xác minh Kỹ thuật, SQL, biến FE/BE, class Test).
  4. Không chứa LaTeX thô (\\Delta, _{, \\le, \\ge, \\times, \\$).
  5. Không chứa \\n\\n trần chưa bọc HTML <p>/<br> trong summary/preconditions.
  6. Không lặp chuỗi Business flow hoặc lặp mã US-x.y-zz trong thẻ truy vết Summary.
  7. Không phụ thuộc chéo giữa các ca ("Như HP_", "như TC").
  8. Không kết quả mong đợi mơ hồ 2 nhánh ("hoặc HTTP", "hoặc hiện thông báo").
  9. Không để trống preconditions/steps; khi --strict-names kiểm HTML 2 khối & bỏ tiền tố mã thừa.
 10. Không trùng tên test case trong cùng một sub-suite.
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

FORBIDDEN_TECH_TOKENS = [
    "[Hộp Xác minh Kỹ thuật",
    "SELECT ",
    "INSERT INTO",
    "UPDATE public.",
    'public."order"',
    "localStorage",
    "SCREEN_COLUMNS",
    "useScreenColumns",
    "requiredColumns",
    "ExportFieldRegistry",
    "nhánh develop",
    "UserEventRecorderTest",
    "StaffBootstrapServiceTest",
    "CheckTrungBatchUpdateSqlTest",
    "ACCOUNTING_USER_SYNC_BOOTSTRAP",
    "DevTools",
    "ads_system",
    "ads_iam",
    "Golden Thread",
    "RabbitMQ",
    "DLQ",
    "outbox",
    "jnt-webhook-curl-test",
    "curl ",
    "HTTP 503",
    "HTTP 400",
    "HTTP 500",
    "POST /api/",
    "POST /internal/",
    "JWT token",
    "Fail-Closed",
    "Whitelist Backend",
    "ScreenFieldRegistry",
    "ở backend",
    "schemaVersion",
    "bootstrap",
    "Giả lập/Mock",
    "Dữ liệu giả lập",
    "ngắt kết nối mạng",
    "mô phỏng lỗi",
    "mô phỏng API",
    "seed DB",
    "lỗi mạng",
    "timeout/",
]

RAW_LATEX_TOKENS = [
    "\\Delta",
    "_{",
    "\\le",
    "\\ge",
    "\\times",
    "\\$",
]

CROSS_DEP_TOKENS = [
    "Như HP_",
    "như HP_",
    "như TC",
    "Như TC",
]

AMBIGUOUS_TOKENS = [
    "hoặc HTTP",
    "hoặc hiện thông báo",
]

STRICT_PREFIX_RE = re.compile(
    r"^(?:TC_NGD_|TC\d+-|HP_\d+|EC_\d+|MAN-\d+\s*\([A-Z_]+\))"
)
UPPER_CODE_SUITE_RE = re.compile(r"^[A-Z][A-Z0-9_]{2,}$")
TRACE_BRACKET_RE = re.compile(r"\[([^\]]+)\]")
US_ID_RE = re.compile(r"US-\d+(?:\.\d+)+-\d+")


def check_text_rules(ctx: str, text: str, errors: List[str], check_html: bool = False, check_summary: bool = False) -> None:
    """Kiểm tra token cấm, LaTeX, HTML, phụ thuộc chéo và câu mơ hồ."""
    if not text:
        return
    for tok in FORBIDDEN_TECH_TOKENS:
        if tok in text:
            errors.append(f"{ctx}: chứa token kỹ thuật cấm '{tok}'")
    for tok in RAW_LATEX_TOKENS:
        if tok in text:
            errors.append(f"{ctx}: chứa LaTeX thô '{tok}'")
    for tok in CROSS_DEP_TOKENS:
        if tok in text:
            errors.append(f"{ctx}: chứa phụ thuộc chéo '{tok}'")
    for tok in AMBIGUOUS_TOKENS:
        if tok in text:
            errors.append(f"{ctx}: chứa kết quả mơ hồ '{tok}'")
    if check_html and "\n\n" in text and "<p>" not in text and "<br" not in text.lower():
        errors.append(f"{ctx}: có '\\n\\n' trần chưa bọc HTML <p>/<br>")
    if check_summary:
        if "] Business flow (HP-00):" in text:
            errors.append(f"{ctx}: lặp chuỗi '] Business flow (HP-00):'")
        m = TRACE_BRACKET_RE.search(text)
        if m:
            us_list = US_ID_RE.findall(m.group(1))
            if len(us_list) != len(set(us_list)):
                errors.append(f"{ctx}: lặp mã US trong thẻ truy vết Summary ({us_list})")


def check_case_obj(
    suite_path: str,
    case_id: str,
    name: str,
    summary: str,
    preconditions: str,
    steps: List[Dict[str, Any]],
    strict_names: bool,
    seen_names: Dict[str, set],
    errors: List[str],
    warnings: List[str],
    require_html_blocks: bool = True,
) -> None:
    """Kiểm chuẩn 1 test case độc lập."""
    ctx = f"[{suite_path} :: {case_id}]"
    if not name or not name.strip():
        errors.append(f"{ctx}: thiếu tên test case")
    else:
        if len(name) > 100:
            errors.append(f"{ctx}: tên quá 100 ký tự ({len(name)}): {name}")
        bucket = seen_names.setdefault(suite_path, set())
        if name in bucket:
            errors.append(f"{ctx}: trùng tên test case trong cùng suite '{suite_path}': {name}")
        bucket.add(name)
        if strict_names and STRICT_PREFIX_RE.search(name):
            errors.append(f"{ctx}: tên vẫn còn tiền tố mã thừa: {name}")

    check_text_rules(f"{ctx} name", name, errors)
    check_text_rules(f"{ctx} summary", summary, errors, check_html=True, check_summary=True)
    if not preconditions or not preconditions.strip():
        errors.append(f"{ctx}: preconditions rỗng")
    else:
        check_text_rules(f"{ctx} preconditions", preconditions, errors, check_html=True)

    if require_html_blocks:
        if "<b>Truy vết:</b>" not in summary or "<b>Mục tiêu:</b>" not in summary:
            errors.append(f"{ctx}: summary thiếu cấu trúc '<b>Truy vết:</b>' / '<b>Mục tiêu:</b>'")
        if "<b>Điều kiện:</b>" not in preconditions:
            errors.append(f"{ctx}: preconditions thiếu '<b>Điều kiện:</b>'")

    if not steps:
        errors.append(f"{ctx}: steps rỗng")
    else:
        if strict_names and len(steps) == 1:
            act = str(steps[0].get("actions", ""))
            if " và " in act and ("F5" in act or "nhấp" in act.lower() or "bấm" in act.lower()):
                warnings.append(f"{ctx}: chỉ có 1 bước có dấu hiệu gộp hành động: {act[:80]}")
        for idx, st in enumerate(steps, 1):
            act = str(st.get("actions", ""))
            exp = str(st.get("expected_results", ""))
            if not act.strip() or not exp.strip():
                errors.append(f"{ctx} step {idx}: actions hoặc expected_results rỗng")
            check_text_rules(f"{ctx} step {idx} actions", act, errors)
            check_text_rules(f"{ctx} step {idx} expected", exp, errors)


def match_plan_name(name: str, suite_id: str, plan_map: Dict[str, str], errors: List[str], ctx: str) -> None:
    """Đối chiếu tên suite gốc với bảng Planning."""
    if not plan_map:
        return
    if suite_id and suite_id in plan_map:
        expected = plan_map[suite_id]
        if name != expected:
            errors.append(f"{ctx}: tên suite lệch Plan. Thực tế='{name}' != Plan='{expected}'")
        return
    m = re.match(r"^\[([^\]]+)\]", name.strip())
    if m:
        key = m.group(1)
        if key in plan_map and name != plan_map[key]:
            errors.append(f"{ctx}: tên suite lệch Plan. Thực tế='{name}' != Plan='{plan_map[key]}'")


def lint_json(path: Path, plan_map: Dict[str, str], strict_names: bool, errors: List[str], warnings: List[str]) -> Tuple[int, int]:
    """Kiểm tra file JSON payload (cập nhật live hoặc tạo mới)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    suite_count = 0
    case_count = 0
    seen_names: Dict[str, set] = {}

    if "root_suite" in data:
        rs = data["root_suite"]
        suite_count += 1
        rname = rs.get("suite_name") or rs.get("name", "")
        if len(rname) > 100:
            errors.append(f"{path.name} root_suite: tên quá 100 ký tự ({len(rname)}): {rname}")
        match_plan_name(rname, str(rs.get("plan_key", "")), plan_map, errors, f"{path.name} root_suite")
        check_text_rules(f"{path.name} root_suite details", rs.get("details", ""), errors)

    for s in data.get("sub_suites", []):
        suite_count += 1
        sname = s.get("suite_name") or s.get("name", "")
        if len(sname) > 100:
            errors.append(f"{path.name} sub_suite: tên quá 100 ký tự ({len(sname)}): {sname}")
        if strict_names and UPPER_CODE_SUITE_RE.match(sname.strip()):
            errors.append(f"{path.name} sub_suite: còn tên mã code thô '{sname}'")
        check_text_rules(f"{path.name} sub_suite {sname}", sname + " " + s.get("details", ""), errors)

    for s in data.get("suites", []):
        suite_count += 1
        sid = str(s.get("testsuite_id", ""))
        sname = s.get("name", "")
        if sname:
            if len(sname) > 100:
                errors.append(f"{path.name} suite {sid}: tên quá 100 ký tự ({len(sname)}): {sname}")
            match_plan_name(sname, sid, plan_map, errors, f"{path.name} suite {sid}")
        check_text_rules(f"{path.name} suite {sid} details", s.get("details", ""), errors)

    for c in data.get("cases", []):
        case_count += 1
        cid = str(c.get("testcase_external_id") or c.get("external_id") or c.get("id") or f"idx-{case_count}")
        spath = str(c.get("suite_path") or c.get("sub_suite_key") or c.get("testsuite_id") or "default")
        steps = c.get("steps") or []
        req_html = bool(c.get("require_html_blocks", True))
        # Cho phep ca chi update summary bo qua kiem tra steps/preconditions neu payload khong gui
        partial_only = "steps" not in c
        if partial_only:
            ctx = f"[{spath} :: {cid}]"
            cname = c.get("name", "")
            if cname:
                if len(cname) > 100:
                    errors.append(f"{ctx}: tên quá 100 ký tự ({len(cname)})")
                check_text_rules(f"{ctx} name", cname, errors)
            if "summary" in c:
                summary = c.get("summary", "")
                check_text_rules(f"{ctx} summary", summary, errors, check_html=True, check_summary=True)
                if req_html and ("<b>Truy vết:</b>" not in summary or "<b>Mục tiêu:</b>" not in summary):
                    errors.append(f"{ctx}: summary thiếu cấu trúc '<b>Truy vết:</b>' / '<b>Mục tiêu:</b>'")
            if "preconditions" in c:
                pre = c.get("preconditions", "")
                if not pre.strip():
                    errors.append(f"{ctx}: preconditions rỗng")
                else:
                    check_text_rules(f"{ctx} preconditions", pre, errors, check_html=True)
                    if req_html and "<b>Điều kiện:</b>" not in pre:
                        errors.append(f"{ctx}: preconditions thiếu '<b>Điều kiện:</b>'")
        else:
            check_case_obj(
                spath,
                cid,
                c.get("name", ""),
                c.get("summary", ""),
                c.get("preconditions", ""),
                steps,
                strict_names and not bool(c.get("preserve_name", False)),
                seen_names,
                errors,
                warnings,
                require_html_blocks=req_html,
            )
    return suite_count, case_count


def walk_xml_suite(
    el: ET.Element,
    path_parts: List[str],
    is_root: bool,
    plan_map: Dict[str, str],
    strict_names: bool,
    seen_names: Dict[str, set],
    errors: List[str],
    warnings: List[str],
) -> Tuple[int, int]:
    """Đệ quy duyệt cây <testsuite> trong file XML TestLink."""
    sname = el.attrib.get("name", "")
    details = (el.findtext("details") or "").strip()
    cur_parts = path_parts + [sname]
    suite_path = " / ".join(cur_parts)
    suite_cnt = 1
    case_cnt = 0

    if len(sname) > 100:
        errors.append(f"XML suite '{suite_path}': tên quá 100 ký tự ({len(sname)})")
    if is_root:
        match_plan_name(sname, "", plan_map, errors, f"XML root '{sname}'")
    elif strict_names and UPPER_CODE_SUITE_RE.match(sname.strip()):
        errors.append(f"XML sub-suite '{suite_path}': tên còn dạng mã code thô '{sname}'")
    check_text_rules(f"XML suite '{suite_path}'", sname + " " + details, errors)

    for child in el:
        if child.tag == "testsuite":
            sc, cc = walk_xml_suite(child, cur_parts, False, plan_map, strict_names, seen_names, errors, warnings)
            suite_cnt += sc
            case_cnt += cc
        elif child.tag == "testcase":
            case_cnt += 1
            cname = child.attrib.get("name", "")
            ext_id = (child.findtext("externalid") or f"tc-{case_cnt}").strip()
            summary = child.findtext("summary") or ""
            pre = child.findtext("preconditions") or ""
            steps: List[Dict[str, Any]] = []
            steps_el = child.find("steps")
            if steps_el is not None:
                for st_el in steps_el.findall("step"):
                    steps.append(
                        {
                            "step_number": (st_el.findtext("step_number") or "").strip(),
                            "actions": st_el.findtext("actions") or "",
                            "expected_results": st_el.findtext("expectedresults") or "",
                        }
                    )
            check_case_obj(
                suite_path,
                ext_id,
                cname,
                summary,
                pre,
                steps,
                strict_names,
                seen_names,
                errors,
                warnings,
                require_html_blocks=True,
            )
    return suite_cnt, case_cnt


def lint_xml(path: Path, plan_map: Dict[str, str], strict_names: bool, errors: List[str], warnings: List[str]) -> Tuple[int, int]:
    """Kiểm tra 1 file XML TestLink."""
    tree = ET.parse(path)
    root = tree.getroot()
    if root.tag != "testsuite":
        errors.append(f"{path.name}: root tag phải là <testsuite>, thấy <{root.tag}>")
        return 0, 0
    seen_names: Dict[str, set] = {}
    return walk_xml_suite(root, [], True, plan_map, strict_names, seen_names, errors, warnings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm chuẩn TestLink XML và JSON payload.")
    parser.add_argument("--xml", action="append", default=[], help="Đường dẫn file XML TestLink")
    parser.add_argument("--json", action="append", default=[], help="Đường dẫn file JSON payload")
    parser.add_argument("--plan-map", help="File JSON ánh xạ mã suite -> tên chính xác trên Google Sheet Planning")
    parser.add_argument("--strict-names", action="store_true", help="Bắt buộc sạch tiền tố mã thừa & tên sub-suite không dùng mã code")
    args = parser.parse_args()

    if not args.xml and not args.json:
        parser.error("Cần truyền ít nhất một --xml hoặc --json")

    plan_map: Dict[str, str] = {}
    if args.plan_map:
        plan_map = json.loads(Path(args.plan_map).read_text(encoding="utf-8"))

    errors: List[str] = []
    warnings: List[str] = []
    total_suites = 0
    total_cases = 0

    for jpath in args.json:
        sc, cc = lint_json(Path(jpath), plan_map, args.strict_names, errors, warnings)
        total_suites += sc
        total_cases += cc
    for xpath in args.xml:
        sc, cc = lint_xml(Path(xpath), plan_map, args.strict_names, errors, warnings)
        total_suites += sc
        total_cases += cc

    print(f"TESTLINK LINT: suites={total_suites} | cases={total_cases} | errors={len(errors)} | warnings={len(warnings)}")
    for w in warnings[:20]:
        print(f"  [WARN] {w}")
    for e in errors[:50]:
        print(f"  [ERROR] {e}")
    if len(errors) > 50:
        print(f"  ... và {len(errors) - 50} lỗi nữa")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
