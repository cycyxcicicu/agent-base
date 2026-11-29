#!/usr/bin/env python3
"""tests/test_knowledge_push.py

Bộ kiểm thử đơn vị tự chứa (Self-contained unit test suite) cho hook đẩy tri thức & kỹ năng JIT.
Nạp script từ `Path(__file__).resolve().parent.parent / "scripts"` để chạy chuẩn trong `agent-base/tests/`.
Mọi test đều đặt `AGENT_BASE_STATE_DIR` vào thư mục tạm, không ghi vào `.local` thật.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
HOOK_SCRIPT = SCRIPTS_DIR / "knowledge-hook.py"

spec = importlib.util.spec_from_file_location("knowledge_hook", str(HOOK_SCRIPT))
hook_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook_mod)


def run_hook_cli(payload, root_dir, env_extra=None, args=None, state_file=None, log_file=None, state_dir=None):
    """Hàm bổ trợ chạy hook CLI qua subprocess, luôn cô lập state vào thư mục tạm."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if state_dir is not None:
        env["AGENT_BASE_STATE_DIR"] = str(state_dir)
    if env_extra:
        env.update(env_extra)

    if isinstance(payload, (dict, list)):
        stdin = json.dumps(payload, ensure_ascii=False)
    elif payload is None:
        stdin = ""
    else:
        stdin = str(payload)

    cmd = [sys.executable, str(HOOK_SCRIPT), "--root", str(root_dir)]
    if state_file:
        cmd.extend(["--state-file", str(state_file)])
    if log_file:
        cmd.extend(["--log-file", str(log_file)])
    if args:
        cmd.extend(args)

    return subprocess.run(
        cmd,
        cwd=str(root_dir),
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )


class TestKnowledgePush(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Khởi tạo kho giả lập tự chứa hoàn toàn trong thư mục tạm."""
        cls.mock_env = tempfile.TemporaryDirectory(prefix="agentbase_mock_")
        cls.root = Path(cls.mock_env.name)

        (cls.root / "agents" / "knowledge" / "ky-thuat").mkdir(parents=True, exist_ok=True)
        (cls.root / "agents" / "knowledge" / "quy-trinh").mkdir(parents=True, exist_ok=True)
        (cls.root / ".agents" / "skills" / "liquibase-gdt").mkdir(parents=True, exist_ok=True)
        (cls.root / ".agents" / "skills" / "ve-so-do-gdt").mkdir(parents=True, exist_ok=True)
        (cls.root / "scripts").mkdir(parents=True, exist_ok=True)
        (cls.root / ".local").mkdir(parents=True, exist_ok=True)

        manifest_data = {
            "schema_version": 1,
            "nodes": [
                {
                    "id": "Design:chuan-sql-va-loi",
                    "title": "Chuẩn SQL và xử lý lỗi DB",
                    "kind": "Design",
                    "content_ref": "agents/knowledge/ky-thuat/chuan-sql-va-loi.md",
                    "keywords": ["liquibase", "changeset", "migration", "sql", "bang"],
                    "summary": "Chuẩn đặt tên bảng và xử lý migration an toàn",
                },
                {
                    "id": "Design:quy-trinh-ve-so-do",
                    "title": "Quy trình vẽ sơ đồ bằng JSON",
                    "kind": "Design",
                    "content_ref": "agents/knowledge/quy-trinh/quy-trinh-ve-so-do.md",
                    "keywords": ["so-do", "drawio", "activity", "ve-so-do", "diagram", "so do"],
                    "summary": "Quy trình vẽ sơ đồ tự động hóa",
                },
                {
                    "id": "Requirement:bug-repro",
                    "title": "Tái hiện lỗi trước khi sửa",
                    "kind": "Requirement",
                    "content_ref": "agents/knowledge/quy-trinh/bug-repro.md",
                    "keywords": ["loi", "sua", "repro", "tai-hien", "file"],
                    "summary": "Luôn tái hiện lỗi trước khi sửa",
                },
            ],
        }
        (cls.root / "agents" / "knowledge" / "knowledge-manifest.json").write_text(
            json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        (cls.root / "agents" / "knowledge" / "ky-thuat" / "chuan-sql-va-loi.md").write_text(
            "# Chuẩn SQL và lỗi DB\n## Quy tắc đặt tên\nĐặt tên snake_case.\n## Migration\nAuthor ducnvh.\n",
            encoding="utf-8",
        )
        (cls.root / "agents" / "knowledge" / "quy-trinh" / "quy-trinh-ve-so-do.md").write_text(
            "# Quy trình vẽ sơ đồ\n## Bước 1: JSON spec\nViết file spec trước.\n## Bước 2: Sinh ảnh\nDùng python3 ve-so-do.py.\n",
            encoding="utf-8",
        )
        (cls.root / "agents" / "knowledge" / "quy-trinh" / "bug-repro.md").write_text(
            "# Tái hiện lỗi\n## Quy tắc\nTái hiện lỗi trước khi sửa.\n",
            encoding="utf-8",
        )

        (cls.root / ".agents" / "skills" / "liquibase-gdt" / "SKILL.md").write_text(
            "---\nname: liquibase-gdt\ndescription: Viết changeset Liquibase cho gdt-workspace\n---\n"
            "# liquibase-gdt\n## Quy tắc Liquibase\n- author='ducnvh'\n- Không sửa changeset cũ\n",
            encoding="utf-8",
        )
        (cls.root / ".agents" / "skills" / "ve-so-do-gdt" / "SKILL.md").write_text(
            "---\nname: ve-so-do-gdt\ndescription: Vẽ sơ đồ bằng JSON cho gdt-workspace\n---\n"
            "# ve-so-do-gdt\n## Quy tắc vẽ sơ đồ\n- JSON trước, drawio và PNG sau\n",
            encoding="utf-8",
        )

        skill_router_code = '''#!/usr/bin/env python3
import re
from pathlib import Path

def discover_all_skills(root):
    skills_dir = Path(root) / ".agents" / "skills"
    skills = []
    if not skills_dir.is_dir():
        return skills
    for p in skills_dir.iterdir():
        if p.is_dir() and (p / "SKILL.md").is_file():
            text = (p / "SKILL.md").read_text(encoding="utf-8")
            name = p.name
            desc = ""
            m_name = re.search(r"^name:\\s*(.+)$", text, re.M)
            if m_name:
                name = m_name.group(1).strip()
            m_desc = re.search(r"^description:\\s*(.+)$", text, re.M)
            if m_desc:
                desc = m_desc.group(1).strip()
            headings = re.findall(r"^##+\\s+(.+)$", text, re.M)
            skills.append({
                "name": name,
                "path": str(p / "SKILL.md"),
                "description": desc,
                "rules_checklist": headings[:3],
            })
    return skills

def route_skills(prompt, all_skills, top_k=2, min_score=0.5):
    prompt_lower = prompt.lower()
    scored = []
    for s in all_skills:
        name = s["name"]
        desc = s["description"].lower()
        score = 0.0
        if "liquibase" in prompt_lower and "liquibase" in name:
            score = 0.95
        elif ("sơ đồ" in prompt_lower or "so do" in prompt_lower or "drawio" in prompt_lower) and "ve-so-do" in name:
            score = 0.95
        elif any(w in desc for w in prompt_lower.split() if len(w) > 3):
            score = 0.6
        if score >= min_score:
            scored.append((score, s))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]
'''
        (cls.root / "scripts" / "skill-router.py").write_text(skill_router_code, encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.mock_env.cleanup()

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp_dir.name)
        self.state_dir = self.tmp_path / "state"
        self.state_file = self.state_dir / "test-session-state.json"
        self.log_file = self.state_dir / "test-knowledge-push.jsonl"
        self._old_state_env = os.environ.get("AGENT_BASE_STATE_DIR")
        os.environ["AGENT_BASE_STATE_DIR"] = str(self.state_dir)

    def tearDown(self):
        if self._old_state_env is None:
            os.environ.pop("AGENT_BASE_STATE_DIR", None)
        else:
            os.environ["AGENT_BASE_STATE_DIR"] = self._old_state_env
        self.tmp_dir.cleanup()

    def test_liquibase_returns_liquibase_gdt(self):
        """Câu hỏi về Liquibase phải ra skill liquibase-gdt và đường dẫn SKILL.md."""
        res = hook_mod.suggest(
            "viết changeset liquibase thêm cột mới vào bảng giao dịch",
            root=self.root,
            bypass_dedup=True,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        output = res["output"]
        # Từ 29/11/2026 lời nhắc KHÔNG hiện gợi ý skill (model tự chọn tốt hơn); skill vẫn nằm trong dữ liệu trả về.
        self.assertNotIn("Kỹ năng:", output)
        self.assertLess(len(output), 1500)

        skill_names = [s["name"] for s in res["skills"]]
        self.assertIn("liquibase-gdt", skill_names)

        r = run_hook_cli(
            {"prompt": "viết changeset liquibase thêm cột mới", "session_id": "test-lb-1"},
            root_dir=self.root,
            state_dir=self.state_dir,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        self.assertEqual(r.returncode, 0)
        self.assertIn("Tri thức:", r.stdout)
        self.assertNotIn("Kỹ năng:", r.stdout)

    def test_ve_so_do_returns_ve_so_do_gdt(self):
        """Câu hỏi về vẽ sơ đồ phải ra skill ve-so-do-gdt và tri thức vẽ sơ đồ."""
        res = hook_mod.suggest(
            "vẽ sơ đồ activity cho UC bằng drawio",
            root=self.root,
            bypass_dedup=True,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        output = res["output"]
        self.assertTrue(output, "Output không được rỗng (gợi ý tri thức vẽ sơ đồ vẫn phải hiện)")
        self.assertNotIn("Kỹ năng:", output)
        self.assertIn("ve-so-do-gdt", [s["name"] for s in res["skills"]])

        node_ids = [n["id"] for n in res["nodes"]]
        self.assertTrue(
            any("so-do" in nid or "quy-trinh-ve-so-do" in nid for nid in node_ids),
            f"Tri thức vẽ sơ đồ phải có trong danh sách: {node_ids}",
        )

        r = run_hook_cli(
            {"prompt": "vẽ sơ đồ activity cho UC bằng drawio", "session_id": "test-vsd-1"},
            root_dir=self.root,
            state_dir=self.state_dir,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        self.assertEqual(r.returncode, 0)
        self.assertIn("Tri thức:", r.stdout)
        self.assertNotIn("Kỹ năng:", r.stdout)

    def test_nonsense_prompts_return_empty(self):
        """Các câu hội thoại thông thường, lệnh CLI đơn giản, hoặc vô nghĩa phải IM LẶNG (output rỗng)."""
        nonsense_cases = [
            "xin chào bạn nhé hôm nay",
            "chạy lệnh git status giúp tôi",
            "sửa lỗi chính tả trong file này",
            "tiếp tục làm đi nhé",
            "nấu cơm cho bữa tối",
            "asdfghjkl zxcvbnm 123456",
            "ok cảm ơn bạn",
        ]
        for p in nonsense_cases:
            res = hook_mod.suggest(
                p,
                root=self.root,
                bypass_dedup=True,
                state_file=self.state_file,
                log_file=self.log_file,
            )
            self.assertEqual(
                res["output"],
                "",
                f"Prompt '{p}' phải im lặng tuyệt đối nhưng lại trả về: {res['output']}",
            )

            r = run_hook_cli(
                {"prompt": p},
                root_dir=self.root,
                state_dir=self.state_dir,
                state_file=self.state_file,
                log_file=self.log_file,
            )
            self.assertEqual(
                (r.returncode, r.stdout),
                (0, ""),
                f"Subprocess CLI cho prompt '{p}' phải exit 0 và stdout rỗng",
            )

    def test_ordinary_prompts_independent_of_state_and_order(self):
        """Bốn câu thường luôn im lặng kể cả khi đã có state/log từ các lượt đẩy trước."""
        # Đẩy một chủ đề có thật trước để tạo state và log
        run_hook_cli(
            {"prompt": "viết changeset liquibase thêm cột mới", "session_id": "order-sess"},
            root_dir=self.root,
            state_dir=self.state_dir,
        )
        for p in (
            "xin chào bạn nhé hôm nay",
            "chạy lệnh git status giúp tôi",
            "sửa lỗi chính tả trong file này",
            "tiếp tục làm đi nhé",
        ):
            r = run_hook_cli({"prompt": p}, root_dir=self.root, state_dir=self.state_dir)
            self.assertEqual((r.returncode, r.stdout), (0, ""), p)

    def test_state_dir_env_isolates_local(self):
        """Biến môi trường AGENT_BASE_STATE_DIR phải chuyển hướng state/log, không ghi vào root/.local."""
        custom_state = self.tmp_path / "custom_state_dir"
        r = run_hook_cli(
            {"prompt": "viết changeset liquibase thêm cột mới", "session_id": "env-test-1"},
            root_dir=self.root,
            state_dir=custom_state,
        )
        self.assertEqual(r.returncode, 0)
        self.assertTrue((custom_state / "knowledge-session-state.json").is_file())
        self.assertTrue((custom_state / "knowledge-push.jsonl").is_file())
        self.assertFalse((self.root / ".local" / "knowledge-session-state.json").exists())
        self.assertFalse((self.root / ".local" / "knowledge-push.jsonl").exists())

    def test_budget_within_limit(self):
        """Gói con trỏ không được vượt trần ngân sách 1.200 tokens và < 1.500 ký tự."""
        test_prompts = [
            "viết changeset liquibase thêm cột mới vào bảng giao dịch",
            "vẽ sơ đồ activity cho UC bằng drawio",
        ]
        for p in test_prompts:
            res = hook_mod.suggest(
                p,
                root=self.root,
                bypass_dedup=True,
                state_file=self.state_file,
                log_file=self.log_file,
            )
            tokens = res["tokens"]
            self.assertGreater(tokens, 0, f"Token của prompt '{p}' phải > 0")
            self.assertLessEqual(tokens, 1200)
            self.assertLess(len(res["output"]), 1500)

    def test_log_is_written(self):
        """Nhật ký phải được ghi nhận đúng chuẩn JSONL vào file chỉ định."""
        sess_id = "test-log-session"
        prompt = "viết changeset liquibase tạo bảng mới"
        hook_mod.suggest(
            prompt,
            root=self.root,
            session_id=sess_id,
            bypass_dedup=False,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        self.assertTrue(self.log_file.exists(), "File log phải được tạo")

        lines = self.log_file.read_text(encoding="utf-8").strip().splitlines()
        self.assertGreaterEqual(len(lines), 1, "Phải có ít nhất 1 dòng log")

        entry = json.loads(lines[-1])
        self.assertIn("ts", entry)
        self.assertEqual(entry["session_id"], sess_id)
        self.assertEqual(entry["q"], prompt[:200])
        self.assertIn("liquibase-gdt", entry["pushed_skills"])
        self.assertGreater(entry["tokens"], 0)

    def test_session_dedup_prevents_duplicate_push(self):
        """Trong cùng một phiên có session_id, nút hoặc skill đã đẩy không được đẩy lặp lại."""
        sess_id = "test-dedup-sess-1"
        prompt = "viết changeset liquibase thêm bảng"

        res1 = hook_mod.suggest(
            prompt,
            root=self.root,
            session_id=sess_id,
            bypass_dedup=False,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        self.assertTrue(res1["output"], "Lần 1 phải có output")
        self.assertIn("liquibase-gdt", [s["name"] for s in res1["skills"]])

        res2 = hook_mod.suggest(
            prompt,
            root=self.root,
            session_id=sess_id,
            bypass_dedup=False,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        self.assertEqual(res2["output"], "")

        res3 = hook_mod.suggest(
            "vẽ sơ đồ activity cho UC bằng drawio",
            root=self.root,
            session_id=sess_id,
            bypass_dedup=False,
            state_file=self.state_file,
            log_file=self.log_file,
        )
        self.assertTrue(res3["output"], "Chủ đề mới trong phiên phải được đẩy")
        self.assertIn("ve-so-do-gdt", [s["name"] for s in res3["skills"]])

    def test_resolve_task_requirements_public_api(self):
        """Hàm công khai resolve_task_requirements trả về (nodes, skills) mà không ghi state/log."""
        nodes, skills = hook_mod.resolve_task_requirements(
            "viết changeset liquibase thêm cột mới",
            root=self.root,
        )
        self.assertIn("liquibase-gdt", skills)
        self.assertIsInstance(nodes, list)
        self.assertFalse(self.state_file.exists())
        self.assertFalse(self.log_file.exists())

    def test_task_card_mode(self):
        """Chế độ --task-card tính 1 lần, ghim khối tự sinh vào card và không nhân đôi khi chạy lại."""
        card_file = self.tmp_path / "T-100-test.md"
        card_content = """---
id: T-100
title: Cấu hình Liquibase và tạo bảng giao dịch
status: todo
---

# T-100: Cấu hình Liquibase và tạo bảng giao dịch

## 1. Bản Chất Bài Toán & Lát Cắt Dọc
Cần viết changeset liquibase để bổ sung cột và bảng transaction.

## 2. Tiêu Chí Nghiệm Thu
- [ ] Chạy migration thành công.
"""
        card_file.write_text(card_content, encoding="utf-8")

        ok1 = hook_mod.update_task_card(card_file, root=self.root)
        self.assertTrue(ok1, "Cập nhật lần 1 phải thành công")
        c1 = card_file.read_text(encoding="utf-8")
        self.assertIn("## Gói tri thức và skill (tự sinh)", c1)
        self.assertIn("liquibase-gdt", c1)
        self.assertEqual(c1.count("## Gói tri thức và skill (tự sinh)"), 1)

        ok2 = hook_mod.update_task_card(card_file, root=self.root)
        self.assertTrue(ok2, "Cập nhật lần 2 phải thành công")
        c2 = card_file.read_text(encoding="utf-8")
        self.assertEqual(c2.count("## Gói tri thức và skill (tự sinh)"), 1)

    def test_disable_via_env(self):
        """Biến môi trường AGENT_BASE_NO_HOOK=1 phải tắt hook hoàn toàn."""
        r = run_hook_cli(
            {"prompt": "viết changeset liquibase thêm cột mới"},
            root_dir=self.root,
            state_dir=self.state_dir,
            env_extra={"AGENT_BASE_NO_HOOK": "1"},
            state_file=self.state_file,
            log_file=self.log_file,
        )
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_never_breaks_the_session(self):
        """Các payload lỗi, rỗng, không phải JSON không bao giờ làm hỏng phiên."""
        bad_payloads = ["", "không phải json", "{}", json.dumps({"prompt": None}), json.dumps({"other": 123})]
        for bad in bad_payloads:
            r = run_hook_cli(
                bad,
                root_dir=self.root,
                state_dir=self.state_dir,
                state_file=self.state_file,
                log_file=self.log_file,
            )
            self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
