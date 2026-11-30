#!/usr/bin/env python3
"""tests/test_model_theo_tang.py

Ép model/effort theo tầng (model_tier) vào frontmatter subagent Claude Code:
build_claude (sync-adapters) và build_subagent_frontmatter (sinh-quyen) phải cho kết quả GIỐNG NHAU.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANG = json.loads((ROOT / "agents" / "model-theo-tang.json").read_text(encoding="utf-8"))


def _nap(ten: str, tep: str, argv: list[str]):
    spec = importlib.util.spec_from_file_location(ten, str(ROOT / "scripts" / tep))
    old = sys.argv
    try:
        sys.argv = [str(ROOT / "scripts" / tep), *argv]
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.argv = old
    return mod


sync_adapters = _nap("sync_adapters_mtt", "sync-adapters.py", ["--check"])
sinh_quyen = _nap("sinh_quyen_mtt", "sinh-quyen.py", [])


def _meta(**kw) -> dict:
    meta = {"name": "dev", "description": "Vai dev", "mode": "all", "bash": "full", "web": "deny",
            "edit_allow": ["*"], "model_tier": "standard"}
    meta.update(kw)
    return meta


def _dong_model(text: str) -> list[str]:
    return [x for x in text.splitlines() if x.startswith(("model:", "effort:"))]


class TestBuildClaude(unittest.TestCase):
    def test_tier_to_model_effort(self) -> None:
        for tier, want in BANG["claude"].items():
            out = sync_adapters.build_claude(_meta(model_tier=tier), "body", "agents/roles/dev.md")
            self.assertEqual(_dong_model(out), [f"model: {want['model']}", f"effort: {want['effort']}"], tier)
            self.assertNotIn("model: inherit", out)

    def test_no_tier_keeps_inherit(self) -> None:
        meta = _meta()
        meta.pop("model_tier")
        out = sync_adapters.build_claude(meta, "body", "agents/roles/dev.md")
        self.assertEqual(_dong_model(out), ["model: inherit"])

    def test_missing_table_keeps_inherit(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        old = sync_adapters.ROOT
        try:
            sync_adapters.ROOT = tmp
            out = sync_adapters.build_claude(_meta(), "body", "agents/roles/dev.md")
        finally:
            sync_adapters.ROOT = old
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(_dong_model(out), ["model: inherit"])


class TestHaiNoiGiongNhau(unittest.TestCase):
    def test_same_lines_for_every_tier(self) -> None:
        for tier in BANG["claude"]:
            a = _dong_model(sync_adapters.build_claude(_meta(model_tier=tier), "b", "x.md"))
            tmp = Path(tempfile.mkdtemp())
            try:
                (tmp / "agents" / "roles").mkdir(parents=True)
                shutil.copy(ROOT / "agents" / "model-theo-tang.json", tmp / "agents" / "model-theo-tang.json")
                (tmp / "agents" / "roles" / "dev.md").write_text(f"---\nname: dev\nmodel_tier: {tier}\n---\nx\n", encoding="utf-8")
                b = _dong_model(sinh_quyen.build_subagent_frontmatter("dev", {"tools": ["Read"]}, root=tmp))
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            self.assertEqual(a, b, tier)

    def test_sinh_quyen_without_role_file_inherit(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        try:
            out = sinh_quyen.build_subagent_frontmatter("dev", {"tools": ["Read"]}, root=tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(_dong_model(out), ["model: inherit"])


class TestFileSinhRaThat(unittest.TestCase):
    def test_every_claude_agent_follows_mapping(self) -> None:
        for md in sorted((ROOT / "agents" / "roles").glob("*.md")):
            head = md.read_text(encoding="utf-8").split("\n---", 1)[0]
            if "\nmode: primary" in head:
                continue
            tier = next(x.split(":", 1)[1].strip() for x in head.splitlines() if x.startswith("model_tier:"))
            gen = (ROOT / ".claude" / "agents" / md.name).read_text(encoding="utf-8")
            want = BANG["claude"][tier]
            self.assertEqual(_dong_model(gen), [f"model: {want['model']}", f"effort: {want['effort']}"], md.name)


class TestHookModel(unittest.TestCase):
    """kiem-giao-viec: cấm fable ở mọi chế độ, opus chỉ cảnh báo + ghi log."""

    def setUp(self) -> None:
        from tests.test_kiem_giao_viec import _Base
        self.b = _Base()
        self.b.setUp()

    def tearDown(self) -> None:
        self.b.tearDown()

    def goi(self, model, *extra: str, target: str = "dev"):
        from tests.test_kiem_giao_viec import agent
        p = agent("lead", target)
        if model is not None:
            p["tool_input"]["model"] = model
        return self.b.run_hook(p, *extra)

    def test_fable_denied_even_in_warn_mode(self) -> None:
        for mode in ((), ("--enforce",)):
            res = self.goi("fable", *mode)
            self.assertEqual(res.returncode, 2, mode)
            self.assertIn("model-bi-cam", res.stderr)
        rec = self.b.log()[-1]
        self.assertEqual(rec["quyet_dinh"], "deny")
        self.assertIn("model-bi-cam", rec["ly_do"])
        self.assertNotIn("NOI-DUNG-BI-MAT-1", json.dumps(self.b.log()))

    def test_fable_case_insensitive_and_substring(self) -> None:
        self.assertEqual(self.goi("Fable").returncode, 2)
        self.assertEqual(self.goi("claude-fable-5").returncode, 2)

    def test_opus_warns_and_logs_but_allows(self) -> None:
        res = self.goi("opus", "--enforce")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("card", res.stderr)
        rec = self.b.log()[-1]
        self.assertEqual((rec["quyet_dinh"], rec["ly_do"]), ("allow", "nang-opus"))

    def test_cheaper_or_absent_model_passes_silently(self) -> None:
        for model in ("sonnet", "haiku", None):
            res = self.goi(model, "--enforce")
            self.assertEqual(res.returncode, 0, model)
            self.assertEqual(res.stderr.strip(), "", model)
        self.assertTrue(all(r.get("ly_do", "") == "" for r in self.b.log()))


class TestCongKiemBangTang(unittest.TestCase):
    """chinh-sach-check kiểm agents/model-theo-tang.json (repo giả có đủ vai, md vai và frontmatter)."""

    def setUp(self) -> None:
        from tests.test_chinh_sach_check import _FakeRepo
        self.repo = _FakeRepo()
        self.repo.setUp()
        self.tmp = self.repo.tmp
        self.bang = json.loads(json.dumps(BANG))
        policy = json.loads((ROOT / "agents" / "quyen-theo-vai.json").read_text(encoding="utf-8"))
        (self.tmp / ".claude" / "agents").mkdir(parents=True)
        for name in policy["roles"]:
            tier = {"lead": "strong", "runner": "fast"}.get(name, "standard")
            (self.tmp / "agents" / "roles" / f"{name}.md").write_text(
                f"---\nname: {name}\nmodel_tier: {tier}\n---\nx\n", encoding="utf-8")
            if name != "lead":
                m = BANG["claude"][tier]
                (self.tmp / ".claude" / "agents" / f"{name}.md").write_text(
                    f"---\nname: {name}\nmodel: {m['model']}\neffort: {m['effort']}\n---\nx\n", encoding="utf-8")
        self.ghi()

    def tearDown(self) -> None:
        self.repo.tearDown()

    def ghi(self) -> None:
        (self.tmp / "agents" / "model-theo-tang.json").write_text(json.dumps(self.bang), encoding="utf-8")

    def chay(self):
        from tests.test_chinh_sach_check import _run
        return _run(self.tmp, "--skip-sync")

    def test_valid_passes(self) -> None:
        res = self.chay()
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_fable_anywhere_fails(self) -> None:
        self.bang["agy"]["fast"]["model"] = "fable-5"
        self.ghi()
        res = self.chay()
        self.assertEqual(res.returncode, 1)
        self.assertIn("fable", res.stdout)

    def test_missing_tier_fails(self) -> None:
        del self.bang["claude"]["fast"]
        self.ghi()
        res = self.chay()
        self.assertEqual(res.returncode, 1)
        self.assertIn("claude", res.stdout)
        del self.bang["agy"]["standard"]
        self.ghi()
        self.assertIn("agy", self.chay().stdout)

    def test_bad_alias_or_effort_fails(self) -> None:
        self.bang["claude"]["strong"]["model"] = "claude-sonnet-5-5"
        self.ghi()
        self.assertEqual(self.chay().returncode, 1)
        self.bang["claude"]["strong"]["model"] = "sonnet"
        self.bang["claude"]["strong"]["effort"] = "ultra"
        self.ghi()
        self.assertEqual(self.chay().returncode, 1)

    def test_role_without_valid_tier_fails(self) -> None:
        (self.tmp / "agents" / "roles" / "dev.md").write_text("---\nname: dev\nmodel_tier: cheap\n---\n", encoding="utf-8")
        res = self.chay()
        self.assertEqual(res.returncode, 1)
        self.assertIn("dev", res.stdout)

    def test_frontmatter_mismatch_fails(self) -> None:
        p = self.tmp / ".claude" / "agents" / "dev.md"
        p.write_text("---\nname: dev\nmodel: inherit\n---\nx\n", encoding="utf-8")
        res = self.chay()
        self.assertEqual(res.returncode, 1)
        self.assertIn("dev", res.stdout)

    def test_stale_date_is_warn_only(self) -> None:
        self.bang["ngay_kiem_tra"] = "2020-01-01"
        self.ghi()
        res = self.chay()
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("WARN", res.stdout)
        self.assertIn("ngay_kiem_tra", res.stdout)


if __name__ == "__main__":
    unittest.main()
