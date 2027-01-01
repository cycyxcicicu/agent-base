#!/usr/bin/env python3
"""Điền hồ sơ MỘT chức năng vào bản sao mẫu SRS_FDD từ một file nội dung JSON.

  python3 scripts/dien-ho-so.py mau  > noi-dung.json          # khuôn nội dung (ví dụ)
  python3 scripts/dien-ho-so.py kiem noi-dung.json            # chỉ kiểm, không ghi file
  python3 scripts/dien-ho-so.py dien noi-dung.json ra.xlsx    # kiểm rồi điền, --ghi-de nếu ra.xlsx đã có

Vị trí ô nằm ở agents/templates/srs-fdd/bieu-mau-dien.json. Mẫu gốc không bao giờ bị ghi.
Mã thoát: 0 đạt; 1 nội dung có lỗi; 2 không điền được (mẫu lệch, file đã có...).
"""

import argparse
import importlib.util
import json
import re
import sys
import zipfile
from pathlib import Path

try:
    import openpyxl
    from openpyxl.formula.translate import Translator
except ImportError:  # pragma: no cover
    sys.exit("Thiếu openpyxl (chỉ dùng để đọc mẫu): pip install openpyxl")

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "agents/templates/srs-fdd/bieu-mau-dien.json"

_spec = importlib.util.spec_from_file_location("xlsx_dien_mau", ROOT / "scripts/xlsx-dien-mau.py")
xlsx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(xlsx)

NOI_DUNG_VI_DU = {
    "phien_ban": 1,
    "chuc_nang": "Quản lý cửa hàng (ví dụ)",
    "ma_yeu_cau": "VD-01",
    "nguoi_phu_trach": "",
    "use_case": {
        "ma": "UC01",
        "ten": "Kết nối cửa hàng",
        "mo_ta": "Người bán kết nối cửa hàng để hệ thống lấy được đơn hàng",
        "tac_nhan_chinh": "Người bán",
        "tac_nhan_phu": "Sàn thương mại điện tử",
        "tien_dieu_kien": "Người bán đã đăng nhập",
        "luong_chinh": ["Người bán chọn kết nối cửa hàng", "Hệ thống chuyển sang trang cấp quyền của sàn",
                        "Người bán đồng ý cấp quyền", "Hệ thống lưu cửa hàng và báo đã kết nối"],
        "thay_the": [],
        "ngoai_le": [{"ma": "E1", "buoc": 3, "noi_dung": "Người bán từ chối: hệ thống báo chưa kết nối, không lưu"}],
        "dieu_kien_sau": "Cửa hàng ở trạng thái đã kết nối",
        "muc_can_thiet": "A"
    },
    "story": [{
        "ma": "US01", "vai": "người bán", "muon": "kết nối cửa hàng", "de": "xem đơn ở một nơi",
        "ac": [{"ma": "AC-01", "cho": "người bán đã đăng nhập", "khi": "đồng ý cấp quyền",
                "thi": "cửa hàng hiện trong danh sách với trạng thái đã kết nối"}]
    }],
    "viec": [
        {"ma": "US01-1", "story": "US01", "ten": "Lưu và lấy thông tin cửa hàng", "ghi_chu": "BE",
         "ac": ["AC-01"], "gio": 6.4, "truoc": "", "nguoi": ""},
        {"ma": "US01-2", "story": "US01", "ten": "Màn hình kết nối cửa hàng", "ghi_chu": "FE",
         "ac": ["AC-01"], "gio": None, "truoc": "US01-1", "nguoi": ""}
    ],
    "test": [
        {"ma": "HP_01", "ten": "Kết nối thành công", "kiem": ["AC-01"],
         "buoc": ["Đăng nhập", "Chọn kết nối", "Đồng ý cấp quyền"], "mong_doi": "Cửa hàng hiện trạng thái đã kết nối"},
        {"ma": "EC_01", "ten": "Từ chối cấp quyền", "kiem": ["E1"],
         "buoc": ["Đăng nhập", "Chọn kết nối", "Từ chối"], "mong_doi": "Báo chưa kết nối, danh sách không đổi"},
        {"ma": "EC_02", "ten": "Kết nối lại sau khi từ chối", "kiem": ["AC-01", "E1"],
         "buoc": ["Từ chối", "Kết nối lại", "Đồng ý"], "mong_doi": "Cửa hàng hiện một lần"}
    ],
    "rtm": [{"yeu_cau": "Kết nối cửa hàng", "mo_ta": "", "tai_lieu": "UC01", "code": "", "ut": "", "it": ""}]
}

KHOA = {
    "goc": ({"phien_ban", "chuc_nang", "use_case", "story", "viec", "test"}, {"ma_yeu_cau", "nguoi_phu_trach", "rtm"}),
    "use_case": ({"ma", "ten", "mo_ta", "tac_nhan_chinh", "tien_dieu_kien", "luong_chinh", "dieu_kien_sau"},
                 {"tac_nhan_phu", "thay_the", "ngoai_le", "muc_can_thiet"}),
    "nhanh": ({"ma", "buoc", "noi_dung"}, set()),
    "story": ({"ma", "vai", "muon", "de", "ac"}, set()),
    "ac": ({"ma", "cho", "khi", "thi"}, set()),
    "viec": ({"ma", "story", "ten", "ac"}, {"ghi_chu", "gio", "truoc", "nguoi"}),
    "test": ({"ma", "ten", "kiem", "buoc", "mong_doi"}, set()),
    "rtm": ({"yeu_cau"}, {"mo_ta", "tai_lieu", "code", "ut", "it"}),
}
KY_THUAT = re.compile(r"\b(HTTP|SELECT|INSERT|UPDATE|DELETE|API|JSON)\b|\w+\(\)|/api/")


class LoiDien(Exception):
    pass


def doc_cau_hinh():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def kiem(data, config):
    """Trả về (lỗi, cảnh báo). Có lỗi thì không điền."""
    loi, canh_bao = [], []

    def khoa(obj, loai, noi):
        if not isinstance(obj, dict):
            loi.append(f"{noi}: phải là một đối tượng")
            return False
        bat_buoc, tuy_chon = KHOA[loai]
        thieu = sorted(k for k in bat_buoc if obj.get(k) in (None, "", []))
        la = sorted(set(obj) - bat_buoc - tuy_chon)
        if thieu:
            loi.append(f"{noi}: thiếu {', '.join(thieu)}")
        if la:
            loi.append(f"{noi}: trường không có trong khuôn (gõ sai?): {', '.join(la)}")
        return not thieu

    def trung(ds, noi):
        for ma in sorted({m for m in ds if ds.count(m) > 1}):
            loi.append(f"{noi}: mã {ma} bị trùng")

    if not khoa(data, "goc", "file"):
        return loi, canh_bao
    if data["phien_ban"] not in config["phien_ban_noi_dung"]:
        loi.append(f"phien_ban {data['phien_ban']} không được hỗ trợ ({config['phien_ban_noi_dung']})")

    uc = data["use_case"]
    if not khoa(uc, "use_case", "use_case"):
        return loi, canh_bao
    toi_da = config["sheets"]["uc"]["so_dong_luong"]
    nhanh = list(uc.get("thay_the") or []) + list(uc.get("ngoai_le") or [])
    for ten, ds in (("luồng chính", uc["luong_chinh"]), ("luồng thay thế", uc.get("thay_the") or []),
                    ("luồng ngoại lệ", uc.get("ngoai_le") or [])):
        if len(ds) > toi_da:
            loi.append(f"use_case: {ten} có {len(ds)} dòng, mẫu chỉ chứa {toi_da}. Tách use case nhỏ hơn hoặc gộp bước")
    for i, n in enumerate(nhanh):
        if khoa(n, "nhanh", f"nhánh {i + 1}") and not 1 <= int(n["buoc"]) <= len(uc["luong_chinh"]):
            loi.append(f"nhánh {n['ma']}: bước gốc {n['buoc']} không có trong luồng chính")
    if not uc.get("ngoai_le"):
        canh_bao.append("use_case chưa có luồng ngoại lệ nào")
    for buoc in uc["luong_chinh"]:
        if re.search(r"(?i)\bnếu\b", buoc):
            canh_bao.append(f"luồng chính có chữ 'nếu', nên tách sang nhánh: {buoc}")
    if uc.get("muc_can_thiet", "A") not in ("A", "B", "C"):
        loi.append("use_case: muc_can_thiet phải là A, B hoặc C")

    stories = [s for i, s in enumerate(data["story"]) if khoa(s, "story", f"story {i + 1}")]
    ac = [a for s in stories for a in s["ac"] if khoa(a, "ac", f"AC của {s['ma']}")]
    viec = [v for i, v in enumerate(data["viec"]) if khoa(v, "viec", f"việc {i + 1}")]
    test = [t for i, t in enumerate(data["test"]) if khoa(t, "test", f"test {i + 1}")]
    for i, r in enumerate(data.get("rtm") or []):
        khoa(r, "rtm", f"rtm {i + 1}")
    rtm_cf = config["sheets"]["rtm"]
    if len(data.get("rtm") or []) > rtm_cf["dong_cuoi"] - rtm_cf["dong_dau"]:
        loi.append(f"RTM chỉ chứa {rtm_cf['dong_cuoi'] - rtm_cf['dong_dau']} dòng")
    if loi:
        return loi, canh_bao

    ma_story, ma_ac, ma_viec = [s["ma"] for s in stories], [a["ma"] for a in ac], [v["ma"] for v in viec]
    ma_nhanh = [n["ma"] for n in nhanh]
    trung(ma_story + ma_viec, "story/việc")
    trung(ma_ac + ma_nhanh, "AC/nhánh")
    trung([t["ma"] for t in test], "test")

    so_dong = len(stories) + len(ac)
    cho_phep = config["sheets"]["uc"]["story_dong_cuoi"] - config["sheets"]["uc"]["story_dong_dau"] + 1
    if so_dong > cho_phep:
        loi.append(f"story và AC cần {so_dong} dòng, mẫu chỉ chứa {cho_phep}. Chia thành nhiều file nội dung")

    wbs = config["sheets"]["wbs"]
    can, chua = len(stories) + len(viec), wbs["dong_cuoi"] - wbs["dong_dau"] + 1
    if can > chua:
        loi.append(f"WBS cần {can} dòng, vùng dữ liệu của mẫu chỉ chứa {chua}")

    truoc = {v["ma"]: v.get("truoc") or "" for v in viec}
    for v in viec:
        if v["story"] not in ma_story:
            loi.append(f"việc {v['ma']}: story {v['story']} không tồn tại")
        for a in v["ac"]:
            if a not in ma_ac:
                loi.append(f"việc {v['ma']}: AC {a} không tồn tại")
        p = truoc[v["ma"]]
        if p == v["ma"]:
            loi.append(f"việc {v['ma']}: phụ thuộc chính nó")
        elif p and p not in ma_viec:
            loi.append(f"việc {v['ma']}: việc trước {p} không tồn tại (chỉ ghi một mã)")
        else:
            da_qua, hien = {v["ma"]}, p
            while hien:
                if hien in da_qua:
                    loi.append(f"việc {v['ma']}: phụ thuộc vòng")
                    break
                da_qua.add(hien)
                hien = truoc.get(hien, "")
        gio = v.get("gio")
        if gio is None:
            canh_bao.append(f"việc {v['ma']}: chưa có giờ công")
        elif not isinstance(gio, (int, float)) or isinstance(gio, bool) or gio <= 0:
            loi.append(f"việc {v['ma']}: gio phải là số lớn hơn 0 hoặc null")

    for s in stories:
        if not any(v["story"] == s["ma"] for v in viec):
            loi.append(f"story {s['ma']}: chưa có việc nào")
    da_kiem = {k for t in test for k in t["kiem"]}
    for k in sorted(da_kiem - set(ma_ac) - set(ma_nhanh)):
        loi.append(f"test kiểm mã không tồn tại: {k}")
    for k in ma_ac + ma_nhanh:
        if k not in da_kiem:
            loi.append(f"{k} chưa có test")
    for a in ac:
        if a["ma"] not in {x for v in viec for x in v["ac"]}:
            loi.append(f"{a['ma']} chưa có việc nào làm")
        if KY_THUAT.search(f"{a['cho']} {a['khi']} {a['thi']}"):
            canh_bao.append(f"{a['ma']}: AC đang tả kỹ thuật, nên viết theo điều người dùng thấy")
    return loi, canh_bao


def kiem_tieu_de(book, config):
    for khoi in config["sheets"].values():
        if khoi["ten"] not in book.sheetnames:
            raise LoiDien(f"Mẫu không có sheet {khoi['ten']}")
        for o, chu in khoi["tieu_de"].items():
            if chu not in str(book[khoi["ten"]][o].value or ""):
                raise LoiDien(f"Mẫu lệch: {khoi['ten']}!{o} phải chứa '{chu}'. Sửa bieu-mau-dien.json trước khi điền")


def dong_cuoi(sheet, cot, tu):
    return max([tu - 1] + [r for r in range(tu, sheet.max_row + 1) if any(sheet[f"{c}{r}"].value for c in cot)])


def lap_o(data, config, book):
    """Trả về {tên sheet: {ô: giá trị}}. Chuỗi bắt đầu bằng '=' trong cột công thức là công thức (CongThuc)."""
    ra = {}
    stories, viec = data["story"], data["viec"]

    cf = config["sheets"]["wbs"]
    ws, o = book[cf["ten"]], {}
    hang = []
    for s in stories:
        con = [v for v in viec if v["story"] == s["ma"]]
        hang.append(("story", s, len(con)))
        hang.extend(("viec", v, 0) for v in con)
    dau, mau = cf["dong_dau"], cf["dong_cong_thuc_mau"]
    for r in range(dau, cf["dong_cuoi"] + 1):
        for c in cf["cot_nhap"]:
            o[f"{c}{r}"] = None
        for c in cf["cot_cong_thuc"]:
            goc = str(ws[f"{c}{mau}"].value or "")
            if not goc.startswith("="):
                raise LoiDien(f"Mẫu lệch: {cf['ten']}!{c}{mau} không còn là công thức")
            o[f"{c}{r}"] = CongThuc(Translator(goc, origin=f"{c}{mau}").translate_formula(f"{c}{r}"))
    for i, (loai, x, so_con) in enumerate(hang):
        r = dau + i
        if loai == "story":
            a, b = r + 1, r + so_con
            o.update({f"A{r}": x["ma"], f"B{r}": f"{x['muon']}".capitalize(), f"D{r}": CongThuc(f"=SUM(D{a}:D{b})"),
                      f"H{r}": CongThuc(f"=MIN(H{a}:H{b})"), f"I{r}": CongThuc(f"=MAX(I{a}:I{b})")})
        else:
            ghi_chu = "; ".join(p for p in (x.get("ghi_chu"), "Đáp ứng " + ", ".join(x["ac"])) if p)
            o.update({f"A{r}": x["ma"], f"B{r}": x["ten"], f"C{r}": ghi_chu, f"D{r}": x.get("gio"),
                      f"F{r}": x.get("truoc") or None, f"G{r}": x.get("nguoi") or None})
    dong_story = [f"D{dau + i}" for i, (loai, _, _) in enumerate(hang) if loai == "story"]
    o[cf["o_tong"]] = CongThuc(f"=SUM({','.join(dong_story)})")
    ra[cf["ten"]] = o

    cf, uc = config["sheets"]["uc"], data["use_case"]
    o, r0 = {}, cf["dong"]
    for r in range(r0, cf["dong_cuoi_bang"] + 1):
        for c in "BCDEFGHIJKLN":
            o[f"{c}{r}"] = None
    o.update({f"B{r0}": uc["ma"], f"C{r0}": uc["ten"], f"D{r0}": uc["mo_ta"], f"E{r0}": uc["tac_nhan_chinh"],
              f"F{r0}": uc.get("tac_nhan_phu"), f"G{r0}": uc["tien_dieu_kien"], f"K{r0}": uc["dieu_kien_sau"],
              f"L{r0}": uc.get("muc_can_thiet")})
    for i, buoc in enumerate(uc["luong_chinh"]):
        o[f"H{r0 + i}"] = f"{i + 1}. {buoc}"
    for cot, ds in (("I", uc.get("thay_the") or []), ("J", uc.get("ngoai_le") or [])):
        for i, n in enumerate(ds):
            o[f"{cot}{r0 + i}"] = f"{n['ma']} (bước {n['buoc']}): {n['noi_dung']}"
    dong = []
    for s in stories:
        dong.append(f"{s['ma']}: Là {s['vai']}, tôi muốn {s['muon']} để {s['de']}")
        dong.extend(f"  {a['ma']}: Cho {a['cho']}, khi {a['khi']}, thì {a['thi']}" for a in s["ac"])
    for i, r in enumerate(range(cf["story_dong_dau"], cf["story_dong_cuoi"] + 1)):
        o[f"C{r}"] = dong[i] if i < len(dong) else None
    ra[cf["ten"]] = o

    cf = config["sheets"]["test"]
    ws, o, dau = book[cf["ten"]], {}, cf["dong_dau"]
    for r in range(dau, max(dong_cuoi(ws, "ABCDEFGHI", dau), dau + len(data["test"]) - 1) + 1):
        for c in "ABCDEFGHI":
            o[f"{c}{r}"] = None
    for i, t in enumerate(data["test"]):
        r = dau + i
        o.update({f"B{r}": t["ma"], f"C{r}": t["ten"], f"D{r}": "Kiểm " + ", ".join(t["kiem"]),
                  f"E{r}": "\n".join(f"{n}. {b}" for n, b in enumerate(t["buoc"], 1)),
                  f"F{r}": t["mong_doi"], f"G{r}": "Not run"})
    ra[cf["ten"]] = o

    cf = config["sheets"]["rtm"]
    ws, o, dau = book[cf["ten"]], {}, cf["dong_dau"]
    rtm = data.get("rtm") or []
    for r in range(dau, cf["dong_cuoi"] + 1):
        for c in "ABCDEFGHIJKLMNOPQR":
            o[f"{c}{r}"] = None
    o.update({"A2": f"Mã yêu cầu: {data.get('ma_yeu_cau') or ''}",
              "A3": f"Người thực hiện / EPIC Leader: {data.get('nguoi_phu_trach') or ''}",
              f"A{dau}": "1.0", f"G{dau}": data["chuc_nang"]})
    for i, x in enumerate(rtm, 1):
        r = dau + i
        o.update({f"B{r}": "2.0", f"F{r}": i, f"G{r}": x["yeu_cau"], f"H{r}": x.get("mo_ta"),
                  f"J{r}": x.get("tai_lieu"), f"N{r}": x.get("code"), f"O{r}": x.get("ut"), f"P{r}": x.get("it")})
    ra[cf["ten"]] = o
    return ra


class CongThuc(str):
    pass


def tach_cong_thuc_chung(xml, sheet):
    """Thay công thức chia sẻ bằng công thức riêng từng ô, để ghi đè ô gốc không làm hỏng ô phụ thuộc."""
    def replace(m):
        body = m.group("body") or ""
        if 't="shared"' not in body:
            return m.group(0)
        ref = m.group("col") + m.group("row")
        cong_thuc = str(sheet[ref].value or "")[1:]
        body = re.sub(r"<f [^>]*t=\"shared\"[^>]*?(?:/>|>.*?</f>)", lambda _: f"<f>{xlsx.escape(cong_thuc)}</f>", body,
                      count=1, flags=re.S)
        head = m.group(0)[:m.start("body") - m.start()]
        return head + body + "</c>"

    return xlsx.CELL_RE.sub(replace, xml)


def bo_gop(xml, o):
    """Bỏ các vùng gộp đè lên ô sắp ghi mà ô đó không phải góc trái trên (gộp của dữ liệu ví dụ)."""
    ghi = {(xlsx.col_index(c), r) for c, r in (xlsx.split_ref(k) for k, v in o.items() if v is not None)}

    def replace(m):
        c1, r1, c2, r2 = xlsx.expand_range(m.group(1))
        con = {(c, r) for c in range(xlsx.col_index(c1), xlsx.col_index(c2) + 1) for r in range(r1, r2 + 1)}
        return "" if (con - {(xlsx.col_index(c1), r1)}) & ghi else m.group(0)

    xml = re.sub(r'<mergeCell ref="([A-Z]+\d+:[A-Z]+\d+)"\s*/>', replace, xml)
    so = len(re.findall(r"<mergeCell ", xml))
    if not so:
        return re.sub(r"<mergeCells[^>]*>\s*</mergeCells>", "", xml)
    return re.sub(r'<mergeCells count="\d+"', f'<mergeCells count="{so}"', xml)


def ghi_sheet(xml, o):
    gop = xlsx.merged_children(xml)
    o = {k: v for k, v in o.items()
         if v is not None or (xlsx.col_index(xlsx.split_ref(k)[0]), xlsx.split_ref(k)[1]) not in gop}
    xml, bo_qua = xlsx.apply_values(xml, {k: (None if isinstance(v, CongThuc) else v) for k, v in o.items()}, True)
    if bo_qua:
        raise LoiDien(f"Không ghi được ô: {bo_qua[:5]}")
    cong_thuc = {k: v for k, v in o.items() if isinstance(v, CongThuc)}
    xml, thieu = chen_o_trong(xml, cong_thuc)

    def replace(m):
        ref = m.group("col") + m.group("row")
        if ref not in cong_thuc:
            return m.group(0)
        style = xlsx.cell_style(m)
        s = f' s="{style}"' if style else ""
        return f'<c r="{ref}"{s}><f>{xlsx.escape(cong_thuc[ref][1:])}</f></c>'

    return xlsx.CELL_RE.sub(replace, xml)


def chen_o_trong(xml, cong_thuc):
    co = {m.group("col") + m.group("row") for m in xlsx.CELL_RE.finditer(xml)}
    thieu = [k for k in cong_thuc if k not in co]
    for ref in thieu:
        xml = xlsx.insert_cell(xml, ref, f'<c r="{ref}"/>')
    return xml, thieu


def dien(data, out, config, ghi_de=False):
    out, mau = Path(out), ROOT / config["mau"]
    loi, canh_bao = kiem(data, config)
    if loi:
        raise LoiDien("Nội dung có lỗi:\n  - " + "\n  - ".join(loi))
    if out.resolve() == mau.resolve():
        raise LoiDien("Không được ghi vào file mẫu")
    if out.exists() and not ghi_de:
        raise LoiDien(f"{out} đã có. Chọn tên khác hoặc thêm --ghi-de")
    book = openpyxl.load_workbook(mau)
    kiem_tieu_de(book, config)
    o_theo_sheet = lap_o(data, config, book)

    tam = out.with_name("~tam-" + out.stem + ".xlsx")
    try:
        with zipfile.ZipFile(mau) as zin, zipfile.ZipFile(tam, "w") as zout:
            parts = xlsx.sheet_parts(zin)
            doi = {}
            for ten, o in o_theo_sheet.items():
                xml = tach_cong_thuc_chung(zin.read(parts[ten]).decode("utf-8"), book[ten])
                doi[parts[ten]] = ghi_sheet(bo_gop(xml, o), o)
            for info in zin.infolist():
                ten = info.filename
                if ten == "xl/calcChain.xml":
                    continue
                noi = zin.read(ten)
                if ten in doi:
                    noi = doi[ten].encode("utf-8")
                elif ten == "xl/workbook.xml":
                    noi = xlsx.force_recalculation(noi.decode("utf-8")).encode("utf-8")
                elif ten in ("[Content_Types].xml", "xl/_rels/workbook.xml.rels"):
                    noi = re.sub(rb"<(?:Override|Relationship)\b[^>]*calcChain[^>]*/>", b"", noi)
                zout.writestr(info, noi, compress_type=info.compress_type)
        openpyxl.load_workbook(tam).close()
        tam.replace(out)
    finally:
        tam.unlink(missing_ok=True)
    con_mau = [n for n in book.sheetnames if n not in o_theo_sheet]
    return canh_bao, sorted(o_theo_sheet), con_mau


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="lenh", required=True)
    sub.add_parser("mau")
    sub.add_parser("kiem").add_argument("noi_dung")
    cmd = sub.add_parser("dien")
    cmd.add_argument("noi_dung")
    cmd.add_argument("ra")
    cmd.add_argument("--ghi-de", action="store_true")
    args = parser.parse_args()
    if args.lenh == "mau":
        print(json.dumps(NOI_DUNG_VI_DU, ensure_ascii=False, indent=2))
        return 0
    try:
        config = doc_cau_hinh()
        data = json.loads(Path(args.noi_dung).read_text(encoding="utf-8"))
        loi, canh_bao = kiem(data, config)
        for c in canh_bao:
            print(f"CẢNH BÁO: {c}")
        for e in loi:
            print(f"LỖI: {e}")
        if loi:
            return 1
        if args.lenh == "dien":
            _, da_dien, con_mau = dien(data, args.ra, config, args.ghi_de)
            print(f"Đã ghi {args.ra}. Sheet đã điền: {', '.join(da_dien)}")
            print(f"CHÚ Ý, các sheet sau VẪN LÀ DỮ LIỆU VÍ DỤ của mẫu: {', '.join(con_mau)}")
        else:
            print("Đạt")
        return 0
    except (LoiDien, OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile) as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
