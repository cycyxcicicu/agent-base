#!/usr/bin/env python3
"""CLI đối soát suite/case live trên TestLink và tạo bảng ánh xạ khôi phục PASS.

Hai lệnh con:
  - check-suites: kiểm tra 100% suite trong plan-map đều tồn tại trên TestLink live.
  - reconcile: đối soát live cases với bundle theo Natural Key (parent_id, name),
               kiểm trùng external_id và tạo file mapping old_external_id -> new_id.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _unwrap_data(payload: Any) -> Any:
    if isinstance(payload, dict) and "data" in payload:
        return payload["data"]
    return payload


def _ext_num(ext_id: str) -> int:
    m = re.search(r"(\d+)$", ext_id or "")
    return int(m.group(1)) if m else 0


def _walk_bundle_cases(node: dict[str, Any]) -> list[dict[str, Any]]:
    cases = list(node.get("cases", []))
    for sub in node.get("sub_suites", []):
        cases.extend(_walk_bundle_cases(sub))
    return cases


def _parse_plan_names(raw: Any) -> list[str]:
    if isinstance(raw, dict):
        if "suites" in raw and isinstance(raw["suites"], list):
            return [str(x).strip() for x in raw["suites"]]
        return [str(v).strip() for v in raw.values()]
    if isinstance(raw, list):
        return [str(x).strip() for x in raw]
    raise ValueError("plan-map must be a JSON dict or list")


def _index_plan_snapshot(snapshot_path: Path | None) -> dict[str, dict[str, Any]]:
    if not snapshot_path:
        return {}
    raw = _unwrap_data(_load_json(snapshot_path))
    by_ext: dict[str, dict[str, Any]] = {}
    if isinstance(raw, dict):
        for rows in raw.values():
            if isinstance(rows, list):
                for row in rows:
                    ext = row.get("full_external_id")
                    if ext:
                        by_ext[str(ext)] = row
    elif isinstance(raw, list):
        for row in raw:
            ext = row.get("full_external_id")
            if ext:
                by_ext[str(ext)] = row
    return by_ext


def cmd_check_suites(args: argparse.Namespace) -> int:
    """Verify every Planning suite in --plan-map exists in live top-level TestLink suites."""
    live_rows = _unwrap_data(_load_json(Path(args.live_suites)))
    if not isinstance(live_rows, list):
        print("ERROR: live-suites JSON must resolve to a list", file=sys.stderr)
        return 1

    target_names = _parse_plan_names(_load_json(Path(args.plan_map)))
    live_by_name: dict[str, list[str]] = {}
    for row in live_rows:
        name = str(row.get("name", "")).strip()
        if name:
            live_by_name.setdefault(name, []).append(str(row.get("id", "")))

    missing: list[str] = []
    duplicates: list[str] = []
    for name in target_names:
        ids = live_by_name.get(name, [])
        if not ids:
            missing.append(name)
            print(f"  MISSING | {name}")
        elif len(ids) > 1:
            duplicates.append(name)
            print(f"  DUP_ROOT| ids={ids} | {name}")
        else:
            print(f"  FOUND   | suite_id={ids[0]:>5} | {name}")

    print(
        f"CHECK-SUITES: expected={len(target_names)} | found={len(target_names) - len(missing)} | missing={len(missing)} | dup_roots={len(duplicates)}"
    )
    return 0 if not missing and not duplicates else 1


def _load_extra_suites(
    extra_path: Path | None, snap_by_ext: dict[str, dict[str, Any]]
) -> dict[str, list[dict[str, Any]]]:
    if not extra_path:
        return {}
    raw = _load_json(extra_path)
    items = raw.get("suites", []) if isinstance(raw, dict) else raw
    result: dict[str, list[dict[str, Any]]] = {}
    for item in items:
        sname = str(item["suite_name"]).strip()
        cases_out: list[dict[str, Any]] = []
        for c in item.get("cases", []):
            old_ext = c.get("old_external_id") or c.get("testcase_external_id")
            snap = snap_by_ext.get(str(old_ext), {}) if old_ext else {}
            was_pass = (
                bool(c["was_pass"])
                if "was_pass" in c and c["was_pass"] is not None
                else snap.get("exec_status") == "p"
            )
            old_build = c.get("old_build_id")
            if old_build is None and snap:
                old_build = snap.get("exec_on_build") or None
            cases_out.append(
                {
                    "old_external_id": old_ext,
                    "name": c["name"],
                    "was_pass": was_pass,
                    "old_build_id": str(old_build) if old_build else None,
                }
            )
        result[sname] = cases_out
    return result


def cmd_reconcile(args: argparse.Namespace) -> int:
    """Reconcile live suites against expected bundle using Natural Key (parent_id, name)."""
    bundle = _load_json(Path(args.bundle))
    live_map_raw = _load_json(Path(args.live_map))
    live_entries = (
        live_map_raw.get("suites", [])
        if isinstance(live_map_raw, dict)
        else live_map_raw
    )
    snap_by_ext = _index_plan_snapshot(
        Path(args.plan_snapshot) if args.plan_snapshot else None
    )

    expected_by_name: dict[str, list[dict[str, Any]]] = {}
    for s in bundle.get("suites", []):
        expected_by_name[str(s["suite_name"]).strip()] = _walk_bundle_cases(s)

    extra_by_name = _load_extra_suites(
        Path(args.extra_suites) if args.extra_suites else None, snap_by_ext
    )
    expected_by_name.update(extra_by_name)

    suite_summaries: list[dict[str, Any]] = []
    all_mappings: list[dict[str, Any]] = []
    unmatched: list[dict[str, Any]] = []
    count_mismatches: list[str] = []

    for entry in live_entries:
        sid = str(entry["suite_id"])
        sname = str(entry["suite_name"]).strip()
        if "live_file" in entry and entry["live_file"]:
            live_cases = _unwrap_data(_load_json(Path(entry["live_file"])))
        else:
            live_cases = entry.get("cases", [])

        if sname not in expected_by_name:
            print(f"ERROR: Suite '{sname}' not found in bundle/extra-suites", file=sys.stderr)
            return 1
        exp_cases = expected_by_name[sname]

        sub_name_counts = Counter(
            (str(c.get("parent_id", "")), str(c.get("name", ""))) for c in live_cases
        )
        within_dups = {k: v for k, v in sub_name_counts.items() if v > 1}
        cross_name_counts = Counter(str(c.get("name", "")) for c in live_cases)
        cross_shared = sum(1 for v in cross_name_counts.values() if v > 1)
        ext_counts = Counter(str(c.get("external_id", "")) for c in live_cases)
        dup_exts = {k: v for k, v in ext_counts.items() if v > 1}

        exp_by_name: dict[str, list[dict[str, Any]]] = {}
        for ec in exp_cases:
            exp_by_name.setdefault(str(ec["name"]), []).append(ec)

        ext_nums: list[int] = []
        was_pass_count = 0
        old_build_ids: set[str] = set()

        live_sorted = sorted(live_cases, key=lambda x: _ext_num(str(x.get("external_id", ""))))
        for lc in live_sorted:
            ext_id = str(lc.get("external_id", ""))
            ext_nums.append(_ext_num(ext_id))
            cname = str(lc.get("name", ""))
            candidates = exp_by_name.get(cname, [])
            if not candidates:
                unmatched.append({"suite_id": sid, "external_id": ext_id, "name": cname})
                continue
            ec = candidates.pop(0)
            old_ext = ec.get("old_external_id")
            snap = snap_by_ext.get(str(old_ext), {}) if old_ext else {}
            wp = bool(ec.get("was_pass", False)) or (snap.get("exec_status") == "p")
            ob = ec.get("old_build_id") or (snap.get("exec_on_build") if snap else None)
            if wp:
                was_pass_count += 1
            if ob:
                old_build_ids.add(str(ob))

            all_mappings.append(
                {
                    "root_suite_id": sid,
                    "root_suite_name": sname,
                    "new_id": str(lc.get("id", "")),
                    "new_external_id": ext_id,
                    "new_parent_id": str(lc.get("parent_id", "")),
                    "name": cname,
                    "old_external_id": old_ext,
                    "was_pass": wp,
                    "old_build_id": str(ob) if ob else None,
                }
            )

        if len(live_cases) != len(exp_cases):
            count_mismatches.append(f"{sid} ({len(live_cases)}/{len(exp_cases)})")

        ext_prefix = "TC_ACC-"
        if live_sorted and "-" in str(live_sorted[0].get("external_id", "")):
            ext_prefix = str(live_sorted[0]["external_id"]).rsplit("-", 1)[0] + "-"

        suite_summaries.append(
            {
                "root_suite_id": sid,
                "suite_name": sname,
                "live_count": len(live_cases),
                "expected_count": len(exp_cases),
                "within_subsuite_dup_names": len(within_dups),
                "cross_subsuite_shared_names": cross_shared,
                "within_suite_dup_ext_ids": len(dup_exts),
                "min_external_id": f"{ext_prefix}{min(ext_nums)}" if ext_nums else None,
                "max_external_id": f"{ext_prefix}{max(ext_nums)}" if ext_nums else None,
                "was_pass_count": was_pass_count,
                "old_build_ids": sorted(old_build_ids),
            }
        )

    total_live = sum(s["live_count"] for s in suite_summaries)
    total_expected = sum(s["expected_count"] for s in suite_summaries)
    total_dups = sum(
        s["within_subsuite_dup_names"] + s["within_suite_dup_ext_ids"]
        for s in suite_summaries
    )
    total_pass = sum(s["was_pass_count"] for s in suite_summaries)

    output = {
        "project_id": args.project_id,
        "testplan_id": args.testplan_id,
        "total_suites": len(suite_summaries),
        "total_live_cases": total_live,
        "total_expected_cases": total_expected,
        "total_within_suite_dups": total_dups,
        "total_was_pass": total_pass,
        "unmatched_count": len(unmatched),
        "unmatched": unmatched,
        "suites": suite_summaries,
        "cases": all_mappings,
    }
    Path(args.out).write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"TOTAL_SUITES={len(suite_summaries)}")
    print(
        f"TOTAL_LIVE={total_live} | TOTAL_EXPECTED={total_expected} | DUPS={total_dups} | UNMATCHED={len(unmatched)} | TOTAL_PASS={total_pass}"
    )
    for s in suite_summaries:
        print(
            f"  {s['root_suite_id']:>5} | live={s['live_count']:>3}/{s['expected_count']:<3} | sub_dup={s['within_subsuite_dup_names']} | ext_dup={s['within_suite_dup_ext_ids']} | pass={s['was_pass_count']:>2} | builds={s['old_build_ids']} | {s['min_external_id']}..{s['max_external_id']} | {s['suite_name']}"
        )

    ok = (
        total_dups == 0
        and len(unmatched) == 0
        and not count_mismatches
        and total_live == total_expected
    )
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Kiểm tra đủ suite và đối soát TestLink live cases <-> bundle để lập bảng mapping khôi phục PASS."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser(
        "check-suites",
        help="Đối chiếu danh sách suite live với file plan-map.",
    )
    p_check.add_argument("--live-suites", required=True, help="JSON output của testlink_list_test_suites")
    p_check.add_argument("--plan-map", required=True, help="JSON dict/list chứa tên suite gốc từ Planning")
    p_check.set_defaults(func=cmd_check_suites)

    p_rec = sub.add_parser(
        "reconcile",
        help="Đối soát live cases với bundle theo (parent_id, name) và xuất *_mapping.json.",
    )
    p_rec.add_argument("--bundle", required=True, help="File JSON bundle chuẩn đã qua testlink-lint")
    p_rec.add_argument("--live-map", required=True, help="JSON list/dict trỏ tới cases/output live của từng suite")
    p_rec.add_argument("--extra-suites", help="JSON danh sách suite bổ sung ngoài bundle (nếu có)")
    p_rec.add_argument("--plan-snapshot", help="JSON output của testlink_list_plan_test_cases để tra was_pass/build")
    p_rec.add_argument("--project-id", type=int, default=17, help="TestLink project ID (mặc định: 17)")
    p_rec.add_argument("--testplan-id", type=int, default=40, help="TestLink test plan ID (mặc định: 40)")
    p_rec.add_argument("--out", required=True, help="Đường dẫn file *_mapping.json đầu ra")
    p_rec.set_defaults(func=cmd_reconcile)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
