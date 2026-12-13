import json
import re
import unittest
from pathlib import Path

try:
    import jsonschema
except ImportError:  # pragma: no cover - optional dependency
    jsonschema = None


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "agents" / "quyen-theo-vai.json"
SCHEMA_PATH = ROOT / "agents" / "quyen-theo-vai.schema.json"
ROLES_DIR = ROOT / "agents" / "roles"
ORCHESTRATION_RULE = ROOT / ".agents" / "rules" / "01-orchestration.md"


class TestRoleSkillMatrix(unittest.TestCase):
    """Kiểm tra đồng bộ ma trận vai trò - skill - đối tượng đọc và schema."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_schema_validates_quyen_theo_vai_json(self) -> None:
        if jsonschema is not None:
            jsonschema.validate(instance=self.policy, schema=self.schema)

        gd = self.policy["global_defaults"]
        gd_schema = self.schema["properties"]["global_defaults"]
        allowed_gd_keys = set(gd_schema["properties"].keys())
        self.assertTrue(set(gd.keys()).issubset(allowed_gd_keys), msg=f"Thừa khóa global_defaults: {set(gd.keys()) - allowed_gd_keys}")
        for req_key in gd_schema["required"]:
            self.assertIn(req_key, gd)

        trunk_paths = gd.get("trunk_paths", [])
        self.assertIsInstance(trunk_paths, list)
        for expected in ("AGENTS.md", "agents/**", "scripts/**", "**/migrations/**"):
            self.assertIn(expected, trunk_paths)

        fkm = gd.get("file_knowledge_map", [])
        self.assertGreaterEqual(len(fkm), 5)
        for entry in fkm:
            self.assertEqual(set(entry.keys()), {"globs", "knowledge_ids", "skills"})
            for field in ("globs", "knowledge_ids", "skills"):
                self.assertIsInstance(entry[field], list)
                self.assertGreater(len(entry[field]), 0)

        role_schema = self.schema["properties"]["roles"]["additionalProperties"]
        allowed_role_keys = set(role_schema["properties"].keys())
        for role_name, cfg in self.policy["roles"].items():
            extra = set(cfg.keys()) - allowed_role_keys
            self.assertEqual(extra, set(), msg=f"{role_name} có khóa ngoài schema: {extra}")
            for req_key in role_schema["required"]:
                self.assertIn(req_key, cfg, msg=f"{role_name} thiếu khóa bắt buộc {req_key}")

    def test_all_21_roles_have_required_skills_and_audience(self) -> None:
        roles = self.policy["roles"]
        role_files = {p.stem for p in ROLES_DIR.glob("*.md")}
        self.assertEqual(len(roles), 21)
        self.assertEqual(set(roles.keys()), role_files)

        valid_audiences = {"human", "agent", "mixed"}
        for role_name, cfg in roles.items():
            req = cfg.get("skills_bat_buoc")
            rec = cfg.get("skills_khuyen_nghi")
            aud = cfg.get("writing_audience")
            self.assertIsInstance(req, list, msg=f"{role_name}: skills_bat_buoc phải là list")
            self.assertGreater(len(req), 0, msg=f"{role_name}: skills_bat_buoc không được rỗng")
            self.assertIsInstance(rec, list, msg=f"{role_name}: skills_khuyen_nghi phải là list")
            self.assertIn(aud, valid_audiences, msg=f"{role_name}: writing_audience={aud!r} không hợp lệ")
            self.assertEqual(set(req) & set(rec), set(), msg=f"{role_name}: skill trùng giữa bắt buộc và khuyến nghị")

    def test_human_doc_roles_have_humanizer_and_quy_tac_chung(self) -> None:
        roles = self.policy["roles"]
        for role_name in ("writer", "ba", "product"):
            cfg = roles[role_name]
            self.assertEqual(cfg["writing_audience"], "human")
            self.assertIn("humanizer", cfg["skills_bat_buoc"])
            self.assertIn("in-your-own-words", cfg["skills_bat_buoc"])

        for role_name in ("writer", "ba", "product", "architect", "analyst", "researcher", "lead"):
            vung_doc = roles[role_name].get("vung_doc", [])
            self.assertIn("quy-tac-chung", vung_doc, msg=f"{role_name} thiếu quy-tac-chung trong vung_doc")

    def test_role_markdown_files_synced_with_json_and_clean(self) -> None:
        roles = self.policy["roles"]
        for role_name, cfg in roles.items():
            md_path = ROLES_DIR / f"{role_name}.md"
            text = md_path.read_text(encoding="utf-8")
            self.assertIn("## Kỹ năng & Cẩm nang áp dụng (Skills Applied)", text, msg=f"{role_name}.md thiếu mục Skills Applied")
            self.assertNotIn("755 skills", text, msg=f"{role_name}.md còn cụm cũ '755 skills'")
            for skill in cfg["skills_bat_buoc"] + cfg["skills_khuyen_nghi"]:
                self.assertIn(skill, text, msg=f"{role_name}.md thiếu skill {skill!r}")

        for role_name in ("writer", "ba", "product", "architect", "analyst", "researcher"):
            text = (ROLES_DIR / f"{role_name}.md").read_text(encoding="utf-8")
            for marker in ("in-your-own-words", "humanizer", "writing-for-agents"):
                self.assertIn(marker, text, msg=f"{role_name}.md phải phân tách văn phong và nhắc {marker!r}")

    def test_antigravity_orchestration_includes_required_skills(self) -> None:
        text = ORCHESTRATION_RULE.read_text(encoding="utf-8")
        self.assertIn("| Vai trò | EnableWriteTools | Phạm vi sửa (`edit_allow`) | Skills bắt buộc | Mô tả |", text)
        stripped = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S)
        self.assertLessEqual(len(stripped), 28000)

        core_roles = ("dev", "researcher", "runner", "reviewer", "security", "lead")
        for role_name in core_roles:
            req = ", ".join(self.policy["roles"][role_name]["skills_bat_buoc"])
            self.assertRegex(text, rf"\|\s*`{re.escape(role_name)}`\s*\|.*`{re.escape(req)}`")

        for extra_role in sorted(set(self.policy["roles"].keys()) - set(core_roles)):
            self.assertIn(f"`{extra_role}`", text)


if __name__ == "__main__":
    unittest.main()
