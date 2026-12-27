#!/usr/bin/env python3
"""
scripts/bootstrap-project.py
Cài agent-base vào một dự án khác theo agents/manifest.txt.

  --mode git     agent-base nằm trong git của dự án (copy cả phần gitonly).
  --mode hidden  agent-base chỉ nằm trên máy: không copy phần gitonly, ghi các đường dẫn
                 đã copy vào <target>/.git/info/exclude. Cần `git init` ở dự án trước.

Không bao giờ ghi đè file đã có ở dự án đích: file trùng được bỏ qua và liệt kê ra.
Ghi <target>/.agent-base.json (nguồn, commit agent-base, băm từng file) để
scripts/agent-base-diff.py biết phía nào đã sửa về sau.

Usage:
  python scripts/bootstrap-project.py --target D:/du-an-moi --mode hidden
  python scripts/bootstrap-project.py --target D:/du-an-moi --mode git --dry-run
"""

import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

BASE = Path(__file__).resolve().parent.parent
SKIP_DIRS = {'__pycache__', '.pytest_cache'}

FRESH = {
    'tasks/quick-log.md': (
        '# Nhật ký việc nhỏ\n\n'
        'Mỗi việc cỡ "nhỏ" (fix bug, sửa chữ, 1 chức năng) ghi một dòng. Việc từ cỡ "vừa" trở lên dùng task card riêng.\n\n'
        '| Ngày | Task ID | Agent | Mô tả | File | Commit |\n|---|---|---|---|---|---|\n'
    ),
    'docs/PROJECT-NOTES.md': (
        '# Sổ tay dự án (PROJECT-NOTES)\n\n'
        'Bộ nhớ chung của dự án cho mọi agent. **Đọc file này (và `docs/notes/inbox/`) trước khi bắt đầu việc.**\n\n'
        '- Chỉ **Tech Writer** sửa file này, bằng cách gộp các ghi chú từ `docs/notes/inbox/` sau mỗi lần merge.\n'
        '- Mỗi mục có ID (N-001...), ngày, nguồn (T-xxx và agent), và phạm vi ảnh hưởng.\n\n'
        '## Trạng thái hiện tại\n\nMới cài agent-base, chưa có task nào.\n\n'
        '## Lưu ý và bẫy đã gặp\n\n| ID | Ngày | Nguồn | Phạm vi | Lưu ý |\n|---|---|---|---|---|\n\n'
        '## Quyết định quan trọng\n\n| ID | Ngày | Quyết định | ADR |\n|---|---|---|---|\n'
    ),
    'docs/DEBT.md': (
        '# Sổ Cái Nợ Kỹ Thuật (Technical Debt Ledger)\n\n'
        '> Tổng số khoản nợ được ghi nhận: **0**\n\n'
        '| Vị trí (File:Dòng) | Đi Tắt (Shortcut) | Trần Chịu Đựng (Ceiling) | Lộ Trình Nâng Cấp (Upgrade) |\n'
        '| :--- | :--- | :--- | :--- |\n'
    ),
}


def read_manifest() -> list:
    entries = []
    for raw in (BASE / 'agents' / 'manifest.txt').read_text(encoding='utf-8').splitlines():
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        kind, path = line.split(None, 1)
        entries.append((kind, path.strip()))
    return entries


def expand(root: Path, path: str) -> list:
    """Danh sách file (đường dẫn tương đối, dạng /) mà một mục manifest trỏ tới dưới root."""
    p = root / path
    if path.endswith('/'):
        if not p.is_dir():
            return []
        return sorted(
            f.relative_to(root).as_posix() for f in p.rglob('*')
            if f.is_file() and not (set(f.relative_to(root).parts) & SKIP_DIRS)
        )
    return [path] if p.is_file() else []


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _is_gdt_only_rel(rel: str) -> bool:
    """Nhận diện tài liệu/skill đặc thù GDT để không phát sang dự án khác khi không chọn --profile gdt."""
    if rel.startswith('agents/knowledge/quy-trinh/cong-ty/'):
        return True
    if rel.startswith('.agents/skills/ship-gdt/') or rel.startswith('.agents/skills/testlink-qa-writing/'):
        return True
    return False


def _install_rules_dir(src_rules: Path, target: Path, dry_run: bool, hide: set, copied: list, skipped: list, record: dict) -> None:
    """Cài các file rule vào <target>/.claude/rules/."""
    if not src_rules.is_dir():
        return
    for src in sorted(src_rules.rglob('*')):
        if not src.is_file() or (set(src.relative_to(src_rules).parts) & SKIP_DIRS):
            continue
        rel = (Path('.claude') / 'rules' / src.relative_to(src_rules)).as_posix()
        hide.add(rel)
        dst = target / rel
        if dst.exists():
            skipped.append(rel)
            continue
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        copied.append(rel)
        record[rel] = sha(src)


def _install_stack(stack_name: str, target: Path, dry_run: bool, hide: set, copied: list, skipped: list, record: dict) -> None:
    """Cài bổ sung rules của một stack (vd: java-spring, liquibase, python, node-next)."""
    stack_dir = BASE / 'stacks' / stack_name
    if not stack_dir.is_dir():
        sys.exit(f'LỖI  không tìm thấy stack: {stack_name} ({stack_dir})')
    _install_rules_dir(stack_dir / 'rules', target, dry_run, hide, copied, skipped, record)


def _install_profile(profile_name: str, target: Path, dry_run: bool, hide: set, copied: list, skipped: list, record: dict) -> None:
    """Cài bổ sung skill và rules của một profile (vd: gdt) vào dự án đích."""
    prof_dir = BASE / 'profiles' / profile_name
    if not prof_dir.is_dir():
        sys.exit(f'LỖI  không tìm thấy profile: {profile_name} ({prof_dir})')
    _install_rules_dir(prof_dir / 'rules', target, dry_run, hide, copied, skipped, record)
    skills_dir = prof_dir / 'skills'
    if not skills_dir.is_dir():
        return
    for src in sorted(skills_dir.rglob('*')):
        if not src.is_file() or (set(src.relative_to(skills_dir).parts) & SKIP_DIRS):
            continue
        rel = (Path('.agents') / 'skills' / src.relative_to(skills_dir)).as_posix()
        hide.add(rel)
        dst = target / rel
        if dst.exists():
            skipped.append(rel)
            continue
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        copied.append(rel)
        record[rel] = sha(src)


def base_commit() -> str:
    try:
        return subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=BASE, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return ''


def main():
    ap = argparse.ArgumentParser(description='Cài agent-base vào dự án khác theo agents/manifest.txt.')
    ap.add_argument('--target', required=True, help='thư mục gốc của dự án đích')
    ap.add_argument('--mode', choices=['git', 'hidden'], required=True,
                    help='git: agent-base lên git của dự án; hidden: chỉ nằm trên máy (.git/info/exclude)')
    ap.add_argument('--profile', action='append', default=[],
                    help='cài thêm profile nghiệp vụ (vd: --profile gdt)')
    ap.add_argument('--stack', action='append', default=[],
                    help='cài thêm stack rules (vd: --stack java-spring,liquibase hoặc --stack python)')
    ap.add_argument('--prefix', default='',
                    help='prefix XERJ riêng cho dự án (mặc định lấy theo tên thư mục dự án)')
    ap.add_argument('--dry-run', action='store_true', help='chỉ in ra sẽ làm gì')
    args = ap.parse_args()
    stacks = [s.strip() for item in args.stack for s in item.split(',') if s.strip()]
    include_gdt = 'gdt' in args.profile

    target = Path(args.target).resolve()
    if not target.is_dir():
        sys.exit(f'LỖI  không có thư mục đích: {target}')
    if target == BASE:
        sys.exit('LỖI  thư mục đích chính là agent-base')
    if args.mode == 'hidden' and not (target / '.git').is_dir():
        sys.exit('LỖI  --mode hidden cần git ở dự án đích. Chạy trước: git init -b main (trong thư mục dự án)')

    copied, skipped, created, record = [], [], [], {}
    hide = set()
    if args.mode == 'hidden':
        for d in ('docs', 'tasks'):
            if (target / d).exists():
                print(f'CẢNH BÁO  dự án đã có {d}/: chế độ hidden sẽ giấu cả {d}/ khỏi git. Kiểm tra git status sau khi chạy.')

    manifest = read_manifest()
    templates = {p for k, p in manifest if k == 'template'}
    done = set()
    for kind, path in manifest:
        if kind == 'gitonly' and args.mode != 'git':
            continue
        if kind in ('template', 'copy', 'generated', 'gitonly'):
            hide.add(path)
            for rel in expand(BASE, path):
                if rel in done:
                    continue
                if not include_gdt and _is_gdt_only_rel(rel):
                    continue
                done.add(rel)
                dst = target / rel
                if dst.exists():
                    skipped.append(rel)
                    continue
                if not args.dry_run:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(BASE / rel, dst)
                copied.append(rel)
                if kind not in ('generated', 'template') and rel not in templates:
                    record[rel] = sha(BASE / rel)
        elif kind == 'fresh':
            dst = target / path
            hide.add(path.split('/')[0] + '/')
            if dst.exists():
                skipped.append(path)
            else:
                if not args.dry_run:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_text(FRESH.get(path, ''), encoding='utf-8')
                created.append(path)
        elif kind == 'mkdir':
            hide.add(path.split('/')[0] + '/')
            if not args.dry_run:
                (target / path).mkdir(parents=True, exist_ok=True)
        else:
            sys.exit(f'LỖI  manifest có loại không hợp lệ: {kind} {path}')

    for st in stacks:
        _install_stack(st, target, args.dry_run, hide, copied, skipped, record)
    for prof in args.profile:
        _install_profile(prof, target, args.dry_run, hide, copied, skipped, record)

    if not args.dry_run:
        commit_id = base_commit()
        meta = {
            'source': str(BASE),
            'hub_path': str(BASE),
            'commit': commit_id,
            'mode': args.mode,
            'profiles': list(args.profile),
            'stacks': stacks,
            'installed': datetime.date.today().isoformat(),
            'files': record,
        }
        meta_json = json.dumps(meta, ensure_ascii=False, indent=2) + '\n'
        for link_name in ['.agent-base.json', '.agentbase.json']:
            (target / link_name).write_text(meta_json, encoding='utf-8')
        proj_cfg_dir = target / '.agentbase'
        proj_cfg_dir.mkdir(parents=True, exist_ok=True)
        proj_cfg = {
            'profile': args.profile[0] if args.profile else '',
            'profiles': list(args.profile),
            'stacks': stacks,
            'prefix': (args.prefix or target.name).strip(),
            'core_commit': commit_id,
        }
        (proj_cfg_dir / 'project.json').write_text(json.dumps(proj_cfg, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    if args.mode == 'hidden':
        hide.add('.agent-base.json')
        hide.add('.agentbase.json')
        hide.add('.agentbase/')
        hide.add('.local/')
        exclude = target / '.git' / 'info' / 'exclude'
        have = exclude.read_text(encoding='utf-8').splitlines() if exclude.exists() else []
        add = [p for p in sorted(hide) if p not in have]
        if add and not args.dry_run:
            exclude.parent.mkdir(parents=True, exist_ok=True)
            with exclude.open('a', encoding='utf-8') as fh:
                fh.write('\n# agent-base (local only, not in git) - scripts/bootstrap-project.py\n' + '\n'.join(add) + '\n')
        print(f'exclude  {len(add)} đường dẫn thêm vào .git/info/exclude')

    pre = '[dry-run] ' if args.dry_run else ''
    print(f'{pre}copy     {len(copied)} file')
    print(f'{pre}fresh    {len(created)} file mẫu trống')
    if skipped:
        print(f'{pre}bỏ qua   {len(skipped)} file đã có ở dự án (không ghi đè):')
        for s in skipped:
            print(f'           {s}')
    print()
    steps = ['.\\setup.ps1 (hoặc ./setup.sh trên Mac/Linux)  # Khởi tạo toàn diện kho kỹ năng & adapter 1-click']
    if args.mode == 'git':
        steps.append('python scripts/install-hooks.py')
    else:
        steps.append('git status: chỉ còn file thật của dự án. Không dùng worktree (xem onboarding.md, Kịch bản 3)')
    steps += ['Mở đúng thư mục dự án trong editor, Developer: Reload Window, chọn vai lead',
              'Theo agents/protocols/onboarding.md: điền PROJECT.md, thay bảng tasks/EPICS.md']
    print('Bước tiếp (trong thư mục dự án):')
    for i, s in enumerate(steps, 1):
        print(f'  {i}. {s}')


if __name__ == '__main__':
    main()
