#!/usr/bin/env python3
"""
tim-tai-lieu.py
Tra cứu tài liệu dự án theo MỤC ĐÍCH công việc từ DOC-INDEX.json.

Cách dùng:
  python3 tim-tai-lieu.py -q "đổi lược đồ lưu mã vận đơn" --index DOC-INDEX.json
  python3 tim-tai-lieu.py -q "sửa lỗi phân quyền ws-iam" --index DOC-INDEX.json --json
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

STOPWORDS = {
    "va", "cua", "cho", "voi", "trong", "tren", "duoi", "den", "tu", "tai",
    "la", "de", "khi", "cac", "mot", "nhung", "nay", "do", "bi", "duoc",
    "dang", "lam", "viec", "can", "phai", "doc", "gi", "theo", "ve", "qua",
    "lieu", "file", "the", "and", "for", "with", "from", "into", "on", "in",
    "to", "of", "how", "is", "are", "a", "an", "by", "or",
}

# Từ điển mở rộng song ngữ tổng quát bổ trợ cho bilingual-query.py
# (chỉ dùng thuật ngữ phần mềm / API / tài liệu phổ thông, trọng số thấp hơn từ khóa gốc)
VI_EN_GENERAL: dict[str, list[str]] = {
    "huy": ["cancel", "cancellation"],
    "huy don": ["cancel", "order", "orderserve"],
    "tao don": ["create", "order", "addorder"],
    "tra cuu": ["query", "search", "lookup", "trace"],
    "hanh trinh": ["logistics", "tracking", "trace"],
    "trang thai": ["status", "state"],
    "phan hoi": ["feedback", "response", "callback"],
    "van chuyen": ["logistics", "shipping", "carrier", "delivery"],
    "in nhan": ["print", "printorder", "waybill", "label"],
    "nhan van don": ["waybill", "label", "printorder"],
    "dang ky": ["subscribe", "register"],
    "tim kiem": ["search", "query", "find"],
    "hang loat": ["batch", "bulk"],
    "so do lop": ["class", "design", "diagram"],
    "lop": ["class"],
    "quy uoc": ["convention", "conventions", "standard"],
    "su kien": ["event", "events"],
    "hang doi": ["queue", "dlq", "rabbitmq", "kafka"],
    "ghi chu": ["note", "notes"],
    "thiet ke": ["design", "architecture"],
    "bo loc": ["filter", "criteria"],
    "loc": ["filter"],
    "phan quyen": ["permission", "access", "rbac", "auth"],
    "quyen": ["permission", "access", "role"],
    "xac thuc": ["auth", "authentication", "signature", "digest"],
    "chu ky": ["signature", "digest"],
    "doi soat": ["reconcile", "reconciliation", "doi chieu"],
    "tich hop": ["integration", "integrations"],
    "loi": ["error", "exception", "fault"],
    "ma loi": ["error", "code"],
    "cau hinh": ["config", "configuration", "setting"],
    "huong dan": ["guide", "manual", "runbook"],
    "kiem thu": ["test", "testing", "qa", "contract"],
    "xuat": ["export"],
    "lich su": ["history", "audit", "log"],
    "bao cao": ["report", "reports"],
    "chi tiet": ["detail", "details"],
    "danh sach": ["list"],
    "tong quan": ["overview", "summary", "readme"],
    "nguoi dung": ["user", "staff"],
    "nhan vien": ["staff", "employee"],
    "dong bo": ["sync", "synchronization"],
    "cancel": ["huy"],
    "query": ["tra", "cuu", "tim"],
    "error": ["loi"],
    "filter": ["loc"],
    "export": ["xuat"],
    "history": ["lich", "su"],
    "permission": ["phan", "quyen"],
    "convention": ["quy", "uoc"],
    "conventions": ["quy", "uoc"],
    "event": ["su", "kien"],
    "testing": ["kiem", "thu"],
    "test": ["kiem", "thu"],
}

OVERVIEW_INTENT_WORDS = {
    "readme", "tong quan", "overview", "muc luc", "ban do", "board", "bang cong viec",
}

GENERIC_DIR_TOKENS = {"doc", "docs", "md", "features", "references", "delivery"}
GENERIC_FILENAMES = {"readme", "index"}


def split_camel_case(text: str) -> str:
    """Tách từ dạng camelCase/PascalCase thành các từ riêng trước khi hạ chữ thường."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text or "")
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", s)
    return s


def fold_vi(text: str) -> str:
    """Chuyển tiếng Việt có dấu sang không dấu viết thường."""
    s = (text or "").lower().replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s


def stem_en(tok: str) -> str:
    """Rút gọn hậu tố tiếng Anh đơn giản để khớp tests/testing/test, conventions/convention."""
    if len(tok) < 5 or not tok.isascii():
        return tok
    if tok.endswith("ies") and len(tok) > 5:
        return tok[:-3] + "y"
    if tok.endswith("ing") and len(tok) > 6:
        return tok[:-3]
    if tok.endswith("es") and len(tok) > 5 and tok[-3] in ("s", "x", "z", "h"):
        return tok[:-2]
    if tok.endswith("s") and not tok.endswith("ss") and len(tok) >= 5:
        return tok[:-1]
    return tok


def tokenize(text: str) -> list[str]:
    """Tách từ khóa có nghĩa (tách camelCase, không dấu, bỏ từ nối)."""
    split_text = split_camel_case(text)
    folded = fold_vi(split_text)
    raw = re.findall(r"[a-z0-9]+", folded)
    tokens: list[str] = []
    for tok in raw:
        if len(tok) < 2 and not tok.isdigit():
            continue
        if tok in STOPWORDS:
            continue
        tokens.append(tok)
    return tokens


def extract_date_tokens(text: str) -> set[str]:
    """Trích xuất token ngày tháng chuẩn hóa (date:YYYY-MM-DD, date:MM-DD)."""
    s = fold_vi(text)
    dates: set[str] = set()

    # Dạng YYYY-MM-DD hoặc YYYY/MM/DD
    for y, m, d in re.findall(r"(?<!\d)(20\d{2})[-/](\d{1,2})[-/](\d{1,2})(?!\d)", s):
        mi, di = int(m), int(d)
        if 1 <= mi <= 12 and 1 <= di <= 31:
            dates.add(f"date:{y}-{mi:02d}-{di:02d}")
            dates.add(f"date:{mi:02d}-{di:02d}")

    # Dạng DD/MM/YYYY hoặc DD-MM-YYYY
    for d, m, y in re.findall(r"(?<!\d)(\d{1,2})[-/](\d{1,2})[-/](20\d{2})(?!\d)", s):
        mi, di = int(m), int(d)
        if 1 <= mi <= 12 and 1 <= di <= 31:
            dates.add(f"date:{y}-{mi:02d}-{di:02d}")
            dates.add(f"date:{mi:02d}-{di:02d}")

    # Dạng DD/MM hoặc DD-MM (không liền năm)
    for d, m in re.findall(r"(?<!\d)(\d{1,2})[-/](\d{1,2})(?!\d|[-/]\d)", s):
        mi, di = int(m), int(d)
        if 1 <= mi <= 12 and 1 <= di <= 31:
            dates.add(f"date:{mi:02d}-{di:02d}")

    # Dạng tiếng Việt: "ngay 25 thang 11"
    for d, m in re.findall(r"\bngay\s+(\d{1,2})\s+thang\s+(\d{1,2})\b", s):
        mi, di = int(m), int(d)
        if 1 <= mi <= 12 and 1 <= di <= 31:
            dates.add(f"date:{mi:02d}-{di:02d}")

    return dates


def bigrams(tokens: list[str]) -> set[str]:
    """Tạo tập 2-gram liền nhau."""
    return {f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)}


def trigrams(tokens: list[str]) -> set[str]:
    """Tạo tập 3-gram liền nhau."""
    return {f"{tokens[i]} {tokens[i + 1]} {tokens[i + 2]}" for i in range(len(tokens) - 2)}


def _is_edit_distance_one(a: str, b: str) -> bool:
    """Kiểm tra khoảng cách chỉnh sửa <= 1 cho từ dài >= 5 để chịu lỗi gõ nhẹ."""
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or min(la, lb) < 5:
        return False
    if a == b:
        return True
    # Trường hợp cùng độ dài: 1 ký tự khác hoặc hoán vị 2 ký tự kề nhau (vd: logisitcs vs logistics)
    if la == lb:
        diffs = [i for i in range(la) if a[i] != b[i]]
        if len(diffs) == 1:
            return True
        if len(diffs) == 2 and diffs[1] == diffs[0] + 1:
            return a[diffs[0]] == b[diffs[1]] and a[diffs[1]] == b[diffs[0]]
        return False
    # Trường hợp lệch 1 ký tự (thiếu hoặc dư 1 ký tự)
    short, long_s = (a, b) if la < lb else (b, a)
    i = j = 0
    skipped = False
    while i < len(short) and j < len(long_s):
        if short[i] == long_s[j]:
            i += 1
            j += 1
        elif not skipped:
            skipped = True
            j += 1
        else:
            return False
    return True


_BILINGUAL_EXPANDER: Any = None
_BILINGUAL_LOADED = False


def _get_bilingual_expander():
    """Nạp hàm expand_bilingual_query từ bilingual-query.py cùng thư mục (nếu có)."""
    global _BILINGUAL_EXPANDER, _BILINGUAL_LOADED
    if _BILINGUAL_LOADED:
        return _BILINGUAL_EXPANDER
    _BILINGUAL_LOADED = True
    bq_path = Path(__file__).resolve().parent / "bilingual-query.py"
    if bq_path.is_file():
        try:
            spec = importlib.util.spec_from_file_location("bilingual_query", str(bq_path))
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                _BILINGUAL_EXPANDER = getattr(mod, "expand_bilingual_query", None)
        except Exception:
            _BILINGUAL_EXPANDER = None
    return _BILINGUAL_EXPANDER


def expand_query_tokens(query: str) -> tuple[list[str], list[str]]:
    """
    Trả về (orig_tokens, expanded_tokens).
    expanded_tokens chỉ chứa các từ mở rộng song ngữ chưa có trong orig_tokens.
    """
    orig_tokens = tokenize(query)
    orig_set = set(orig_tokens)
    expanded_set: set[str] = set()

    # 1. Mở rộng qua bilingual-query.py (CORE_MAPPINGS + synonyms.json) nếu có
    expander = _get_bilingual_expander()
    if expander is not None:
        try:
            res = expander(query)
            for raw_tok in res.get("expanded_en_code_tokens") or []:
                for sub_tok in tokenize(raw_tok):
                    if sub_tok not in orig_set:
                        expanded_set.add(sub_tok)
        except Exception:
            pass

    # 2. Mở rộng qua từ điển song ngữ tổng quát VI_EN_GENERAL
    norm_q = " " + " ".join(orig_tokens) + " "
    for vi_phrase, en_list in VI_EN_GENERAL.items():
        if f" {vi_phrase} " in norm_q:
            for en_tok in en_list:
                for sub_tok in tokenize(en_tok):
                    if sub_tok not in orig_set:
                        expanded_set.add(sub_tok)

    return orig_tokens, sorted(expanded_set)


def score_field(
    orig_tokens: list[str],
    expanded_tokens: list[str],
    orig_bg: set[str],
    orig_tg: set[str],
    orig_phrase: str,
    field_text: str,
    weight: float,
    idf_map: dict[str, float] | None = None,
    allow_fuzzy: bool = False,
) -> float:
    """Tính điểm khớp của một trường tài liệu với từ khóa gốc, mở rộng, cụm từ và IDF."""
    if not field_text or not orig_tokens:
        return 0.0
    f_tokens = tokenize(field_text)
    if not f_tokens:
        return 0.0
    f_set = set(f_tokens)
    f_stems = {stem_en(ft) for ft in f_set}
    f_bg = bigrams(f_tokens)
    f_tg = trigrams(f_tokens) if len(orig_tg) > 0 else set()
    joined = " ".join(f_tokens)

    def _idf(tok: str) -> float:
        return idf_map.get(tok, 1.0) if idf_map else 1.0

    # 1. Điểm từ khóa gốc (trọng số 1.0 * IDF)
    orig_hits = 0.0
    weighted_hits = 0.0
    for t in orig_tokens:
        idf_w = _idf(t)
        t_stem = stem_en(t)
        if t in f_set or t_stem in f_stems:
            orig_hits += 1.0
            weighted_hits += idf_w
        elif len(t) >= 4 and t in joined:
            orig_hits += 0.6
            weighted_hits += 0.6 * idf_w
        elif allow_fuzzy and len(t) >= 5:
            # Kiểm tra lỗi chính tả nhẹ (khoảng cách <= 1) trên trường quan trọng
            if any(_is_edit_distance_one(t, ft) for ft in f_set):
                orig_hits += 0.65
                weighted_hits += 0.65 * idf_w

    # 2. Điểm từ khóa mở rộng song ngữ (trọng số 0.75 * IDF, vẫn thấp hơn từ khóa gốc 1.0)
    exp_weighted_hits = 0.0
    exp_raw_hits = 0.0
    for t in expanded_tokens:
        idf_w = min(2.5, _idf(t))
        t_stem = stem_en(t)
        if t in f_set or t_stem in f_stems:
            exp_raw_hits += 1.0
            exp_weighted_hits += 0.75 * idf_w
        elif len(t) >= 4 and t in joined:
            exp_raw_hits += 0.5
            exp_weighted_hits += 0.40 * idf_w

    if weighted_hits == 0 and exp_weighted_hits == 0:
        return 0.0

    # 3. Điểm cụm từ liền nhau (bigram, trigram, và nguyên cụm truy vấn)
    bg_hits = len(orig_bg & f_bg)
    tg_hits = len(orig_tg & f_tg)
    phrase_bonus = 0.0
    if orig_phrase and len(orig_tokens) >= 2 and orig_phrase in joined:
        phrase_bonus = weight * 3.0

    # Độ phủ từ khóa gốc
    coverage = orig_hits / max(len(set(orig_tokens)), 1)
    # Nếu chỉ khớp từ mở rộng, độ phủ tính nhẹ hơn
    if orig_hits == 0 and exp_raw_hits > 0:
        coverage = min(0.6, exp_raw_hits / max(len(set(orig_tokens)) * 2, 1))

    return (
        (weighted_hits * weight)
        + (exp_weighted_hits * weight)
        + (bg_hits * weight * 2.5)
        + (tg_hits * weight * 3.5)
        + phrase_bonus
        + (coverage * weight * 1.2)
    )


def pick_best_section(doc: dict[str, Any], orig_tokens: list[str], expanded_tokens: list[str]) -> tuple[str, int]:
    """Chọn đầu mục liên quan nhất và số dòng của nó trong tài liệu."""
    sections = doc.get("sections") or []
    if not sections:
        return doc.get("title", ""), 1

    best_sec = sections[0]
    best_score = -1.0
    q_bg = bigrams(orig_tokens)
    q_tg = trigrams(orig_tokens)
    q_phrase = " ".join(orig_tokens)
    for sec in sections:
        s = score_field(
            orig_tokens,
            expanded_tokens,
            q_bg,
            q_tg,
            q_phrase,
            sec.get("title", ""),
            1.0,
        )
        if s > best_score:
            best_score = s
            best_sec = sec
    return best_sec.get("title", ""), int(best_sec.get("line", 1))


def _split_path_signals(rel_path: str) -> tuple[str, str]:
    """Tách đường dẫn thành (tên_tệp_không_đuôi, tên_thư_mục_có_nghĩa)."""
    p = Path(rel_path)
    stem_low = p.stem.lower()
    filename_text = "" if stem_low in GENERIC_FILENAMES else p.stem.replace("-", " ").replace("_", " ").replace(".", " ")

    dir_parts = [
        part.replace("-", " ").replace("_", " ").replace(".", " ")
        for part in p.parts[:-1]
        if part.lower() not in GENERIC_DIR_TOKENS
    ]
    dirname_text = " ".join(dir_parts)
    return filename_text, dirname_text


_IDF_BAG_CACHE: dict[int, tuple[int, list[set[str]]]] = {}


def _build_idf_map(index_id: int, docs: list[dict[str, Any]], tokens_to_score: list[str]) -> dict[str, float]:
    """Tính IDF nhẹ trên kho tài liệu (có cache theo index_id) để giảm nhiễu từ phổ biến."""
    if not docs or not tokens_to_score:
        return {}
    n_docs = len(docs)
    cached = _IDF_BAG_CACHE.get(index_id)
    if cached and cached[0] == n_docs:
        doc_token_sets = cached[1]
    else:
        doc_token_sets = []
        for doc in docs:
            bag_text = " ".join([
                doc.get("path", "").replace("/", " ").replace("-", " ").replace("_", " "),
                doc.get("title", ""),
                doc.get("purpose", ""),
                " ".join(doc.get("read_when") or []),
                " ".join(doc.get("keywords") or []),
                " ".join(s.get("title", "") for s in (doc.get("sections") or [])),
            ])
            toks = set(tokenize(bag_text))
            toks.update(stem_en(t) for t in list(toks))
            doc_token_sets.append(toks)
        _IDF_BAG_CACHE[index_id] = (n_docs, doc_token_sets)

    target_set = set(tokens_to_score) | {stem_en(t) for t in tokens_to_score}
    df: dict[str, int] = {t: 0 for t in target_set}
    for doc_tokens in doc_token_sets:
        for t in target_set & doc_tokens:
            df[t] += 1

    idf_map: dict[str, float] = {}
    for t in tokens_to_score:
        count = max(df.get(t, 0), df.get(stem_en(t), 0))
        raw_idf = math.log(1.0 + n_docs / (1.0 + count))
        # Chuẩn hóa về khoảng [0.6, 3.0] để không triệt tiêu hoàn toàn từ phổ biến nhưng ưu tiên rõ từ hiếm
        idf_map[t] = max(0.6, min(3.0, raw_idf * 0.65))
    return idf_map


def _has_overview_intent(query: str) -> bool:
    """Kiểm tra câu hỏi có chủ đích tìm tài liệu tổng quan/mục lục/README hay không."""
    q_fold = " " + " ".join(re.findall(r"[a-z0-9]+", fold_vi(query))) + " "
    return any(f" {kw} " in q_fold for kw in OVERVIEW_INTENT_WORDS)


def search_docs(
    index_data: dict[str, Any],
    query: str,
    limit: int = 5,
    include_superseded: bool = False,
) -> list[dict[str, Any]]:
    """Xếp hạng tài liệu theo mục đích, tên tệp, cụm từ, song ngữ Việt-Anh và trạng thái."""
    orig_tokens, expanded_tokens = expand_query_tokens(query)
    q_dates = extract_date_tokens(query)
    if not orig_tokens and not q_dates:
        return []

    q_bg = bigrams(orig_tokens)
    q_tg = trigrams(orig_tokens)
    q_phrase = " ".join(orig_tokens)
    overview_intent = _has_overview_intent(query)
    q_fold = fold_vi(query)

    docs = index_data.get("documents") or []
    idf_map = _build_idf_map(id(index_data), docs, orig_tokens + expanded_tokens)
    scored: list[tuple[int, float, dict[str, Any]]] = []

    for doc in docs:
        status = (doc.get("status") or "active").lower()
        is_superseded = status in ("superseded", "thay thế", "thay_the")
        if not include_superseded and is_superseded:
            continue

        rel_path = doc.get("path", "")
        filename_text, dirname_text = _split_path_signals(rel_path)

        rw_text = " ; ".join(doc.get("read_when") or [])
        kw_text = " ".join(doc.get("keywords") or [])
        title_text = doc.get("title", "")
        purpose_text = f"{doc.get('purpose', '')} {doc.get('scope', '')}"
        sec_text = " ; ".join(s.get("title", "") for s in (doc.get("sections") or []))

        s_rw = score_field(orig_tokens, expanded_tokens, q_bg, q_tg, q_phrase, rw_text, 9.5, idf_map, allow_fuzzy=True)
        s_fn = score_field(orig_tokens, expanded_tokens, q_bg, q_tg, q_phrase, filename_text, 7.5, idf_map, allow_fuzzy=True)
        s_kw = score_field(orig_tokens, expanded_tokens, q_bg, q_tg, q_phrase, kw_text, 6.5, idf_map, allow_fuzzy=True)
        s_tit = score_field(orig_tokens, expanded_tokens, q_bg, q_tg, q_phrase, title_text, 6.0, idf_map, allow_fuzzy=True)
        s_pur = score_field(orig_tokens, expanded_tokens, q_bg, q_tg, q_phrase, purpose_text, 5.0, idf_map)
        s_dir = score_field(orig_tokens, expanded_tokens, q_bg, q_tg, q_phrase, dirname_text, 3.5, idf_map)
        s_sec = score_field(orig_tokens, expanded_tokens, q_bg, q_tg, q_phrase, sec_text, 3.0, idf_map)

        total = s_rw + s_fn + s_kw + s_tit + s_pur + s_dir + s_sec

        # Khớp ngày tháng (vd: câu hỏi "25/11" khớp với tên tệp "note-uc04-2026-11-25.md")
        if q_dates:
            path_dates = extract_date_tokens(rel_path)
            title_dates = extract_date_tokens(title_text)
            body_dates = extract_date_tokens(f"{purpose_text} {rw_text} {sec_text}")
            exact_full_dates = {d for d in q_dates if len(d) == 15}  # date:YYYY-MM-DD
            if exact_full_dates & (path_dates | title_dates):
                total += 22.0
            elif q_dates & (path_dates | title_dates):
                total += 16.0
            elif q_dates & body_dates:
                total += 8.0

        if total <= 0:
            continue

        # Điều chỉnh cấu trúc: ưu tiên tài liệu cụ thể, phạt README/tài liệu chung khi không hỏi tổng quan
        p_low = rel_path.lower()
        if "/phan-tich-agentbase/" in p_low and "agentbase" not in q_fold:
            total *= 0.45
        elif "/test-case/" in p_low or "/testlink/" in p_low:
            total *= 0.65
        elif "/_ban-ghi/" in p_low:
            total *= 0.6
        elif "/notes/inbox/" in p_low and not any(w in q_fold for w in ("note", "ghi chu", "inbox")):
            total *= 0.72
        elif "/delivery/handover/" in p_low and not any(w in q_fold for w in ("handover", "ban giao")):
            total *= 0.85

        if not overview_intent:
            if p_low in ("readme.md", "doc/readme.md", "doc/features/readme.md", "doc/architecture/readme.md"):
                total *= 0.45
            elif p_low.endswith("/readme.md") or p_low.endswith("/index.md") or p_low == "index.md":
                total *= 0.65
            elif p_low.endswith("/ban-do-tai-lieu.md") or p_low.endswith("/board.md"):
                total *= 0.60

        if not doc.get("suy-ra", True):
            total *= 1.08

        # Tài liệu superseded luôn bị phạt điểm nặng và luôn xếp sau bản hiện hành
        if is_superseded:
            total *= 0.15

        sec_title, sec_line = pick_best_section(doc, orig_tokens, expanded_tokens)
        rounded_score = round(total, 2)
        scored.append((
            1 if is_superseded else 0,
            -rounded_score,
            {
                "path": rel_path,
                "line": sec_line,
                "locator": f"{rel_path}:{sec_line}",
                "section": sec_title,
                "purpose": doc.get("purpose", ""),
                "read_when": doc.get("read_when") or [],
                "status": status,
                "suy-ra": bool(doc.get("suy-ra", False)),
                "score": rounded_score,
            },
        ))

    # Đảm bảo điểm hiển thị của tài liệu superseded luôn nhỏ hơn bản hiện hành thấp nhất
    active_scores = [item[2]["score"] for item in scored if item[0] == 0]
    if active_scores:
        min_active = min(active_scores)
        adjusted: list[tuple[int, float, dict[str, Any]]] = []
        for is_sup, neg_sc, meta in scored:
            if is_sup == 1 and meta["score"] >= min_active:
                capped = round(max(0.01, min_active * 0.8), 2)
                meta["score"] = capped
                adjusted.append((is_sup, -capped, meta))
            else:
                adjusted.append((is_sup, neg_sc, meta))
        scored = adjusted

    scored.sort(key=lambda x: (x[0], x[1], x[2]["path"]))
    return [item for _, _, item in scored[:limit]]


def main() -> int:
    parser = argparse.ArgumentParser(description="Tra cứu tài liệu dự án theo mục đích công việc")
    parser.add_argument("-q", "--query", required=True, help="Mô tả việc đang làm")
    parser.add_argument("--index", default="DOC-INDEX.json", help="Đường dẫn tới DOC-INDEX.json")
    parser.add_argument("--limit", type=int, default=5, help="Số tài liệu tối đa trả về (mặc định 5)")
    parser.add_argument("--include-superseded", action="store_true", help="Bao gồm cả tài liệu đã thay thế")
    parser.add_argument("--json", action="store_true", help="Xuất JSON cho hook/script")
    args = parser.parse_args()

    index_path = Path(args.index)
    if not index_path.is_file():
        sys.stderr.write(f"Lỗi: Không tìm thấy file mục lục: {args.index}\n")
        return 2

    index_data = json.loads(index_path.read_text(encoding="utf-8"))
    hits = search_docs(
        index_data,
        args.query,
        limit=max(1, min(args.limit, 10)),
        include_superseded=args.include_superseded,
    )

    if args.json:
        print(json.dumps({"query": args.query, "count": len(hits), "results": hits}, indent=2, ensure_ascii=False))
        return 0

    if not hits:
        print(f"Không tìm thấy tài liệu phù hợp cho: '{args.query}'")
        return 0

    print(f"Tài liệu gợi ý theo mục đích ('{args.query}', top {len(hits)}):")
    for i, h in enumerate(hits, 1):
        rw_str = " | ".join(h["read_when"][:2]) if h["read_when"] else "—"
        tag = " [suy-ra]" if h["suy-ra"] else ""
        print(f"  {i}. {h['locator']}{tag} (điểm: {h['score']})")
        print(f"     Mục đích: {h['purpose']}")
        print(f"     Đọc khi: {rw_str}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
