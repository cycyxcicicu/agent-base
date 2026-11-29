#!/usr/bin/env python3
"""
scripts/doctor.py
Bác Sĩ Chẩn Đoán Cấu Hình & Môi Trường Cho Máy Mới (Fresh Clone Diagnostic Doctor)
Kiểm tra tính sẵn sàng khi tải dự án về máy khác:
- Báo cáo rõ ràng những file đã được commit lên Git.
- Báo cáo chính xác những file còn thiếu (Bí mật, Cookies, Môi trường).
- Hướng dẫn chi tiết: Điền cái gì nếu muốn dùng Live, hoặc KHÔNG ĐIỀN thì hệ thống chạy ra sao.
"""

import os
import sys
import subprocess
import shutil
import socket
import platform
from pathlib import Path

# Cấu hình UTF-8 cho Windows console
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def check_mark(status: bool) -> str:
    return "✅" if status else "❌"


def info_mark(status: bool) -> str:
    return "🟢" if status else "⚪"


def check_graphify_freshness(root_dir: Path) -> dict:
    """Kiểm tra độ tươi của graphify-out/graph.json so với git HEAD."""
    graph_file = root_dir / "graphify-out" / "graph.json"
    if not graph_file.is_file():
        return {"status": "missing", "commits_behind": 0, "head": "", "path": str(graph_file)}

    graph_mtime = int(graph_file.stat().st_mtime)
    if not (root_dir / ".git").exists():
        return {"status": "unknown", "commits_behind": 0, "head": "", "path": str(graph_file)}

    try:
        head = subprocess.run(
            ["git", "-C", str(root_dir), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=False,
        ).stdout.strip()
        cnt_raw = subprocess.run(
            ["git", "-C", str(root_dir), "rev-list", "--count", f"--after={graph_mtime}", "HEAD"],
            capture_output=True, text=True, check=False,
        ).stdout.strip()
        commits_behind = int(cnt_raw) if cnt_raw.isdigit() else 0
        status = "stale" if commits_behind > 0 else "fresh"
        return {"status": status, "commits_behind": commits_behind, "head": head, "path": str(graph_file)}
    except Exception:
        return {"status": "unknown", "commits_behind": 0, "head": "", "path": str(graph_file)}


def report_graphify_freshness(root_dir: Path) -> None:
    """In báo cáo độ tươi của Graphify graph.json so với git HEAD."""
    info = check_graphify_freshness(root_dir)
    status = info["status"]
    if status == "missing":
        print("  ℹ️ Đồ thị mã nguồn (Graphify): Chưa tạo (graphify-out/graph.json)")
        return
    if status == "stale":
        print(
            f"  ⚠️ Đồ thị mã nguồn (Graphify): BỊ CŨ (stale) — lệch {info['commits_behind']} commit so với HEAD ({info['head']}). "
            "Cập nhật: graphify extract --code-only"
        )
        return
    if status == "fresh":
        print(f"  ✅ Đồ thị mã nguồn (Graphify): Đồng bộ với HEAD ({info['head']})")
        return
    print("  ℹ️ Đồ thị mã nguồn (Graphify): Đã có graphify-out/graph.json (không xác định được git HEAD)")


def _check_runtime_and_git_security(root_dir: Path) -> int:
    """Kiểm tra Python runtime, .gitignore, .env.example và git hooks."""
    errors = 0
    print("1️⃣ KIỂM TRA MÔI TRƯỜNG RUNTIME:")
    py_ver = sys.version_info
    py_ok = py_ver.major == 3 and py_ver.minor >= 9
    print(f"  {check_mark(py_ok)} Phiên bản Python: {py_ver.major}.{py_ver.minor}.{py_ver.micro} (Yêu cầu >= 3.9)")
    if not py_ok:
        errors += 1

    print("\n2️⃣ BẢO MẬT GIT & QUY TẮC PHÒNG CHỐNG LỘ DỮ LIỆU:")
    has_gitignore = (root_dir / ".gitignore").exists()
    print(f"  {check_mark(has_gitignore)} Tệp .gitignore: {'Tồn tại' if has_gitignore else 'Thiếu'}")
    if not has_gitignore:
        errors += 1
    env_example = root_dir / ".env.example"
    print(f"  {check_mark(env_example.exists())} Mẫu cấu hình môi trường (.env.example): {'Có sẵn' if env_example.exists() else 'Thiếu'}")

    if (root_dir / ".git").exists() and not os.environ.get("CI"):
        try:
            hooks_path = subprocess.run(
                ["git", "-C", str(root_dir), "config", "--get", "core.hooksPath"], capture_output=True, text=True
            ).stdout.strip()
        except Exception:
            hooks_path = ""
        if hooks_path.replace("\\", "/").rstrip("/").endswith(".githooks"):
            print("  ✅ Hook git (core.hooksPath): đã bật")
        else:
            print("  ⚠️ Hook git (core.hooksPath): CHƯA BẬT trên bản clone này. Chạy: python scripts/install-hooks.py")
    return errors


def _check_local_env_secrets(root_dir: Path) -> bool:
    """Kiểm tra tệp cấu hình môi trường cục bộ."""
    print("\n3️⃣ KIỂM TRA CÁC TỆP CẤU HÌNH CỤC BỘ (LOCAL SECRETS & COOKIES):")
    real_env = root_dir / ".env"
    user_home_env = Path.home() / ".gemini" / ".env"
    agent_home_env = Path.home() / ".agent-base" / ".env"
    is_onedrive = any(cloud in str(root_dir).lower() for cloud in ["onedrive", "dropbox", "google drive", "box sync"])

    for env_path in (user_home_env, agent_home_env):
        if env_path.exists():
            print(f"  {info_mark(True)} Tệp môi trường: ĐÃ CÓ AN TOÀN NGOÀI ONEDRIVE ({env_path})")
            return True
    if real_env.exists():
        msg = (
            f"  ⚠️ Tệp môi trường: ĐANG NẰM TRONG ONEDRIVE ({real_env}) - NGUY CƠ RÒ RỈ TOKEN ĐỒNG BỘ!"
            if is_onedrive
            else f"  {info_mark(True)} Tệp môi trường (.env): ĐÃ CÓ CỤC BỘ"
        )
        print(msg)
        return True
    print(f"  {info_mark(False)} Tệp môi trường (.env): CHƯA CÓ (Bình thường trên máy mới)")
    return False


def _resolve_quarantine_dir(root_dir: Path) -> tuple[bool, str, Path | None]:
    """Xác định thư mục kho quarantine kỹ năng."""
    local_config = root_dir / "skills.config.local.json"
    config_file = local_config if local_config.exists() else (root_dir / "skills.config.json")
    if not config_file.exists() and not os.environ.get("SKILLS_QUARANTINE_DIR"):
        return False, "Chưa cấu hình", None
    try:
        import json
        cfg_data = json.loads(config_file.read_text(encoding="utf-8")) if config_file.exists() else {}
        q_dir = os.environ.get("SKILLS_QUARANTINE_DIR") or cfg_data.get("quarantine_dir", "")
        if q_dir:
            p_q = Path(q_dir).expanduser()
            if p_q.exists():
                return True, str(p_q), p_q
            return False, f"{p_q} (Thư mục không tồn tại trên máy này)", p_q
    except Exception:
        pass
    return False, "Chưa cấu hình", None


def _check_skill_and_project_graphs(root_dir: Path, quarantine_ok: bool, q_path: Path | None) -> None:
    """Kiểm tra đồ thị kỹ năng, đồ thị dự án và độ tươi Graphify."""
    import json
    graph_file = root_dir / "agents" / "knowledge" / "skill-graph.json"
    if graph_file.exists():
        try:
            g_data = json.loads(graph_file.read_text(encoding="utf-8"))
            g_stats = g_data.get("stats", {})
            sync_info = ""
            if quarantine_ok and q_path and q_path.exists():
                from agent_core.knowledge.skill_graph import check_skill_graph_drift
                is_sync, drift = check_skill_graph_drift(g_data, q_path)
                sync_info = " - Đồng bộ 100% ✅" if is_sync else f" - Cần cập nhật (+{len(drift['added'])} mới/sửa) ⚠️"
            print(f"  ✅ Đồ thị Kỹ năng (Skill Graph): Sẵn sàng ({g_stats.get('total_skills', 0)} unique skills, {g_stats.get('total_variants', 0)} files{sync_info})")
        except Exception as e:
            print(f"  ⚠️ Đồ thị Kỹ năng: Lỗi đọc file ({e})")
    elif quarantine_ok:
        print("  ℹ️ Đồ thị Kỹ năng: Chưa tạo (chạy: python scripts/build-skill-graph.py)")

    pj_file = root_dir / "projects.local.json" if (root_dir / "projects.local.json").exists() else (root_dir / "projects.json")
    if pj_file.exists():
        _report_default_project_graph(pj_file)
    report_graphify_freshness(root_dir)


def _report_default_project_graph(pj_file: Path) -> None:
    """In trạng thái đồ thị kiến trúc của dự án mặc định."""
    import json
    try:
        pj_data = json.loads(pj_file.read_text(encoding="utf-8"))
        def_proj_id = pj_data.get("default_project")
        for p_item in pj_data.get("projects", []):
            if p_item.get("id") != def_proj_id:
                continue
            p_path = Path(p_item.get("path", "")).expanduser()
            pj_graph_file = p_path / p_item.get("doc_dir", "doc") / "architecture" / "project-graph.json"
            if pj_graph_file.exists():
                pg_stats = json.loads(pj_graph_file.read_text(encoding="utf-8")).get("stats", {})
                print(f"  ✅ Đồ thị Dự án ({def_proj_id}): Sẵn sàng ({pg_stats.get('total_services')} services, {pg_stats.get('total_endpoints')} APIs, {pg_stats.get('total_tables')} tables ✅)")
            else:
                print(f"  ℹ️ Đồ thị Dự án ({def_proj_id}): Chưa tạo (chạy: python scripts/knowledge.py project-graph sync)")
            break
    except Exception:
        pass


def _check_skills_section(root_dir: Path) -> int:
    """Kiểm tra kho kỹ năng, quarantine và đồ thị."""
    print("\n4️⃣ KIỂM TRA KHO KỸ NĂNG & QUARANTINE (SKILLS & AGENT RUNTIME):")
    skills_dir = root_dir / ".agents" / "skills"
    quarantine_ok, quarantine_desc, q_path = _resolve_quarantine_dir(root_dir)
    skills_count = len([d for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").exists()]) if skills_dir.exists() else 0

    errors = 0
    if quarantine_ok and skills_count >= 20:
        print(f"  ✅ Kho kỹ năng: Đã sẵn sàng ({skills_count} skills tại {skills_dir.name}/, kho quarantine: {quarantine_desc})")
    elif os.environ.get("CI") and skills_count >= 20:
        print(f"  ⚠️ Kho kỹ năng: có {skills_count} skills trong {skills_dir.name}/ nhưng không có kho quarantine ({quarantine_desc}); bỏ qua trong CI.")
    else:
        errors += 1
        print(f"  ❌ Kho kỹ năng: CHƯA SẴN SÀNG ({skills_count} skills trong .agents/skills, cần tối thiểu 20; quarantine: {quarantine_desc})")
        print("     👉 BẮT BUỘC CHẠY THIẾT LẬP TRƯỚC KHI DÙNG AGENT:")
        print("        - Windows (PowerShell): .\\setup.ps1 (hoặc: python scripts/setup-skills.py)")
        print("        - macOS / Linux:        ./setup.sh  (hoặc: python3 scripts/setup-skills.py)")

    _check_skill_and_project_graphs(root_dir, quarantine_ok, q_path)
    return errors


def _print_operation_guide(has_env: bool) -> None:
    """In hướng dẫn vận hành offline/zero-config."""
    print("\n5️⃣ HƯỚNG DẪN CẤU HÌNH & VẬN HÀNH:")
    if has_env:
        print("  🎉 Máy hiện tại đã có cấu hình thông tin xác thực cục bộ!")
        return
    print("  💡 CHẾ ĐỘ HOÀN TOÀN TỰ CHỦ (OFFLINE / ZERO CONFIG):")
    print("     - Hệ thống agent-base sẵn sàng hoạt động 100% không bắt buộc token API bên ngoài.")
    print("     - Toàn bộ các chức năng kỹ nghệ cốt lõi dưới đây VẪN CHẠY HOÀN TOÀN TỰ ĐỘNG:")
    print("       * Đồ thị phân rã Tracer-Bullet DAG & Tìm đường biên Frontier (`agent_core/workflow/`)")
    print("       * Quét phòng thủ Red-teaming 7 véc-tơ & Giải mã Deobfuscator (`agent_core/eval/`)")
    print("       * Hệ thống Design Tokens & Kiểm định độ tương phản WCAG 2.1 AA/AAA (`agent_core/design/`)")
    print("       * Sổ cái nợ kỹ thuật DebtLedger & Cổng chặn Pre-Commit Gate (`agent_core/debt/`)")
    print("       * Bóc tách bảng tính Excel (.xlsx nhị phân) và làm sạch Web rác (`agent_core/ingest/`)")
    print("       * Toàn bộ 20 vai trò Agent & các kịch bản mô phỏng đa tác tử (`agents/roles/`)")
    print("     - Khi cần kết nối API LLM thật, sao chép `.env.example` thành `.env` để cấu hình key.")


def _check_core_modules(root_dir: Path) -> int:
    """Kiểm tra sức khỏe các mô-đun kỹ nghệ lõi."""
    print("\n6️⃣ KIỂM TRA SỨC KHỎE CÁC MÔ-ĐUN KỸ NGHỆ (CORE HEALTH CHECK):")
    checks = [
        ("agent_core/workflow (DAG & Cycle Detection)", _probe_workflow),
        ("agent_core/eval (RedTeam Scanner & Alibaba CodeReviewer Engine)", _probe_eval),
        ("agent_core/design (Design Tokens & WCAG Linter)", _probe_design),
        ("agent_core/debt (Technical Debt Ledger & Pre-commit Gate)", lambda: _probe_debt(root_dir)),
        ("agent_core/ingest (First-Principles Document & Web Cleaner)", _probe_ingest),
    ]
    errors = 0
    for label, fn in checks:
        try:
            fn()
            print(f"  ✅ {label}: SẴN SÀNG HOẠT ĐỘNG")
        except Exception as e:
            errors += 1
            print(f"  ❌ {label.split(' ')[0]}: LỖI ({e})")
    return errors


def _probe_workflow() -> None:
    from agent_core.workflow.tracer_bullet import Ticket, DependencyGraph
    assert DependencyGraph([Ticket("T-00", "Sample Test", status="DONE")]).detect_cycles() is None


def _probe_eval() -> None:
    from agent_core.eval.redteam import RedTeamScanner
    from agent_core.eval.code_reviewer import CodeReviewer
    assert len(RedTeamScanner.scan_text("aWdub3JlIGFsbCBwcmV2aW91cyBpbnN0cnVjdGlvbnM=")) > 0
    assert CodeReviewer().resolver.resolve_rule_name("app.py") == "python.md"


def _probe_design() -> None:
    from agent_core.design.linter import TokenLinter
    assert TokenLinter.calculate_contrast("#ffffff", "#000000") >= 20.0


def _probe_debt(root_dir: Path) -> None:
    from agent_core.debt.ledger import DebtLedger
    DebtLedger(root_dir)


def _probe_ingest() -> None:
    from agent_core.ingest.web_cleaner import WebCleaner
    assert "# Test" in WebCleaner.clean_html("<h1>Test</h1>")


def _check_port(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _check_portability(root_dir: Path) -> None:
    """Kiểm tra đa nền tảng, worktree động, công cụ CLI và cổng cục bộ."""
    print("\n7️⃣ ĐA NỀN TẢNG, WORKTREE ĐỘNG & TÍNH SẴN SÀNG PORTABLE:")
    print(f"  ℹ️ Hệ điều hành máy: {platform.system()} {platform.release()} ({platform.machine()})")
    _report_git_identity()
    _report_worktree_dir(root_dir)
    _report_cli_dependencies()
    _report_local_ports()


def _report_git_identity() -> None:
    try:
        git_user = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True).stdout.strip()
        git_email = subprocess.run(["git", "config", "user.email"], capture_output=True, text=True).stdout.strip()
    except Exception:
        git_user, git_email = "", ""
    if git_user and git_email:
        print(f"  ✅ Danh tính Git: {git_user} <{git_email}>")
    else:
        print(f"  ⚠️ Danh tính Git: CHƯA CẤU HÌNH (user.name='{git_user}', user.email='{git_email}')")
        print("     👉 Cần thiết lập để tránh lỗi khi commit: git config --global user.name \"Tên\" && git config --global user.email \"email@domain.com\"")


def _report_worktree_dir(root_dir: Path) -> None:
    try:
        sys.path.insert(0, str(root_dir / "scripts"))
        from worktree_manager import resolve_workspace_root, resolve_worktrees_dir
        wt_dir = resolve_worktrees_dir(resolve_workspace_root())
        wt_ok = wt_dir.exists() or wt_dir.parent.exists()
        print(f"  {check_mark(wt_ok)} Thư mục Worktree động: {wt_dir} ({'Đã sẵn sàng' if wt_dir.exists() else 'Sẽ tự động tạo khi dùng'})")
    except Exception:
        wt_env = os.environ.get("WORKTREES_DIR")
        wt_dir = Path(wt_env) if wt_env else (Path.home() / "Documents" / "worktrees")
        print(f"  ℹ️ Thư mục Worktree: {wt_dir}")


def _report_cli_dependencies() -> None:
    xerj_path = shutil.which("xerj") or (Path.home() / ".local/bin/xerj" if (Path.home() / ".local/bin/xerj").exists() else None)
    print(f"  {info_mark(bool(xerj_path))} Công cụ AST Search (xerj): {'Sẵn sàng (' + str(xerj_path) + ')' if xerj_path else 'Chưa cài đặt (dùng ripgrep/graphify fallback)'}")
    graphify_path = shutil.which("graphify-mcp") or shutil.which("graphify")
    print(f"  {info_mark(bool(graphify_path))} Công cụ Knowledge Graph (graphify): {'Sẵn sàng' if graphify_path else 'Chưa cài đặt (tùy chọn)'}")
    node_path = shutil.which("node")
    print(f"  {info_mark(bool(node_path))} Môi trường Node.js: {'Sẵn sàng (' + str(node_path) + ')' if node_path else 'Chưa cài đặt (cần cho MCP JS/TS)'}")


def _report_local_ports() -> None:
    critical_ports = {
        5432: "PostgreSQL Database", 8080: "API Gateway",
        8761: "Eureka Discovery Server", 8888: "Spring Cloud Config Server",
        16001: "Config Server Internal", 16002: "Discovery Server Internal",
    }
    occupied = [f"{port} ({svc})" for port, svc in critical_ports.items() if _check_port(port)]
    if occupied:
        print(f"  ℹ️ Cổng cục bộ đang hoạt động/chiếm dụng: {', '.join(occupied)}")
    else:
        print("  ✅ Các cổng microservices chuẩn (5432, 8080, 8761, 8888): Hoàn toàn thông thoáng")


def run_diagnostics():
    print("=" * 80)
    print("🩺 BÁC SĨ CHẨN ĐOÁN HỆ THỐNG AGENT-BASE (ONBOARDING & ENVIRONMENT DIAGNOSTIC)")
    print("=" * 80)
    print(f"📁 Thư mục gốc: {ROOT_DIR}\n")

    errors = _check_runtime_and_git_security(ROOT_DIR)
    has_env = _check_local_env_secrets(ROOT_DIR)
    errors += _check_skills_section(ROOT_DIR)
    _print_operation_guide(has_env)
    errors += _check_core_modules(ROOT_DIR)
    _check_portability(ROOT_DIR)

    print("\n" + "=" * 80)
    if errors == 0:
        print("🏆 KẾT LUẬN: HỆ THỐNG ĐÃ ĐƯỢC CHUẨN HÓA TOÀN DIỆN CHO VIỆC CHUYỂN GIAO MÁY KHÁC!")
        print("=" * 80 + "\n")
        sys.exit(0)
    print(f"⚠️ KẾT LUẬN: PHÁT HIỆN {errors} LỖI CẦN KHẮC PHỤC TRƯỚC KHI BÀN GIAO!")
    print("=" * 80 + "\n")
    sys.exit(1)


if __name__ == "__main__":
    run_diagnostics()
