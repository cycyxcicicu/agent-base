"""Test chấm điểm của tools/evals/do-goi-y.py và việc hook không gợi ý skill chưa cài."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _nap(ten, rel):
    spec = importlib.util.spec_from_file_location(ten, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestDoGoiY(unittest.TestCase):
    def test_cham_dem_dung_im_trung_lac(self):
        cau = [{"q": "a", "dung": []}, {"q": "b", "dung": ["x"]}]
        kq = _nap("do_goi_y", "tools/evals/do-goi-y.py").cham(cau, lambda q: ([], []) if q == "a" else (["y"], ["Design:x"]))
        self.assertEqual((kq["im_dung"], kq["trung"], kq["lac"], kq["tong_goi_y"]), (1, 1, 1, 2))

    def test_khong_goi_y_skill_chi_co_trong_kho_tai_ve(self):
        hook = _nap("knowledge_hook", "scripts/knowledge-hook.py")
        kq = hook.suggest("discover x402 paid services and agent identity via roundhouse catalog", root=ROOT, bypass_dedup=True)
        self.assertNotIn("roundhouse-x402", [s["name"] for s in kq["skills"]])

    def test_merge_tool_catalog_hub_va_du_an_con(self):
        hook = _nap("knowledge_hook", "scripts/knowledge-hook.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "agents").mkdir(parents=True)
            (proj / "agents" / "tool-catalog.json").write_text(
                json.dumps({
                    "tools": [
                        {
                            "id": "custom-sync",
                            "script": "scripts/custom-sync.py",
                            "command_template": "python3 scripts/custom-sync.py --run",
                            "intents": ["dong bo custom", "chay custom sync"],
                            "roles": ["dev"],
                        }
                    ]
                }),
                encoding="utf-8",
            )
            hub_tools = hook._match_cli_tools(ROOT, proj, "ve so do architecture diagram drawio", "architect")
            self.assertTrue(any(t["id"] == "ve-so-do" and "AGENT_BASE_DIR" in t["cmd"] for t in hub_tools))
            proj_tools = hook._match_cli_tools(ROOT, proj, "hay chay custom sync ngay", "dev")
            self.assertTrue(any(t["id"] == "custom-sync" and t["cmd"] == "python3 scripts/custom-sync.py --run" for t in proj_tools))


if __name__ == "__main__":
    unittest.main()
