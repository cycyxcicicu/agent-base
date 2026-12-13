#!/usr/bin/env python3
"""
test_chuyen_hook.py
Bộ kiểm thử tự động cho bộ chuyển đổi hook đa nền tảng chuyen-hook-theo-cong-cu.py.

Kiểm tra:
1. Nhận diện công cụ tự động (Claude Code, OpenAI Codex, Antigravity).
2. Chuẩn hóa payload của từng công cụ về chuẩn chung.
3. Cơ chế xác định vai trò (ưu tiên payload > file trạng thái > vai chỉ đọc mặc định).
4. Phản hồi của Antigravity (warn-only vs enforce, cấu trúc JSON).
5. Phản hồi của OpenAI Codex (warn-only exit 0 vs enforce exit 2 + stderr).
6. Sự kiện SubagentStart của Codex và khả năng duy trì vai cho PreToolUse kế tiếp.
7. Rào chắn vùng tri thức (đọc tài liệu ngoài vung_doc).

Tuân thủ: Không đường dẫn tuyệt đối, chú thích tiếng Việt, assert rõ ràng.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


# ==============================================================================
# HÀM TRỢ GIÚP NẠP MODULE ĐỘNG
# ==============================================================================

def _nap_module_chuyen_hook():
    """Nạp module chuyen-hook-theo-cong-cu.py theo đường dẫn tương đối."""
    script_dir = Path(__file__).resolve().parent.parent / "scripts"
    target_script = script_dir / "chuyen-hook-theo-cong-cu.py"
    if not target_script.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp {target_script}")
    spec = importlib.util.spec_from_file_location("chuyen_hook", target_script)
    if not spec or not spec.loader:
        raise ImportError("Không thể tạo spec nạp chuyen-hook-theo-cong-cu.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, target_script


class TestChuyenHookTheoCongCu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod, cls.script_path = _nap_module_chuyen_hook()
        # Tìm tệp chính sách từ G31
        current_dir = Path(__file__).resolve().parent
        candidates_quyen = [
            current_dir.parent / "agents" / "quyen-theo-vai.json",
            current_dir / "quyen-theo-vai.json",
            Path.cwd() / "ra-soat" / "de-xuat" / "G31" / "quyen-theo-vai.json",
        ]
        cls.quyen_path = None
        for p in candidates_quyen:
            if p.is_file():
                cls.quyen_path = p
                break
        if not cls.quyen_path:
            raise FileNotFoundError("Không tìm thấy quyen-theo-vai.json từ G31!")

        candidates_vung = [
            current_dir.parent / "agents" / "vung-tri-thuc.json",
            current_dir / "vung-tri-thuc.json",
            Path.cwd() / "ra-soat" / "de-xuat" / "G31" / "vung-tri-thuc.json",
        ]
        cls.vung_path = None
        for p in candidates_vung:
            if p.is_file():
                cls.vung_path = p
                break

    def setUp(self):
        # Tạo thư mục tạm cách ly cho mỗi test case
        self.test_dir = tempfile.mkdtemp(prefix="test_g32_")
        self.test_root = Path(self.test_dir)
        (self.test_root / ".local").mkdir(parents=True, exist_ok=True)
        (self.test_root / "src").mkdir(parents=True, exist_ok=True)
        (self.test_root / "doc").mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def _chay_cli(self, payload: dict, args_list: list[str]) -> tuple[int, str, str]:
        """Thực thi script qua CLI subprocess với dữ liệu stdin JSON."""
        cmd = [sys.executable, str(self.script_path), "--root", str(self.test_root)]
        if self.quyen_path:
            cmd.extend(["--config", str(self.quyen_path)])
        if self.vung_path:
            cmd.extend(["--vung", str(self.vung_path)])
        cmd.extend(args_list)

        proc = subprocess.run(
            cmd,
            input=json.dumps(payload, ensure_ascii=False),
            text=True,
            capture_output=True,
            cwd=str(self.test_root),
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()

    # --------------------------------------------------------------------------
    # 1. Kiểm tra nhận diện công cụ và chuẩn hóa payload
    # --------------------------------------------------------------------------

    def test_01_nhan_dien_cong_cu_tu_dong(self):
        """Tự động phân loại engine: antigravity, codex, claude."""
        payload_ag = {"toolCall": {"name": "run_command", "args": {"CommandLine": "ls"}}}
        self.assertEqual(self.mod.detect_tool_engine(payload_ag), "antigravity")

        payload_cx = {"session_id": "cx-01", "tool_name": "Bash", "tool_input": {"command": "ls"}}
        self.assertEqual(self.mod.detect_tool_engine(payload_cx), "codex")

        payload_cl = {"tool_name": "Bash", "tool_input": {"command": "ls"}}
        self.assertEqual(self.mod.detect_tool_engine(payload_cl), "claude")

    def test_02_chuan_hoa_payload_cac_cong_cu(self):
        """Chuẩn hóa toolCall của Antigravity và tool_name của Codex về chuẩn Claude."""
        # Antigravity run_command -> Bash
        payload_ag = {
            "toolCall": {"name": "run_command", "args": {"CommandLine": "git status"}},
            "hookEventName": "PreToolUse"
        }
        tool_name, tool_input, role, evt = self.mod.normalize_payload(payload_ag, "antigravity", self.test_root)
        self.assertEqual(tool_name, "Bash")
        self.assertEqual(tool_input.get("command"), "git status")

        # Antigravity edit_file -> Edit
        payload_ag_edit = {
            "toolCall": {"name": "edit_file", "args": {"Path": "src/App.tsx"}},
            "hookEventName": "PreToolUse"
        }
        tool_name, tool_input, role, evt = self.mod.normalize_payload(payload_ag_edit, "antigravity", self.test_root)
        self.assertEqual(tool_name, "Edit")
        self.assertEqual(tool_input.get("file_path"), "src/App.tsx")

        # Codex apply_patch -> Edit
        payload_cx = {
            "tool_name": "apply_patch",
            "tool_input": {"path": "src/main.py"}
        }
        tool_name, tool_input, role, evt = self.mod.normalize_payload(payload_cx, "codex", self.test_root)
        self.assertEqual(tool_name, "Edit")
        self.assertEqual(tool_input.get("file_path"), "src/main.py")

    # --------------------------------------------------------------------------
    # 2. Kiểm tra xác định vai và quyền ưu tiên
    # --------------------------------------------------------------------------

    def test_03_xac_dinh_vai_uu_tien(self):
        """Ưu tiên payload role > .local/role > unassigned default."""
        role_file = self.test_root / ".local" / "role"
        role_file.write_text("dev", encoding="utf-8")

        # Payload có role chỉ định -> payload thắng
        active = self.mod.resolve_active_role(self.test_root, explicit_role="reviewer", role_file_path=role_file)
        self.assertEqual(active, "reviewer")

        # Không có payload role -> đọc .local/role
        active = self.mod.resolve_active_role(self.test_root, explicit_role="", role_file_path=role_file)
        self.assertEqual(active, "dev")

        # Không có cả hai -> fallback readonly
        role_file.unlink()
        active = self.mod.resolve_active_role(self.test_root, explicit_role="", role_file_path=role_file)
        self.assertEqual(active, "readonly")

    # --------------------------------------------------------------------------
    # 3. Kiểm tra Antigravity (warn-only vs enforce, JSON output)
    # --------------------------------------------------------------------------

    def test_04_antigravity_warn_only_cho_phep(self):
        """Antigravity ở mặc định warn-only: xuất JSON allow, cảnh báo ra stderr khi vi phạm."""
        (self.test_root / ".local" / "role").write_text("reviewer", encoding="utf-8")
        payload = {
            "conversationId": "conv-test-01",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "edit_file",
                "args": {"Path": "src/main.py"}
            }
        }
        # Chạy mặc định (không truyền --enforce)
        code, out, err = self._chay_cli(payload, ["--engine", "antigravity"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data.get("decision"), "allow")
        self.assertIn("CẢNH BÁO QUYỀN VAI - WARN ONLY", err)

    def test_05_antigravity_enforce_chan_cung(self):
        """Antigravity khi bật --enforce: xuất JSON decision: deny và lý do chi tiết."""
        (self.test_root / ".local" / "role").write_text("reviewer", encoding="utf-8")
        payload = {
            "conversationId": "conv-test-02",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "edit_file",
                "args": {"Path": "src/main.py"}
            }
        }
        code, out, err = self._chay_cli(payload, ["--engine", "antigravity", "--enforce"])
        self.assertEqual(code, 0)  # Antigravity hook kết thúc mã 0 và trả JSON deny
        data = json.loads(out)
        self.assertEqual(data.get("decision"), "deny")
        self.assertIn("reviewer", data.get("reason", ""))
        self.assertIn("src/main.py", data.get("reason", ""))

    def test_06_antigravity_hop_le_cho_phep(self):
        """Antigravity vai dev sửa code hợp lệ: xuất allow, không có lỗi."""
        (self.test_root / ".local" / "role").write_text("dev", encoding="utf-8")
        payload = {
            "conversationId": "conv-test-03",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "write_file",
                "args": {"Path": "src/App.tsx", "Content": "const App = () => null;"}
            }
        }
        code, out, err = self._chay_cli(payload, ["--engine", "antigravity", "--enforce"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data.get("decision"), "allow")
        self.assertEqual(err, "")

    # --------------------------------------------------------------------------
    # 4. Kiểm tra OpenAI Codex (warn-only exit 0 vs enforce exit 2)
    # --------------------------------------------------------------------------

    def test_07_codex_warn_only_cho_qua(self):
        """Codex ở mặc định warn-only: thoát mã 0, cảnh báo ghi ra stderr."""
        (self.test_root / ".local" / "role").write_text("reviewer", encoding="utf-8")
        payload = {
            "session_id": "cx-sess-01",
            "turn_id": "turn-01",
            "hook_event_name": "PreToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"path": "src/main.py"}
        }
        code, out, err = self._chay_cli(payload, ["--engine", "codex"])
        self.assertEqual(code, 0)
        self.assertIn("CẢNH BÁO QUYỀN VAI - WARN ONLY", err)

    def test_08_codex_enforce_chan_exit_2(self):
        """Codex khi bật --enforce: thoát mã 2 và in lý do ra stderr."""
        (self.test_root / ".local" / "role").write_text("reviewer", encoding="utf-8")
        payload = {
            "session_id": "cx-sess-02",
            "turn_id": "turn-02",
            "hook_event_name": "PreToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"path": "src/main.py"}
        }
        code, out, err = self._chay_cli(payload, ["--engine", "codex", "--enforce"])
        self.assertEqual(code, 2)  # BẮT BUỘC exit 2 theo đặc tả Codex PreToolUse
        self.assertIn("TỪ CHỐI BỞI CHÍNH SÁCH QUYỀN THEO VAI", err)
        self.assertIn("reviewer", err)

    def test_09_codex_chan_lenh_bash_nguy_hiem(self):
        """Codex chặn lệnh bash cấm chung (rm -rf /*) cho mọi vai."""
        (self.test_root / ".local" / "role").write_text("dev", encoding="utf-8")
        payload = {
            "session_id": "cx-sess-03",
            "turn_id": "turn-03",
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "rm -rf /*"}
        }
        code, out, err = self._chay_cli(payload, ["--engine", "codex", "--enforce"])
        self.assertEqual(code, 2)
        self.assertIn("danh sách cấm chung", err)

    # --------------------------------------------------------------------------
    # 5. Kiểm tra sự kiện SubagentStart của Codex
    # --------------------------------------------------------------------------

    def test_10_codex_subagent_start_ghi_cache_vai(self):
        """Sự kiện SubagentStart cập nhật .local/role_codex_active và các tool call sau dùng đúng vai."""
        # 1. Ban đầu vai chính là lead
        (self.test_root / ".local" / "role").write_text("lead", encoding="utf-8")

        # 2. Nhận sự kiện SubagentStart với agent_type = "ba"
        payload_start = {
            "hook_event_name": "SubagentStart",
            "session_id": "cx-sub-sess",
            "agent_type": "ba",
            "agent_id": "subagent-ba-1"
        }
        code, out, err = self._chay_cli(payload_start, ["--engine", "codex"])
        self.assertEqual(code, 0)

        # Kiểm tra file cache đã sinh ra
        cache_file = self.test_root / ".local" / "role_codex_active"
        self.assertTrue(cache_file.is_file())
        self.assertEqual(cache_file.read_text(encoding="utf-8").strip(), "ba")

        # 3. Lời gọi tiếp theo từ subagent cố ghi file code src/service.ts
        payload_tool = {
            "session_id": "cx-sub-sess",
            "turn_id": "turn-sub-1",
            "hook_event_name": "PreToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"path": "src/service.ts"}
        }
        code, out, err = self._chay_cli(payload_tool, ["--engine", "codex", "--enforce"])
        # Phải bị chặn bởi vai 'ba' (không có quyền sửa code), dù phiên chính ban đầu là 'lead'
        self.assertEqual(code, 2)
        self.assertIn("ba", err)

    # --------------------------------------------------------------------------
    # 6. Kiểm tra rào chắn vùng tri thức (kiem-vung-tri-thuc)
    # --------------------------------------------------------------------------

    def test_11_rao_chan_vung_tri_thuc(self):
        """Vai ba cố đọc tệp tri thức an ninh bảo mật ngoài vùng vung_doc bị chặn."""
        (self.test_root / ".local" / "role").write_text("ba", encoding="utf-8")
        payload = {
            "conversationId": "conv-vung-01",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "read_file",
                "args": {"Path": "agents/knowledge/cso-security-framework.md"}
            }
        }
        code, out, err = self._chay_cli(payload, ["--engine", "antigravity", "--enforce"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data.get("decision"), "deny")
        self.assertIn("an-ninh-bao-mat", data.get("reason", ""))
        self.assertIn("security", data.get("reason", ""))

    def test_12_antigravity_enforce_lock_policy_blocks_bash_policy_write(self):
        """Chạy --mode enforce --lock-policy chặn dev ghi file chính sách qua Bash."""
        (self.test_root / ".local" / "role").write_text("dev", encoding="utf-8")
        payload = {
            "conversationId": "conv-lock-01",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "run_command",
                "args": {"CommandLine": "echo x >> CLAUDE.md"}
            }
        }
        code, out, err = self._chay_cli(payload, ["--engine", "antigravity", "--mode", "enforce", "--lock-policy"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data.get("decision"), "deny")
        self.assertIn("chính sách", data.get("reason", ""))

    def test_13_antigravity_call_mcp_tool_vung_tri_thuc(self):
        """Vai ba gọi call_mcp_tool truy vấn file ngoài vung_doc bị chặn; vùng chung được phép."""
        (self.test_root / ".local" / "role").write_text("ba", encoding="utf-8")
        denied_payload = {
            "conversationId": "conv-mcp-01",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "call_mcp_tool",
                "args": {
                    "ServerName": "xerj",
                    "ToolName": "xerj_search",
                    "Arguments": {"query": "agents/knowledge/cso-security-framework.md"},
                },
            },
        }
        code, out, _ = self._chay_cli(denied_payload, ["--engine", "antigravity", "--enforce"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data.get("decision"), "deny")
        self.assertIn("an-ninh-bao-mat", data.get("reason", ""))

        allowed_payload = {
            "conversationId": "conv-mcp-02",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "call_mcp_tool",
                "args": {
                    "ServerName": "xerj",
                    "ToolName": "xerj_def",
                    "Arguments": {"symbol": "OrderService", "prefix": "gdt"},
                },
            },
        }
        code_ok, out_ok, _ = self._chay_cli(allowed_payload, ["--engine", "antigravity", "--enforce"])
        self.assertEqual(code_ok, 0)
        self.assertEqual(json.loads(out_ok).get("decision"), "allow")

    def test_14_default_role_override_when_no_role_file(self):
        """Khi thiếu .local/role mà truyền --default-role lead thì áp dụng vai lead."""
        role_file = self.test_root / ".local" / "role"
        if role_file.exists():
            role_file.unlink()
        ok_payload = {
            "conversationId": "conv-def-01",
            "hookEventName": "PreToolUse",
            "toolCall": {"name": "write_file", "args": {"Path": "tasks/T-01.md", "Content": "# Task"}},
        }
        code_ok, out_ok, _ = self._chay_cli(
            ok_payload, ["--engine", "antigravity", "--enforce", "--default-role", "lead"]
        )
        self.assertEqual(code_ok, 0)
        self.assertEqual(json.loads(out_ok).get("decision"), "allow")

        deny_payload = {
            "conversationId": "conv-def-02",
            "hookEventName": "PreToolUse",
            "toolCall": {"name": "write_file", "args": {"Path": "src/app.py", "Content": "x = 1"}},
        }
        code_deny, out_deny, _ = self._chay_cli(
            deny_payload, ["--engine", "antigravity", "--enforce", "--default-role", "lead"]
        )
        self.assertEqual(code_deny, 0)
        data_deny = json.loads(out_deny)
        self.assertEqual(data_deny.get("decision"), "deny")
        self.assertIn("Vai 'lead'", data_deny.get("reason", ""))

    def test_15_additional_directories_allows_external_shared_dirs_and_blocks_others(self):
        """additional_directories cho phép dev ghi vào ../worktrees, ../agent-base, ../hoc-tap nhưng vẫn chặn vùng lạ."""
        parent = Path(tempfile.mkdtemp(prefix="test_add_dirs_"))
        try:
            proj = parent / "my-proj"
            (proj / ".local").mkdir(parents=True)
            (proj / ".local" / "role").write_text("dev", encoding="utf-8")
            (parent / "worktrees" / "wt-1" / "src").mkdir(parents=True)
            (parent / "agent-base").mkdir(parents=True)
            (parent / "hoc-tap").mkdir(parents=True)
            (parent / "forbidden").mkdir(parents=True)

            for allowed_path in (
                "../worktrees/wt-1/src/app.py",
                "../agent-base/docs/note.md",
                str((parent / "hoc-tap" / "nhat-ky-hoc-tap.md").resolve()),
            ):
                payload = {
                    "conversationId": "conv-ext-ok",
                    "hookEventName": "PreToolUse",
                    "toolCall": {"name": "write_file", "args": {"Path": allowed_path, "Content": "ok"}},
                }
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(self.script_path),
                        "--root",
                        str(proj),
                        "--config",
                        str(self.quyen_path),
                        "--engine",
                        "antigravity",
                        "--enforce",
                    ],
                    input=json.dumps(payload, ensure_ascii=False),
                    text=True,
                    capture_output=True,
                    cwd=str(proj),
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(json.loads(proc.stdout).get("decision"), "allow", allowed_path)

            for denied_path in ("../forbidden/bad.py", str((parent / "forbidden" / "bad.py").resolve())):
                payload = {
                    "conversationId": "conv-ext-deny",
                    "hookEventName": "PreToolUse",
                    "toolCall": {"name": "write_file", "args": {"Path": denied_path, "Content": "bad"}},
                }
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(self.script_path),
                        "--root",
                        str(proj),
                        "--config",
                        str(self.quyen_path),
                        "--engine",
                        "antigravity",
                        "--enforce",
                    ],
                    input=json.dumps(payload, ensure_ascii=False),
                    text=True,
                    capture_output=True,
                    cwd=str(proj),
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(json.loads(proc.stdout).get("decision"), "deny", denied_path)
        finally:
            shutil.rmtree(parent, ignore_errors=True)

    def test_16_git_dash_c_readonly_and_claude_scratchpad_allowed(self):
        """git -C đọc được phép cho runner/lead và scratchpad tạm /private/tmp/claude-* được phép cho dev."""
        for role in ("runner", "lead"):
            (self.test_root / ".local" / "role").write_text(role, encoding="utf-8")
            payload = {
                "conversationId": f"conv-git-c-{role}",
                "hookEventName": "PreToolUse",
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": "git -C ../worktrees/wt-1 status --short"},
                },
            }
            code, out, _ = self._chay_cli(payload, ["--engine", "antigravity", "--enforce"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out).get("decision"), "allow", role)

        (self.test_root / ".local" / "role").write_text("dev", encoding="utf-8")
        ok_scratch = {
            "conversationId": "conv-scratch-ok",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "write_file",
                "args": {"Path": "/private/tmp/claude-501/proj/scratchpad/probe.py", "Content": "x = 1"},
            },
        }
        code_ok, out_ok, _ = self._chay_cli(ok_scratch, ["--engine", "antigravity", "--enforce"])
        self.assertEqual(code_ok, 0)
        self.assertEqual(json.loads(out_ok).get("decision"), "allow")

        deny_tmp = {
            "conversationId": "conv-scratch-deny",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "write_file",
                "args": {"Path": "/private/tmp/other-dir/probe.py", "Content": "x = 1"},
            },
        }
        code_deny, out_deny, _ = self._chay_cli(deny_tmp, ["--engine", "antigravity", "--enforce"])
        self.assertEqual(code_deny, 0)
        self.assertEqual(json.loads(out_deny).get("decision"), "deny")


if __name__ == "__main__":
    unittest.main()
