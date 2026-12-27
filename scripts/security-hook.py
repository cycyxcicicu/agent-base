#!/usr/bin/env python3
"""
scripts/security-hook.py
Claude Code PreToolUse Security Guard.

Chặn cứng:
1. Các lệnh shell vi phạm AGENTS.md (grep, rg, git grep, find mã nguồn).
2. Các lệnh git nguy hiểm hoặc mẹo lách luật (git\\t, git  , "git", command git,
   & git, g`it, $(git ...)) ở tầng token, tránh false-positive lên `git status` / `git -C ... log`.
Khi vi phạm: exit code 2 + stderr thông báo lỗi để Claude Code hủy bỏ tool call.
"""
import json
import os
import re
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from agent_core.workflow.diff_utils import matches as _glob_matches  # noqa: E402

PLAN_ALLOWED_GLOBS = (
    "doc/**",
    "docs/**",
    "tasks/**",
    "**/*.md",
    "**/*.spec.json",
    "**/*.drawio",
    "**/*.xml",
    "**/*.xlsx",
    "**/*.docx",
)
SCOPE_FILENAME = ".agentbase-scope.json"

BLOCKED_CODE_EXTS = (
    ".java", ".ts", ".tsx", ".js", ".jsx",
    ".py", ".go", ".rs", ".kt", ".swift",
    ".cs", ".php", ".c", ".cpp", ".h", ".vue",
)

# Danh sách hạ tầng bất biến chống Trust Handoff (CVE-2026-48124) và tự sửa luật
CRITICAL_IMMUTABLE_PATTERNS = (
    ".git/hooks",
    ".git/config",
    ".gitattributes",
    ".gitmodules",
    ".vscode",
    ".idea",
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    "CODEX.md",
    ".agents/rules",
    "HARD-RULES.json",
    "GLOSSARY.json",
    ".env",
    ".bashrc",
    ".zshrc",
    ".profile",
)

_WRAPPERS = {"sudo", "env", "command", "nohup", "time"}
_OBFUSCATING_WRAPPERS = {"command", "env"}

# Biến môi trường nguy hiểm có thể chiếm quyền thực thi gián tiếp (Hijacking)
DANGEROUS_ENV_VARS = {
    "GIT_EXTERNAL_DIFF", "GIT_SSH_COMMAND", "GIT_EDITOR", "GIT_PAGER", "GIT_EXEC_PATH",
    "LD_PRELOAD", "LD_LIBRARY_PATH", "DYLD_INSERT_LIBRARIES", "DYLD_LIBRARY_PATH",
    "NODE_OPTIONS", "PYTHONPATH", "RUBYOPT", "PERL5OPT",
}

_GIT_GLOBAL_VAL_FLAGS = {
    "-C", "-c", "--git-dir", "--work-tree", "--namespace",
    "--exec-path", "--super-prefix", "--config-env", "--list-cmds",
}

_DANGEROUS_GIT_C_PREFIXES = (
    "alias.", "core.hookspath", "core.sshcommand", "core.editor", "core.pager",
    "core.fsmonitor", "core.askpass", "credential.", "include.", "includeif.",
    "url.", "protocol.", "http.", "user.", "author.", "committer.",
    "commit.gpgsign", "gpg.", "diff.external", "sequence.editor", "pager.",
)

_HARD_DENIED_GIT_SUBCMDS = {
    "reset", "clean", "init", "clone", "filter-branch", "filter-repo",
    "update-ref", "gc", "prune", "replace", "sparse-checkout",
    "bisect", "maintenance",
}

_ALWAYS_ASK_GIT_SUBCMDS = {"add", "commit", "push"}
_MUTATING_GIT_SUBCMDS = {
    "pull", "merge", "rebase", "checkout", "switch", "restore",
    "cherry-pick", "revert", "rm", "mv", "apply", "am",
}
_PROTECTED_BRANCH_NAMES = {"main", "master", "develop"}


_INLINE_DANGER_RE = re.compile(
    r"(?:open\([^)]*['\"][wax+]|write_text|write_bytes|os\.(?:system|popen|remove|unlink|rmdir|rename|replace|environ)"
    r"|subprocess|shutil\.|fs\.(?:write|append|unlink|rm|mkdir|rename|copy)|child_process|process\.env"
    r"|(?:writeFile|appendFile|unlink|rm|mkdir|rename|copyFile)Sync\s*\("
    r"|File\.(?:write|open|delete|unlink|rename)|FileUtils\.|exec\s*\(|execSync|spawn\s*\(|system\s*\("
    r"|urllib\.request|http\.client|requests\.(?:post|put|delete)|\.ssh/|id_rsa)",
    re.I,
)
_SAFE_ENV_NAMES = frozenset({
    ".env.example", ".env.template", ".env.sample", ".env.dist", ".env.schema",
})


def _find_matching_paren(text: str, start: int) -> int:
    """Tìm vị trí đóng ngoặc `)` cho `$(` bắt đầu ở `start` (-1 nếu không khớp)."""
    depth, j, s_q, d_q, n = 1, start, False, False, len(text)
    while j < n and depth > 0:
        c = text[j]
        if c == "\\" and not s_q and j + 1 < n:
            j += 2
            continue
        s_q = (not s_q) if (c == "'" and not d_q) else s_q
        d_q = (not d_q) if (c == '"' and not s_q) else d_q
        if not s_q and not d_q and c in ("(", ")"):
            depth += 1 if c == "(" else -1
        j += 1
    return j if depth == 0 else -1


def _find_closing_backtick(text: str, start: int) -> int:
    """Tìm dấu backtick đóng tương ứng từ `start` (-1 nếu không có)."""
    j, n = start, len(text)
    while j < n:
        if text[j] == "\\" and j + 1 < n:
            j += 2
            continue
        if text[j] == "`":
            return j
        j += 1
    return -1


def _scan_subshell_step(text: str, i: int, in_single: bool, buf: list[str], out: list) -> int:
    """Thử tiêu thụ `$(...)` hoặc `` `...` `` tại vị trí i; trả về chỉ số mới hoặc -1."""
    if in_single:
        return -1
    if text.startswith("$(", i):
        end_p = _find_matching_paren(text, i + 2)
        if end_p == -1:
            return -1
        _scan_shell(text[i + 2:end_p - 1], True, out, False)
        buf.append(text[i:end_p])
        return end_p
    if text[i] == "`":
        end_b = _find_closing_backtick(text, i + 1)
        if end_b == -1:
            return -1
        _scan_shell(text[i + 1:end_b], True, out, False)
        buf.append(text[i:end_b + 1])
        return end_b + 1
    return -1


def _scan_shell(text: str, in_subshell: bool, out: list[tuple[str, bool, bool]], start_pipe: bool = False) -> None:
    """Tách chuỗi shell thành [(segment, in_subshell, after_pipe), ...] tôn trọng ngoặc và subshell."""
    buf: list[str] = []
    in_single = in_double = False
    after_pipe, i, n = start_pipe, 0, len(text)

    def _flush(next_pipe: bool) -> None:
        nonlocal after_pipe
        seg = "".join(buf).strip()
        buf.clear()
        if seg:
            out.append((seg, in_subshell, after_pipe))
        after_pipe = next_pipe

    while i < n:
        ch = text[i]
        if ch == "\\" and not in_single and i + 1 < n:
            buf.extend((ch, text[i + 1]))
            i += 2
            continue
        if ch in ("'", '"'):
            in_single = (not in_single) if (ch == "'" and not in_double) else in_single
            in_double = (not in_double) if (ch == '"' and not in_single) else in_double
            buf.append(ch)
            i += 1
            continue
        nxt = _scan_subshell_step(text, i, in_single, buf, out)
        if nxt != -1:
            i = nxt
            continue
        if not in_single and not in_double and _is_shell_sep(text, i):
            step, after_pipe = _consume_sep(text, i, buf, _flush)
            i += step
            continue
        buf.append(ch)
        i += 1
    _flush(False)


def _is_shell_sep(text: str, i: int) -> bool:
    """Kiểm tra vị trí i có phải toán tử tách lệnh không."""
    ch = text[i]
    if text.startswith(("&&", "||", "|&"), i) or ch in (";", "|", "\n", "\r"):
        return True
    return ch == "&" and (i == 0 or text[i - 1] not in "<>") and not text.startswith("&>", i)


def _consume_sep(text: str, i: int, buf: list[str], flush_fn) -> tuple[int, bool]:
    """Xử lý toán tử tách lệnh tại i, trả về (bước nhảy, next_after_pipe)."""
    if text.startswith(("&&", "||"), i):
        flush_fn(False)
        return 2, False
    if text.startswith("|&", i):
        flush_fn(True)
        return 2, True
    ch = text[i]
    if ch in (";", "\n", "\r"):
        flush_fn(False)
        return 1, False
    if ch == "|":
        flush_fn(True)
        return 1, True
    if "".join(buf).strip():
        flush_fn(False)
    buf.append(ch)
    return 1, False


def _extract_subshells_and_split(cmd: str) -> list[tuple[str, bool, bool]]:
    """Tách chuỗi shell thành [(segment, in_subshell, after_pipe), ...]."""
    out: list[tuple[str, bool, bool]] = []
    _scan_shell(cmd, False, out, False)
    return out


def _tokenize_segment(seg: str) -> list[tuple[str, str, str]]:
    """Trả về [(norm_word, raw_word, preceding_ws), ...]. Bỏ ngoặc nhưng giữ `raw_word` để nhận biết mẹo bọc."""
    tokens: list[tuple[str, str, str]] = []
    i = 0
    n = len(seg)
    while i < n:
        ws_start = i
        while i < n and seg[i] in " \t\r\n":
            i += 1
        ws = seg[ws_start:i]
        if i >= n:
            break
        raw_start = i
        norm_chars: list[str] = []
        in_single = False
        in_double = False
        while i < n:
            ch = seg[i]
            if not in_single and not in_double and ch in " \t\r\n":
                break
            if ch == "'" and not in_double:
                in_single = not in_single
                i += 1
                continue
            if ch == '"' and not in_single:
                in_double = not in_double
                i += 1
                continue
            if ch == "\\" and not in_single and not in_double and i + 1 < n and seg[i + 1] in ("'", '"', " "):
                norm_chars.append(seg[i + 1])
                i += 2
                continue
            norm_chars.append(ch)
            i += 1
        tokens.append(("".join(norm_chars), seg[raw_start:i], ws))
    return tokens


_PY_EXE_RE = re.compile(r"^(python(?:\d+(?:\.\d+)*)?|py)(?:\.exe)?$", re.I)
_ENV_ASSIGN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=.*$")


def _normalize_git_exe(word: str) -> str:
    """Chuẩn hóa tên thực thi git (bỏ dấu backtick PowerShell như g`it -> git)."""
    return os.path.basename(word.replace("`", "").replace("\\", "/")).lower()


def _inline_flag_payload(args: list[str], flags: tuple[str, ...]) -> tuple[bool, str]:
    """Trả về (has_inline_flag, code_text) cho lệnh inline (-c / -e / --eval)."""
    i = 0
    while i < len(args):
        tok = args[i]
        if tok in flags:
            return True, (args[i + 1] if i + 1 < len(args) else "")
        for fl in flags:
            if len(fl) == 2 and fl.startswith("-") and tok.startswith(fl) and len(tok) > 2:
                return True, tok[2:]
        i += 1
    return False, ""


def _is_inline_python_violation(tokens: list[tuple[str, str, str]], py_idx: int) -> tuple[bool, str]:
    """Chỉ chặn python/python3 -c khi có thao tác ghi/xóa/exec/env; cho qua inline chỉ đọc."""
    args = [t[0] for t in tokens[py_idx + 1:]]
    i = 0
    while i < len(args):
        tok = args[i]
        if tok == "-m" or (tok.startswith("-m") and not tok.startswith("--") and len(tok) > 2):
            return False, ""
        if tok in ("-W", "-X", "--check-hash-based-pycs"):
            i += 2
            continue
        if tok in ("-c", "--command") or (tok.startswith("-") and not tok.startswith("--") and "c" in tok[1:]):
            code = args[i + 1] if i + 1 < len(args) else ""
            if _INLINE_DANGER_RE.search(code):
                return True, (
                    "[SECURITY GATE - VI PHẠM AGENTS.md] Lệnh Python inline (`-c`) có thao tác ghi/exec/env bị chặn!\n"
                    "Hãy dùng `Edit`/`Write` hoặc script chính thức."
                )
            return False, ""
        if tok == "-" or tok.startswith("<<"):
            return True, (
                "[SECURITY GATE - VI PHẠM AGENTS.md] Chạy Python inline qua stdin/heredoc (`-` / `<<`) bị chặn cứng!\n"
                "Cấm vá code bằng heredoc Python; hãy dùng `Edit`/`Write` hoặc script chính thức."
            )
        if not tok.startswith("-"):
            return False, ""
        i += 1
    return False, ""


def _is_git_protected_ref(arg: str) -> bool:
    low = arg.lower()
    if low.startswith(":"):
        return True
    if any(low.startswith(p) for p in ("refs/heads/main", "refs/heads/master", "refs/heads/develop", "refs/heads/release/")):
        return True
    if ":" in low:
        rhs = low.split(":", 1)[1]
        if rhs in _PROTECTED_BRANCH_NAMES or rhs.startswith("release/"):
            return True
    return low in _PROTECTED_BRANCH_NAMES or low.startswith("release/")


def _is_git_write_or_hard_denied(
    tokens: list[tuple[str, str, str]], git_idx: int, in_subshell: bool, is_cmd_obfuscated: bool
) -> tuple[bool, str]:
    norms = [t[0] for t in tokens]
    all_after = norms[git_idx + 1:]

    # 1. Cấm --no-verify hoặc -c / --config-env cấu hình khóa nguy hiểm ở bất kỳ vị trí global/subcommand nào
    sub_idx = git_idx + 1
    has_ws_evasion_before_subcmd = False
    while sub_idx < len(tokens) and norms[sub_idx].startswith("-"):
        flag = norms[sub_idx]
        gap = tokens[sub_idx][2]
        if "\t" in gap or "  " in gap:
            has_ws_evasion_before_subcmd = True
        if flag == "-c" and sub_idx + 1 < len(tokens):
            cfg_key = norms[sub_idx + 1].split("=", 1)[0].lower()
            if any(cfg_key.startswith(p) for p in _DANGEROUS_GIT_C_PREFIXES):
                return True, f"[SECURITY GATE] Cờ 'git -c {cfg_key}' bị chặn cứng theo AGENTS.md."
            sub_idx += 2
            continue
        if flag.startswith("-c") and len(flag) > 2:
            cfg_key = flag[2:].split("=", 1)[0].lower()
            if any(cfg_key.startswith(p) for p in _DANGEROUS_GIT_C_PREFIXES):
                return True, f"[SECURITY GATE] Cờ 'git -c {cfg_key}' bị chặn cứng theo AGENTS.md."
            sub_idx += 1
            continue
        if flag == "--config-env" or flag.startswith("--config-env="):
            return True, "[SECURITY GATE] Cờ '--config-env' của git bị chặn cứng theo AGENTS.md."
        if flag in _GIT_GLOBAL_VAL_FLAGS:
            sub_idx += 2
            continue
        sub_idx += 1

    if sub_idx >= len(tokens):
        return False, ""

    if "\t" in tokens[sub_idx][2] or "  " in tokens[sub_idx][2]:
        has_ws_evasion_before_subcmd = True

    subcmd = norms[sub_idx].lower()
    args = norms[sub_idx + 1:]

    if subcmd == "grep":
        return True, (
            "[SECURITY GATE - VI PHẠM AGENTS.md] Lệnh 'git grep' bị chặn cứng!\n"
            "Quy tắc AGENTS.md nghiêm cấm quét mã nguồn bằng grep.\n"
            "-> BẮT BUỘC dùng MCP xerj_def, xerj_search (kèm prefix dự án) hoặc graphify."
        )

    if "--no-verify" in all_after:
        return True, "[SECURITY GATE] Cờ '--no-verify' bị chặn cứng theo AGENTS.md."

    if subcmd in _HARD_DENIED_GIT_SUBCMDS:
        return True, f"[SECURITY GATE] Lệnh 'git {subcmd}' bị chặn cứng theo AGENTS.md."

    args_low = [a.lower() for a in args]
    if subcmd == "config":
        read_modes = {"--get", "--get-all", "--get-regexp", "--get-urlmatch", "--list", "-l"}
        allowed_flags = read_modes | {"--name-only", "--null", "-z"}
        if any(a.startswith("-") and a not in allowed_flags for a in args_low):
            return True, "[SECURITY GATE] Cờ 'git config' không nằm trong danh sách chỉ đọc an toàn bị chặn cứng theo AGENTS.md."
        pos = [a for a in args if not a.startswith("-")]
        if pos and pos[0].lower() in ("set", "unset", "edit", "rename-section", "remove-section"):
            return True, "[SECURITY GATE] Thay đổi cấu hình 'git config' bị chặn cứng theo AGENTS.md."
        if not any(a in read_modes for a in args_low):
            return True, "[SECURITY GATE] Thay đổi cấu hình 'git config' bị chặn cứng theo AGENTS.md."
        if any(a in ("--list", "-l") for a in args_low) and pos:
            return True, "[SECURITY GATE] 'git config --list' không nhận tham số vị trí."
        if not any(a in ("--list", "-l") for a in args_low) and len(pos) != 1:
            return True, "[SECURITY GATE] Lệnh đọc 'git config --get*' chỉ nhận đúng 1 khóa."
    if subcmd == "reflog" and any(a in ("expire", "delete") for a in args_low):
        return True, "[SECURITY GATE] Lệnh 'git reflog expire/delete' bị chặn cứng."
    if subcmd == "notes" and any(a in ("add", "remove") for a in args_low):
        return True, "[SECURITY GATE] Lệnh 'git notes add/remove' bị chặn cứng."
    if subcmd == "submodule" and any(a in ("add", "update") for a in args_low):
        return True, "[SECURITY GATE] Lệnh 'git submodule add/update' bị chặn cứng."
    if subcmd == "branch" and ("-D" in args or "--delete" in args_low):
        return True, "[SECURITY GATE] Xóa nhánh bằng 'git branch -D/--delete' bị chặn cứng."
    if subcmd == "tag" and any(a in ("-d", "-f", "--force", "--delete") for a in args_low):
        return True, "[SECURITY GATE] Thao tác xóa/ép tag bị chặn cứng."
    if subcmd == "stash" and any(a in ("drop", "clear") for a in args_low):
        return True, "[SECURITY GATE] Lệnh 'git stash drop/clear' bị chặn cứng."
    if subcmd == "worktree" and any(a in ("prune", "lock", "unlock") for a in args_low):
        return True, "[SECURITY GATE] Lệnh 'git worktree prune/lock/unlock' bị chặn cứng."
    if subcmd == "remote" and any(a in ("add", "remove", "set-url", "rename") for a in args_low):
        return True, "[SECURITY GATE] Thay đổi remote git bị chặn cứng theo AGENTS.md."
    if subcmd == "checkout" and "-B" in args:
        return True, "[SECURITY GATE] Lệnh 'git checkout -B' bị chặn cứng."
    if subcmd == "switch" and "-C" in args:
        return True, "[SECURITY GATE] Lệnh 'git switch -C' bị chặn cứng."
    if subcmd == "add" and any(a in ("-A", "--all", ".", "-f", "--force") for a in args):
        return True, "[SECURITY GATE] 'git add -A / . / -f' bị chặn cứng; chỉ add từng đường dẫn cụ thể."
    if subcmd == "commit" and any(
        a in ("--amend", "-n", "--author", "--reset-author", "--no-gpg-sign") or a.startswith("--author=")
        for a in args_low
    ):
        return True, "[SECURITY GATE] Cờ sửa lịch sử / giả danh tính trên 'git commit' bị chặn cứng."
    if subcmd == "push":
        if any(
            a in ("--force", "-f", "--force-with-lease", "--delete", "-d", "--mirror", "--all", "--tags", "--prune")
            for a in args_low
        ):
            return True, "[SECURITY GATE] Lệnh 'git push' ép/xóa/hàng loạt bị chặn cứng."
        pos_args = [a for a in args if not a.startswith("-")]
        if any(_is_git_protected_ref(a) for a in pos_args):
            return True, "[SECURITY GATE] Push lên nhánh chung (main/master/develop/release/*) hoặc xóa ref bị chặn cứng."

    # Chặn các dạng lách luật (tab, 2 dấu cách, "git", command git, & git, g`it, $(git ...)) khi gọi lệnh ghi git
    evaded = is_cmd_obfuscated or has_ws_evasion_before_subcmd or in_subshell
    if not evaded:
        return False, ""

    is_mutating_combo = (
        subcmd in _ALWAYS_ASK_GIT_SUBCMDS
        or subcmd in _MUTATING_GIT_SUBCMDS
        or (subcmd == "stash" and any(a in ("push", "pop", "apply", "branch") for a in args_low))
        or (subcmd == "worktree" and any(a in ("add", "remove", "move") for a in args_low))
        or (subcmd == "branch" and not any(a in ("--list", "-l", "-a", "--all", "-v", "-vv", "--show-current", "-r", "--remotes") for a in args_low) and bool([a for a in args if not a.startswith("-")] or any(a in ("-d", "-m", "-M", "-c", "-C", "--move", "--copy") for a in args)))
        or (subcmd == "tag" and any(a in ("-a", "-m") or a.startswith("-m") for a in args_low))
    )
    if is_mutating_combo:
        return True, (
            f"[SECURITY GATE] Phát hiện dạng gọi lệnh ghi 'git {subcmd}' không chuẩn "
            "(tab/nhiều dấu cách/bọc ngoặc/wrapper/subshell) — bị chặn để tránh lách quy tắc kiểm soát."
        )

    return False, ""


def _check_string_level_threats(cmd: str) -> tuple[bool, str]:
    """Chặn các kỹ thuật polyglot/RCE/ghi hook ở tầng chuỗi trước khi tách token."""
    if re.search(r"\b(curl|wget)\b.*\|\s*(?:ba|z)?sh\b", cmd, re.I):
        return True, (
            "[SECURITY GATE] Chặn đứng hành vi tải script từ mạng rồi thực thi trực tiếp qua shell (`curl/wget | sh`).\n"
            "Mọi script phải được kiểm tra nguồn gốc và lưu thành file tĩnh có thể kiểm toán."
        )
    if re.search(r"\b(base64\s+-(?:d|-decode)|xxd\s+-r|openssl\s+enc\s+-d)\b.*\|\s*(?:ba|z)?sh\b", cmd, re.I):
        return True, (
            "[SECURITY GATE] Chặn đứng hành vi giải mã mã độc rồi pipe vào shell (`base64/xxd | sh`).\n"
            "Cấm obfuscation payload trong môi trường agent."
        )
    if re.search(r"(?:>|>>|tee\s+|cp\s+.*|mv\s+.*)\s*.*\.git/hooks", cmd, re.I):
        return True, (
            "[SECURITY GATE] Chặn đứng hành vi ghi đè file hook của Git (`.git/hooks/`).\n"
            "Phòng thủ lỗ hổng Trust Handoff (CVE-2026-48124) — ngăn ngừa chiếm quyền máy Host."
        )
    if re.search(r"\brm\s+(?:-(?:[a-zA-Z]*r[a-zA-Z]*f|[a-zA-Z]*f[a-zA-Z]*r)|-[a-zA-Z]*r\b\s+-[a-zA-Z]*f\b|-[a-zA-Z]*f\b\s+-[a-zA-Z]*r\b)\s+([/~*]|\$HOME|\.\.?/?)", cmd, re.I):
        return True, "[SECURITY GATE] Lệnh 'rm -rf' trên thư mục gốc/nhà/toàn bộ workspace bị chặn cứng theo Cổng rủi ro."
    return False, ""


def _unwrap_cmd_prefix(tokens: list[tuple[str, str, str]]) -> tuple[int, bool, bool, str]:
    """Bóc tách `&`, biến môi trường và wrapper (`env`, `command`, `sudo`, ...)."""
    idx = 1 if tokens[0][0] == "&" else 0
    has_ps_call_op = idx == 1
    used_obfuscating_wrapper = False
    while idx < len(tokens):
        raw_tok = tokens[idx][0]
        if _ENV_ASSIGN_RE.match(raw_tok):
            var_name = raw_tok.split("=", 1)[0].strip().upper()
            if var_name in DANGEROUS_ENV_VARS:
                return -1, False, False, (
                    f"[SECURITY GATE] Biến môi trường nguy hiểm '{var_name}' bị chặn cứng!\n"
                    "Ngăn ngừa kỹ thuật chiếm quyền thực thi gián tiếp (Environment Variable Hijacking)."
                )
            idx += 1
            continue
        base = os.path.basename(raw_tok.replace("\\", "/")).lower()
        if base not in _WRAPPERS:
            break
        used_obfuscating_wrapper = used_obfuscating_wrapper or (base in _OBFUSCATING_WRAPPERS)
        idx += 1
        while base == "env" and idx < len(tokens) and "=" in tokens[idx][0] and not tokens[idx][0].startswith("-"):
            idx += 1
    return idx, has_ps_call_op, used_obfuscating_wrapper, ""


def _is_safe_pipe_grep(after_tokens: list[str], after_pipe: bool) -> bool:
    """Cho phép `cmd | grep <pattern>` lọc stdout, chỉ chặn khi quét đệ quy hoặc trỏ file."""
    if not after_pipe:
        return False
    if any(t in ("-r", "-R", "--recursive") for t in after_tokens):
        return False
    val_flags = {"-e", "-f", "-m", "-A", "-B", "-C", "--max-count"}
    pos, skip_next = 0, False
    for tok in after_tokens:
        if skip_next:
            skip_next = False
            continue
        if tok in val_flags:
            skip_next = True
            continue
        if not tok.startswith("-"):
            pos += 1
    return pos <= 1


def _check_inline_lang_violation(first: str, after_tokens: list[str]) -> tuple[bool, str]:
    """Chặn inline node/perl/ruby khi có thao tác ghi/xóa/exec/env; cho qua script đọc vô hại."""
    specs = {
        "node": (("-e", "--eval", "-p", "--print"), "Node.js inline (`-e`/`--eval`)"),
        "nodejs": (("-e", "--eval", "-p", "--print"), "Node.js inline (`-e`/`--eval`)"),
        "perl": (("-e", "-E"), "Perl inline (`-e`)"),
        "ruby": (("-e",), "Ruby inline (`-e`)"),
    }
    if first not in specs:
        return False, ""
    flags, label = specs[first]
    has_flag, code = _inline_flag_payload(after_tokens, flags)
    if has_flag and _INLINE_DANGER_RE.search(code):
        return True, f"[SECURITY GATE - VI PHẠM AGENTS.md] Lệnh {label} có thao tác ghi/exec/env bị chặn cứng!"
    return False, ""


def _check_accounting_maven_guard(first: str, after_tokens: list[str], cwd: str | None = None) -> tuple[bool, str]:
    """G24 Top 1 & 2: trong accounting-service, cấm chạy mvn/mvnw test hoặc spotless:apply không lọc."""
    cwd_str = str(cwd or os.getcwd()).replace("\\", "/").lower()
    if "accounting-service" not in cwd_str or os.environ.get("CI") == "true":
        return False, ""
    if first not in ("mvn", "mvnw", "mvnw.cmd"):
        return False, ""
    joined = " ".join(after_tokens)
    if "test" in after_tokens and not any(t.startswith("-Dtest=") for t in after_tokens):
        return True, "[BLOCK] accounting-service cấm chạy test trần. Hãy truyền tham số lọc: ./mvnw test -Dtest=<TenTestClass>."
    if "spotless:apply" in joined and not any(t.startswith("-DspotlessFiles=") for t in after_tokens):
        return True, "[BLOCK] accounting-service cấm chạy spotless:apply toàn repo. Hãy truyền -DspotlessFiles=<path>."
    return False, ""


_SAFE_DOC_GREP_EXTS = (".md", ".txt", ".log")
# File cấu hình (json/yaml/xml...) hay chứa khoá nên không mở cho grep; tên gợi bí mật cũng chặn.
_SECRET_PATH_MARKERS = (".env", ".ssh", "secret", "credential", "password", "passwd")


_SAFE_DOC_GREP_SHORT_CHARS = frozenset("inHhlLcvwxoqsEFPbT")
_SAFE_DOC_RG_SHORT_CHARS = frozenset("inHhlLcvwxoqsFPb")
_SAFE_DOC_GREP_LONG_FLAGS = frozenset({
    "--ignore-case", "--line-number", "--with-filename", "--no-filename",
    "--count", "--invert-match", "--word-regexp", "--line-regexp",
    "--only-matching", "--extended-regexp", "--fixed-strings",
})


def _is_safe_single_doc_grep(first: str, after_tokens: list[str]) -> bool:
    """Cho phép grep/rg không đệ quy trên đúng 1 file tài liệu/log theo allowlist cờ an toàn."""
    used_e = False
    short_allow = _SAFE_DOC_RG_SHORT_CHARS if first == "rg" else _SAFE_DOC_GREP_SHORT_CHARS
    val_flags = {"-m", "-A", "-B", "-C", "--max-count"}
    pos, skip_next = [], False
    for tok in after_tokens:
        if skip_next:
            skip_next = False
            continue
        if tok == "-e":
            used_e = True
            skip_next = True
            continue
        if tok.startswith("--regexp="):
            used_e = True
            continue
        if tok in val_flags:
            skip_next = True
            continue
        if tok.startswith("--"):
            if tok not in _SAFE_DOC_GREP_LONG_FLAGS:
                return False
            continue
        if tok.startswith("-") and len(tok) > 1:
            short = tok[1:]
            if not all(c in short_allow for c in short):
                return False
            continue
        pos.append(tok)
    expected_pos = 1 if used_e else 2
    if len(pos) != expected_pos:
        return False
    target = pos[0] if used_e else pos[1]
    low = target.lower()
    if any(ch in target for ch in ("*", "?", "[", "{")) or any(m in low for m in _SECRET_PATH_MARKERS):
        return False
    return low.endswith(_SAFE_DOC_GREP_EXTS)


def _check_other_cmd_violation(
    first: str, seg: str, after_tokens: list[str], after_pipe: bool, cwd: str | None = None
) -> tuple[bool, str]:
    """Kiểm tra grep, find, sed -i, awk system, ln -s, maven filter và inline script."""
    b_mvn, m_mvn = _check_accounting_maven_guard(first, after_tokens, cwd=cwd)
    if b_mvn:
        return True, m_mvn
    if first in ("grep", "egrep", "fgrep", "rg") and not (
        _is_safe_pipe_grep(after_tokens, after_pipe) or _is_safe_single_doc_grep(first, after_tokens)
    ):
        return True, (
            f"[SECURITY GATE - VI PHẠM AGENTS.md] Lệnh '{first}' quét mã nguồn bị chặn cứng!\n"
            "-> BẮT BUỘC dùng MCP xerj_def, xerj_search (kèm prefix dự án) hoặc graphify (pipe lọc stdout vẫn được phép)."
        )
    if first == "find" and any(f"*{ext}" in seg for ext in BLOCKED_CODE_EXTS):
        return True, "[SECURITY GATE - VI PHẠM AGENTS.md] Lệnh 'find' quét file mã nguồn bị chặn! Dùng Glob hoặc XERJ."
    blocked, msg = _check_inline_lang_violation(first, after_tokens)
    if blocked:
        return True, msg
    if first == "sed" and any(t in ("-i", "-i''", "-i.bak") or t.startswith("-i") for t in after_tokens):
        return True, "[SECURITY GATE - VI PHẠM AGENTS.md] Lệnh 'sed -i' bị chặn cứng! Bắt buộc sửa code bằng Edit/Write."
    if first in ("awk", "gawk", "nawk") and "system(" in seg:
        return True, "[SECURITY GATE] Lệnh 'awk' gọi system() bị chặn cứng chống Command Injection!"
    if first == "ln" and any(t in ("-s", "-sf", "-fs") for t in after_tokens):
        for t in after_tokens:
            if (t.startswith(("/etc", "/var", "/root", "/Users")) or "~" in t or ".." in t) and any(
                k in t.lower() for k in (".ssh", "passwd", "shadow", "id_rsa", "config", ".bash", ".zsh")
            ):
                return True, f"[SECURITY GATE] Lệnh 'ln -s' trỏ tới file nhạy cảm '{t}' bị chặn cứng chống Symlink Escape!"
    return False, ""


def check_command_violation(cmd: str, cwd: str | None = None) -> tuple[bool, str]:
    """Kiểm tra vi phạm an ninh trong lệnh shell."""
    if not cmd or not cmd.strip():
        return False, ""
    blocked, msg = _check_string_level_threats(cmd)
    if blocked:
        return True, msg

    for seg, in_subshell, after_pipe in _extract_subshells_and_split(cmd):
        tokens = _tokenize_segment(seg)
        if not tokens:
            continue
        idx, has_ps, used_wrap, err = _unwrap_cmd_prefix(tokens)
        if err:
            return True, err
        if idx >= len(tokens):
            continue
        norm_cmd, raw_cmd, _ = tokens[idx]
        first = os.path.basename(norm_cmd.replace("\\", "/")).lower()
        if _PY_EXE_RE.match(first):
            b_py, m_py = _is_inline_python_violation(tokens, idx)
            if b_py:
                return True, m_py
        b_other, m_other = _check_other_cmd_violation(first, seg, [t[0] for t in tokens[idx + 1:]], after_pipe, cwd=cwd)
        if b_other:
            return True, m_other
        if _normalize_git_exe(norm_cmd) in ("git", "git.exe"):
            evaded = has_ps or used_wrap or any(ch in raw_cmd for ch in ('"', "'", "`", "/", "\\"))
            b_git, m_git = _is_git_write_or_hard_denied(tokens, idx, in_subshell, evaded)
            if b_git:
                return True, m_git
    return False, ""


def _find_scope_file(target: Path, cwd: str | None = None) -> Path | None:
    env_scope = os.environ.get("AGENTBASE_SCOPE_FILE", "").strip()
    if env_scope:
        p = Path(os.path.expanduser(env_scope)).resolve()
        return p if p.exists() else None
    seen: set[Path] = set()
    search_bases = [target.parent]
    if cwd:
        search_bases.append(Path(os.path.expanduser(cwd)).resolve())
    for base in search_bases:
        for cand_dir in (base, *list(base.parents[:6])):
            if cand_dir in seen:
                continue
            seen.add(cand_dir)
            cand = cand_dir / SCOPE_FILENAME
            if cand.exists():
                return cand
    return None


def _is_safe_env_file(target: Path, target_posix: str) -> bool:
    """Cho phép file mẫu .env.example/.env.template hoặc test fixtures."""
    name_low = target.name.lower()
    if name_low in _SAFE_ENV_NAMES:
        return True
    low = target_posix.lower()
    return "/fixtures/" in low or "/testdata/" in low


def _matches_immutable_pattern(target: Path, target_posix: str, pat: str) -> bool:
    """Khớp hạ tầng bất biến theo ranh giới tên/thư mục, tránh trùng chuỗi con .env.example."""
    if pat == ".env":
        if _is_safe_env_file(target, target_posix):
            return False
        return target.name == ".env" or target.name.startswith(".env.")
    wrapped = f"/{target_posix}/"
    return target.name == pat or f"/{pat}/" in wrapped or target_posix.endswith(f"/{pat}")


def _check_implement_scope(cfg: dict, target: Path, rel: str, inside_root: bool, scope_root: Path) -> tuple[bool, str]:
    """Kiểm tra phạm vi ghi ở pha implement theo .agentbase-scope.json."""
    card_path = str(cfg.get("card_path") or "").strip()
    if inside_root and card_path and rel == re.sub(r"^(?:\./)+", "", card_path):
        return False, ""
    if _glob_matches(rel, ("doc/notes/inbox/**", "docs/notes/inbox/**")) or "/notes/inbox/" in target.as_posix():
        return False, ""
    scope_deny = [str(x) for x in (cfg.get("scope_deny") or []) if str(x).strip()]
    scope_edit = [str(x) for x in (cfg.get("scope_edit") or []) if str(x).strip()]
    if not inside_root:
        return True, (
            f"[SCOPE LOCK] File '{target}' nằm ngoài thư mục worktree/dự án đang khóa ({scope_root}).\n"
            "-> Chỉ sửa trong phạm vi `scope_edit` của Task Card hoặc gỡ khóa bằng `task-gate.py clear-scope`."
        )
    if scope_deny and _glob_matches(rel, scope_deny):
        return True, f"[SCOPE LOCK] File '{rel}' nằm trong danh sách cấm `scope_deny` của Task Card."
    if scope_edit and not _glob_matches(rel, scope_edit):
        return True, (
            f"[SCOPE LOCK] File '{rel}' nằm ngoài `scope_edit` của Task Card ({', '.join(scope_edit[:5])}).\n"
            "-> Ghi đề xuất mở rộng vào card thay vì tự ý sửa file ngoài phạm vi."
        )
    return False, ""


def _load_scope_cfg(scope_file: Path) -> tuple[dict | None, str]:
    """Đọc file .agentbase-scope.json theo nguyên tắc fail-closed."""
    try:
        cfg = json.loads(scope_file.read_text(encoding="utf-8"))
        if not isinstance(cfg, dict):
            raise ValueError("scope config must be a JSON object")
        return cfg, ""
    except Exception as exc:
        return None, f"[SCOPE LOCK] File {scope_file} bị lỗi định dạng ({exc}) — chặn sửa file theo nguyên tắc fail-closed."


def check_file_edit_violation(file_path: str, cwd: str | None = None) -> tuple[bool, str]:
    """Kiểm tra khóa phạm vi Edit/Write (.agentbase-scope.json) & hạ tầng bất biến."""
    if not file_path or not file_path.strip():
        return False, ""
    base_dir = Path(os.path.expanduser(cwd)).resolve() if cwd else Path.cwd().resolve()
    raw_target = Path(os.path.expanduser(file_path))
    target = raw_target.resolve() if raw_target.is_absolute() else (base_dir / raw_target).resolve()
    target_posix = target.as_posix()

    for imm_pat in CRITICAL_IMMUTABLE_PATTERNS:
        if _matches_immutable_pattern(target, target_posix, imm_pat):
            return True, (
                f"[SECURITY GATE - IMMUTABLE INFRASTRUCTURE] File '{target.name}' thuộc hạ tầng bất biến!\n"
                f"Nghiêm cấm sửa đổi file nhạy cảm ({imm_pat}) qua công cụ tự động của Agent."
            )
    scope_file = _find_scope_file(target, cwd=str(base_dir))
    if not scope_file:
        return False, ""
    if target == scope_file.resolve():
        return True, "[SCOPE LOCK] Không được tự sửa file .agentbase-scope.json qua Edit/Write."
    cfg, err = _load_scope_cfg(scope_file)
    if err or cfg is None:
        return True, err

    scope_root = scope_file.parent.resolve()
    inside_root = target.is_relative_to(scope_root)
    rel = target.relative_to(scope_root).as_posix() if inside_root else target_posix
    mode = str(cfg.get("mode", "")).strip().lower()
    if mode == "plan":
        check_path = rel if inside_root else target.name
        if not (_glob_matches(check_path, PLAN_ALLOWED_GLOBS) or any(p in target_posix for p in ("/doc/", "/docs/", "/tasks/"))):
            return True, f"[CHALLENGE / PLAN GATE] Đang ở pha 'plan' — CẤM sửa mã nguồn ({target.name})!"
        return False, ""
    return _check_implement_scope(cfg, target, rel, inside_root, scope_root) if mode == "implement" else (False, "")


def _evaluate_hook_payload(payload: dict) -> tuple[bool, str]:
    """Đánh giá payload PreToolUse của security-hook."""
    tool_name = payload.get("tool_name") or payload.get("tool") or payload.get("name") or ""
    tool_input = payload.get("tool_input") or payload.get("input") or {}
    if tool_name in ("Bash", "bash", "execute_command", "terminal", "PowerShell"):
        command = tool_input.get("command") or tool_input.get("CommandLine") or ""
        return check_command_violation(command, cwd=payload.get("cwd"))
    if tool_name in ("Edit", "Write", "MultiEdit", "NotebookEdit", "edit_file", "write_file", "replace_file_content", "write_to_file"):
        target_path = (
            tool_input.get("file_path") or tool_input.get("notebook_path")
            or tool_input.get("path") or tool_input.get("TargetFile") or ""
        )
        return check_file_edit_violation(str(target_path), cwd=payload.get("cwd"))
    return False, ""


def main():
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            sys.exit(0)
        is_violation, reason = _evaluate_hook_payload(json.loads(raw_input))
        if is_violation:
            sys.stderr.write(f"\n{reason}\n\n")
            sys.stderr.flush()
            sys.exit(2)
    except Exception:
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
