#!/usr/bin/env python3
"""
bash_ghi_file.py
Phân tích chuỗi lệnh Bash/shell để phát hiện thao tác GHI, XÓA, hoặc ĐỔI tệp
và trích xuất danh sách đường dẫn đích (cùng các trường hợp chưa xác định chắc chắn).

Không dùng đường dẫn tuyệt đối cố định; toàn bộ chú thích bằng tiếng Việt.
"""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple


# Các đường dẫn thiết bị vô hại không cần coi là ghi file dự án
_THIET_BI_VO_HAI = frozenset({
    "/dev/null",
    "/dev/stdout",
    "/dev/stderr",
    "/dev/tty",
    "nul",
    "NUL",
})

# Các lệnh shell lồng nhau cần bóc tách phần mã bên trong (-c)
_SHELL_WRAPPERS = frozenset({"bash", "sh", "zsh", "dash", "ksh"})

# Các trình thông dịch có thể chạy mã nội tuyến (-c / -e) mở file để ghi
_INTERPRETERS = frozenset({"python", "python3", "python2", "node", "nodejs", "ruby"})

# Tệp giả danh đặc biệt không phải đường dẫn file
_KHONG_PHAI_FILE = frozenset({"-", "--"})


@dataclass
class KetQuaPhanTichBash:
    """Kết quả phân tích một chuỗi lệnh Bash."""
    co_ghi_file: bool = False
    duong_dan_ghi: List[str] = field(default_factory=list)
    khong_chac: List[str] = field(default_factory=list)
    lenh_con: List[str] = field(default_factory=list)
    ly_do: List[str] = field(default_factory=list)

    def hop_nhat(self, khac: "KetQuaPhanTichBash") -> None:
        """Gộp kết quả từ một lệnh con hoặc shell lồng nhau."""
        if khac.co_ghi_file:
            self.co_ghi_file = True
        for p in khac.duong_dan_ghi:
            if p not in self.duong_dan_ghi:
                self.duong_dan_ghi.append(p)
        for u in khac.khong_chac:
            if u not in self.khong_chac:
                self.khong_chac.append(u)
        for l_con in khac.lenh_con:
            if l_con not in self.lenh_con:
                self.lenh_con.append(l_con)
        for r in khac.ly_do:
            if r not in self.ly_do:
                self.ly_do.append(r)


@dataclass
class _Token:
    """Một token đã tách kèm thông tin có dấu nháy hay không."""
    gia_tri: str
    co_nhay: bool = False
    nhay_don: bool = False
    tho: str = ""


def _tach_lenh_con(command: str) -> List[Tuple[str, str]]:
    """Tách chuỗi lệnh Bash thành các cặp (toan_tu_truoc, lenh_con).

    Tôn trọng dấu nháy đơn '...', dấu nháy kép "...", ký tự thoát \\,
    biểu thức $(...) và dấu nháy ngược `...`.
    """
    ket_qua: List[Tuple[str, str]] = []
    buf: List[str] = []
    i = 0
    n = len(command)
    in_single = False
    in_double = False
    paren_depth = 0
    backtick = False
    pending_op = ""

    while i < n:
        ch = command[i]

        if in_single:
            buf.append(ch)
            if ch == "'":
                in_single = False
            i += 1
            continue

        if ch == "\\" and not in_single:
            buf.append(ch)
            if i + 1 < n:
                buf.append(command[i + 1])
                i += 2
            else:
                i += 1
            continue

        if in_double:
            buf.append(ch)
            if ch == '"':
                in_double = False
            elif ch == "$" and i + 1 < n and command[i + 1] == "(":
                paren_depth += 1
                buf.append("(")
                i += 2
                continue
            i += 1
            continue

        # Ngoài dấu nháy
        if ch == "'":
            in_single = True
            buf.append(ch)
            i += 1
            continue

        if ch == '"':
            in_double = True
            buf.append(ch)
            i += 1
            continue

        if ch == "`":
            backtick = not backtick
            buf.append(ch)
            i += 1
            continue

        if ch == "$" and i + 1 < n and command[i + 1] == "(":
            paren_depth += 1
            buf.append("$(")
            i += 2
            continue

        if paren_depth > 0:
            if ch == "(":
                paren_depth += 1
            elif ch == ")":
                paren_depth -= 1
            buf.append(ch)
            i += 1
            continue

        if backtick:
            buf.append(ch)
            i += 1
            continue

        # Các toán tử tách lệnh ở cấp ngoài cùng
        two = command[i:i + 2]
        if two in ("&&", "||", "|&"):
            seg = "".join(buf).strip()
            if seg:
                ket_qua.append((pending_op, seg))
            buf.clear()
            pending_op = two
            i += 2
            continue

        if ch in (";", "|", "\n"):
            # Phân biệt toán tử `>|` (ghi đè noclobber) với đường ống `|`
            if ch == "|" and i > 0 and command[i - 1] == ">":
                buf.append(ch)
                i += 1
                continue
            seg = "".join(buf).strip()
            if seg:
                ket_qua.append((pending_op, seg))
            buf.clear()
            pending_op = ch
            i += 1
            continue

        if ch == "&":
            # Phân biệt & nền với >& hoặc &>
            prev = command[i - 1] if i > 0 else ""
            nxt = command[i + 1] if i + 1 < n else ""
            if prev not in (">", "<") and nxt != ">":
                seg = "".join(buf).strip()
                if seg:
                    ket_qua.append((pending_op, seg))
                buf.clear()
                pending_op = "&"
                i += 1
                continue

        buf.append(ch)
        i += 1

    seg = "".join(buf).strip()
    if seg:
        ket_qua.append((pending_op, seg))

    return ket_qua


def _tokenize_lenh(segment: str) -> List[_Token]:
    """Tách một lệnh con thành danh sách token, giữ nguyên dấu nháy để phân biệt chuyển hướng."""
    tokens: List[_Token] = []
    i = 0
    n = len(segment)

    while i < n:
        while i < n and segment[i].isspace():
            i += 1
        if i >= n:
            break

        # Kiểm tra toán tử chuyển hướng ở cấp ngoài dấu nháy
        m_redir = re.match(r"^(?:[0-9]+|&)?(?:>>|>\||<>|>|<<<|<<|<)(?:&[0-9]+|&-)?", segment[i:])
        if m_redir:
            op = m_redir.group(0)
            tokens.append(_Token(gia_tri=op, co_nhay=False, tho=op))
            i += len(op)
            continue

        buf: List[str] = []
        raw_buf: List[str] = []
        co_nhay = False
        nhay_don = False
        in_single = False
        in_double = False
        paren_depth = 0

        while i < n:
            ch = segment[i]

            if in_single:
                raw_buf.append(ch)
                if ch == "'":
                    in_single = False
                else:
                    buf.append(ch)
                i += 1
                continue

            if ch == "\\":
                raw_buf.append(ch)
                if i + 1 < n:
                    raw_buf.append(segment[i + 1])
                    buf.append(segment[i + 1])
                    i += 2
                else:
                    i += 1
                continue

            if in_double:
                raw_buf.append(ch)
                if ch == '"':
                    in_double = False
                else:
                    buf.append(ch)
                i += 1
                continue

            if ch == "'":
                co_nhay = True
                nhay_don = True
                in_single = True
                raw_buf.append(ch)
                i += 1
                continue

            if ch == '"':
                co_nhay = True
                in_double = True
                raw_buf.append(ch)
                i += 1
                continue

            if ch == "$" and i + 1 < n and segment[i + 1] == "(":
                paren_depth += 1
                buf.append("$(")
                raw_buf.append("$(")
                i += 2
                continue

            if paren_depth > 0:
                if ch == "(":
                    paren_depth += 1
                elif ch == ")":
                    paren_depth -= 1
                buf.append(ch)
                raw_buf.append(ch)
                i += 1
                continue

            if ch.isspace():
                break

            # Gặp toán tử chuyển hướng dính liền (vd: echo hi>file.txt)
            if ch in (">", "<"):
                break
            if ch.isdigit() and i + 1 < n and segment[i + 1] in (">", "<") and not buf:
                break
            if ch == "&" and i + 1 < n and segment[i + 1] == ">" and not buf:
                break

            buf.append(ch)
            raw_buf.append(ch)
            i += 1

        tokens.append(_Token(
            gia_tri="".join(buf),
            co_nhay=co_nhay,
            nhay_don=nhay_don,
            tho="".join(raw_buf),
        ))

    return tokens


def _la_duong_dan_khong_chac(token: _Token) -> bool:
    """Kiểm tra token đường dẫn có chứa biến, command substitution hoặc glob lạ không."""
    val = token.gia_tri
    if not val:
        return True
    if not token.nhay_don:
        if "$" in val or "`" in val:
            return True
    if any(ch in val for ch in ("*", "?", "[")):
        return True
    if val.startswith("~"):
        return True
    return False


def _chuan_hoa_voi_cwd(path_str: str, cwd_rel: str) -> str:
    """Gắn thư mục làm việc tương đối (từ cd trước đó) vào đường dẫn đích."""
    clean = path_str.replace("\\", "/").strip()
    if not clean:
        return clean
    if clean.startswith("/"):
        return clean
    if cwd_rel and cwd_rel != ".":
        joined = posixpath.normpath(posixpath.join(cwd_rel, clean))
    else:
        joined = posixpath.normpath(clean)
    return joined


def _ghi_nhan_dich(
    token: _Token,
    cwd_rel: Optional[str],
    ket_qua: KetQuaPhanTichBash,
    nguon: str,
) -> None:
    """Ghi nhận một đích ghi/xóa/đổi vào kết quả (xác định hoặc không chắc)."""
    val = token.gia_tri.strip()
    if not val or val in _KHONG_PHAI_FILE or val in _THIET_BI_VO_HAI:
        return
    is_abs = val.startswith("/")
    if (cwd_rel is None and not is_abs) or _la_duong_dan_khong_chac(token):
        ket_qua.co_ghi_file = True
        label = val or token.tho or "<khong-ro>"
        if label not in ket_qua.khong_chac:
            ket_qua.khong_chac.append(label)
        ket_qua.ly_do.append(f"{nguon}: đường dẫn chưa xác định ({label})")
        return

    norm = _chuan_hoa_voi_cwd(val, cwd_rel)
    ket_qua.co_ghi_file = True
    if norm not in ket_qua.duong_dan_ghi:
        ket_qua.duong_dan_ghi.append(norm)
    ket_qua.ly_do.append(f"{nguon}: {norm}")


def _trich_xuat_chuyen_huong(
    tokens: List[_Token],
    cwd_rel: Optional[str],
    ket_qua: KetQuaPhanTichBash,
) -> List[_Token]:
    """Tách các toán tử chuyển hướng ghi (`>`, `>>`, `>|`, `<>`, `2>`, `&>`) khỏi danh sách token.

    Trả về danh sách token còn lại của lệnh chính.
    """
    con_lai: List[_Token] = []
    i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i]
        if not tok.co_nhay:
            # Chuyển hướng đầu ra dạng `2>&1` hoặc `>&2` không ghi file
            if re.match(r"^(?:[0-9]+|&)?>(?:&[0-9]+|&-)$", tok.gia_tri):
                i += 1
                continue
            # Chuyển hướng ghi file: >, >>, >|, <>, 1>, 2>, &>, &>>
            if re.match(r"^(?:[0-9]+|&)?(?:>>|>\||<>|>)$", tok.gia_tri):
                if i + 1 < n:
                    _ghi_nhan_dich(tokens[i + 1], cwd_rel, ket_qua, f"chuyển hướng '{tok.gia_tri}'")
                    i += 2
                else:
                    ket_qua.co_ghi_file = True
                    ket_qua.khong_chac.append("<thieu-dich>")
                    i += 1
                continue
            # Chuyển hướng đọc: <, <<, <<<
            if re.match(r"^(?:[0-9]+)?(?:<<<|<<|<)(?:&[0-9]+|&-)?$", tok.gia_tri):
                if "&" in tok.gia_tri:
                    i += 1
                else:
                    i += 2 if i + 1 < n else 1
                continue

        con_lai.append(tok)
        i += 1
    return con_lai


def _bo_qua_tien_to_lenh(tokens: List[_Token]) -> List[_Token]:
    """Bỏ qua biến môi trường đầu lệnh (VAR=val) và tiền tố như env, sudo, command, time, nice."""
    idx = 0
    n = len(tokens)
    while idx < n:
        tok = tokens[idx]
        if not tok.co_nhay and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok.gia_tri):
            idx += 1
            continue
        base = posixpath.basename(tok.gia_tri)
        if base in ("env", "command", "time", "nohup", "sudo", "nice"):
            idx += 1
            # Bỏ qua cờ của env/sudo/nice nếu có
            while idx < n and tokens[idx].gia_tri.startswith("-") and tokens[idx].gia_tri != "--":
                idx += 1
            if idx < n and tokens[idx].gia_tri == "--":
                idx += 1
            continue
        break
    return tokens[idx:]


def _phan_tich_ma_noi_tuyen(
    ngon_ngu: str,
    code: str,
    cwd_rel: Optional[str],
    ket_qua: KetQuaPhanTichBash,
) -> None:
    """Phát hiện thao tác mở file để ghi trong mã dòng lệnh python/node/ruby (-c / -e)."""
    if ngon_ngu.startswith("python"):
        # 1. open(path, 'w'|'a'|'x'|'r+'|...) hoặc open(path, mode='w')
        for m in re.finditer(
            r"""open\(\s*(['"])([^'"]+)\1\s*,\s*(?:mode\s*=\s*)?(['"])([wax+][^'"]*|[rbt]*\+[^'"]*)\3""",
            code,
        ):
            _ghi_nhan_dich(_Token(m.group(2)), cwd_rel, ket_qua, f"{ngon_ngu} -c open()")
            return_seen = True

        # Trường hợp open(var, 'w') không phải chuỗi tĩnh (kể cả ghép chuỗi)
        for m in re.finditer(
            r"""open\(\s*([^,)]+)\s*,\s*(?:mode\s*=\s*)?(['"])([wax+][^'"]*|[rbt]*\+[^'"]*)\2""",
            code,
        ):
            label = m.group(1).strip()
            if not re.fullmatch(r"""(['"])[^'"]+\1""", label):
                ket_qua.co_ghi_file = True
                if label not in ket_qua.khong_chac:
                    ket_qua.khong_chac.append(label)
                ket_qua.ly_do.append(f"{ngon_ngu} -c open() đích động: {label}")

        # 2. Path('...').write_text / write_bytes / open('w') / unlink / touch / mkdir / rename
        for m in re.finditer(
            r"""Path\(\s*(['"])([^'"]+)\1\s*\)\.(?:write_text|write_bytes|unlink|touch|mkdir|rmdir|rename|replace|open\([^)]*['"][wax+])""",
            code,
        ):
            _ghi_nhan_dich(_Token(m.group(2)), cwd_rel, ket_qua, f"{ngon_ngu} -c Path")

        # 3. os.remove / os.unlink / os.mkdir / os.makedirs / shutil.copy* / shutil.move / shutil.rmtree
        for m in re.finditer(
            r"""(?:os\.(?:remove|unlink|mkdir|makedirs|rmdir|rename|replace)|shutil\.(?:copy|copy2|copyfile|copytree|move|rmtree))\(\s*(['"])([^'"]+)\1(?=\s*[,)])(?:\s*,\s*(['"])([^'"]+)\3(?=\s*[,)]))?""",
            code,
        ):
            if m.group(4):
                _ghi_nhan_dich(_Token(m.group(4)), cwd_rel, ket_qua, f"{ngon_ngu} -c shutil/os")
            else:
                _ghi_nhan_dich(_Token(m.group(2)), cwd_rel, ket_qua, f"{ngon_ngu} -c shutil/os")

        # Nếu có lời gọi ghi file nhưng không khớp đường dẫn tĩnh nào
        if not ket_qua.duong_dan_ghi and not ket_qua.khong_chac:
            if re.search(
                r"""\b(?:write_text|write_bytes|shutil\.(?:copy|move|rmtree)|os\.(?:remove|unlink|rmdir|rename|replace|write))\b""",
                code,
            ):
                ket_qua.co_ghi_file = True
                ket_qua.khong_chac.append(f"{ngon_ngu}-c-dynamic")
                ket_qua.ly_do.append(f"{ngon_ngu} -c có thao tác ghi/xóa file động")

    elif ngon_ngu in ("node", "nodejs"):
        node_fs_prefix = (
            r"""(?:fs|require\(\s*['"`]fs['"`]\s*\))(?:\.promises)?\."""
            r"""(?:writeFileSync|writeFile|appendFileSync|appendFile|createWriteStream|unlinkSync|unlink|rmSync|rm|mkdirSync|mkdir|renameSync|rename|copyFileSync|copyFile)"""
        )
        for m in re.finditer(
            node_fs_prefix + r"""\(\s*(['"`])([^'"`]+)\1(?=\s*[,)])(?:\s*,\s*(['"`])([^'"`]+)\3(?=\s*[,)]))?""",
            code,
        ):
            func_text = m.group(0)
            if ("rename" in func_text or "copyFile" in func_text) and m.group(4):
                _ghi_nhan_dich(_Token(m.group(4)), cwd_rel, ket_qua, f"{ngon_ngu} -e")
            else:
                _ghi_nhan_dich(_Token(m.group(2)), cwd_rel, ket_qua, f"{ngon_ngu} -e")
        if not ket_qua.duong_dan_ghi and not ket_qua.khong_chac:
            if re.search(node_fs_prefix + r"\b", code):
                ket_qua.co_ghi_file = True
                ket_qua.khong_chac.append(f"{ngon_ngu}-e-dynamic")
                ket_qua.ly_do.append(f"{ngon_ngu} -e có thao tác ghi/xóa file động")

    elif ngon_ngu == "ruby":
        for m in re.finditer(
            r"""(?:File\.(?:write|open|delete|unlink|rename)|FileUtils\.(?:cp|mv|rm|rm_rf|mkdir_p|touch))\(\s*(['"])([^'"]+)\1(?=\s*[,)])""",
            code,
        ):
            _ghi_nhan_dich(_Token(m.group(2)), cwd_rel, ket_qua, "ruby -e")
        if not ket_qua.duong_dan_ghi and not ket_qua.khong_chac:
            if re.search(r"""(?:File\.(?:write|delete|unlink|rename)|FileUtils\.(?:cp|mv|rm|mkdir_p|touch))""", code):
                ket_qua.co_ghi_file = True
                ket_qua.khong_chac.append("ruby-e-dynamic")
                ket_qua.ly_do.append("ruby -e có thao tác ghi/xóa file động")


def _loc_doi_so_tuy_chon(
    args: List[_Token],
    co_gia_tri: frozenset = frozenset(),
) -> Tuple[List[_Token], List[_Token]]:
    """Tách danh sách đối số thành (flags, positional_args), xử lý cờ có giá trị đi kèm."""
    flags: List[_Token] = []
    pos: List[_Token] = []
    i = 0
    end_of_opts = False
    while i < len(args):
        tok = args[i]
        if not end_of_opts and tok.gia_tri == "--":
            end_of_opts = True
            i += 1
            continue
        if not end_of_opts and tok.gia_tri.startswith("-") and tok.gia_tri != "-":
            flags.append(tok)
            if tok.gia_tri in co_gia_tri and i + 1 < len(args):
                flags.append(args[i + 1])
                i += 2
                continue
            i += 1
            continue
        pos.append(tok)
        i += 1
    return flags, pos


def _la_co_ma_noi_tuyen(tok_val: str, code_flag: str) -> bool:
    """Kiểm tra cờ đơn hoặc cờ gộp kết thúc bằng c/e (vd -uc, -Bc, -pe) hay --eval."""
    if tok_val in (code_flag, "--eval"):
        return True
    if not tok_val.startswith("-") or tok_val.startswith("--") or len(tok_val) < 2:
        return False
    return tok_val[1:].isalpha() and tok_val.endswith(code_flag[1])


def _phan_tich_interpreter_inline(
    cmd: str,
    args: List[_Token],
    cwd_rel: Optional[str],
    ket_qua: KetQuaPhanTichBash,
) -> Optional[str]:
    """Phân tích lệnh chạy mã nội tuyến của python/node/ruby kể cả cờ gộp."""
    code_flag = "-c" if cmd.startswith("python") else "-e"
    for idx, tok in enumerate(args):
        if tok.gia_tri in ("--", "-m"):
            break
        if _la_co_ma_noi_tuyen(tok.gia_tri, code_flag) and idx + 1 < len(args):
            _phan_tich_ma_noi_tuyen(cmd, args[idx + 1].gia_tri, cwd_rel, ket_qua)
            return cwd_rel
    return cwd_rel


def _phan_tich_lenh_don(
    tokens: List[_Token],
    cwd_rel: Optional[str],
    ket_qua: KetQuaPhanTichBash,
) -> Optional[str]:
    """Phân tích một lệnh con đã tách token. Trả về cwd_rel mới (nếu có `cd`)."""
    if not tokens:
        return cwd_rel

    con_lai = _trich_xuat_chuyen_huong(tokens, cwd_rel, ket_qua)
    con_lai = _bo_qua_tien_to_lenh(con_lai)
    if not con_lai:
        return cwd_rel

    cmd_tok = con_lai[0]
    cmd = posixpath.basename(cmd_tok.gia_tri)
    args = con_lai[1:]

    # Kiểm tra `$(...)` hoặc `` `...` `` ẩn trong bất kỳ đối số nào
    for tok in con_lai:
        if not tok.nhay_don:
            for inner in re.findall(r"\$\(([^()]+)\)", tok.gia_tri):
                sub_res = phan_tich_lenh_bash(inner, cwd_rel_mac_dinh=cwd_rel)
                ket_qua.hop_nhat(sub_res)

    # Cập nhật thư mục làm việc nếu là `cd`
    if cmd == "cd":
        if not args or args[0].gia_tri in ("~", "-"):
            return None
        if _la_duong_dan_khong_chac(args[0]):
            return None
        return _chuan_hoa_voi_cwd(args[0].gia_tri, cwd_rel or ".")

    # Shell lồng nhau: bash -c "...", sh -c "..."
    if cmd in _SHELL_WRAPPERS:
        for idx, tok in enumerate(args):
            if tok.gia_tri in ("-c", "-lc") and idx + 1 < len(args):
                inner_cmd = args[idx + 1].gia_tri
                sub_res = phan_tich_lenh_bash(inner_cmd, cwd_rel_mac_dinh=cwd_rel)
                ket_qua.hop_nhat(sub_res)
                return cwd_rel

    # Trình thông dịch chạy mã nội tuyến: python3 -c "...", -uc, node -pe "...", ruby -e "..."
    if cmd in _INTERPRETERS:
        return _phan_tich_interpreter_inline(cmd, args, cwd_rel, ket_qua)

    # tee [opts] FILE...
    if cmd == "tee":
        _, pos = _loc_doi_so_tuy_chon(args)
        for p in pos:
            _ghi_nhan_dich(p, cwd_rel, ket_qua, "tee")
        return cwd_rel

    # sed -i / --in-place
    if cmd in ("sed", "gsed"):
        co_in_place = False
        has_script_flag = False
        in_place_has_separate_suffix = False
        pos: List[_Token] = []
        i = 0
        while i < len(args):
            t = args[i].gia_tri
            if t == "--in-place":
                co_in_place = True
                i += 1
                continue
            if t.startswith("--in-place="):
                co_in_place = True
                i += 1
                continue
            if t in ("-e", "-f", "--expression", "--file"):
                has_script_flag = True
                i += 2
                continue
            if t.startswith("-") and t != "-":
                if "i" in t[1:] and not t.startswith("--"):
                    co_in_place = True
                    # Nếu là `-i` đứng riêng, đối số kế tiếp có thể là hậu tố backup ('' hoặc .bak)
                    if t == "-i":
                        in_place_has_separate_suffix = True
                i += 1
                continue
            pos.append(args[i])
            i += 1

        if co_in_place:
            idx_start = 0
            if in_place_has_separate_suffix and pos:
                first_val = pos[0].gia_tri
                # BSD sed trên macOS thường dùng `sed -i '' 's/.../' file` hoặc `sed -i .bak ...`
                if first_val == "" or (first_val.startswith(".") and "/" not in first_val and len(pos) >= 3):
                    idx_start = 1
            if not has_script_flag and idx_start < len(pos):
                # Bỏ qua biểu thức sed (vd: 's/a/b/')
                idx_start += 1
            targets = pos[idx_start:]
            if targets:
                for p in targets:
                    _ghi_nhan_dich(p, cwd_rel, ket_qua, "sed -i")
            else:
                ket_qua.co_ghi_file = True
                ket_qua.khong_chac.append("sed-i-unknown")
        return cwd_rel

    # perl -i / -pi -e
    if cmd == "perl":
        co_in_place = False
        pos = []
        i = 0
        while i < len(args):
            t = args[i].gia_tri
            if t in ("-e", "-E"):
                i += 2
                continue
            if t.startswith("-") and t != "-":
                if "i" in t[1:] and not t.startswith("--"):
                    co_in_place = True
                i += 1
                continue
            pos.append(args[i])
            i += 1
        if co_in_place:
            for p in pos:
                _ghi_nhan_dich(p, cwd_rel, ket_qua, "perl -i")
        return cwd_rel

    # mv: cả nguồn (bị xóa/di chuyển) và đích đều bị tác động
    if cmd == "mv":
        flags, pos = _loc_doi_so_tuy_chon(args, frozenset({"-t", "--target-directory", "-S", "--suffix"}))
        for j, fl in enumerate(flags):
            if fl.gia_tri in ("-t", "--target-directory") and j + 1 < len(flags):
                _ghi_nhan_dich(flags[j + 1], cwd_rel, ket_qua, "mv -t")
        for p in pos:
            _ghi_nhan_dich(p, cwd_rel, ket_qua, "mv")
        return cwd_rel

    # cp / install
    if cmd in ("cp", "install"):
        opts_with_arg = frozenset({"-t", "--target-directory", "-S", "--suffix", "-m", "-o", "-g"})
        flags, pos = _loc_doi_so_tuy_chon(args, opts_with_arg)
        has_t = False
        is_install_dir = cmd == "install" and any(fl.gia_tri == "-d" for fl in flags)
        for j, fl in enumerate(flags):
            if fl.gia_tri in ("-t", "--target-directory") and j + 1 < len(flags):
                _ghi_nhan_dich(flags[j + 1], cwd_rel, ket_qua, f"{cmd} -t")
                has_t = True
        if is_install_dir:
            for p in pos:
                _ghi_nhan_dich(p, cwd_rel, ket_qua, "install -d")
        elif not has_t and pos:
            _ghi_nhan_dich(pos[-1], cwd_rel, ket_qua, cmd)
        return cwd_rel

    # rm / rmdir / unlink / shred
    if cmd in ("rm", "rmdir", "unlink", "shred"):
        _, pos = _loc_doi_so_tuy_chon(args)
        for p in pos:
            _ghi_nhan_dich(p, cwd_rel, ket_qua, cmd)
        return cwd_rel

    # touch / mkdir
    if cmd in ("touch", "mkdir"):
        opts_with_arg = frozenset({"-t", "-d", "-r", "--date", "--reference", "-m", "--mode"})
        _, pos = _loc_doi_so_tuy_chon(args, opts_with_arg)
        for p in pos:
            _ghi_nhan_dich(p, cwd_rel, ket_qua, cmd)
        return cwd_rel

    # truncate
    if cmd == "truncate":
        _, pos = _loc_doi_so_tuy_chon(args, frozenset({"-s", "--size", "-r", "--reference"}))
        for p in pos:
            _ghi_nhan_dich(p, cwd_rel, ket_qua, "truncate")
        return cwd_rel

    # dd of=...
    if cmd == "dd":
        for tok in args:
            if tok.gia_tri.startswith("of="):
                target_val = tok.gia_tri[3:]
                _ghi_nhan_dich(_Token(target_val, tok.co_nhay, tok.nhay_don, tok.tho), cwd_rel, ket_qua, "dd of=")
        return cwd_rel

    # patch
    if cmd == "patch":
        flags, pos = _loc_doi_so_tuy_chon(args, frozenset({"-p", "-i", "-o", "-d", "-F", "-b"}))
        out_given = False
        for j, fl in enumerate(flags):
            if fl.gia_tri == "-o" and j + 1 < len(flags):
                _ghi_nhan_dich(flags[j + 1], cwd_rel, ket_qua, "patch -o")
                out_given = True
        if not out_given:
            if pos:
                _ghi_nhan_dich(pos[0], cwd_rel, ket_qua, "patch")
            else:
                ket_qua.co_ghi_file = True
                ket_qua.khong_chac.append("patch-stdin")
                ket_qua.ly_do.append("patch đọc từ stdin/file patch nên không chắc tệp đích")
        return cwd_rel

    # git các lệnh ghi/khôi phục file
    if cmd == "git" and args:
        sub = args[0].gia_tri
        sub_args = args[1:]
        if sub == "checkout":
            if "--" in [t.gia_tri for t in sub_args]:
                idx_dd = [t.gia_tri for t in sub_args].index("--")
                for p in sub_args[idx_dd + 1:]:
                    _ghi_nhan_dich(p, cwd_rel, ket_qua, "git checkout --")
        elif sub == "restore":
            _, pos = _loc_doi_so_tuy_chon(sub_args, frozenset({"-s", "--source"}))
            for p in pos:
                _ghi_nhan_dich(p, cwd_rel, ket_qua, "git restore")
        elif sub == "apply":
            ket_qua.co_ghi_file = True
            ket_qua.khong_chac.append("git-apply-patch")
            ket_qua.ly_do.append("git apply sửa tệp theo nội dung patch nên chưa xác định hết đường dẫn đích")
        elif sub in ("rm", "mv"):
            _, pos = _loc_doi_so_tuy_chon(sub_args)
            for p in pos:
                _ghi_nhan_dich(p, cwd_rel, ket_qua, f"git {sub}")
        return cwd_rel

    return cwd_rel


def phan_tich_lenh_bash(command: str, cwd_rel_mac_dinh: Optional[str] = ".") -> KetQuaPhanTichBash:
    """Phân tích toàn bộ chuỗi lệnh Bash, trả về KetQuaPhanTichBash."""
    ket_qua = KetQuaPhanTichBash()
    if not command or not command.strip():
        return ket_qua

    cac_lenh = _tach_lenh_con(command)
    cwd_rel: Optional[str] = cwd_rel_mac_dinh

    for op, seg in cac_lenh:
        ket_qua.lenh_con.append(seg)
        tokens = _tokenize_lenh(seg)
        # Đường ống `|` chạy trong subshell nên không giữ thay đổi `cd` sang sau
        if op in ("|", "|&"):
            _phan_tich_lenh_don(tokens, cwd_rel, ket_qua)
        else:
            cwd_rel = _phan_tich_lenh_don(tokens, cwd_rel, ket_qua)

    return ket_qua
