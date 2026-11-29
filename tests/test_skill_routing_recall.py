#!/usr/bin/env python3
"""Kiểm thử sàng lọc skill mới, quản lý skill toàn cục và độ trúng định tuyến (Wave 1)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
COLD_HUB = Path("/Users/ducnvh/Documents/skill")


def _load_module(name: str, path: Path) -> Any:
    """Nạp động một script Python theo đường dẫn tuyệt đối."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _make_fake_skill(parent: Path, name: str) -> Path:
    """Tạo thư mục skill giả lập tối thiểu trong TemporaryDirectory."""
    sdir = parent / name
    sdir.mkdir(parents=True, exist_ok=True)
    (sdir / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Skill {name} test.\n---\n\n# {name}\n",
        encoding="utf-8",
    )
    return sdir


class TestSkillRoutingAndLifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.router = _load_module("skill_router", SCRIPTS_DIR / "skill-router.py")
        cls.global_mgr = _load_module(
            "quan_ly_skill_toan_cuc", SCRIPTS_DIR / "quan-ly-skill-toan-cuc.py"
        )
        cls.aliases = json.loads((ROOT / "agents" / "bi-danh-skill.json").read_text(encoding="utf-8"))

    def test_01_in_your_own_words_passes_check_skills_and_length(self) -> None:
        """Skill in-your-own-words dưới 200 dòng, có 3 chế độ và qua check-skills.py sạch."""
        skill_dir = ROOT / ".agents" / "skills" / "in-your-own-words"
        skill_md = skill_dir / "SKILL.md"
        self.assertTrue(skill_md.is_file(), "Thiếu .agents/skills/in-your-own-words/SKILL.md")
        content = skill_md.read_text(encoding="utf-8")
        lines = content.splitlines()
        self.assertLessEqual(len(lines), 200, f"SKILL.md vượt 200 dòng ({len(lines)})")
        for marker in ("Comprehension Check", "Human-First Synthesis", "Cite-or-Abstain"):
            self.assertIn(marker, content)

        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "check-skills.py"),
                "--path",
                str(skill_dir),
                "--registry",
                str(ROOT / "agents" / "knowledge" / "skills.md"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"check-skills.py failed:\n{proc.stdout}\n{proc.stderr}")
        self.assertIn("0 problem(s), 0 warning(s)", proc.stdout)

    def test_02_hot_core_skills_installed_and_registered(self) -> None:
        """7 skill Hot Core đã chép thật (không symlink) và đăng ký trong skills.md."""
        skills_reg = (ROOT / "agents" / "knowledge" / "skills.md").read_text(encoding="utf-8")
        expected = [
            "in-your-own-words",
            "database-migrations",
            "springboot-security",
            "docker-patterns",
            "simplify-codebase",
            "deep-research",
            "verification-loop",
            "archify-tuning",
        ]
        for name in expected:
            sdir = ROOT / ".agents" / "skills" / name
            self.assertTrue(sdir.is_dir(), f"Thiếu thư mục skill {name}")
            self.assertFalse(sdir.is_symlink(), f"{name} phải là bản copy thật, không phải symlink")
            self.assertTrue((sdir / "SKILL.md").is_file(), f"Thiếu SKILL.md trong {name}")
            self.assertRegex(skills_reg, rf"(?m)^\|\s*{name}\s*\|")

    def test_03_global_skill_manager_symlink_compact_and_restore(self) -> None:
        """quan-ly-skill-toan-cuc.py hỗ trợ --status, --compact --dry-run/--apply và --restore an toàn."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cold_dir = root / "cold-hub"
            for i in range(12):
                _make_fake_skill(cold_dir, f"cold-skill-{i}")

            hub_dir = root / "agent-base"
            hot_dir = hub_dir / ".agents" / "skills"
            for name in ("in-your-own-words", "database-migrations", "verification-loop"):
                _make_fake_skill(hot_dir, name)

            global_dir = root / "home" / ".agents" / "skills"
            global_dir.parent.mkdir(parents=True, exist_ok=True)
            global_dir.symlink_to(cold_dir)
            state_file = root / "state" / "global-skill-state.json"

            # 1. --status
            p_status = self._run_mgr(global_dir, hub_dir, state_file, ["--status", "--json"])
            self.assertEqual(p_status["kind"], "symlink")
            self.assertEqual(p_status["skill_count"], 12)

            # 2. --compact --dry-run không sửa đĩa
            p_dry = self._run_mgr(global_dir, hub_dir, state_file, ["--compact", "--dry-run", "--json"])
            self.assertFalse(p_dry["applied"])
            self.assertEqual(p_dry["hot_core_count"], 3)
            self.assertTrue(global_dir.is_symlink())
            self.assertFalse(state_file.exists())

            # 3. --compact --apply chỉ giữ 3 symlink Hot Core và lưu state
            p_apply = self._run_mgr(global_dir, hub_dir, state_file, ["--compact", "--apply", "--json"])
            self.assertTrue(p_apply["applied"])
            self.assertFalse(global_dir.is_symlink())
            self.assertEqual(p_apply["status_after"]["skill_count"], 3)
            saved = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertTrue(saved["compacted"])
            self.assertEqual(saved["original_target"], str(cold_dir))

            # 4. --restore khôi phục symlink gốc về cold_dir
            p_restore = self._run_mgr(global_dir, hub_dir, state_file, ["--restore", "--json"])
            self.assertTrue(global_dir.is_symlink())
            self.assertEqual(global_dir.resolve(), cold_dir.resolve())
            self.assertEqual(p_restore["status_after"]["skill_count"], 12)

    def test_04_global_skill_manager_real_directory_backup_and_restore(self) -> None:
        """Khi global_dir là thư mục thật, --compact --apply sao lưu và --restore hoàn nguyên đủ."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            global_dir = root / "global-skills"
            _make_fake_skill(global_dir, "custom-local-skill")
            hub_dir = root / "agent-base"
            _make_fake_skill(hub_dir / ".agents" / "skills", "in-your-own-words")
            state_file = root / "state" / "global-skill-state.json"

            self._run_mgr(global_dir, hub_dir, state_file, ["--compact", "--apply", "--json"])
            self.assertTrue((global_dir / "in-your-own-words").is_symlink())
            self.assertFalse((global_dir / "custom-local-skill").exists())

            self._run_mgr(global_dir, hub_dir, state_file, ["--restore", "--json"])
            self.assertTrue((global_dir / "custom-local-skill" / "SKILL.md").is_file())
            self.assertFalse((global_dir / "in-your-own-words").exists())

    def test_05_multi_group_routing_recall_at_least_90_percent(self) -> None:
        """Tỷ lệ định tuyến trúng đạt >= 90% trên >= 12 truy vấn đa nhóm (Hot + Cold Library)."""
        skills = self._discover_with_cold_fallback()
        queries: List[tuple[str, str]] = [
            ("tóm tắt hiểu bài toán bằng lời tự nhiên và kiểm chứng trích dẫn cite or abstain", "in-your-own-words"),
            ("đổi tên cột zero downtime expand contract khi database migration", "database-migrations"),
            ("bảo mật spring boot cấu hình jwt filter và phân quyền preauthorize", "springboot-security"),
            ("viết dockerfile multi stage và gỡ lỗi healthcheck docker compose", "docker-patterns"),
            ("tinh giản codebase bỏ độ phức tạp thừa và xóa mã chết", "simplify-codebase"),
            ("nghiên cứu chuyên sâu đa nguồn trên web bằng deep-research", "deep-research"),
            ("chạy vòng kiểm chứng 6 pha verification-loop trước khi tạo pr", "verification-loop"),
            ("tinh chỉnh bộ sinh sơ đồ archify tuning và chạy replay benchmark", "archify-tuning"),
            ("bật chế độ trả lời tiết kiệm token caveman để nói siêu ngắn", "caveman"),
            ("sinh thông điệp commit siêu gọn caveman dưới 50 ký tự", "caveman-commit"),
            ("tìm kiếm ký ức các phiên làm việc trước với claude-mem", "mem-search"),
            ("vẽ bản đồ luồng phát hiện trùng lặp hệ thống bằng pathfinder", "pathfinder"),
            ("thiết kế landing page đẹp tránh giao diện mẫu ai bằng taste-skill", "design-taste-frontend"),
            ("gỡ lỗi bằng điều hướng đồ thị mã nguồn debug-issue", "debug-issue"),
            ("khoan đã kiểm tra lại giả định có gì sai sai bằng wait-what", "wait-what"),
        ]
        self.assertGreaterEqual(len(queries), 12)

        hits = 0
        misses: List[str] = []
        for query, expected in queries:
            res = self.router.route_skills(
                query, skills, top_k=3, min_score=0.5, aliases=self.aliases
            )
            got = [item["name"] for _, item in res]
            if expected in got:
                hits += 1
            else:
                misses.append(f"'{query}' -> kỳ vọng '{expected}', thực tế {got}")

        recall = hits / len(queries)
        self.assertGreaterEqual(
            recall,
            0.90,
            f"Recall={recall:.1%} ({hits}/{len(queries)}) < 90%. Misses: {misses}",
        )

    def _run_mgr(
        self, global_dir: Path, hub_dir: Path, state_file: Path, extra_args: List[str]
    ) -> Dict[str, Any]:
        """Chạy scripts/quan-ly-skill-toan-cuc.py trong TemporaryDirectory và parse JSON."""
        cmd = [
            sys.executable,
            str(SCRIPTS_DIR / "quan-ly-skill-toan-cuc.py"),
            "--global-dir",
            str(global_dir),
            "--hub-dir",
            str(hub_dir),
            "--state-file",
            str(state_file),
            *extra_args,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"Command failed: {proc.stderr}\n{proc.stdout}")
        return json.loads(proc.stdout)

    def _discover_with_cold_fallback(self) -> List[Dict[str, Any]]:
        """Nạp skills từ repo và bổ sung thư mục Cold Hub hoặc metadata bí danh nếu đã thu gọn."""
        skills = self.router.discover_all_skills(ROOT)
        seen = {s["name"] for s in skills}
        if COLD_HUB.is_dir():
            for d in sorted(COLD_HUB.iterdir()):
                if d.is_dir() and not d.name.startswith("."):
                    meta = self.router.parse_skill_meta(d)
                    if meta and meta["name"] not in seen:
                        skills.append(meta)
                        seen.add(meta["name"])
        for name, info in self.aliases.items():
            if name not in seen and isinstance(info, dict):
                skills.append(
                    {
                        "name": name,
                        "path": f"cold/{name}",
                        "description": info.get("mo_ta_vi", ""),
                        "rules_checklist": [],
                        "raw_text": f"{name} {info.get('mo_ta_vi', '')}",
                    }
                )
                seen.add(name)
        return skills


if __name__ == "__main__":
    unittest.main()
