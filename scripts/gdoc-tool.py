#!/usr/bin/env python3
"""gdoc-tool.py — Unified CLI wrapper for Google Docs inspection & safe image replacement.

Automatically loads and refreshes the OAuth token managed by the Antigravity gdrive plugin
(/Users/ducnvh/.gemini/antigravity/plugin_data/gdrive/token.json) and injects GCLI_ACCESS_TOKEN
when delegating mutations to the gdocs CLI.
"""

import argparse
import json
import os
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

TOKEN_FILE = Path.home() / ".gemini" / "antigravity" / "plugin_data" / "gdrive" / "token.json"
GDRIVE_CLI = Path.home() / ".gemini" / "config" / "plugins" / "gdrive" / "skills" / "gdrive" / "scripts" / "gdrive"
GDOCS_CLI = Path.home() / ".gemini" / "config" / "plugins" / "gdocs" / "skills" / "gdocs" / "scripts" / "gdocs"


def extract_doc_id(url_or_id: str) -> str:
    """Extract the Google Doc ID from a docs.google.com URL or return the ID as-is."""
    match = re.search(r"/document/d/([A-Za-z0-9_-]+)", url_or_id)
    return match.group(1) if match else url_or_id.strip()


def _is_token_expiring(token_data: dict) -> bool:
    expiry_str = token_data.get("token", {}).get("expiry")
    if not expiry_str:
        return False
    try:
        expiry = datetime.fromisoformat(expiry_str.replace("Z", "+00:00"))
        return (expiry - datetime.now(timezone.utc)).total_seconds() < 120
    except ValueError:
        return False


def refresh_gdrive_token() -> None:
    """Trigger gdrive plugin token auto-refresh."""
    if not GDRIVE_CLI.exists():
        raise FileNotFoundError(f"Missing gdrive CLI at {GDRIVE_CLI}")
    proc = subprocess.run([str(GDRIVE_CLI), "readonly", "ls", "--max", "1"], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Token refresh failed: {proc.stderr.strip() or proc.stdout.strip()}")


def load_access_token(force_refresh: bool = False) -> str:
    """Load a valid OAuth access token from plugin_data/gdrive/token.json."""
    if not TOKEN_FILE.exists():
        raise FileNotFoundError(f"Missing token file at {TOKEN_FILE}")

    data = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
    if force_refresh or _is_token_expiring(data):
        refresh_gdrive_token()
        data = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))

    access_token = data.get("token", {}).get("access_token")
    if not access_token:
        raise RuntimeError(f"No access_token found in {TOKEN_FILE}")
    return access_token


def fetch_document_json(doc_id: str) -> dict:
    """Fetch full Google Docs Document JSON via REST API with 401 auto-refresh retry."""
    url = f"https://docs.googleapis.com/v1/documents/{doc_id}"
    ctx = ssl._create_unverified_context()

    for attempt in range(2):
        bearer = load_access_token(force_refresh=(attempt == 1))
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {bearer}"})
        try:
            with urllib.request.urlopen(req, context=ctx, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code == 401 and attempt == 0:
                continue
            raise RuntimeError(f"Docs API HTTP {err.code}: {err.read().decode('utf-8', errors='replace')[:300]}") from err
    raise RuntimeError("Unreachable")


def _iter_paragraphs(doc: dict):
    """Yield (start_idx, end_idx, named_style, text, image_ids) for body paragraphs."""
    for elem in doc.get("body", {}).get("content", []):
        para = elem.get("paragraph")
        if not para:
            continue
        style = para.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")
        parts = []
        img_ids = []
        for run in para.get("elements", []):
            if "textRun" in run:
                parts.append(run["textRun"].get("content", ""))
            if "inlineObjectElement" in run:
                obj_id = run["inlineObjectElement"].get("inlineObjectId")
                if obj_id:
                    img_ids.append(obj_id)
        yield elem.get("startIndex", 0), elem.get("endIndex", 0), style, "".join(parts).strip(), img_ids


def cmd_inspect(args: argparse.Namespace) -> int:
    """Show document title, headings, and inline images matching optional query."""
    doc_id = extract_doc_id(args.doc)
    doc = fetch_document_json(doc_id)
    print(f"Title: {doc.get('title')}")
    print(f"DocID: {doc_id}")

    query = (args.query or "").lower()
    prev_text = ""
    matches = []
    for start, end, style, text, img_ids in _iter_paragraphs(doc):
        is_heading = style.startswith("HEADING_")
        label = prev_text if img_ids and not text else text
        hit = not query or query in text.lower() or query in prev_text.lower()

        if is_heading and hit:
            matches.append(f"[{start}-{end}] ({style}) {text[:100]}")
        elif img_ids and hit:
            matches.append(f"[{start}-{end}] IMAGE {img_ids} <- {label[:90]}")

        if text:
            prev_text = text

    limit = args.limit
    for line in matches[:limit]:
        print(line)
    if len(matches) > limit:
        print(f"... ({len(matches) - limit} more; pass --limit or -q to narrow)")
    return 0


def cmd_read_section(args: argparse.Namespace) -> int:
    """Read text and inline image IDs around a matching heading or phrase."""
    doc_id = extract_doc_id(args.doc)
    doc = fetch_document_json(doc_id)
    query = args.query.lower()

    paragraphs = list(_iter_paragraphs(doc))
    start_pos = next((i for i, p in enumerate(paragraphs) if query in p[3].lower()), None)
    if start_pos is None:
        print(f"No section matching '{args.query}' found.", file=sys.stderr)
        return 1

    start_style = paragraphs[start_pos][2]
    count = 0
    for i in range(start_pos, len(paragraphs)):
        start, end, style, text, img_ids = paragraphs[i]
        if i > start_pos and style.startswith("HEADING_") and style <= start_style:
            break
        if text or img_ids:
            img_tag = f" | images: {img_ids}" if img_ids else ""
            print(f"[{start}-{end}] ({style}) {text}{img_tag}")
            count += 1
            if count >= args.max_lines:
                print(f"... (truncated at {args.max_lines} non-empty paragraphs)")
                break
    return 0


def cmd_replace_image(args: argparse.Namespace) -> int:
    """Replace an inline image safely via gdocs CLI using OAuth access token."""
    doc_id = extract_doc_id(args.doc)
    img_path = Path(args.file).expanduser().resolve()
    if not img_path.is_file():
        raise FileNotFoundError(f"Image file not found: {img_path}")
    if not GDOCS_CLI.exists():
        raise FileNotFoundError(f"Missing gdocs CLI at {GDOCS_CLI}")

    for attempt in range(2):
        bearer = load_access_token(force_refresh=(attempt == 1))
        env = os.environ.copy()
        env["GCLI_ACCESS_TOKEN"] = bearer
        cmd = [
            str(GDOCS_CLI),
            "mutate",
            "replace-image-safe",
            doc_id,
            str(img_path),
            "--image-id",
            args.image_id,
        ]
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if proc.returncode == 0:
            print(proc.stdout.strip() or f"Replaced {args.image_id} in {doc_id} with {img_path.name}")
            return 0
        err_msg = proc.stderr.strip() or proc.stdout.strip()
        if attempt == 0 and ("401" in err_msg or "unauthorized" in err_msg.lower() or "credentials" in err_msg.lower()):
            continue
        raise RuntimeError(f"gdocs replace-image-safe failed: {err_msg}")
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Google Docs API & CLI helper for AI agents.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ins = sub.add_parser("inspect", help="List headings and inline image IDs in a Google Doc.")
    p_ins.add_argument("doc", help="Google Doc URL or ID")
    p_ins.add_argument("-q", "--query", help="Optional filter substring")
    p_ins.add_argument("-l", "--limit", type=int, default=40, help="Max output lines (default: 40)")
    p_ins.set_defaults(func=cmd_inspect)

    p_read = sub.add_parser("read-section", help="Read paragraphs and image IDs in a matching section.")
    p_read.add_argument("doc", help="Google Doc URL or ID")
    p_read.add_argument("-q", "--query", required=True, help="Heading or text query to start reading from")
    p_read.add_argument("--max-lines", type=int, default=60, help="Max paragraphs to print (default: 60)")
    p_read.set_defaults(func=cmd_read_section)

    p_rep = sub.add_parser("replace-image", help="Replace an inline image object ID without cropping.")
    p_rep.add_argument("doc", help="Google Doc URL or ID")
    p_rep.add_argument("--image-id", required=True, help="Inline object ID (e.g. kix.q5whycsvmxp0)")
    p_rep.add_argument("--file", required=True, help="Path to local PNG/JPG file")
    p_rep.set_defaults(func=cmd_replace_image)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
