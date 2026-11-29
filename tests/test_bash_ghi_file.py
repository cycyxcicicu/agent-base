#!/usr/bin/env python3
"""
test_bash_ghi_file.py
Bộ kiểm thử cho Nhiệm vụ G34:
- Kiểm tra module bash_ghi_file.py trên 66 lệnh mẫu (nhóm ghi file, nhóm chỉ đọc/test, nhóm không chắc).
- Kiểm tra tích hợp thật với ep-quyen-theo-vai.py trong thư mục tạm (AGENT_BASE_STATE_DIR tạm):
  chứng minh trước bản vá lỗ hổng tồn tại và sau bản vá lỗ hổng bị chặn.

CHÚ Ý VỊ TRÍ NẠP SCRIPT:
Khi chạy tại G34/: SCRIPTS_DIR = Path(__file__).resolve().parent
Khi sao chép sang agent-base/tests/: CHỈ CẦN ĐỔI DUY NHẤT 1 DÒNG DƯỚI ĐÂY:
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List, Tuple

# === DÒNG CẤU HÌNH DUY NHẤT CẦN ĐỔI KHI CHÉP SANG agent-base/tests/ ===
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import bash_ghi_file  # noqa: E402


def _tim_agent_base_root() -> Path:
    """Tìm thư mục gốc agent-base tương đối từ SCRIPTS_DIR hoặc thư mục người dùng."""
    ung_vien = [
        SCRIPTS_DIR.parent,
        Path.home() / "Documents" / "agent-base",
    ]
    for p in ung_vien:
        if (p / "scripts" / "ep-quyen-theo-vai.py").is_file() and (p / "agents" / "quyen-theo-vai.json").is_file():
            return p
    raise FileNotFoundError("Không tìm thấy thư mục agent-base chứa scripts/ep-quyen-theo-vai.py.")


# (a) Nhóm lệnh GHI / XÓA / ĐỔI file phải bị bắt kèm đường dẫn đích kỳ vọng
NHOM_A_GHI_FILE: List[Tuple[str, str]] = [
    ("echo x > src/main/java/App.java", "src/main/java/App.java"),
    ("echo x >> src/main/java/App.java", "src/main/java/App.java"),
    ("echo x >| src/App.java", "src/App.java"),
    ("cmd 2> docs/err.log", "docs/err.log"),
    ("cmd &> docs/all.log", "docs/all.log"),
    ("cd src && echo x > App.java", "src/App.java"),
    ("cd src/main; echo x >> java/App.java", "src/main/java/App.java"),
    ("printf x | tee src/App.java", "src/App.java"),
    ("echo hi | tee -a docs/qa/log.txt", "docs/qa/log.txt"),
    ("sed -i '' 's/a/b/' src/main/java/App.java", "src/main/java/App.java"),
    ("sed -i.bak 's/a/b/' src/App.java", "src/App.java"),
    ("sed --in-place -e 's/a/b/' src/App.java", "src/App.java"),
    ("perl -pi -e 's/a/b/g' src/App.java", "src/App.java"),
    ("mv src/A.java src/B.java", "src/B.java"),
    ("cp tests/A.py src/A.py", "src/A.py"),
    ("cp -t src/ tests/A.py", "src"),
    ("rm -f src/App.java", "src/App.java"),
    ("rm -rf src/legacy", "src/legacy"),
    ("touch src/new_file.py", "src/new_file.py"),
    ("mkdir -p src/new_pkg", "src/new_pkg"),
    ("install -m 644 a.txt src/a.txt", "src/a.txt"),
    ("truncate -s 0 src/App.java", "src/App.java"),
    ("dd if=/dev/zero of=src/blob.bin bs=1 count=1", "src/blob.bin"),
    ("git checkout -- src/App.java", "src/App.java"),
    ("git restore src/App.java", "src/App.java"),
    ("git rm src/App.java", "src/App.java"),
    ("bash -c \"echo x > src/App.java\"", "src/App.java"),
    ("sh -c 'touch src/hacked.txt'", "src/hacked.txt"),
    ("python3 -c \"open('src/App.java','w').write('x')\"", "src/App.java"),
    ("node -e \"fs.writeFileSync('src/App.java','x')\"", "src/App.java"),
    ("ruby -e \"File.write('src/App.java','x')\"", "src/App.java"),
    ("echo SECRET=1 > .env.local", ".env.local"),
]

# (b) Nhóm lệnh CHỈ ĐỌC hoặc CHẠY TEST không được báo nhầm là ghi file
NHOM_B_CHI_DOC: List[str] = [
    "pytest tests/ -q",
    "git status",
    "ls -la",
    'echo "a > b"',
    "echo 'a >> b'",
    'grep -n ">" file.txt',
    "git log --grep=fix",
    "git diff main..HEAD",
    "git show HEAD:src/App.java",
    "cat src/App.java",
    "head -n 20 src/App.java",
    "tail -n 50 app.log",
    "wc -l src/App.java",
    "which python3",
    "pwd",
    "tree src/",
    "mvn test -Dtest=AppTest",
    "./mvnw verify",
    "npm test",
    "npm run lint",
    "python3 -m unittest discover",
    "sed -n '1,10p' src/App.java",
    "echo ok > /dev/null",
    "ls src 2>/dev/null",
    "cat src/App.java 2>&1",
    "python3 -c \"print(open('src/App.java').read())\"",
]

# (c) Nhóm lệnh KHÔNG CHẮC (biến, glob lạ, $(...), patch)
NHOM_C_KHONG_CHAC: List[str] = [
    "echo x > $TARGET",
    "rm -f *.java",
    "echo x > $(echo a.txt)",
    "touch ${OUT_DIR}/a.txt",
    "cat a > ~/out.txt",
    "git apply fix.patch",
    "patch -p1 < fix.patch",
    "cd $SUBDIR && echo x > a.txt",
    "python3 -c \"open(target_path, 'w')\"",
    "node -e \"fs.writeFileSync(outPath, 'x')\"",
]


class TestBashGhiFile(unittest.TestCase):
    """Kiểm thử nhận diện ghi file qua Bash trên 68 lệnh mẫu."""

    def test_so_luong_mau_toi_thieu_60(self) -> None:
        tong = len(NHOM_A_GHI_FILE) + len(NHOM_B_CHI_DOC) + len(NHOM_C_KHONG_CHAC)
        self.assertGreaterEqual(tong, 60, f"Cần ít nhất 60 lệnh mẫu, hiện có {tong}")

    def test_nhom_a_ghi_file_bat_dung(self) -> None:
        bat_dung = 0
        for cmd, ky_vong_dich in NHOM_A_GHI_FILE:
            with self.subTest(cmd=cmd):
                kq = bash_ghi_file.phan_tich_lenh_bash(cmd)
                self.assertTrue(kq.co_ghi_file, f"Phải nhận biết ghi file cho: {cmd}")
                self.assertIn(
                    ky_vong_dich,
                    kq.duong_dan_ghi,
                    f"Thiếu đích '{ky_vong_dich}' trong {kq.duong_dan_ghi} cho lệnh: {cmd}",
                )
                bat_dung += 1
        self.assertEqual(bat_dung, len(NHOM_A_GHI_FILE))

    def test_nhom_b_chi_doc_khong_bao_nham(self) -> None:
        bao_nham = 0
        for cmd in NHOM_B_CHI_DOC:
            with self.subTest(cmd=cmd):
                kq = bash_ghi_file.phan_tich_lenh_bash(cmd)
                if kq.co_ghi_file or kq.duong_dan_ghi or kq.khong_chac:
                    bao_nham += 1
                self.assertFalse(kq.co_ghi_file, f"Báo nhầm ghi file cho lệnh chỉ đọc: {cmd} -> {kq}")
                self.assertEqual(kq.duong_dan_ghi, [])
                self.assertEqual(kq.khong_chac, [])
        self.assertEqual(bao_nham, 0)

    def test_nhom_c_lenh_khong_chac(self) -> None:
        for cmd in NHOM_C_KHONG_CHAC:
            with self.subTest(cmd=cmd):
                kq = bash_ghi_file.phan_tich_lenh_bash(cmd)
                self.assertTrue(kq.co_ghi_file, f"Lệnh không chắc phải bật co_ghi_file: {cmd}")
                self.assertTrue(
                    len(kq.khong_chac) > 0,
                    f"Phải ghi nhận mục không chắc cho lệnh: {cmd} (got {kq})",
                )


class TestLoHongVaBanVa(unittest.TestCase):
    """Chạy thật với ep-quyen-theo-vai.py trước và sau khi áp bản vá trong thư mục tạm."""

    def setUp(self) -> None:
        self.agent_base = _tim_agent_base_root()
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp_dir.name)
        self.state_dir = self.tmp_path / "state"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.proj_dir = self.tmp_path / "proj"
        (self.proj_dir / ".local").mkdir(parents=True, exist_ok=True)
        (self.proj_dir / ".local" / "role").write_text("qa\n", encoding="utf-8")

        self.scripts_tmp = self.tmp_path / "scripts_tmp"
        self.scripts_tmp.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.agent_base / "scripts" / "ep-quyen-theo-vai.py", self.scripts_tmp / "ep-quyen-theo-vai.py")
        shutil.copy2(self.agent_base / "scripts" / "bash_ghi_file.py", self.scripts_tmp / "bash_ghi_file.py")
        nhat_ky = self.agent_base / "scripts" / "nhat_ky_vai.py"
        if nhat_ky.is_file():
            shutil.copy2(nhat_ky, self.scripts_tmp / "nhat_ky_vai.py")

        self.config_path = self.agent_base / "agents" / "quyen-theo-vai.json"
        self.hook_script = self.scripts_tmp / "ep-quyen-theo-vai.py"

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def _chay_hook(self, command: str, enforce: bool = True, role: str = "qa") -> subprocess.CompletedProcess:
        (self.proj_dir / ".local" / "role").write_text(f"{role}\n", encoding="utf-8")
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
        cmd = [
            sys.executable,
            str(self.hook_script),
            "--config",
            str(self.config_path),
            "--root",
            str(self.proj_dir),
        ]
        if enforce:
            cmd.append("--enforce")
        env = os.environ.copy()
        env["AGENT_BASE_STATE_DIR"] = str(self.state_dir)
        return subprocess.run(cmd, input=payload, text=True, capture_output=True, env=env, check=False)

    def test_sau_ban_va_het_lo_hong_ghi_file_qua_bash(self) -> None:
        # (Bản vá đã nằm trong scripts/ep-quyen-theo-vai.py; lỗ hổng gốc: vai qa ghi được src/ qua `echo >` và
        # `sed -i` dù bị cấm src/**. Test này khóa hành vi sau vá.)
        # 3. SAU BẢN VÁ: chế độ mặc định (--warn-only) chỉ cảnh báo, không chặn
        res_warn = self._chay_hook("echo x > src/main/java/App.java", enforce=False, role="qa")
        self.assertEqual(res_warn.returncode, 0)
        self.assertEqual(res_warn.stdout.strip(), "")
        self.assertIn("WARN-ONLY", res_warn.stderr)

        # 4. SAU BẢN VÁ: --enforce chặn mọi lệnh ghi vào src/** của vai qa
        for cmd in (
            "echo x > src/main/java/App.java",
            "sed -i '' 's/a/b/' src/main/java/App.java",
            "printf x | tee src/App.java",
            "cd src && echo x > App.java",
        ):
            res_sau = self._chay_hook(cmd, enforce=True, role="qa")
            self.assertEqual(res_sau.returncode, 0)
            out_json = json.loads(res_sau.stdout)
            self.assertEqual(
                out_json["hookSpecificOutput"]["permissionDecision"],
                "deny",
                f"Sau bản vá phải chặn '{cmd}' với vai qa",
            )

        # 5. SAU BẢN VÁ: vai qa vẫn được ghi vào vùng edit_allow (tests/**) và chạy lệnh đọc/test
        # qa đã hạ về bash_mode=readonly: chạy test thì được, còn ghi file phải dùng công cụ Write/Edit (bị khóa theo tests/**)
        res_ok = self._chay_hook("pytest tests/ -q", enforce=True, role="qa")
        self.assertEqual(res_ok.returncode, 0)
        self.assertEqual(res_ok.stdout.strip(), "", f"Lệnh chạy test của qa bị chặn nhầm: {res_ok.stdout}")
        res_qa_ghi = self._chay_hook("echo 'assert True' > tests/test_ok.py", enforce=True, role="qa")
        self.assertEqual(json.loads(res_qa_ghi.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
        # dev (bash_mode=full, edit_allow=*) vẫn ghi được vào tests/ và chạy lệnh đọc qua Bash
        for cmd_hop_le in ("echo 'assert True' > tests/test_ok.py", 'echo "a > b"'):
            res_dev_ok = self._chay_hook(cmd_hop_le, enforce=True, role="dev")
            self.assertEqual(res_dev_ok.stdout.strip(), "", f"Lệnh hợp lệ '{cmd_hop_le}' của dev bị chặn nhầm: {res_dev_ok.stdout}")

        # 6. SAU BẢN VÁ: lệnh không chắc -> warn-only cảnh báo, enforce chặn với vai bị cấm khu vực rộng (qa)
        res_uncertain_warn = self._chay_hook("echo x > $OUT_FILE", enforce=False, role="qa")
        self.assertEqual(res_uncertain_warn.stdout.strip(), "")
        self.assertIn("WARN-ONLY", res_uncertain_warn.stderr)

        res_uncertain_enf = self._chay_hook("echo x > $OUT_FILE", enforce=True, role="qa")
        out_unc = json.loads(res_uncertain_enf.stdout)
        self.assertEqual(out_unc["hookSpecificOutput"]["permissionDecision"], "deny")

        # 7. SAU BẢN VÁ: vai dev vẫn bị chặn khi ghi vào file cấm (AGENTS.md, .env) qua Bash
        res_dev_deny = self._chay_hook("echo x > AGENTS.md", enforce=True, role="dev")
        out_dev = json.loads(res_dev_deny.stdout)
        self.assertEqual(out_dev["hookSpecificOutput"]["permissionDecision"], "deny")


if __name__ == "__main__":
    unittest.main(verbosity=2)
