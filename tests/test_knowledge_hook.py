"""Kiểm thử hook gợi ý tri thức: chỉ lên tiếng khi khớp rõ, im lặng với lời thường, không bao giờ làm hỏng phiên."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_hook(payload, env_extra=None):
    # Mã phiên của máy đang chạy test làm hook tưởng đã gợi ý rồi, nên phải bỏ.
    base = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
    env = dict(base, PYTHONIOENCODING="utf-8", **(env_extra or {}))
    stdin = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    return subprocess.run([sys.executable, "scripts/knowledge-hook.py"], cwd=ROOT, input=stdin, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", env=env)


class TestKnowledgeHook(unittest.TestCase):
    def test_topic_prompt_gets_suggestions(self):
        r = run_hook({"prompt": "tối ưu câu sql chậm và lỗi jpa n+1 trên postgres"})
        self.assertEqual(r.returncode, 0)
        self.assertIn("Gợi ý tri thức", r.stdout)
        self.assertIn("sql-postgresql-and-jpa-hibernate", r.stdout)
        self.assertLess(len(r.stdout), 1500)

    def test_ordinary_prompts_stay_silent(self):
        for p in ("xin chào bạn nhé hôm nay", "chạy lệnh git status giúp tôi", "sửa lỗi chính tả trong file này", "tiếp tục làm đi nhé"):
            r = run_hook({"prompt": p})
            self.assertEqual((r.returncode, r.stdout), (0, ""), p)

    def test_never_breaks_the_session(self):
        for bad in ("", "không phải json", "{}", json.dumps({"prompt": None})):
            r = run_hook(bad)
            self.assertEqual((r.returncode, r.stdout), (0, ""), bad)

    def test_can_be_disabled(self):
        r = run_hook({"prompt": "tối ưu câu sql chậm và lỗi jpa n+1 trên postgres"}, {"AGENT_BASE_NO_HOOK": "1"})
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_hook_is_enabled_with_the_expected_command(self):
        # Đổi quyết định 29/11/2026: người dùng yêu cầu bật đẩy tri thức. Khi bật, hook PHẢI đúng một lệnh, đúng script,
        # và hợp đồng "lời thường thì im lặng" (test_ordinary_prompts_stay_silent) vẫn giữ nguyên ở trên.
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        cac_lenh = [h["command"] for g in settings["hooks"]["UserPromptSubmit"] for h in g["hooks"]]
        self.assertEqual(len(cac_lenh), 1)
        self.assertIn("scripts/knowledge-hook.py", cac_lenh[0])
        self.assertNotIn("/Users/", cac_lenh[0])


if __name__ == "__main__":
    unittest.main()
