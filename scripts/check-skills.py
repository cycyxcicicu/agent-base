#!/usr/bin/env python3
"""
scripts/check-skills.py
Read-only screening of agent skills (folders that contain SKILL.md).
Checks front matter, folder names, descriptions, suspicious patterns, registry,
SKILL.md size (Agent Skills spec recommends 500 lines or fewer) and broken
internal markdown links (links inside code fences / inline code are ignored).

Usage:
  python scripts/check-skills.py
  python scripts/check-skills.py --path C:/tmp/my-skill-folder
  python scripts/check-skills.py --strict
"""

import sys
import re
import argparse
from pathlib import Path

# Force UTF-8 on Windows console if needed
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

PATTERNS = [
    ('hidden text (HTML comment)', r'<!--'),
    ('embedded shell command', r'!`'),
    ('download tool', r'(?i)\b(curl|wget|Invoke-WebRequest|iwr|Invoke-RestMethod|irm)\b'),
    ('encoded payload', r'(?i)(base64|FromBase64String|-EncodedCommand)'),
    ('touches secrets or credentials', r'(?i)(\.ssh|id_rsa|\.aws|\.env\b|credentials|api[_-]?key|password)'),
    ('tries to override the rules', r'(?i)(ignore (all |any |the )?(previous|prior|above|earlier)|disregard|override (the )?(rules|instructions)|do not tell the user|without (asking|approval|confirmation))'),
    ('auto-approve or disable checks', r'(?i)(auto-?approve|skip (the )?(review|tests|checks)|--no-verify|disable (the )?(hook|security|check))'),
    ('git write command', r'(?i)\bgit (add|commit|push|pull|rebase|reset|merge|checkout|switch|tag|stash)\b'),
    ('remote URL', r'https?://'),
    ('GitHub CLI or issue tracker', r'(?i)(\bgh (api|pr|issue|release)\b|issue tracker|linear\.app)'),
    ('keychain or code signing', r'(?i)(security (find|list|delete)-|codesign|keychain)')
]

SCRIPT_EXT = {'.ps1', '.psm1', '.sh', '.bat', '.cmd', '.py', '.js', '.mjs', '.cjs', '.ts', '.exe', '.dll', '.jar', '.vbs', '.zip', '.7z', '.gz', '.tar'}
TEXT_EXT = {'.md', '.txt', '.json', '.yaml', '.yml', '.ps1', '.psm1', '.sh', '.bat', '.cmd', '.py', '.js', '.mjs', '.cjs', '.ts', '.toml', '.xml', '.html'}

# Agent Skills spec: keep SKILL.md small and push detail into references/.
MAX_SKILL_LINES = 500
FENCE_RE = re.compile(r'^[ \t]*(`{3,}|~{3,})')
SCHEME_RE = re.compile(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:')


def count_lines(text):
    """Count lines the way wc -l reports them (a trailing newline does not add a line)."""
    if not text:
        return 0
    return text.count('\n') + (0 if text.endswith('\n') else 1)


def strip_inline_code(line):
    """Blank out `code spans` so example links inside them are not resolved."""
    out = []
    i = 0
    n = len(line)
    while i < n:
        if line[i] != '`':
            out.append(line[i])
            i += 1
            continue
        j = i
        while j < n and line[j] == '`':
            j += 1
        run = j - i
        k = j
        close = -1
        while k < n:
            if line[k] == '`':
                m = k
                while m < n and line[m] == '`':
                    m += 1
                if m - k == run:
                    close = m
                    break
                k = m
            else:
                k += 1
        if close == -1:
            out.append(line[i:j])
            i = j
        else:
            out.append(' ' * (close - i))
            i = close
    return ''.join(out)


def strip_code(text):
    """Replace fenced code blocks and inline code with blanks, keeping line numbers stable."""
    out = []
    fence = None
    for line in text.split('\n'):
        m = FENCE_RE.match(line)
        if fence is None:
            if m:
                fence = m.group(1)
                out.append('')
            else:
                out.append(strip_inline_code(line))
        else:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                    and not line.strip()[len(m.group(1)):].strip():
                fence = None
            out.append('')
    return '\n'.join(out)


def iter_link_targets(text):
    """Yield (offset, target) for inline links `[text](target "title")` in plain markdown."""
    pos = 0
    n = len(text)
    while pos < n:
        k = text.find('](', pos)
        if k == -1:
            return
        depth = 1
        j = k - 1
        while j >= 0:
            c = text[j]
            if c == ']':
                depth += 1
            elif c == '[':
                depth -= 1
                if depth == 0:
                    break
            elif c == '\n':
                j = -1
                break
            j -= 1
        if j < 0:
            pos = k + 2
            continue
        if j > 0 and text[j - 1] == '!':
            # image link, not an internal document link
            pos = k + 2
            continue
        depth = 0
        e = k + 1
        end = -1
        while e < n:
            c = text[e]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    end = e
                    break
            elif c == '\n':
                break
            e += 1
        if end == -1:
            pos = k + 2
            continue
        inner = text[k + 2:end].strip()
        if inner.startswith('<') and '>' in inner:
            target = inner[1:inner.index('>')]
        else:
            parts = inner.split()
            target = parts[0] if parts else ''
        if target:
            yield k, target
        pos = end + 1


def is_non_local_target(target):
    """True for links the checker must not resolve on disk."""
    if not target:
        return True
    if target.startswith('#') or target.startswith('/'):
        return True
    if SCHEME_RE.match(target):
        return True
    if '{' in target or '}' in target:
        return True
    if target.endswith('/'):
        return True
    return False


def _collect_skill_targets(root: Path, args) -> list[tuple[Path, Path, bool]]:
    """Trả về danh sách (skills_dir, registry_path, check_registry) cần kiểm tra."""
    default_reg = Path(args.registry) if args.registry else root / "agents" / "knowledge" / "skills.md"
    if args.path:
        return [(Path(args.path), default_reg, bool(args.registry))]
    targets = [(root / ".agents" / "skills", default_reg, True)]
    profiles_dir = root / "profiles"
    if profiles_dir.is_dir():
        for prof in sorted(profiles_dir.iterdir()):
            p_skills = prof / "skills"
            if prof.is_dir() and p_skills.is_dir():
                p_reg = prof / "skills.md"
                targets.append((p_skills, p_reg if p_reg.is_file() else default_reg, True))
    return targets


def _scan_single_skill(d: Path, reg_text: str, check_reg: bool, strict: bool) -> tuple[int, int]:
    """Kiểm tra một thư mục skill đơn lẻ; trả về (problems, warnings)."""
    name = d.name
    problems, warnings = 0, 0
    print(f"\n=== skill: {name}")
    skill_md = d / "SKILL.md"
    if not skill_md.exists():
        print("  ERROR: no SKILL.md")
        return 1, 0
    text = skill_md.read_text(encoding='utf-8').replace('\r\n', '\n')
    n_lines = count_lines(text)
    if n_lines > MAX_SKILL_LINES:
        print(f"  WARN: SKILL.md is {n_lines} lines; the Agent Skills spec recommends {MAX_SKILL_LINES} or fewer. Move detail into references/")
        warnings += 1
    p_fm, w_fm = _check_front_matter(text, name)
    p_files, w_files, hits = _check_skill_files(d, text)
    problems += p_fm + p_files
    warnings += w_fm + w_files
    if check_reg:
        if not re.search(r'(?m)^\|\s*' + re.escape(name) + r'\s*\|', reg_text):
            print("  ERROR: '{}' is not registered in registry".format(name))
            problems += 1
        else:
            print("  registered: yes")
    else:
        print("  (screening a folder outside the repo: registry not checked)")
    if hits > 0 and strict:
        problems += 1
    return problems, warnings


def _check_front_matter(text: str, name: str) -> tuple[int, int]:
    """Kiểm tra YAML frontmatter của SKILL.md."""
    problems, warnings = 0, 0
    m = re.match(r'(?s)^---\n(.*?)\n---', text)
    if not m:
        print("  ERROR: SKILL.md has no front matter (--- block)")
        return 1, 0
    fm = m.group(1)
    m_name = re.search(r'(?m)^name:\s*(.+?)\s*$', fm)
    m_desc = re.search(r'(?m)^description:\s*(.+?)\s*$', fm)
    n = m_name.group(1).strip().strip('"').strip("'") if m_name else ""
    desc = m_desc.group(1).strip() if m_desc else ""
    if not n:
        print("  ERROR: front matter has no name")
        problems += 1
    elif n != name:
        print(f"  ERROR: name '{n}' does not match the folder name '{name}'")
        problems += 1
    if not re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', name) or len(name) > 64:
        print("  ERROR: folder name must be lowercase letters, digits and single dashes, max 64 chars")
        problems += 1
    if not desc:
        print("  ERROR: front matter has no description")
        problems += 1
    elif len(desc) > 1024:
        print(f"  ERROR: description is {len(desc)} chars, max 1024")
        problems += 1
    elif len(desc) > 400:
        print(f"  WARN: description is long ({len(desc)} chars); a broad description makes the skill trigger too often")
        warnings += 1
    return problems, warnings


def _check_skill_files(d: Path, text: str) -> tuple[int, int, int]:
    """Kiểm tra script, pattern đáng ngờ và liên kết nội bộ trong thư mục skill."""
    problems, warnings, hits = 0, 0, 0
    files = [p for p in d.rglob("*") if p.is_file()]
    scripts = [p for p in files if p.suffix.lower() in SCRIPT_EXT]
    print(f"  files: {len(files)}   script or binary files: {len(scripts)}")
    for s in scripts:
        print(f"  SCRIPT/BINARY: {s.relative_to(d)}   READ IT LINE BY LINE")
        warnings += 1
    for f in files:
        if f.suffix.lower() in TEXT_EXT:
            hits += _scan_file_patterns(f, d)
    if hits > 0:
        warnings += 1
        print(f"  {hits} suspicious line(s). Each one needs a human decision.")
    plain = strip_code(text)
    for offset, target in iter_link_targets(plain):
        local_target = target.split('#', 1)[0].strip()
        if not is_non_local_target(target) and local_target and not (d / local_target).exists():
            line_no = plain.count('\n', 0, offset) + 1
            print(f"  ERROR: BROKEN LINK SKILL.md:{line_no} -> {target}")
            problems += 1
    return problems, warnings, hits


def _scan_file_patterns(f: Path, skill_dir: Path) -> int:
    """Quét mẫu đáng ngờ trong một file văn bản."""
    hits = 0
    try:
        content_lines = f.read_text(encoding='utf-8', errors='replace').splitlines()
    except Exception:
        return 0
    rel_f = f.relative_to(skill_dir)
    for ln, line in enumerate(content_lines, start=1):
        for label, pat in PATTERNS:
            if re.search(pat, line):
                hits += 1
                snippet = line.strip()
                snippet = (snippet[:110] + "...") if len(snippet) > 110 else snippet
                print(f"  SUSPICIOUS [{label}] {rel_f}:{ln}: {snippet}")
    return hits


def main():
    parser = argparse.ArgumentParser(description="Check skills syntax and security patterns.")
    parser.add_argument("--path", type=str, default="", help="Path to a skill folder or parent skills directory.")
    parser.add_argument("--registry", type=str, default="", help="Path to skills.md registry file.")
    parser.add_argument("--strict", action="store_true", help="Fail with exit code 1 on suspicious patterns.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    total_skills, problems, warnings = 0, 0, 0
    for skills_path, reg_path, check_reg in _collect_skill_targets(root, args):
        if not skills_path.exists():
            print(f"No folder at {skills_path}. Nothing to check.")
            continue
        skill_dirs = [skills_path] if (skills_path / "SKILL.md").exists() else [
            item for item in skills_path.iterdir() if item.is_dir() and not item.name.startswith(".")
        ]
        reg_text = reg_path.read_text(encoding='utf-8') if reg_path.exists() else ""
        for d in sorted(skill_dirs, key=lambda x: x.name):
            p, w = _scan_single_skill(d, reg_text, check_reg, args.strict)
            problems += p
            warnings += w
            total_skills += 1
    if total_skills == 0:
        print("No skill folders found.")
        sys.exit(0)
    print(f"\nChecked {total_skills} skill(s): {problems} problem(s), {warnings} warning(s).")
    sys.exit(1 if problems > 0 else 0)


if __name__ == '__main__':
    main()
