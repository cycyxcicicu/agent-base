#!/usr/bin/env python3
"""tests/test_chinh_sach_check.py

scripts/chinh-sach-check.py: cấu hình giả sai -> FAIL, đúng -> PASS; repo thật PASS (WARN cho roles/security.md).
"""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "chinh-sach-check.py"
POLICY = json.loads((ROOT / "agents" / "quyen-theo-vai.json").read_text(encoding="utf-8"))


def _run(root: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *extra], text=True,
                          capture_output=True, check=False)


class _FakeRepo(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "agents" / "roles").mkdir(parents=True)
        (self.tmp / "scripts").mkdir()
        for rel in POLICY["global_defaults"]["policy_protected_paths"]:
            p = self.tmp / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x", encoding="utf-8")
        # Hai file chính sách có nội dung thật (ghi sau để không bị placeholder đè).
        shutil.copy(ROOT / "agents" / "vung-tri-thuc.json", self.tmp / "agents" / "vung-tri-thuc.json")
        shutil.copy(ROOT / "agents" / "model-theo-tang.json", self.tmp / "agents" / "model-theo-tang.json")
        for name in ("ep-quyen-theo-vai.py", "nhat_ky_vai.py", "bash_ghi_file.py"):  # ep-quyen import hai module sau
            shutil.copy(ROOT / "scripts" / name, self.tmp / "scripts" / name)
        (self.tmp / "agents" / "executors").mkdir()
        shutil.copy(ROOT / "agents" / "executors" / "agy.md", self.tmp / "agents" / "executors" / "agy.md")
        self.write(copy.deepcopy(POLICY))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, policy: dict) -> None:
        (self.tmp / "agents" / "quyen-theo-vai.json").write_text(json.dumps(policy), encoding="utf-8")

    def check(self, mutate=None):
        pol = copy.deepcopy(POLICY)
        if mutate:
            mutate(pol)
        self.write(pol)
        return _run(self.tmp, "--skip-sync")


class TestFakeRepo(_FakeRepo):
    def test_valid_config_passes(self) -> None:
        res = self.check()
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("PASS", res.stdout)

    def test_missing_co_the_giao_fails(self) -> None:
        res = self.check(lambda p: p["roles"]["dev"].pop("co_the_giao"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("dev: thiếu hoặc sai kiểu `co_the_giao`", res.stdout)

    def test_missing_co_the_hoi_fails(self) -> None:
        res = self.check(lambda p: p["roles"]["qa"].pop("co_the_hoi"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("`co_the_hoi`", res.stdout)

    def test_unknown_target_fails(self) -> None:
        res = self.check(lambda p: p["roles"]["dev"].__setitem__("co_the_hoi", ["ghost"]))
        self.assertEqual(res.returncode, 1)
        self.assertIn("'ghost'", res.stdout)
        res = self.check(lambda p: p["roles"]["dev"].__setitem__("co_the_giao", ["ghost"]))
        self.assertEqual(res.returncode, 1)

    def test_star_only_valid_in_co_the_giao(self) -> None:
        self.assertEqual(self.check(lambda p: p["roles"]["dev"].__setitem__("co_the_giao", ["*"])).returncode, 0)
        self.assertEqual(self.check(lambda p: p["roles"]["dev"].__setitem__("co_the_hoi", ["*"])).returncode, 1)

    def test_wrong_role_count_fails(self) -> None:
        res = self.check(lambda p: p["roles"].pop("writer"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("cần 21", res.stdout)

    def test_agy_dich_hop_le_trong_co_the_giao_va_khong_tinh_vao_21_vai(self) -> None:
        res = self.check(lambda p: p["roles"]["dev"].__setitem__("co_the_giao", ["agy"]))
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertEqual(len(POLICY["roles"]), 21)
        self.assertIn("agy", POLICY["executors"])

    def test_agy_khong_con_trong_executors_thi_dich_agy_fail(self) -> None:
        res = self.check(lambda p: p.pop("executors"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("vai 'agy' không tồn tại", res.stdout)

    def test_executor_trung_ten_vai_fail(self) -> None:
        res = self.check(lambda p: p["executors"].__setitem__("dev", copy.deepcopy(p["executors"]["agy"])))
        self.assertEqual(res.returncode, 1)
        self.assertIn("trùng tên vai", res.stdout)

    def test_executor_agy_quyen_sai_fail(self) -> None:
        res = self.check(lambda p: p["executors"]["agy"]["bash_allow"].append("git status*"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("agy-giao.py", res.stdout)
        res = self.check(lambda p: p["executors"]["agy"].__setitem__("edit_allow", ["docs/**"]))
        self.assertEqual(res.returncode, 1)
        self.assertIn("edit_allow", res.stdout)
        res = self.check(lambda p: p["executors"]["agy"].__setitem__("web", "allow"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("web", res.stdout)

    def test_executor_thieu_dinh_nghia_fail(self) -> None:
        (self.tmp / "agents" / "executors" / "agy.md").unlink()
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1)
        self.assertIn("agents/executors/agy.md", res.stdout)

    def test_file_sinh_agy_lech_tang_fast_fail(self) -> None:
        d = self.tmp / ".claude" / "agents"
        d.mkdir(parents=True)
        (d / "agy.md").write_text("---\nname: agy\nmodel: opus\neffort: high\n---\nx\n", encoding="utf-8")
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1)
        self.assertIn(".claude/agents/agy.md", res.stdout)
        (d / "agy.md").write_text("---\nname: agy\nmodel: haiku\neffort: medium\n---\nx\n", encoding="utf-8")
        self.assertEqual(_run(self.tmp, "--skip-sync").returncode, 0)

    def test_id_agy_sai_mau_hoac_bi_cam_fail(self) -> None:
        tep = self.tmp / "agents" / "model-theo-tang.json"
        data = json.loads(tep.read_text(encoding="utf-8"))
        data["agy"]["fast"]["model"] = "llama-3"
        tep.write_text(json.dumps(data), encoding="utf-8")
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1)
        self.assertIn("model-theo-tang.agy.fast", res.stdout)
        data["agy"]["fast"]["model"] = "gemini-fable-low"
        tep.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(_run(self.tmp, "--skip-sync").returncode, 1)

    def test_web_rules(self) -> None:
        res = self.check(lambda p: p["roles"]["security"].__setitem__("web", "ask"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("security: web='ask'", res.stdout)
        res = self.check(lambda p: p["roles"]["dev"]["tools"].append("WebFetch"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("WebFetch", res.stdout)
        # researcher là ngoại lệ có chủ đích
        self.assertEqual(self.check(lambda p: p["roles"]["researcher"].__setitem__("web", "allow")).returncode, 0)

    def test_protected_must_be_in_dev_edit_deny(self) -> None:
        res = self.check(lambda p: p["roles"]["dev"]["edit_deny"].remove("CLAUDE.md"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("dev.edit_deny thiếu file chính sách 'CLAUDE.md'", res.stdout)

    def test_protected_must_equal_code_default(self) -> None:
        def add(p: dict) -> None:
            p["global_defaults"]["policy_protected_paths"].append("docs/x.md")
            p["roles"]["dev"]["edit_deny"].append("docs/x.md")
        (self.tmp / "docs").mkdir()
        (self.tmp / "docs" / "x.md").write_text("x", encoding="utf-8")
        res = self.check(add)
        self.assertEqual(res.returncode, 1)
        self.assertIn("lệch _DEFAULT_POLICY_PROTECTED", res.stdout)

    def test_agy_fallback_list_must_equal_code_default(self) -> None:
        hook = self.tmp / "scripts" / "chuyen-hook-theo-cong-cu.py"
        src = (ROOT / "scripts" / "chuyen-hook-theo-cong-cu.py").read_text(encoding="utf-8")
        hook.write_text(src, encoding="utf-8")
        self.assertEqual(_run(self.tmp, "--skip-sync").returncode, 0)
        hook.write_text(src.replace('    "scripts/kiem-giao-viec.py",\n)', ")", 1), encoding="utf-8")
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1)
        self.assertIn("_LOCK_FALLBACK_PATHS", res.stdout)

    def test_protected_file_must_exist(self) -> None:
        (self.tmp / "CODEX.md").unlink()
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1)
        self.assertIn("'CODEX.md' không tồn tại", res.stdout)

    def test_unknown_zone_fails(self) -> None:
        res = self.check(lambda p: p["roles"]["dev"]["vung_doc"].append("vung-ma"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("'vung-ma'", res.stdout)

    def test_roles_md_web_mismatch_is_warn_only(self) -> None:
        (self.tmp / "agents" / "roles" / "security.md").write_text("---\nname: security\nweb: ask\nmodel_tier: strong\n---\nx\n", encoding="utf-8")
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("WARN agents/roles/security.md ghi web: ask", res.stdout)

    def test_bad_policy_json_fails(self) -> None:
        (self.tmp / "agents" / "quyen-theo-vai.json").write_text("{bad", encoding="utf-8")
        self.assertEqual(_run(self.tmp, "--skip-sync").returncode, 1)

    def test_non_object_json_fails(self) -> None:
        for content in ("[]", "123", '"x"', "null"):
            (self.tmp / "agents" / "quyen-theo-vai.json").write_text(content, encoding="utf-8")
            res = _run(self.tmp, "--skip-sync")
            self.assertEqual(res.returncode, 1, content)
            self.assertIn("quyen-theo-vai.json", res.stdout)
        self.write(copy.deepcopy(POLICY))
        (self.tmp / "agents" / "vung-tri-thuc.json").write_text("[]", encoding="utf-8")
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1)
        self.assertIn("vung-tri-thuc.json", res.stdout)

    def test_hub_missing_policy_fails(self) -> None:
        (self.tmp / "agents" / "quyen-theo-vai.json").unlink()
        res = _run(self.tmp)  # còn scripts/ep-quyen-theo-vai.py => là hub
        self.assertEqual(res.returncode, 1)
        self.assertIn("thiếu agents/quyen-theo-vai.json", res.stdout)

    def test_hub_detected_by_agent_core_dir(self) -> None:
        (self.tmp / "agents" / "quyen-theo-vai.json").unlink()
        (self.tmp / "scripts" / "ep-quyen-theo-vai.py").unlink()
        (self.tmp / "agent_core").mkdir()
        self.assertEqual(_run(self.tmp).returncode, 1)

    def test_hub_missing_model_table_fails(self) -> None:
        (self.tmp / "agents" / "model-theo-tang.json").unlink()
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1, res.stdout)
        self.assertIn("model-theo-tang.json", res.stdout)

    def test_downstream_missing_model_table_does_not_fail(self) -> None:
        (self.tmp / "agents" / "model-theo-tang.json").unlink()
        (self.tmp / "scripts" / "ep-quyen-theo-vai.py").unlink()  # downstream: không còn dấu hiệu hub
        res = _run(self.tmp, "--skip-sync")
        self.assertNotIn("FAIL agents/model-theo-tang", res.stdout)
        self.assertIn("WARN không có agents/model-theo-tang.json", res.stdout)

    def test_model_table_group_not_dict_fails_without_crash(self) -> None:
        tep = self.tmp / "agents" / "model-theo-tang.json"
        data = json.loads(tep.read_text(encoding="utf-8"))
        data["claude"] = ["x"]
        data["claude_nang_opus"] = ["x"]
        tep.write_text(json.dumps(data), encoding="utf-8")
        res = _run(self.tmp, "--skip-sync")
        self.assertEqual(res.returncode, 1, res.stdout)
        self.assertNotIn("Traceback", res.stderr)
        self.assertIn("FAIL", res.stdout)

    def test_downstream_repo_without_policy_skips(self) -> None:
        shutil.rmtree(self.tmp / "agents")
        shutil.rmtree(self.tmp / "scripts")  # downstream: không có ep-quyen-theo-vai.py lẫn agent_core/
        res = _run(self.tmp)
        self.assertEqual(res.returncode, 0)
        self.assertIn("bỏ qua", res.stdout)


class TestRealRepo(unittest.TestCase):
    def test_real_repo_passes_with_warn_for_roles_md(self) -> None:
        res = _run(ROOT)
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("PASS", res.stdout)
        self.assertIn("WARN agents/roles/security.md ghi web: ask nhưng JSON là deny", res.stdout)

    def test_wired_into_verify_gate(self) -> None:
        text = (ROOT / "scripts" / "verify-gate.py").read_text(encoding="utf-8")
        self.assertIn('("chinh-sach-check", "chinh-sach-check.py")', text)


if __name__ == "__main__":
    unittest.main()
