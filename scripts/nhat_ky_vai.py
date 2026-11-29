"""Nhật ký vi phạm quyền theo vai (dùng chung cho ep-quyen-theo-vai.py và kiem-vung-tri-thuc.py).

Chế độ cảnh báo chỉ in ra stderr, mà stderr của hook thường không ai đọc; không có nhật ký thì không có dữ liệu để
chỉnh vùng và quyền trước khi bật chặn cứng. Mỗi lần hook thấy vi phạm (dù chỉ cảnh báo hay đã chặn) ghi một dòng
JSON vào `<thư mục trạng thái>/vi-pham-vai.jsonl`. Lỗi ghi nhật ký KHÔNG được làm hỏng hook.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

TEN_TEP = "vi-pham-vai.jsonl"


def thu_muc_trang_thai(goc_du_an: Path | None = None) -> Path:
    """AGENT_BASE_STATE_DIR nếu có, không thì <gốc>/.local (cùng quy ước với knowledge_pointer.py)."""
    giá_trị = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    if giá_trị:
        return Path(giá_trị).expanduser().resolve()
    return ((goc_du_an or Path.cwd()) / ".local").resolve()


def ghi_vi_pham(nguon: str, vai: str, cong_cu: str, ly_do: str, quyet_dinh: str,
                goc_du_an: Path | None = None, muc_tieu: str = "") -> None:
    """nguon: 'quyen' hoặc 'vung'; quyet_dinh: 'canh-bao' hoặc 'chan'."""
    try:
        thu_muc = thu_muc_trang_thai(goc_du_an)
        thu_muc.mkdir(parents=True, exist_ok=True)
        dong = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "nguon": nguon,
            "vai": vai,
            "cong_cu": cong_cu,
            "muc_tieu": muc_tieu[:300],
            "quyet_dinh": quyet_dinh,
            "ly_do": ly_do[:500],
        }
        with (thu_muc / TEN_TEP).open("a", encoding="utf-8") as f:
            f.write(json.dumps(dong, ensure_ascii=False) + "\n")
    except Exception:
        pass
