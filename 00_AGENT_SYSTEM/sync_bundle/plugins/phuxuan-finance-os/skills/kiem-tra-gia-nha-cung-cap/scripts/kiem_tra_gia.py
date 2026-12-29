#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kiem_tra_gia.py - Bộ công cụ KIỂM TRA, KIỂM SOÁT GIÁ NHÀ CUNG CẤP so với GIÁ THỊ TRƯỜNG (Phú Xuân Standard)

Các lệnh con (subcommands):
  template : Tạo file nhập liệu trống (GIA_NCC + GIA_THAM_CHIEU).
  history  : Quét toàn bộ "Báo giá*.xlsx" các đợt -> Thư viện giá lịch sử (phát hiện NCC tăng giá qua các đợt).
  import   : Chuyển báo giá NCC (mẫu chuẩn TT | Nội dung | ĐVT | SL | Đơn giá | Thành tiền) -> file nhập liệu,
             tự gắn Mã nhóm, Mã hàng và tự điền giá lịch sử (nguồn LS) từ Thư viện giá.
  build    : Dựng file Excel đối chiếu giá (công thức sống 100%, sheet 99_KIEM_TRA) từ file nhập liệu.
  report   : Mở file kết quả bằng Excel COM, tính lại và in tóm tắt rủi ro.
             Exit 0 = không có ngoại lệ ĐỎ; Exit 3 = có dòng ĐỎ / LỖI -> DỪNG, báo cáo anh trước khi thanh toán.

Ví dụ:
  python kiem_tra_gia.py history --root "<...\\2. ĐỐI CHIẾU CÔNG NỢ\\1. Dữ liệu đầu vào>" --out "<...\\04_THU_VIEN_GIA\\THU_VIEN_GIA_LICH_SU.xlsx>"
  python kiem_tra_gia.py import --quote "Báo giá vật tư đợt 53.xlsx" --quote "Báo giá sửa chữa vật tư đợt 53.xlsx" --dot 53 --history "<THU_VIEN_GIA_LICH_SU.xlsx>" --out "<NhapLieu.xlsx>"
  python kiem_tra_gia.py build --input "<NhapLieu.xlsx>" --out "<YYYYMMDD_KiemTraGia_Dot53.xlsx>" --dot "Đợt 53" --ngay-kiem-tra 2026-12-15
  python kiem_tra_gia.py report "<YYYYMMDD_KiemTraGia_Dot53.xlsx>"
"""
import argparse
import datetime as dt
import os
import re
import sys
import unicodedata

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ============================================================================
# 1. DANH MỤC CHUẨN (có thể chỉnh trực tiếp trong sheet 01_THAM_SO của file kết quả)
# ============================================================================
COMPANY = "CÔNG TY CỔ PHẦN PHÁT TRIỂN HẠ TẦNG PHÚ XUÂN"

# (Mã nhóm, Tên nhóm, Vàng cao, Đỏ cao, Vàng thấp, Đỏ thấp)
GROUPS = [
    ("VL", "Vật liệu xây dựng (cát, đá, xi măng, thép, bê tông...)", 0.05, 0.10, 0.10, 0.20),
    ("VT", "Vật tư tiêu hao, khí - vật tư hàn cắt, vật tư phụ", 0.10, 0.20, 0.20, 0.35),
    ("DM", "Dầu mỡ bôi trơn, dầu thủy lực, nước làm mát", 0.08, 0.15, 0.15, 0.30),
    ("PT", "Phụ tùng thay thế xe, máy, thiết bị", 0.10, 0.20, 0.25, 0.40),
    ("TB", "Thiết bị, máy cầm tay, công cụ dụng cụ", 0.10, 0.20, 0.20, 0.35),
    ("GC", "Gia công cơ khí, phục hồi chi tiết", 0.15, 0.30, 0.25, 0.40),
    ("SC", "Bảo dưỡng, sửa chữa thiết bị (dịch vụ, nhân công)", 0.15, 0.30, 0.25, 0.40),
    ("NL", "Nhiên liệu (dầu diesel, xăng)", 0.03, 0.05, 0.05, 0.10),
    ("VC", "Vận chuyển, cước xe, bốc xếp", 0.10, 0.20, 0.20, 0.35),
    ("KH", "Khác", 0.10, 0.20, 0.20, 0.35),
]

# (Mã nguồn, Mô tả, Trọng số độ tin cậy)
SOURCES = [
    ("CBG", "Công bố giá của Sở Xây dựng / cơ quan nhà nước", 1.0),
    ("BGC", "Báo giá cạnh tranh của NCC khác (có ký, đóng dấu)", 1.0),
    ("HANG", "Giá niêm yết của hãng / đại lý chính hãng", 1.0),
    ("HD", "Hợp đồng / hóa đơn mua thực tế (đơn vị khác, dự án khác)", 0.9),
    ("LS", "Lịch sử mua nội bộ các đợt trước (cùng/khác NCC)", 0.8),
    ("WEB", "Website / sàn TMĐT (giá tham khảo internet)", 0.6),
    ("KHAC", "Khác / ước tính chuyên gia", 0.5),
]

# (Mức rủi ro, Đề xuất xử lý, Điểm nghiêm trọng)
RISKS = [
    ("ĐỎ - GIÁ CAO", "Yêu cầu NCC giải trình bằng văn bản; đàm phán giảm về ≤ giá trần chấp nhận; nếu không giảm: trình BLĐ, lấy bổ sung báo giá cạnh tranh hoặc đổi NCC", 5),
    ("VÀNG - GIÁ CAO", "Đàm phán giảm giá; yêu cầu làm rõ xuất xứ, chất lượng, chi phí vận chuyển đã gồm trong đơn giá", 3),
    ("XANH - HỢP LÝ", "Chấp nhận đơn giá", 0),
    ("VÀNG - GIÁ THẤP", "Lưu ý kiểm tra đúng quy cách, xuất xứ, CO/CQ và số lượng khi nghiệm thu", 2),
    ("ĐỎ - GIÁ THẤP BẤT THƯỜNG", "Rủi ro hàng giả, kém chất lượng, thiếu khối lượng: kiểm tra CO/CQ, tem chính hãng, nghiệm thu thực tế trước khi thanh toán", 4),
    ("XÁM - THIẾU GIÁ THAM CHIẾU", "Chưa đủ căn cứ kết luận: bổ sung giá tham chiếu (báo giá cạnh tranh, giá hãng, công bố giá) trước khi duyệt", 3),
    ("LỖI MÃ NHÓM", "Sửa Mã nhóm hàng theo danh mục tại 01_THAM_SO", 5),
]
RISK_NAMES = [r[0] for r in RISKS]

PARAMS_DEFAULT = {
    "TuoiMax": 180,
    "MinNguon": 3,
    "NguongTrongYeu": 20_000_000,
    "NguongDaiTu": 150_000_000,
    "XH_A": 0.02,
    "XH_B": 0.05,
    "XH_C": 0.10,
}

# Cột file nhập liệu (header dòng 1, dữ liệu từ dòng 2)
IN_NCC_COLS = ["Ngày chứng từ", "Số chứng từ/Báo giá", "Nhà cung cấp", "Dự án/Công trường", "Mã nhóm",
               "Mã hàng", "Tên hàng hóa/dịch vụ", "Quy cách/Model/Mã TB", "Hãng/Xuất xứ", "ĐVT",
               "Số lượng", "Đơn giá NCC (chưa VAT)", "Thuế suất VAT", "Ghi chú/File nguồn"]
IN_REF_COLS = ["Mã hàng", "Tên hàng theo nguồn", "Quy cách/Hãng", "ĐVT nguồn",
               "Hệ số quy đổi (số ĐVT chuẩn/1 ĐVT nguồn)", "Loại nguồn", "Tên nguồn/Đơn vị báo giá",
               "Link/Số văn bản/Bằng chứng", "Ngày giá", "Đơn giá nguồn", "Đã gồm VAT (C/K)",
               "Thuế suất VAT", "Ghi chú"]

# ============================================================================
# 2. ĐỊNH DẠNG
# ============================================================================
FONT = "Times New Roman"
_thin = Side(style="thin", color="808080")
BORDER = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)
HDR_FILL = PatternFill("solid", fgColor="1F4E78")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
TOTAL_FILL = PatternFill("solid", fgColor="D9E1F2")
SEC_FILL = PatternFill("solid", fgColor="DDEBF7")
F_NORMAL = Font(name=FONT, size=11)
F_BOLD = Font(name=FONT, size=11, bold=True)
F_HDR = Font(name=FONT, size=11, bold=True, color="FFFFFF")
F_TITLE = Font(name=FONT, size=15, bold=True, color="1F4E78")
F_SUB = Font(name=FONT, size=11, italic=True)
NUM = "#,##0"
PCT = "0.0%"
DATE = "dd/mm/yyyy"
WRAP_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
WRAP_L = Alignment(horizontal="left", vertical="center", wrap_text=True)

RED_FILL = PatternFill("solid", fgColor="FFC7CE")
YEL_FILL = PatternFill("solid", fgColor="FFEB9C")
GRN_FILL = PatternFill("solid", fgColor="C6EFCE")
ORG_FILL = PatternFill("solid", fgColor="F8CBAD")
GRY_FILL = PatternFill("solid", fgColor="D9D9D9")


def norm(s):
    """Chuẩn hóa tên hàng: bỏ dấu, chữ thường, bỏ ký tự đặc biệt (an toàn cho COUNTIFS/SUMIFS)."""
    s = str(s or "").replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def item_key(name):
    return norm(name)[:200]


def clean_dvt(s):
    """ĐVT gọn (bỏ khoảng trắng thừa); trống -> '-' để COUNTIFS không coi là ô rỗng."""
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s or "-"


def to_date(v):
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)):
        try:
            return (dt.datetime(1899, 12, 30) + dt.timedelta(days=float(v))).date()
        except Exception:
            return None
    s = str(v).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y", "%d/%m/%y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def to_num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(" ", "")
    if re.fullmatch(r"-?\d{1,3}([.,]\d{3})+", s):
        s = re.sub(r"[.,]", "", s)
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def style_header(ws, row, headers, widths=None, height=45):
    for i, h in enumerate(headers, start=1):
        c = ws.cell(row, i, h)
        c.font = F_HDR
        c.fill = HDR_FILL
        c.alignment = WRAP_C
        c.border = BORDER
        if widths:
            ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
    ws.row_dimensions[row].height = height


def title(ws, text, sub=None, last_col=10):
    ws["A1"] = text
    ws["A1"].font = F_TITLE
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 24
    if sub:
        ws["A2"] = sub
        ws["A2"].font = F_SUB
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=last_col)


def box(ws, r1, r2, c1, c2, font=F_NORMAL):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(r, c)
            cell.border = BORDER
            if cell.font is None or not cell.font.bold:
                cell.font = font


def page_setup(ws, landscape=True, print_title_rows=None):
    ws.page_setup.paperSize = 9
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = 0.25
    ws.page_margins.right = 0.2
    ws.page_margins.top = 0.3
    ws.page_margins.bottom = 0.3
    if print_title_rows:
        ws.print_title_rows = print_title_rows


def add_name(wb, name, ref):
    dn = DefinedName(name, attr_text=ref)
    try:
        wb.defined_names[name] = dn
    except TypeError:
        wb.defined_names.append(dn)


def risk_cf(ws, rng, first_cell):
    """Tô màu theo mức rủi ro. first_cell dạng '$X6'."""
    rules = [
        (f'LEFT({first_cell},2)="ĐỎ"', RED_FILL, "9C0006"),
        (f'LEFT({first_cell},3)="LỖI"', RED_FILL, "9C0006"),
        (f'LEFT({first_cell},4)="VÀNG"', YEL_FILL, "7F6000"),
        (f'LEFT({first_cell},4)="XANH"', GRN_FILL, "006100"),
        (f'LEFT({first_cell},3)="XÁM"', GRY_FILL, "404040"),
    ]
    for f, fill, color in rules:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f], fill=fill, font=Font(name=FONT, bold=True, color=color)))


# ============================================================================
# 3. ĐỌC BÁO GIÁ NCC (mẫu chuẩn TT | Nội dung | ĐVT | SL | Đơn giá | Thành tiền)
# ============================================================================
CLASS_RULES = [
    ("SC", [r"\bkiem dinh\b", r"\bbao duong\b", r"\bsua chua\b", r"\bdai tu\b", r"\btrung tu\b", r"\bnhan cong\b",
            r"\bthao lap\b", r"\bcong tho\b", r"\bcan chinh\b", r"\bxu ly su co\b", r"\bquan ruot\b"]),
    ("GC", [r"\bgia cong\b", r"\bphuc hoi\b", r"\bphun son\b", r"\bdoa\b", r"\bbo mat\b", r"\bmai phang\b", r"\bthay ruot\b"]),
    ("NL", [r"\bdiesel\b", r"\bdau do\b", r"\bxang\b", r"\bron 95\b", r"\be5\b"]),
    ("VL", [r"\bthep\b", r"\bsat\b", r"\bxi mang\b", r"\bcat\b", r"\bda\b", r"\bbe tong\b", r"\bgach\b", r"\bdinh\s*\d",
            r"\bong cong\b", r"\bong nhua\b", r"\bhdpe\b", r"\bpvc\b", r"\bton\b", r"\bxa go\b", r"\bvan khuon\b",
            r"\bnhua duong\b", r"\bnhu tuong\b", r"\bbat xanh\b", r"\bday dien\b", r"\bcap dien\b"]),
    ("VT", [r"\bque han\b", r"\boxy\b", r"\boxi\b", r"\bgas\b", r"\bga lanh\b", r"\bkhi\b", r"\bda cat\b", r"\bda mai\b",
            r"\bbang dinh\b", r"\bbang keo\b", r"\bbang tan\b", r"\bgie lau\b", r"\bday thep\b", r"\bdien cuc\b",
            r"\bluoi cat\b", r"\bgang tay\b", r"\bkeo\b", r"\bson xit\b", r"\brp7\b", r"\bamiang\b", r"\bdau cos\b",
            r"\bdui den\b", r"\bphich cam\b", r"\bbong den\b", r"\bat to mat\b", r"\baptomat\b", r"\bday thung\b",
            r"\bcap vai\b", r"\bxich den\b", r"\bxich chiu tai\b", r"\bmoc cau\b", r"\bsau kep\b", r"\bvoi bom\b",
            r"\bvoi xa\b"]),
    ("TB", [r"\bkich thuy luc\b", r"\bba lang\b", r"\bpalang\b", r"\bmay nen khi\b", r"\bbom nuoc\b", r"\bmay cat\b",
            r"\bmay han\b", r"\bmay khoan\b", r"\bmay mai\b", r"\bdong ho\b", r"\bbo co le\b", r"\bbo khau\b",
            r"\bbo tuyp\b", r"\bkim dien\b", r"\bbua\b", r"\bdao roc\b", r"\bdao rua\b", r"\bban xoa\b", r"\bmui taro\b",
            r"\bbut thu dien\b", r"\btui dung\b", r"\bbo kich binh\b", r"\bbom mo\b", r"\blo lan son\b"]),
    ("DM", [r"\bdau dong co\b", r"\bdau thuy luc\b", r"\bdau hop so\b", r"\bdau cau\b", r"\bdau phanh\b",
            r"\bnhot\b", r"\bxo mo\b", r"\bmo xo\b", r"\bphuy dau\b", r"\bnuoc lam mat\b", r"\bci4\b", r"\b15w\b", r"\baw\d+\b"]),
    ("PT", [r"\bloc\b", r"\bphot\b", r"\bac gau\b", r"\btruc ac\b", r"\bbac gau\b", r"\bvong bi\b", r"\bbi mat trau\b",
            r"\bbac dan\b", r"\bgiam chan\b", r"\bgiam xoc\b", r"\brang gau\b", r"\bxi lanh\b", r"\bxy lanh\b",
            r"\bty thuy luc\b", r"\bkim phun\b", r"\bturbo\b", r"\bmay phat\b", r"\bcu de\b", r"\bo khoa\b",
            r"\bbom dau\b", r"\blop\b", r"\bxich boc lop\b", r"\bsam\b", r"\byem\b", r"\bac quy\b", r"\bcuroa\b",
            r"\bgioang\b", r"\broang\b", r"\bron\b", r"\bbu long\b", r"\bbulong\b", r"\bbanh rang\b", r"\bma phanh\b",
            r"\bla con\b", r"\bban ep\b", r"\bly hop\b", r"\bden led\b", r"\bden lui\b", r"\bden suon\b", r"\bden pha\b",
            r"\bcoi\b", r"\bcam bien\b", r"\brole\b", r"\btiet che\b", r"\bguong\b", r"\btuy o\b", r"\btyo\b",
            r"\bong dau\b", r"\bkhop noi\b", r"\bguoc\b", r"\bcon lan\b", r"\bmat bich\b", r"\bchot\b", r"\bphu tung\b",
            r"\bvan scv\b", r"\bvan limit\b", r"\bvan ap\b", r"\bvan cam bien\b", r"\bcum scv\b", r"\bbuly\b",
            r"\bloc dieu hoa\b", r"\bmay dao\b", r"\bmay ui\b", r"\bxe ben\b", r"\bhowo\b", r"\blap may\b", r"\blap xe\b"]),
    ("VC", [r"\bvan chuyen\b", r"\bcuoc\b", r"\bthue xe\b", r"\bboc xep\b"]),
]


def strip_purpose(n):
    """Bỏ cụm mô tả mục đích ('phục vụ ...', 'dự phòng ...') để phân loại/so khớp theo bản chất hàng hóa."""
    n = re.sub(r"\b(phuc vu|du phong|cho cac|cap cho)\b.*$", "", n)
    return n.strip()


def classify(name):
    n = " " + strip_purpose(norm(name)) + " "
    for grp, pats in CLASS_RULES:
        for p in pats:
            if re.search(p, n):
                return grp
    return "KH"


def _find_col(hdr_norm, keys):
    for i, h in enumerate(hdr_norm):
        for k in keys:
            if h == k or h.startswith(k):
                return i
    return None


def parse_quote(path):
    """Trả về list dict các dòng báo giá. Hỗ trợ nhiều sheet."""
    wb = openpyxl.load_workbook(lp(path), data_only=True)
    out = []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(min_row=1, max_row=ws.max_row, values_only=True))
        ncc = ""
        for r in rows[:6]:
            for v in r:
                if isinstance(v, str) and "CÔNG TY" in v.upper() and "PHÚ XUÂN" not in v.upper():
                    ncc = v.strip()
                    break
            if ncc:
                break
        hdr_idx, cmap = None, None
        for i, r in enumerate(rows[:40]):
            hn = [norm(v) for v in r]
            c_name = _find_col(hn, ["noi dung", "ten vat tu", "ten hang", "dien giai", "ten", "hang muc"])
            c_price = _find_col(hn, ["don gia"])
            if c_name is not None and c_price is not None:
                hdr_idx = i
                cmap = {
                    "name": c_name, "price": c_price,
                    "dvt": _find_col(hn, ["dvt", "don vi"]),
                    "qty": _find_col(hn, ["sl", "so luong", "khoi luong"]),
                    "amt": _find_col(hn, ["thanh tien"]),
                }
                break
        if hdr_idx is None:
            continue
        for r in rows[hdr_idx + 1:]:
            name = r[cmap["name"]] if cmap["name"] < len(r) else None
            first = norm(r[0]) if r and r[0] is not None else ""
            nname = norm(name)
            if (first.startswith("tong") or first.startswith("bang chu") or first.startswith("cong")
                    or nname.startswith("tong") or nname.startswith("bang chu")):
                break
            if not name or not str(name).strip():
                continue
            price = to_num(r[cmap["price"]]) if cmap["price"] < len(r) else None
            qty = to_num(r[cmap["qty"]]) if cmap["qty"] is not None and cmap["qty"] < len(r) else None
            if price is None:
                continue
            out.append({
                "ncc": ncc, "sheet": ws.title, "name": re.sub(r"\s+", " ", str(name)).strip(),
                "dvt": str(r[cmap["dvt"]]).strip() if cmap["dvt"] is not None and r[cmap["dvt"]] is not None else "",
                "qty": qty if qty is not None else 0.0, "price": price,
            })
    wb.close()
    return out


def dot_from_name(path):
    m = re.search(r"\bdot\s*(\d+)", norm(os.path.basename(path)))
    return int(m.group(1)) if m else None


def series_from_name(path):
    """Chuỗi hồ sơ (VD 'tt' = Thông Thụ, 'dt' = Động Trìm, '' = chuỗi chính) để không so lẫn số đợt giữa các dự án."""
    s = norm(os.path.splitext(os.path.basename(path))[0])
    s = re.sub(r"\bbao gia\b|\bsua chua\b|\bvat tu\b|\bdot\s*\d+\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def lp(path):
    """Hỗ trợ đường dẫn dài > 260 ký tự trên Windows."""
    ap = os.path.abspath(path)
    if os.name == "nt" and len(ap) >= 240 and not ap.startswith("\\\\?\\"):
        return "\\\\?\\" + ap
    return ap


# ============================================================================
# 4. LỆNH template
# ============================================================================
def write_input_workbook(path, ncc_rows, ref_rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "GIA_NCC"
    style_header(ws, 1, IN_NCC_COLS, [12, 22, 32, 16, 9, 10, 48, 18, 14, 8, 10, 15, 9, 30])
    for r, row in enumerate(ncc_rows, start=2):
        for c, v in enumerate(row, start=1):
            cell = ws.cell(r, c, v)
            cell.font = F_NORMAL
            cell.border = BORDER
        ws.cell(r, 1).number_format = DATE
        ws.cell(r, 11).number_format = "#,##0.##"
        ws.cell(r, 12).number_format = NUM
        ws.cell(r, 13).number_format = "0%"
    ws.freeze_panes = "A2"
    dv = DataValidation(type="list", formula1='"' + ",".join(g[0] for g in GROUPS) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("E2:E2000")

    ws2 = wb.create_sheet("GIA_THAM_CHIEU")
    style_header(ws2, 1, IN_REF_COLS, [10, 40, 18, 10, 12, 10, 34, 45, 12, 15, 10, 9, 30])
    for r, row in enumerate(ref_rows, start=2):
        for c, v in enumerate(row, start=1):
            cell = ws2.cell(r, c, v)
            cell.font = F_NORMAL
            cell.border = BORDER
        ws2.cell(r, 9).number_format = DATE
        ws2.cell(r, 10).number_format = NUM
        ws2.cell(r, 12).number_format = "0%"
    ws2.freeze_panes = "A2"
    dv2 = DataValidation(type="list", formula1='"' + ",".join(s[0] for s in SOURCES) + '"', allow_blank=True)
    ws2.add_data_validation(dv2)
    dv2.add("F2:F5000")
    dv3 = DataValidation(type="list", formula1='"C,K"', allow_blank=True)
    ws2.add_data_validation(dv3)
    dv3.add("K2:K5000")

    ws3 = wb.create_sheet("HUONG_DAN")
    lines = [
        "HƯỚNG DẪN NHẬP LIỆU KIỂM TRA GIÁ NCC",
        "1. Sheet GIA_NCC: mỗi dòng là 1 mặt hàng/dịch vụ NCC chào giá hoặc đề nghị thanh toán. Đơn giá nhập CHƯA VAT.",
        "2. Mã hàng: mã nội bộ để nối giá NCC với giá tham chiếu (VD H001). Cùng 1 mặt hàng phải cùng 1 mã ở cả 2 sheet. Không dùng ký tự * ? ~.",
        "3. Mã nhóm: " + "; ".join(f"{g[0]} = {g[1]}" for g in GROUPS),
        "4. Sheet GIA_THAM_CHIEU: mỗi dòng là 1 nguồn giá thị trường của 1 mã hàng. Tối thiểu 3 nguồn độc lập (không tính LS) với dòng trọng yếu.",
        "5. Loại nguồn: " + "; ".join(f"{s[0]} = {s[1]} (trọng số {s[2]})" for s in SOURCES),
        "6. Hệ số quy đổi: số ĐVT chuẩn chứa trong 1 ĐVT nguồn (VD nguồn bán theo phuy 200 lít, ĐVT chuẩn là lít -> hệ số 200). Để trống = 1.",
        "7. Đã gồm VAT: C = giá nguồn đã gồm VAT (sẽ tự quy đổi về chưa VAT theo Thuế suất), K = chưa gồm VAT.",
        "8. Ngày giá BẮT BUỘC nhập (giá quá hạn > số ngày tối đa tại 01_THAM_SO sẽ bị loại). Link/Số văn bản là bằng chứng bắt buộc để lưu hồ sơ.",
    ]
    for i, t in enumerate(lines, start=1):
        ws3.cell(i, 1, t).font = F_BOLD if i == 1 else F_NORMAL
    ws3.column_dimensions["A"].width = 160
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wb.save(path)


def cmd_template(args):
    write_input_workbook(args.out, [], [])
    print(f"[OK] Đã tạo file nhập liệu trống: {args.out}")


# ============================================================================
# 5. LỆNH history - Thư viện giá lịch sử
# ============================================================================
def cmd_history(args):
    rows, seen, files = [], set(), 0
    for root, _dirs, fnames in os.walk(args.root):
        for fn in fnames:
            if fn.startswith("~$") or not fn.lower().endswith(".xlsx"):
                continue
            if not norm(fn).startswith("bao gia"):
                continue
            path = os.path.join(root, fn)
            dot = dot_from_name(path)
            loai = "SC" if "sua chua" in norm(fn) else "VT"
            try:
                items = parse_quote(path)
            except Exception as e:
                print(f"[BỎ QUA] {path}: {e}")
                continue
            files += 1
            mdate = dt.date.fromtimestamp(os.path.getmtime(lp(path)))
            series = series_from_name(path)
            for it in items:
                dvt = clean_dvt(it["dvt"])
                k = (dot, series, loai, it["sheet"], item_key(it["name"]), dvt.lower(), it["price"], it["qty"])
                if k in seen:
                    continue
                seen.add(k)
                rows.append((dot, loai, it["ncc"], it["sheet"], it["name"], item_key(it["name"]), dvt,
                             it["qty"], it["price"], os.path.relpath(path, args.root), mdate, series))
    rows.sort(key=lambda x: (x[0] or 0, x[1], x[3], x[4]))
    print(f"Đã quét {files} file báo giá, {len(rows)} dòng giá (đã khử trùng lặp).")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "LICH_SU_CHI_TIET"
    title(ws, "THƯ VIỆN GIÁ LỊCH SỬ – CHI TIẾT CÁC ĐỢT BÁO GIÁ NCC",
          f"Nguồn: {args.root} | Cập nhật: {dt.date.today():%d/%m/%Y}", 14)
    hdr = ["STT", "Đợt", "Loại (VT/SC)", "Nhà cung cấp", "Sheet/Dự án", "Tên hàng hóa/dịch vụ", "Khóa chuẩn hóa",
           "ĐVT", "Số lượng", "Đơn giá (chưa VAT)", "Thành tiền", "File nguồn", "Ngày file", "Chuỗi hồ sơ"]
    style_header(ws, 4, hdr, [6, 6, 8, 30, 14, 50, 40, 8, 10, 14, 15, 50, 11, 10])
    r0 = 5
    for i, row in enumerate(rows):
        r = r0 + i
        vals = [i + 1] + list(row[:9])
        for c, v in enumerate(vals, start=1):
            ws.cell(r, c, v)
        ws.cell(r, 11, f"=I{r}*J{r}")
        ws.cell(r, 12, row[9])
        ws.cell(r, 13, row[10])
        ws.cell(r, 14, row[11])
        ws.cell(r, 9).number_format = "#,##0.##"
        ws.cell(r, 10).number_format = NUM
        ws.cell(r, 11).number_format = NUM
        ws.cell(r, 13).number_format = DATE
    r_end = max(r0, r0 + len(rows) - 1)
    rt = r_end + 1
    ws.cell(rt, 6, "TỔNG CỘNG").font = F_BOLD
    ws.cell(rt, 11, f"=SUM(K{r0}:K{r_end})").number_format = NUM
    for c in range(1, 15):
        ws.cell(rt, c).fill = TOTAL_FILL
        ws.cell(rt, c).font = F_BOLD
    box(ws, r0, rt, 1, 14)
    ws.freeze_panes = "G5"
    ws.auto_filter.ref = f"A4:N{r_end}"

    # Tổng hợp theo mã hàng (khóa + ĐVT)
    uniq, dvt_rep = {}, {}
    for row in rows:
        k = (row[5], row[6].lower())  # COUNTIFS không phân biệt hoa/thường
        uniq[k] = row[4]  # giữ tên của đợt sau cùng (đã sort theo đợt)
        dvt_rep.setdefault(k, row[6])
    ws2 = wb.create_sheet("TONG_HOP_MA_HANG")
    title(ws2, "THƯ VIỆN GIÁ LỊCH SỬ – TỔNG HỢP THEO MẶT HÀNG & CẢNH BÁO BIẾN ĐỘNG GIÁ",
          "Giá đợt đầu/gần nhất là bình quân các dòng trong đợt đó. Cảnh báo khi giá gần nhất tăng/giảm > 10% so đợt đầu hoặc biên độ max/min > 20%.", 16)
    hdr2 = ["STT", "Khóa chuẩn hóa", "Tên hàng hóa/dịch vụ (đợt gần nhất)", "ĐVT", "Số lần mua", "Tổng SL", "Tổng giá trị",
            "Giá thấp nhất", "Giá cao nhất", "Giá BQ gia quyền", "Đợt đầu", "Đợt gần nhất", "Giá đợt đầu", "Giá đợt gần nhất",
            "% biến động (gần nhất/đầu)", "Cảnh báo"]
    style_header(ws2, 4, hdr2, [6, 34, 50, 8, 8, 10, 15, 13, 13, 13, 7, 8, 13, 13, 11, 30])
    D = "LICH_SU_CHI_TIET"
    rg = lambda col: f"'{D}'!${col}${r0}:${col}${r_end}"
    s0 = 5
    for i, ((key, dvt_l), name) in enumerate(sorted(uniq.items(), key=lambda x: (norm(x[1]), x[0][1]))):
        r = s0 + i
        ws2.cell(r, 1, i + 1)
        ws2.cell(r, 2, key)
        ws2.cell(r, 3, name)
        ws2.cell(r, 4, dvt_rep[(key, dvt_l)])
        crit = f"{rg('G')},$B{r},{rg('H')},$D{r}"
        ws2.cell(r, 5, f"=COUNTIFS({crit})")
        ws2.cell(r, 6, f"=SUMIFS({rg('I')},{crit})")
        ws2.cell(r, 7, f"=SUMIFS({rg('K')},{crit})")
        ws2.cell(r, 8, f"=_xlfn.MINIFS({rg('J')},{crit})")
        ws2.cell(r, 9, f"=_xlfn.MAXIFS({rg('J')},{crit})")
        ws2.cell(r, 10, f"=IF(F{r}>0,G{r}/F{r},AVERAGEIFS({rg('J')},{crit}))")
        ws2.cell(r, 11, f"=_xlfn.MINIFS({rg('B')},{crit})")
        ws2.cell(r, 12, f"=_xlfn.MAXIFS({rg('B')},{crit})")
        ws2.cell(r, 13, f"=IFERROR(AVERAGEIFS({rg('J')},{crit},{rg('B')},K{r}),J{r})")
        ws2.cell(r, 14, f"=IFERROR(AVERAGEIFS({rg('J')},{crit},{rg('B')},L{r}),J{r})")
        ws2.cell(r, 15, f"=IF(M{r}>0,N{r}/M{r}-1,0)")
        ws2.cell(r, 16, f'=IF(O{r}>0.1,"TĂNG GIÁ >10%",IF(O{r}<-0.1,"GIẢM GIÁ >10%",""))&IF(AND(H{r}>0,I{r}/H{r}-1>0.2)," | BIÊN ĐỘ GIÁ >20%","")')
        for c in (6,):
            ws2.cell(r, c).number_format = "#,##0.##"
        for c in (7, 8, 9, 10, 13, 14):
            ws2.cell(r, c).number_format = NUM
        ws2.cell(r, 15).number_format = PCT
    s_end = max(s0, s0 + len(uniq) - 1)
    st = s_end + 1
    ws2.cell(st, 3, "TỔNG CỘNG")
    ws2.cell(st, 5, f"=SUM(E{s0}:E{s_end})")
    ws2.cell(st, 7, f"=SUM(G{s0}:G{s_end})").number_format = NUM
    for c in range(1, 17):
        ws2.cell(st, c).fill = TOTAL_FILL
        ws2.cell(st, c).font = F_BOLD
    box(ws2, s0, st, 1, 16)
    ws2.freeze_panes = "D5"
    ws2.auto_filter.ref = f"A4:P{s_end}"
    ws2.conditional_formatting.add(f"P{s0}:P{s_end}", FormulaRule(formula=[f'LEFT($P{s0},4)="TĂNG"'], fill=RED_FILL))
    ws2.conditional_formatting.add(f"P{s0}:P{s_end}", FormulaRule(formula=[f'ISNUMBER(SEARCH("BIÊN ĐỘ",$P{s0}))'], fill=YEL_FILL))

    ws3 = wb.create_sheet("99_KIEM_TRA")
    _write_check_sheet(ws3, "KIỂM TRA CHÉO THƯ VIỆN GIÁ LỊCH SỬ", [
        ("CHK-01", "Tổng giá trị chi tiết = Tổng giá trị tổng hợp theo mặt hàng", f"='{D}'!K{rt}", f"='TONG_HOP_MA_HANG'!G{st}"),
        ("CHK-02", "Số dòng chi tiết = Tổng số lần mua theo mặt hàng", f"=COUNTA('{D}'!F{r0}:F{r_end})", f"='TONG_HOP_MA_HANG'!E{st}"),
    ], [])
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    wb.save(args.out)
    print(f"[OK] Đã tạo Thư viện giá lịch sử: {args.out} ({len(uniq)} mặt hàng)")


def load_history(path):
    """Đọc giá trị (không công thức) từ thư viện: dict (key, dvt_norm) -> list rows."""
    wb = openpyxl.load_workbook(path, data_only=False, read_only=True)
    ws = wb["LICH_SU_CHI_TIET"]
    lib = {}
    for row in ws.iter_rows(min_row=5, values_only=True):
        if not row or row[0] is None or not isinstance(row[0], (int, float)):
            continue
        dot, loai, ncc, sheet, name, key, dvt, qty, price, _amt, f, mdate = row[1:13]
        series = row[13] if len(row) > 13 else ""
        if price is None:
            continue
        lib.setdefault((key, norm(dvt)), []).append({"dot": dot, "ncc": ncc, "name": name, "dvt": dvt, "series": series or "",
                                                      "price": float(price), "file": f, "date": to_date(mdate)})
    wb.close()
    return lib


# ============================================================================
# 6. LỆNH import
# ============================================================================
def cmd_import(args):
    lib = load_history(args.history) if args.history else {}
    ncc_rows, ref_rows, codes = [], [], {}
    cur_series = series_from_name(args.quote[0])
    cur_files = {os.path.basename(q).lower() for q in args.quote}
    for q in args.quote:
        items = parse_quote(q)
        for it in items:
            it["dvt"] = clean_dvt(it["dvt"])
        mdate = dt.date.fromtimestamp(os.path.getmtime(lp(q)))
        stem = os.path.splitext(os.path.basename(q))[0]
        print(f"- {os.path.basename(q)}: {len(items)} dòng")
        for it in items:
            k = (item_key(it["name"]), norm(it["dvt"]))
            if k not in codes:
                codes[k] = f"H{len(codes) + 1:03d}"
            ncc_rows.append([mdate, stem, it["ncc"], it["sheet"], classify(it["name"]), codes[k], it["name"], "", "",
                             clean_dvt(it["dvt"]), it["qty"], it["price"], None, os.path.basename(q)])
    # Giá lịch sử (LS): tối đa 3 đợt gần nhất trước đợt hiện tại (khớp chính xác, nếu không có thì khớp gần đúng)
    import difflib
    by_dvt = {}
    for (lk, ld), lst in lib.items():
        by_dvt.setdefault(ld, []).append((lk, lst))
    n_ls = 0
    n_fuzzy = 0
    for k, code in codes.items():
        cands = list(lib.get(k, []))
        fuzzy_note = ""
        if not cands:
            core = strip_purpose(k[0])
            nums = sorted(re.findall(r"\d+", core))
            best, best_r = None, 0.0
            for lk, lst in by_dvt.get(k[1], []):
                lcore = strip_purpose(lk)
                if sorted(re.findall(r"\d+", lcore)) != nums:
                    continue
                ratio = difflib.SequenceMatcher(None, core, lcore).ratio()
                if ratio > best_r:
                    best, best_r = lst, ratio
            if best is not None and best_r >= 0.80:
                cands = list(best)
                fuzzy_note = f" – KHỚP GẦN ĐÚNG {best_r:.0%}, cần rà soát"
                n_fuzzy += 1
        hist = [h for h in cands if h["dot"] is not None
                and os.path.basename(str(h["file"])).lower() not in cur_files
                and (args.dot is None or h["series"] != cur_series or h["dot"] < args.dot)]
        hist.sort(key=lambda h: (h["series"] == cur_series, h["dot"]), reverse=True)
        used_dots = []
        for h in hist:
            tag = (h["series"], h["dot"])
            if tag in used_dots:
                continue
            used_dots.append(tag)
            chuoi = f" ({h['series'].upper()})" if h["series"] else ""
            ref_rows.append([code, h["name"], "", h["dvt"], 1, "LS", f"{h['ncc']} – Báo giá đợt {h['dot']}{chuoi}",
                             h["file"], h["date"], h["price"], "K", 0, f"Lịch sử mua đợt {h['dot']}{chuoi}{fuzzy_note}"])
            n_ls += 1
            if len(used_dots) >= 3:
                break
    write_input_workbook(args.out, ncc_rows, ref_rows)
    print(f"[OK] File nhập liệu: {args.out}")
    print(f"     {len(ncc_rows)} dòng giá NCC, {len(codes)} mã hàng, {n_ls} dòng giá lịch sử (LS) tự điền"
          f" ({n_fuzzy} mã khớp gần đúng – cần rà soát).")
    print("     BƯỚC TIẾP: rà Mã nhóm tự gán, bổ sung giá thị trường (CBG/BGC/HANG/HD/WEB) vào sheet GIA_THAM_CHIEU rồi chạy lệnh build.")


# ============================================================================
# 7. LỆNH build - Dựng file Excel đối chiếu (công thức sống)
# ============================================================================
def read_input(path):
    wb = openpyxl.load_workbook(path, data_only=True)

    def read_sheet(name, cols):
        ws = wb[name]
        hdr = [norm(c.value) for c in ws[1]]
        idx = []
        for col in cols:
            nc = norm(col)
            idx.append(hdr.index(nc) if nc in hdr else None)
        out = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            vals = [row[i] if i is not None and i < len(row) else None for i in idx]
            if all(v is None or str(v).strip() == "" for v in vals):
                continue
            out.append(vals)
        return out

    ncc = read_sheet("GIA_NCC", IN_NCC_COLS)
    ref = read_sheet("GIA_THAM_CHIEU", IN_REF_COLS)
    wb.close()
    return ncc, ref


def _write_check_sheet(ws, heading, checks, infos):
    ws["A1"] = heading
    ws["A1"].font = F_TITLE
    ws["A2"] = "Quy ước: cột E = Giá trị A - Giá trị B, phải bằng 0 (|lệch| < 1). Dòng INF- là thông tin nghiệp vụ, không phải lỗi file."
    ws["A2"].font = F_SUB
    style_header(ws, 4, ["Mã KT", "Nội dung đối chiếu", "Giá trị A", "Giá trị B", "Chênh lệch", "Kết quả"],
                 [9, 70, 18, 18, 14, 14], 30)
    r = 5
    for code, desc, fa, fb in checks:
        ws.cell(r, 1, code)
        ws.cell(r, 2, desc)
        ws.cell(r, 3, fa)
        ws.cell(r, 4, fb)
        ws.cell(r, 5, f"=C{r}-D{r}")
        ws.cell(r, 6, f'=IF(ABS(E{r})<1,"KHỚP","LỆCH")')
        r += 1
    for code, desc, fa in infos:
        ws.cell(r, 1, code)
        ws.cell(r, 2, desc)
        ws.cell(r, 3, fa)
        ws.cell(r, 6, "THÔNG TIN")
        r += 1
    for rr in range(5, r):
        for c in (3, 4, 5):
            ws.cell(rr, c).number_format = NUM
    box(ws, 5, r - 1, 1, 6)
    ws.conditional_formatting.add(f"F5:F{r - 1}", FormulaRule(formula=['$F5="LỆCH"'], fill=RED_FILL))
    ws.conditional_formatting.add(f"F5:F{r - 1}", FormulaRule(formula=['$F5="KHỚP"'], fill=GRN_FILL))
    ws.freeze_panes = "A5"
    page_setup(ws)


def cmd_build(args):
    ncc, ref = read_input(args.input)
    if not ncc:
        print("[LỖI] File nhập liệu không có dòng giá NCC nào.")
        sys.exit(2)
    ngay_kt = to_date(args.ngay_kiem_tra) if args.ngay_kiem_tra else dt.date.today()
    spare = args.spare
    n_rows = len(ncc) + spare
    n_ref = len(ref) + max(spare * 3, 60)
    R0 = 6
    RE = R0 + n_rows - 1          # dòng cuối vùng dữ liệu 02/04
    RRE = R0 + n_ref - 1          # dòng cuối vùng dữ liệu 03
    S2, S3, S4 = "'02_GIA_NCC'", "'03_GIA_THI_TRUONG'", "'04_DOI_CHIEU'"

    wb = openpyxl.Workbook()
    ws0 = wb.active
    ws0.title = "00_HUONG_DAN"

    # ---------------- 01_THAM_SO ----------------
    wp = wb.create_sheet("01_THAM_SO")
    title(wp, "THAM SỐ KIỂM SOÁT GIÁ (ô nền vàng được phép chỉnh)", "Mọi công thức của file tham chiếu sheet này.", 7)
    for col, w in zip("ABCDEFG", [4, 52, 22, 14, 14, 14, 14]):
        wp.column_dimensions[col].width = w
    wp["A3"] = "A. THÔNG SỐ CHUNG"
    wp["A3"].font = F_BOLD
    gen = [
        ("Đơn vị", COMPANY, None, None),
        ("Đợt / phạm vi kiểm tra", args.dot or "", None, None),
        ("Ngày kiểm tra", ngay_kt, "NgayKT", DATE),
        ("Tuổi tối đa của giá tham chiếu (ngày)", PARAMS_DEFAULT["TuoiMax"], "TuoiMax", "0"),
        ("Số nguồn giá thị trường độc lập tối thiểu (không tính LS)", PARAMS_DEFAULT["MinNguon"], "MinNguon", "0"),
        ("Ngưỡng giá trị trọng yếu của 1 dòng (đ) – bắt buộc đủ nguồn", PARAMS_DEFAULT["NguongTrongYeu"], "NguongTrongYeu", NUM),
        ("Ngưỡng đại tu / sửa chữa lớn (đ/lần)", PARAMS_DEFAULT["NguongDaiTu"], "NguongDaiTu", NUM),
        ("Xếp hạng NCC loại A nếu tỷ lệ tiền đề nghị giảm trừ ≤", PARAMS_DEFAULT["XH_A"], "XH_A", "0.0%"),
        ("Xếp hạng NCC loại B nếu tỷ lệ ≤", PARAMS_DEFAULT["XH_B"], "XH_B", "0.0%"),
        ("Xếp hạng NCC loại C nếu tỷ lệ ≤ (lớn hơn → loại D)", PARAMS_DEFAULT["XH_C"], "XH_C", "0.0%"),
    ]
    r = 4
    for label, val, name, fmt in gen:
        wp.cell(r, 2, label)
        c = wp.cell(r, 3, val)
        c.fill = INPUT_FILL
        if fmt:
            c.number_format = fmt
        if name:
            add_name(wb, name, f"'01_THAM_SO'!$C${r}")
            wp.cell(r, 4, name).font = Font(name=FONT, size=9, italic=True, color="808080")
        r += 1
    box(wp, 4, r - 1, 2, 3)
    dot_cell = "'01_THAM_SO'!$C$5"

    r += 1
    wp.cell(r, 1, "B. NGƯỠNG CẢNH BÁO CHÊNH LỆCH ĐƠN GIÁ THEO NHÓM HÀNG (so giá thị trường chuẩn)").font = F_BOLD
    r += 1
    hdr_r = r
    for i, h in enumerate(["Mã nhóm", "Tên nhóm hàng", "Vàng cao (>)", "Đỏ cao (>)", "Vàng thấp (< -)", "Đỏ thấp (< -)"], start=2):
        c = wp.cell(r, i, h)
        c.font = F_HDR
        c.fill = HDR_FILL
        c.alignment = WRAP_C
    r += 1
    g0 = r
    for g in GROUPS:
        for i, v in enumerate(g, start=2):
            c = wp.cell(r, i, v)
            if i >= 4:
                c.number_format = "0%"
                c.fill = INPUT_FILL
        r += 1
    g1 = r - 1
    box(wp, hdr_r, g1, 2, 7)
    add_name(wb, "tblNhom", f"'01_THAM_SO'!$B${g0}:$G${g1}")
    add_name(wb, "dsNhom", f"'01_THAM_SO'!$B${g0}:$B${g1}")
    wp.column_dimensions["C"].width = 52

    r += 1
    wp.cell(r, 1, "C. LOẠI NGUỒN GIÁ THAM CHIẾU & TRỌNG SỐ ĐỘ TIN CẬY").font = F_BOLD
    r += 1
    hdr_r = r
    for i, h in enumerate(["Mã nguồn", "Mô tả nguồn giá", "Trọng số"], start=2):
        c = wp.cell(r, i, h)
        c.font = F_HDR
        c.fill = HDR_FILL
        c.alignment = WRAP_C
    r += 1
    n0 = r
    for s in SOURCES:
        wp.cell(r, 2, s[0])
        wp.cell(r, 3, s[1])
        c = wp.cell(r, 4, s[2])
        c.fill = INPUT_FILL
        c.number_format = "0.0"
        r += 1
    n1 = r - 1
    box(wp, hdr_r, n1, 2, 4)
    add_name(wb, "tblNguon", f"'01_THAM_SO'!$B${n0}:$D${n1}")
    add_name(wb, "dsNguon", f"'01_THAM_SO'!$B${n0}:$B${n1}")

    r += 1
    wp.cell(r, 1, "D. MỨC RỦI RO GIÁ & HƯỚNG XỬ LÝ").font = F_BOLD
    r += 1
    hdr_r = r
    for i, h in enumerate(["Mức rủi ro", "Đề xuất xử lý", "Điểm nghiêm trọng"], start=2):
        c = wp.cell(r, i, h)
        c.font = F_HDR
        c.fill = HDR_FILL
        c.alignment = WRAP_C
    r += 1
    k0 = r
    for rk in RISKS:
        wp.cell(r, 2, rk[0])
        wp.cell(r, 3, rk[1]).alignment = WRAP_L
        wp.cell(r, 4, rk[2])
        wp.row_dimensions[r].height = 42
        r += 1
    k1 = r - 1
    box(wp, hdr_r, k1, 2, 4)
    risk_cf(wp, f"B{k0}:B{k1}", f"$B{k0}")
    add_name(wb, "tblRuiRo", f"'01_THAM_SO'!$B${k0}:$D${k1}")
    page_setup(wp, landscape=False)

    # ---------------- 02_GIA_NCC ----------------
    w2 = wb.create_sheet("02_GIA_NCC")
    title(w2, "BẢNG GIÁ NHÀ CUNG CẤP CHÀO / ĐỀ NGHỊ THANH TOÁN (đơn giá chưa VAT)",
          "Ô nền vàng là ô nhập liệu. Thêm dòng mới vào các dòng trống phía dưới (STT, Mã dòng, Thành tiền tự tính).", 17)
    h2 = ["STT", "Mã dòng", "Ngày chứng từ", "Số chứng từ/Báo giá", "Nhà cung cấp", "Dự án/Công trường", "Mã nhóm",
          "Mã hàng", "Tên hàng hóa/dịch vụ", "Quy cách/Model/Mã TB", "Hãng/Xuất xứ", "ĐVT", "Số lượng",
          "Đơn giá NCC (chưa VAT)", "Thành tiền (chưa VAT)", "Thuế suất VAT", "Ghi chú/File nguồn"]
    style_header(w2, 5, h2, [5, 8, 11, 22, 28, 14, 7, 8, 46, 16, 12, 7, 9, 14, 16, 7, 26])
    for i in range(n_rows):
        rr = R0 + i
        w2.cell(rr, 1, f'=IF(I{rr}="","",COUNTA($I${R0}:I{rr}))')
        w2.cell(rr, 2, f'=IF(I{rr}="","","D"&TEXT(A{rr},"000"))')
        w2.cell(rr, 15, f'=IF(OR(I{rr}="",M{rr}="",N{rr}=""),"",M{rr}*N{rr})')
        if i < len(ncc):
            v = ncc[i]
            vals = {3: to_date(v[0]), 4: v[1], 5: v[2], 6: v[3], 7: (str(v[4]).strip().upper() if v[4] else None),
                    8: (str(v[5]).strip() if v[5] is not None else None), 9: v[6], 10: v[7], 11: v[8], 12: v[9],
                    13: to_num(v[10]), 14: to_num(v[11]), 16: to_num(v[12]), 17: v[13]}
            for c, val in vals.items():
                w2.cell(rr, c, val)
        for c in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17):
            w2.cell(rr, c).fill = INPUT_FILL
        w2.cell(rr, 3).number_format = DATE
        w2.cell(rr, 13).number_format = "#,##0.##"
        w2.cell(rr, 14).number_format = NUM
        w2.cell(rr, 15).number_format = NUM
        w2.cell(rr, 16).number_format = "0%"
    t2 = RE + 1
    w2.cell(t2, 9, "TỔNG CỘNG")
    w2.cell(t2, 15, f"=SUM(O{R0}:O{RE})").number_format = NUM
    for c in range(1, 18):
        w2.cell(t2, c).fill = TOTAL_FILL
        w2.cell(t2, c).font = F_BOLD
    box(w2, R0, t2, 1, 17)
    w2.freeze_panes = "J6"
    w2.auto_filter.ref = f"A5:Q{RE}"
    dv = DataValidation(type="list", formula1="=dsNhom", allow_blank=True)
    w2.add_data_validation(dv)
    dv.add(f"G{R0}:G{RE}")
    page_setup(w2, print_title_rows="5:5")

    # ---------------- 03_GIA_THI_TRUONG ----------------
    w3 = wb.create_sheet("03_GIA_THI_TRUONG")
    title(w3, "BẢNG GIÁ THAM CHIẾU THỊ TRƯỜNG (mỗi dòng = 1 nguồn giá của 1 mã hàng)",
          "Đơn giá quy đổi = Đơn giá nguồn / Hệ số / (1+VAT nếu đã gồm VAT). Hợp lệ = có Mã hàng, giá > 0, có Ngày giá, tuổi ≤ TuoiMax, trọng số > 0.", 19)
    h3 = ["STT", "Mã hàng", "Tên hàng theo nguồn", "Quy cách/Hãng", "ĐVT nguồn", "Hệ số quy đổi (ĐVT chuẩn/1 ĐVT nguồn)",
          "Loại nguồn", "Tên nguồn/Đơn vị báo giá", "Link/Số văn bản/Bằng chứng", "Ngày giá", "Đơn giá nguồn",
          "Đã gồm VAT (C/K)", "Thuế suất VAT", "Đơn giá quy đổi chưa VAT/ĐVT chuẩn", "Tuổi dữ liệu (ngày)", "Trọng số",
          "Hợp lệ (1/0)", "Giá × Trọng số", "Ghi chú"]
    style_header(w3, 5, h3, [5, 8, 36, 14, 8, 10, 8, 30, 36, 11, 14, 8, 7, 15, 8, 7, 7, 15, 24])
    for i in range(n_ref):
        rr = R0 + i
        w3.cell(rr, 1, f'=IF(B{rr}="","",COUNTA($B${R0}:B{rr}))')
        w3.cell(rr, 14, f'=IF(OR(B{rr}="",K{rr}=""),"",K{rr}/IF(N(F{rr})>0,F{rr},1)/IF(L{rr}="C",1+N(M{rr}),1))')
        w3.cell(rr, 15, f'=IF(OR(B{rr}="",J{rr}=""),"",NgayKT-J{rr})')
        w3.cell(rr, 16, f'=IF(B{rr}="","",IFERROR(VLOOKUP(G{rr},tblNguon,3,FALSE),0))')
        w3.cell(rr, 17, f'=IF(AND(B{rr}<>"",ISNUMBER(N{rr}),ISNUMBER(O{rr})),IF(AND(N{rr}>0,O{rr}<=TuoiMax,N(P{rr})>0),1,0),0)')
        w3.cell(rr, 18, f'=IF(Q{rr}=1,N{rr}*P{rr},0)')
        if i < len(ref):
            v = ref[i]
            vals = {2: (str(v[0]).strip() if v[0] is not None else None), 3: v[1], 4: v[2], 5: v[3], 6: to_num(v[4]),
                    7: (str(v[5]).strip().upper() if v[5] else None), 8: v[6], 9: v[7], 10: to_date(v[8]),
                    11: to_num(v[9]), 12: (str(v[10]).strip().upper() if v[10] else "K"), 13: to_num(v[11]), 19: v[12]}
            for c, val in vals.items():
                w3.cell(rr, c, val)
        for c in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 19):
            w3.cell(rr, c).fill = INPUT_FILL
        w3.cell(rr, 10).number_format = DATE
        w3.cell(rr, 11).number_format = NUM
        w3.cell(rr, 13).number_format = "0%"
        w3.cell(rr, 14).number_format = NUM
        w3.cell(rr, 18).number_format = NUM
    box(w3, R0, RRE, 1, 19)
    w3.freeze_panes = "D6"
    w3.auto_filter.ref = f"A5:S{RRE}"
    dvs = DataValidation(type="list", formula1="=dsNguon", allow_blank=True)
    w3.add_data_validation(dvs)
    dvs.add(f"G{R0}:G{RRE}")
    dvc = DataValidation(type="list", formula1='"C,K"', allow_blank=True)
    w3.add_data_validation(dvc)
    dvc.add(f"L{R0}:L{RRE}")
    w3.conditional_formatting.add(f"Q{R0}:Q{RRE}", FormulaRule(formula=[f'AND($B{R0}<>"",$Q{R0}=0)'], fill=RED_FILL))
    page_setup(w3, print_title_rows="5:5")

    def r3(col):
        return f"{S3}!${col}${R0}:${col}${RRE}"

    # ---------------- 04_DOI_CHIEU ----------------
    w4 = wb.create_sheet("04_DOI_CHIEU")
    title(w4, "BẢNG ĐỐI CHIẾU ĐƠN GIÁ NCC VỚI GIÁ THỊ TRƯỜNG & ĐÁNH GIÁ RỦI RO",
          "Giá chuẩn = bình quân gia quyền theo trọng số độ tin cậy các nguồn hợp lệ. Giá trần chấp nhận = Giá chuẩn × (1 + ngưỡng Vàng cao của nhóm).", 36)
    h4 = ["STT", "Mã dòng", "Nhà cung cấp", "Dự án", "Mã nhóm", "Mã hàng", "Tên hàng hóa/dịch vụ", "ĐVT", "Số lượng",
          "Đơn giá NCC", "Thành tiền NCC", "Số nguồn hợp lệ (gồm LS)", "Số nguồn TT độc lập (≠LS)", "Giá TT thấp nhất",
          "Giá TT cao nhất", "Giá TT chuẩn (BQ gia quyền)", "Chênh lệch đơn giá so giá chuẩn (đ)", "% so giá chuẩn",
          "% so giá thấp nhất", "Ngưỡng Vàng cao", "Ngưỡng Đỏ cao", "Ngưỡng Vàng thấp", "Ngưỡng Đỏ thấp",
          "MỨC RỦI RO GIÁ", "Độ tin cậy dữ liệu", "Cờ trọng yếu", "Cờ ngưỡng đại tu", "Giá trần chấp nhận",
          "Đơn giá đề xuất duyệt", "Tiền đề nghị giảm trừ", "Giá trị chênh lệch so giá chuẩn (đ)",
          "Thành tiền NCC có tham chiếu", "Đề xuất xử lý", "Ngoại lệ (1/0)", "STT ngoại lệ", "Ghi chú kiểm tra"]
    widths4 = [5, 7, 24, 12, 6, 7, 40, 6, 8, 13, 15, 8, 8, 13, 13, 13, 13, 9, 9, 7, 7, 7, 7, 24, 18, 20, 16, 13, 13, 14,
               15, 15, 60, 7, 7, 24]
    style_header(w4, 5, h4, widths4, 60)
    m2 = {"B": "B", "C": "E", "D": "F", "E": "G", "F": "H", "G": "I", "H": "L", "I": "M", "J": "N", "K": "O"}
    for i in range(n_rows):
        r = R0 + i
        w4.cell(r, 1, f'=IF({S2}!$I{r}="","",{S2}!A{r})')
        for col, src in m2.items():
            w4[f"{col}{r}"] = f'=IF($A{r}="","",{S2}!{src}{r})'
        w4[f"L{r}"] = f'=IF($A{r}="","",COUNTIFS({r3("B")},$F{r},{r3("Q")},1))'
        w4[f"M{r}"] = f'=IF($A{r}="","",COUNTIFS({r3("B")},$F{r},{r3("Q")},1,{r3("G")},"<>LS"))'
        w4[f"N{r}"] = f'=IF(OR($A{r}="",N($L{r})=0),"",_xlfn.MINIFS({r3("N")},{r3("B")},$F{r},{r3("Q")},1))'
        w4[f"O{r}"] = f'=IF(OR($A{r}="",N($L{r})=0),"",_xlfn.MAXIFS({r3("N")},{r3("B")},$F{r},{r3("Q")},1))'
        w4[f"P{r}"] = (f'=IF(OR($A{r}="",N($L{r})=0),"",SUMIFS({r3("R")},{r3("B")},$F{r},{r3("Q")},1)'
                       f'/SUMIFS({r3("P")},{r3("B")},$F{r},{r3("Q")},1))')
        w4[f"Q{r}"] = f'=IF(OR(NOT(ISNUMBER($P{r})),NOT(ISNUMBER($J{r}))),"",$J{r}-$P{r})'
        w4[f"R{r}"] = f'=IF(OR(NOT(ISNUMBER($P{r})),NOT(ISNUMBER($J{r}))),"",$J{r}/$P{r}-1)'
        w4[f"S{r}"] = f'=IF(OR(NOT(ISNUMBER($N{r})),NOT(ISNUMBER($J{r}))),"",$J{r}/$N{r}-1)'
        for col, k in (("T", 3), ("U", 4), ("V", 5), ("W", 6)):
            w4[f"{col}{r}"] = f'=IF($A{r}="","",IFERROR(VLOOKUP($E{r},tblNhom,{k},FALSE),""))'
        w4[f"X{r}"] = (f'=IF($A{r}="","",IF($T{r}="","LỖI MÃ NHÓM",IF(NOT(ISNUMBER($R{r})),"XÁM - THIẾU GIÁ THAM CHIẾU",'
                       f'IF($R{r}>$U{r},"ĐỎ - GIÁ CAO",IF($R{r}>$T{r},"VÀNG - GIÁ CAO",IF($R{r}<-$W{r},"ĐỎ - GIÁ THẤP BẤT THƯỜNG",'
                       f'IF($R{r}<-$V{r},"VÀNG - GIÁ THẤP","XANH - HỢP LÝ")))))))')
        w4[f"Y{r}"] = f'=IF($A{r}="","",IF(N($M{r})>=MinNguon,"ĐỦ NGUỒN","THIẾU NGUỒN TT ("&N($M{r})&"/"&MinNguon&")"))'
        w4[f"Z{r}"] = (f'=IF($A{r}="","",IF(N($K{r})>=NguongTrongYeu,IF(N($M{r})<MinNguon,"TRỌNG YẾU - BỔ SUNG BÁO GIÁ",'
                       f'"TRỌNG YẾU"),""))')
        w4[f"AA{r}"] = f'=IF($A{r}="","",IF(AND(OR($E{r}="SC",$E{r}="GC"),N($K{r})>=NguongDaiTu),"CHẠM NGƯỠNG ĐẠI TU",""))'
        w4[f"AB{r}"] = f'=IF(AND(ISNUMBER($P{r}),ISNUMBER($T{r})),$P{r}*(1+$T{r}),"")'
        w4[f"AC{r}"] = f'=IF($A{r}="","",IF(ISNUMBER($AB{r}),MIN(N($J{r}),$AB{r}),N($J{r})))'
        w4[f"AD{r}"] = f'=IF($A{r}="",0,(N($J{r})-$AC{r})*N($I{r}))'
        w4[f"AE{r}"] = f'=IF(ISNUMBER($P{r}),(N($J{r})-$P{r})*N($I{r}),0)'
        w4[f"AF{r}"] = f'=IF(ISNUMBER($P{r}),N($K{r}),0)'
        w4[f"AG{r}"] = (f'=IF($A{r}="","",IFERROR(VLOOKUP($X{r},tblRuiRo,2,FALSE),"")'
                        f'&IF(ISNUMBER(SEARCH("BỔ SUNG",$Z{r}))," | Giá trị trọng yếu: bổ sung đủ "&MinNguon&" nguồn giá thị trường độc lập","")'
                        f'&IF($AA{r}<>""," | Chạm ngưỡng 150 tr: rà soát tách tờ trình đại tu/sửa chữa lớn",""))')
        w4[f"AH{r}"] = (f'=IF($A{r}="",0,IF(OR(LEFT($X{r},4)<>"XANH",ISNUMBER(SEARCH("BỔ SUNG",$Z{r})),$AA{r}<>""),1,0))')
        w4[f"AI{r}"] = f'=IF($AH{r}=1,SUM($AH${R0}:$AH{r}),"")'
        w4[f"AJ{r}"].fill = INPUT_FILL
        for col in ("I",):
            w4[f"{col}{r}"].number_format = "#,##0.##"
        for col in ("J", "K", "N", "O", "P", "Q", "AB", "AC", "AD", "AE", "AF"):
            w4[f"{col}{r}"].number_format = NUM
        for col in ("R", "S", "T", "U", "V", "W"):
            w4[f"{col}{r}"].number_format = PCT
        w4[f"AG{r}"].alignment = WRAP_L
        w4[f"G{r}"].alignment = WRAP_L
    t4 = RE + 1
    w4.cell(t4, 7, "TỔNG CỘNG")
    for col in ("K", "AD", "AE", "AF", "AH"):
        w4[f"{col}{t4}"] = f"=SUM({col}{R0}:{col}{RE})"
        w4[f"{col}{t4}"].number_format = NUM
    for c in range(1, 37):
        w4.cell(t4, c).fill = TOTAL_FILL
    box(w4, R0, t4, 1, 36)
    for c in range(1, 37):
        w4.cell(t4, c).font = F_BOLD
    risk_cf(w4, f"X{R0}:X{RE}", f"$X{R0}")
    w4.conditional_formatting.add(f"Y{R0}:Y{RE}", FormulaRule(formula=[f'LEFT($Y{R0},6)="THIẾU "'], fill=ORG_FILL))
    w4.conditional_formatting.add(f"Z{R0}:Z{RE}", FormulaRule(formula=[f'ISNUMBER(SEARCH("BỔ SUNG",$Z{R0}))'], fill=ORG_FILL))
    w4.conditional_formatting.add(f"AA{R0}:AA{RE}", FormulaRule(formula=[f'$AA{R0}<>""'], fill=RED_FILL))
    for col in ("T", "U", "V", "W", "AH", "AI"):
        w4.column_dimensions[col].outlineLevel = 1
        w4.column_dimensions[col].hidden = True
    w4.freeze_panes = "H6"
    w4.auto_filter.ref = f"A5:AJ{RE}"
    page_setup(w4, print_title_rows="5:5")

    def r4(col):
        return f"{S4}!${col}${R0}:${col}${RE}"

    # ---------------- 05_TONG_HOP_NCC ----------------
    w5 = wb.create_sheet("05_TONG_HOP_NCC")
    title(w5, "TỔNG HỢP & XẾP HẠNG NHÀ CUNG CẤP THEO MỨC ĐỘ HỢP LÝ VỀ GIÁ",
          "Xếp hạng theo tỷ lệ Tiền đề nghị giảm trừ / Tổng giá trị: A ≤ XH_A; B ≤ XH_B; C ≤ XH_C; D > XH_C. Thêm NCC mới vào dòng trống.", 18)
    h5 = ["STT", "Nhà cung cấp", "Số dòng", "Tổng giá trị NCC", "Giá trị có tham chiếu", "ĐỎ - GIÁ CAO", "VÀNG - GIÁ CAO",
          "XANH - HỢP LÝ", "VÀNG - GIÁ THẤP", "ĐỎ - GIÁ THẤP BẤT THƯỜNG", "XÁM - THIẾU GIÁ THAM CHIẾU", "LỖI MÃ NHÓM",
          "Tiền đề nghị giảm trừ", "Tỷ lệ giảm trừ / giá trị", "Giá trị chênh lệch so giá chuẩn",
          "% chênh lệch BQ so giá chuẩn", "Xếp hạng", "Kết luận"]
    style_header(w5, 5, h5, [5, 40, 7, 16, 16, 8, 8, 8, 8, 9, 9, 7, 15, 9, 15, 9, 8, 60], 48)
    suppliers = []
    for v in ncc:
        if v[2] and str(v[2]).strip() not in suppliers:
            suppliers.append(str(v[2]).strip())
    n5 = len(suppliers) + 5
    for i in range(n5):
        r = R0 + i
        if i < len(suppliers):
            w5.cell(r, 2, suppliers[i])
        w5.cell(r, 2).fill = INPUT_FILL
        w5.cell(r, 1, f'=IF(B{r}="","",COUNTA($B${R0}:B{r}))')
        w5[f"C{r}"] = f'=IF($B{r}="","",COUNTIFS({r4("C")},$B{r}))'
        w5[f"D{r}"] = f'=IF($B{r}="","",SUMIFS({r4("K")},{r4("C")},$B{r}))'
        w5[f"E{r}"] = f'=IF($B{r}="","",SUMIFS({r4("AF")},{r4("C")},$B{r}))'
        for j, col in enumerate(["F", "G", "H", "I", "J", "K", "L"]):
            w5[f"{col}{r}"] = f'=IF($B{r}="","",COUNTIFS({r4("C")},$B{r},{r4("X")},{col}$5))'
        w5[f"M{r}"] = f'=IF($B{r}="","",SUMIFS({r4("AD")},{r4("C")},$B{r}))'
        w5[f"N{r}"] = f'=IF($B{r}="","",IF(N($D{r})>0,$M{r}/$D{r},0))'
        w5[f"O{r}"] = f'=IF($B{r}="","",SUMIFS({r4("AE")},{r4("C")},$B{r}))'
        w5[f"P{r}"] = f'=IF($B{r}="","",IF(N($E{r})>0,$O{r}/$E{r},""))'
        w5[f"Q{r}"] = (f'=IF($B{r}="","",IF(N($C{r})=0,"",IF(OR(N($K{r})+N($L{r})=$C{r},AND(N($D{r})>0,N($E{r})/$D{r}<0.5)),"CHƯA ĐỦ DỮ LIỆU",'
                       f'IF($N{r}<=XH_A,"A",IF($N{r}<=XH_B,"B",IF($N{r}<=XH_C,"C","D"))))))')
        w5[f"R{r}"] = (f'=IF($Q{r}="","",CHOOSE(MATCH($Q{r},{{"A","B","C","D","CHƯA ĐỦ DỮ LIỆU"}},0),'
                       f'"Giá hợp lý – tiếp tục hợp tác","Cơ bản hợp lý – đàm phán các dòng vượt giá trần",'
                       f'"Cảnh báo – yêu cầu giải trình, giảm giá, bổ sung báo giá cạnh tranh",'
                       f'"Rủi ro cao – trình BLĐ xem xét đàm phán lại / lựa chọn NCC thay thế",'
                       f'"Bổ sung giá tham chiếu trước khi xếp hạng")'
                       f'&IF(N($J{r})>0," | Có "&$J{r}&" dòng giá thấp bất thường: kiểm soát chất lượng","")'
                       f'&IF(N($K{r})>0," | "&$K{r}&" dòng chưa có giá tham chiếu",""))')
        for col in ("D", "E", "M", "O"):
            w5[f"{col}{r}"].number_format = NUM
        for col in ("N", "P"):
            w5[f"{col}{r}"].number_format = PCT
        w5[f"R{r}"].alignment = WRAP_L
    e5 = R0 + n5 - 1
    t5 = e5 + 1
    w5.cell(t5, 2, "TỔNG CỘNG")
    for col in ("C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "O"):
        w5[f"{col}{t5}"] = f"=SUM({col}{R0}:{col}{e5})"
        w5[f"{col}{t5}"].number_format = NUM
    w5[f"N{t5}"] = f"=IF(D{t5}>0,M{t5}/D{t5},0)"
    w5[f"N{t5}"].number_format = PCT
    w5[f"P{t5}"] = f'=IF(E{t5}>0,O{t5}/E{t5},"")'
    w5[f"P{t5}"].number_format = PCT
    for c in range(1, 19):
        w5.cell(t5, c).fill = TOTAL_FILL
    box(w5, R0, t5, 1, 18)
    for c in range(1, 19):
        w5.cell(t5, c).font = F_BOLD
    for val, fill in (("A", GRN_FILL), ("B", PatternFill("solid", fgColor="E2EFDA")), ("C", YEL_FILL), ("D", RED_FILL),
                      ("CHƯA ĐỦ DỮ LIỆU", GRY_FILL)):
        w5.conditional_formatting.add(f"Q{R0}:Q{e5}", FormulaRule(formula=[f'$Q{R0}="{val}"'], fill=fill, font=F_BOLD))
    w5.freeze_panes = "C6"
    page_setup(w5, print_title_rows="5:5")

    # ---------------- 06_TONG_HOP_NHOM ----------------
    w6 = wb.create_sheet("06_TONG_HOP_NHOM")
    title(w6, "TỔNG HỢP KẾT QUẢ KIỂM TRA GIÁ THEO NHÓM HÀNG", "Danh mục nhóm lấy từ 01_THAM_SO.", 15)
    h6 = ["STT", "Mã nhóm", "Tên nhóm hàng", "Số dòng", "Tổng giá trị NCC", "ĐỎ - GIÁ CAO", "VÀNG - GIÁ CAO",
          "XANH - HỢP LÝ", "VÀNG - GIÁ THẤP", "ĐỎ - GIÁ THẤP BẤT THƯỜNG", "XÁM - THIẾU GIÁ THAM CHIẾU",
          "Tiền đề nghị giảm trừ", "Tỷ lệ giảm trừ / giá trị", "Giá trị chênh lệch so giá chuẩn", "% chênh lệch BQ so giá chuẩn"]
    style_header(w6, 5, h6, [5, 8, 46, 7, 16, 8, 8, 8, 8, 9, 9, 15, 9, 15, 9], 48)
    for i in range(len(GROUPS)):
        r = R0 + i
        w6.cell(r, 1, i + 1)
        w6[f"B{r}"] = f"='01_THAM_SO'!B{g0 + i}"
        w6[f"C{r}"] = f"='01_THAM_SO'!C{g0 + i}"
        w6[f"D{r}"] = f'=COUNTIFS({r4("E")},$B{r})'
        w6[f"E{r}"] = f'=SUMIFS({r4("K")},{r4("E")},$B{r})'
        for col in ("F", "G", "H", "I", "J", "K"):
            w6[f"{col}{r}"] = f'=COUNTIFS({r4("E")},$B{r},{r4("X")},{col}$5)'
        w6[f"L{r}"] = f'=SUMIFS({r4("AD")},{r4("E")},$B{r})'
        w6[f"M{r}"] = f'=IF(E{r}>0,L{r}/E{r},0)'
        w6[f"N{r}"] = f'=SUMIFS({r4("AE")},{r4("E")},$B{r})'
        w6[f"O{r}"] = f'=IF(SUMIFS({r4("AF")},{r4("E")},$B{r})>0,N{r}/SUMIFS({r4("AF")},{r4("E")},$B{r}),"")'
        for col in ("E", "L", "N"):
            w6[f"{col}{r}"].number_format = NUM
        for col in ("M", "O"):
            w6[f"{col}{r}"].number_format = PCT
    e6 = R0 + len(GROUPS) - 1
    t6 = e6 + 1
    w6.cell(t6, 3, "TỔNG CỘNG")
    for col in ("D", "E", "F", "G", "H", "I", "J", "K", "L", "N"):
        w6[f"{col}{t6}"] = f"=SUM({col}{R0}:{col}{e6})"
        w6[f"{col}{t6}"].number_format = NUM
    w6[f"M{t6}"] = f"=IF(E{t6}>0,L{t6}/E{t6},0)"
    w6[f"M{t6}"].number_format = PCT
    for c in range(1, 16):
        w6.cell(t6, c).fill = TOTAL_FILL
    box(w6, R0, t6, 1, 15)
    for c in range(1, 16):
        w6.cell(t6, c).font = F_BOLD
    w6.freeze_panes = "D6"
    page_setup(w6)

    # ---------------- 07_BAO_CAO ----------------
    w7 = wb.create_sheet("07_BAO_CAO")
    for col, wdt in zip("ABCDEFGHIJK", [6, 30, 40, 7, 9, 13, 13, 9, 22, 14, 50]):
        w7.column_dimensions[col].width = wdt
    w7["A1"] = COMPANY
    w7["A1"].font = F_BOLD
    w7.merge_cells("A1:C1")
    w7["F1"] = "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"
    w7["F1"].font = F_BOLD
    w7["F2"] = "Độc lập - Tự do - Hạnh phúc"
    w7["F2"].font = Font(name=FONT, size=11, bold=True, underline="single")
    w7.merge_cells("F1:K1")
    w7.merge_cells("F2:K2")
    w7["F1"].alignment = w7["F2"].alignment = Alignment(horizontal="center")
    w7["A4"] = "BÁO CÁO KIỂM TRA, KIỂM SOÁT GIÁ CUNG CẤP CỦA NHÀ CUNG CẤP SO VỚI GIÁ THỊ TRƯỜNG"
    w7["A4"].font = Font(name=FONT, size=14, bold=True)
    w7.merge_cells("A4:K4")
    w7["A4"].alignment = Alignment(horizontal="center")
    w7["A5"] = f'="Phạm vi: "&{dot_cell}&"   –   Ngày kiểm tra: "&TEXT(NgayKT,"dd/mm/yyyy")'
    w7.merge_cells("A5:K5")
    w7["A5"].alignment = Alignment(horizontal="center")
    w7["A5"].font = F_SUB

    def sec(row, text):
        w7.cell(row, 1, text).font = F_BOLD
        for c in range(1, 12):
            w7.cell(row, c).fill = SEC_FILL

    def hrow(row, items):
        for c, h in items:
            cell = w7.cell(row, c, h)
            cell.font = F_HDR
            cell.fill = HDR_FILL
            cell.alignment = WRAP_C
            cell.border = BORDER
        w7.row_dimensions[row].height = 32

    r = 7
    sec(r, "I. TỔNG QUAN KẾT QUẢ KIỂM TRA")
    r += 1
    hrow(r, [(1, "STT"), (2, "Mức rủi ro giá"), (4, "Số dòng"), (6, "Giá trị NCC (đ)"), (8, "Tỷ trọng"), (9, "Hướng xử lý")])
    w7.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    w7.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
    w7.merge_cells(start_row=r, start_column=6, end_row=r, end_column=7)
    w7.merge_cells(start_row=r, start_column=9, end_row=r, end_column=11)
    r += 1
    i0 = r
    for j, rk in enumerate(RISK_NAMES):
        w7.cell(r, 1, j + 1)
        w7.cell(r, 2, rk)
        w7.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        w7.cell(r, 4, f'=COUNTIFS({r4("X")},$B{r})')
        w7.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        w7.cell(r, 6, f'=SUMIFS({r4("K")},{r4("X")},$B{r})').number_format = NUM
        w7.merge_cells(start_row=r, start_column=6, end_row=r, end_column=7)
        w7.cell(r, 8, f'=IF({S4}!$K${t4}>0,F{r}/{S4}!$K${t4},0)').number_format = PCT
        w7.cell(r, 9, f'=IFERROR(VLOOKUP($B{r},tblRuiRo,2,FALSE),"")').alignment = WRAP_L
        w7.merge_cells(start_row=r, start_column=9, end_row=r, end_column=11)
        w7.row_dimensions[r].height = 30
        r += 1
    i1 = r - 1
    w7.cell(r, 2, "CỘNG")
    w7.cell(r, 4, f"=SUM(D{i0}:D{i1})")
    w7.cell(r, 6, f"=SUM(F{i0}:F{i1})").number_format = NUM
    w7.cell(r, 8, f"=SUM(H{i0}:H{i1})").number_format = PCT
    for c in range(1, 12):
        w7.cell(r, c).fill = TOTAL_FILL
    i_tot = r
    box(w7, i0 - 1, i_tot, 1, 11)
    for c in range(1, 12):
        w7.cell(i_tot, c).font = F_BOLD
    risk_cf(w7, f"B{i0}:B{i1}", f"$B{i0}")
    r += 2

    sec(r, "II. XẾP HẠNG NHÀ CUNG CẤP")
    r += 1
    hrow(r, [(1, "STT"), (2, "Nhà cung cấp"), (4, "Số dòng"), (6, "Tổng giá trị NCC"), (7, "Tiền đề nghị giảm trừ"),
             (8, "Tỷ lệ giảm trừ"), (9, "Xếp hạng"), (10, "% chênh BQ"), (11, "Kết luận")])
    w7.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    w7.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
    r += 1
    n0r = r
    for i in range(n5):
        sr = R0 + i
        w7.cell(r, 1, f"='05_TONG_HOP_NCC'!A{sr}")
        w7.cell(r, 2, f'=IF(\'05_TONG_HOP_NCC\'!B{sr}="","",\'05_TONG_HOP_NCC\'!B{sr})')
        w7.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        w7.cell(r, 4, f"='05_TONG_HOP_NCC'!C{sr}")
        w7.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        w7.cell(r, 6, f"='05_TONG_HOP_NCC'!D{sr}").number_format = NUM
        w7.cell(r, 7, f"='05_TONG_HOP_NCC'!M{sr}").number_format = NUM
        w7.cell(r, 8, f"='05_TONG_HOP_NCC'!N{sr}").number_format = PCT
        w7.cell(r, 9, f"='05_TONG_HOP_NCC'!Q{sr}").alignment = WRAP_C
        w7.cell(r, 10, f"='05_TONG_HOP_NCC'!P{sr}").number_format = PCT
        w7.cell(r, 11, f"='05_TONG_HOP_NCC'!R{sr}").alignment = WRAP_L
        r += 1
    box(w7, n0r - 1, r - 1, 1, 11)
    r += 1

    sec(r, "III. DANH SÁCH NGOẠI LỆ CẦN XỬ LÝ (giá cao/thấp bất thường, thiếu tham chiếu, trọng yếu thiếu nguồn, chạm ngưỡng đại tu)")
    r += 1
    hrow(r, [(1, "STT"), (2, "Nhà cung cấp"), (3, "Tên hàng hóa/dịch vụ"), (4, "ĐVT"), (5, "Số lượng"),
             (6, "Đơn giá NCC"), (7, "Giá TT chuẩn"), (8, "% so giá chuẩn"), (9, "Mức rủi ro"),
             (10, "Tiền đề nghị giảm trừ"), (11, "Đề xuất xử lý")])
    r += 1
    x0 = r
    rank = r4("AI")
    for k in range(1, n_rows + 1):
        w7.cell(r, 1, f'=IF({k}<=MAX({rank}),{k},"")')

        def pick(col):
            return f'=IF($A{r}="","",INDEX({r4(col)},MATCH($A{r},{rank},0)))'

        w7.cell(r, 2, pick("C"))
        w7.cell(r, 3, pick("G")).alignment = WRAP_L
        w7.cell(r, 4, pick("H"))
        w7.cell(r, 5, pick("I")).number_format = "#,##0.##"
        w7.cell(r, 6, pick("J")).number_format = NUM
        w7.cell(r, 7, pick("P")).number_format = NUM
        w7.cell(r, 8, pick("R")).number_format = PCT
        w7.cell(r, 9, pick("X")).alignment = WRAP_C
        w7.cell(r, 10, pick("AD")).number_format = NUM
        w7.cell(r, 11, pick("AG")).alignment = WRAP_L
        r += 1
    x1 = r - 1
    box(w7, x0 - 1, x1, 1, 11)
    risk_cf(w7, f"I{x0}:I{x1}", f"$I{x0}")
    r += 1

    sec(r, "IV. KẾT LUẬN VÀ KIẾN NGHỊ")
    r += 1
    red = f'(COUNTIFS({r4("X")},"ĐỎ - GIÁ CAO")+COUNTIFS({r4("X")},"ĐỎ - GIÁ THẤP BẤT THƯỜNG"))'
    concl = [
        f'="1. Tổng giá trị kiểm tra: "&TEXT({S4}!K{t4},"#,##0")&" đ (chưa VAT), gồm "&D{i_tot}&" dòng hàng của "&COUNTIF(\'05_TONG_HOP_NCC\'!C{R0}:C{e5},">0")&" nhà cung cấp."',
        f'="2. Giá cao bất hợp lý (ĐỎ): "&D{i0}&" dòng; giá cao cần đàm phán (VÀNG): "&D{i0 + 1}&" dòng; hợp lý (XANH): "&D{i0 + 2}&" dòng."',
        f'="3. Giá thấp bất thường – rủi ro chất lượng/hàng giả (ĐỎ thấp): "&D{i0 + 4}&" dòng; giá thấp cần lưu ý (VÀNG thấp): "&D{i0 + 3}&" dòng."',
        f'="4. Chưa có giá tham chiếu (XÁM): "&D{i0 + 5}&" dòng; dòng trọng yếu thiếu nguồn: "&COUNTIFS({r4("Z")},"TRỌNG YẾU - BỔ SUNG BÁO GIÁ")&" dòng – bổ sung trước khi trình duyệt."',
        f'="5. Tổng tiền đề nghị NCC giảm trừ / đàm phán về giá trần: "&TEXT({S4}!AD{t4},"#,##0")&" đ ("&TEXT(IF({S4}!K{t4}>0,{S4}!AD{t4}/{S4}!K{t4},0),"0.00%")&" tổng giá trị)."',
        f'="6. Kết luận: "&IF({red}+D{i0 + 5}+D{i0 + 6}=0,"Đơn giá NCC phù hợp mặt bằng giá thị trường, đủ điều kiện chuyển bước đối chiếu công nợ – lập hồ sơ thanh toán.","CHƯA đủ điều kiện duyệt giá toàn bộ – xử lý các ngoại lệ tại mục III (giải trình, đàm phán, bổ sung báo giá) trước khi lập hồ sơ thanh toán.")',
    ]
    for f in concl:
        w7.cell(r, 1, f).alignment = WRAP_L
        w7.merge_cells(start_row=r, start_column=1, end_row=r, end_column=11)
        w7.row_dimensions[r].height = 32
        r += 1
    r += 1
    w7.cell(r, 8, '="Ngày "&TEXT(TODAY(),"dd")&" tháng "&TEXT(TODAY(),"mm")&" năm "&TEXT(TODAY(),"yyyy")').font = F_SUB
    w7.merge_cells(start_row=r, start_column=8, end_row=r, end_column=11)
    r += 1
    sig = [(1, 2, "BAN LÃNH ĐẠO DUYỆT", ""), (3, 3, "BAN ĐIỀU HÀNH CÔNG TRƯỜNG", "Nguyễn Như Tạ Kiếm"),
           (4, 7, "PHÒNG QUẢN LÝ MÁY - THIẾT BỊ", "Nguyễn Văn Cường"), (8, 11, "NGƯỜI LẬP (KẾ TOÁN BĐH)", "Nguyễn Quốc Tú")]
    for c1, c2, ttl, nm in sig:
        w7.cell(r, c1, ttl).font = F_BOLD
        w7.cell(r, c1).alignment = Alignment(horizontal="center")
        w7.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2)
        w7.cell(r + 5, c1, nm).font = F_BOLD
        w7.cell(r + 5, c1).alignment = Alignment(horizontal="center")
        w7.merge_cells(start_row=r + 5, start_column=c1, end_row=r + 5, end_column=c2)
    last7 = r + 5
    page_setup(w7)
    w7.print_area = f"A1:K{last7}"

    # ---------------- 99_KIEM_TRA ----------------
    w9 = wb.create_sheet("99_KIEM_TRA")
    checks = [
        ("CHK-01", "Tổng thành tiền 02_GIA_NCC = Tổng thành tiền 04_DOI_CHIEU", f"={S2}!O{t2}", f"={S4}!K{t4}"),
        ("CHK-02", "Tổng giá trị 04_DOI_CHIEU = Tổng giá trị 05_TONG_HOP_NCC (phát hiện NCC chưa có trong danh sách)",
         f"={S4}!K{t4}", f"='05_TONG_HOP_NCC'!D{t5}"),
        ("CHK-03", "Tổng giá trị 04_DOI_CHIEU = Tổng giá trị 06_TONG_HOP_NHOM (phát hiện mã nhóm sai)",
         f"={S4}!K{t4}", f"='06_TONG_HOP_NHOM'!E{t6}"),
        ("CHK-04", "Số dòng 02_GIA_NCC = Tổng số dòng phân loại rủi ro tại 05_TONG_HOP_NCC",
         f"=COUNTA({S2}!I{R0}:I{RE})", f"=SUM('05_TONG_HOP_NCC'!F{t5}:L{t5})"),
        ("CHK-05", "Số dòng 02_GIA_NCC = Tổng số dòng tại 06_TONG_HOP_NHOM",
         f"=COUNTA({S2}!I{R0}:I{RE})", f"='06_TONG_HOP_NHOM'!D{t6}"),
        ("CHK-06", "Tiền đề nghị giảm trừ 04_DOI_CHIEU = 05_TONG_HOP_NCC", f"={S4}!AD{t4}", f"='05_TONG_HOP_NCC'!M{t5}"),
        ("CHK-07", "Tiền đề nghị giảm trừ 04_DOI_CHIEU = 06_TONG_HOP_NHOM", f"={S4}!AD{t4}", f"='06_TONG_HOP_NHOM'!L{t6}"),
        ("CHK-08", "Số ngoại lệ 04_DOI_CHIEU = Số dòng ngoại lệ hiển thị tại 07_BAO_CAO mục III",
         f"={S4}!AH{t4}", f"=COUNT('07_BAO_CAO'!A{x0}:A{x1})"),
        ("CHK-09", "Số dòng 02_GIA_NCC = Dòng CỘNG mục I của 07_BAO_CAO", f"=COUNTA({S2}!I{R0}:I{RE})", f"='07_BAO_CAO'!D{i_tot}"),
        ("CHK-10", "Tổng giá trị 04_DOI_CHIEU = Giá trị dòng CỘNG mục I của 07_BAO_CAO", f"={S4}!K{t4}", f"='07_BAO_CAO'!F{i_tot}"),
        ("CHK-11", "Số dòng LỖI MÃ NHÓM phải = 0", f'=COUNTIFS({r4("X")},"LỖI MÃ NHÓM")', "=0"),
        ("CHK-12", "Số dòng có tên hàng nhưng thiếu Mã hàng phải = 0",
         f'=COUNTIFS({S2}!I{R0}:I{RE},"<>",{S2}!H{R0}:H{RE},"")', "=0"),
    ]
    infos = [
        ("INF-01", "Số dòng XÁM – chưa có giá tham chiếu hợp lệ", f'=COUNTIFS({r4("X")},"XÁM - THIẾU GIÁ THAM CHIẾU")'),
        ("INF-02", "Số dòng trọng yếu thiếu nguồn giá thị trường độc lập", f'=COUNTIFS({r4("Z")},"TRỌNG YẾU - BỔ SUNG BÁO GIÁ")'),
        ("INF-03", "Số dòng giá tham chiếu bị loại (quá hạn/thiếu ngày/giá ≤ 0)", f'=COUNTA({r3("B")})-SUM({r3("Q")})'),
        ("INF-04", "Số dòng giá tham chiếu quá hạn (> TuoiMax ngày)", f'=COUNTIFS({r3("O")},">"&TuoiMax)'),
        ("INF-05", "Số dòng chạm ngưỡng đại tu/sửa chữa lớn", f'=COUNTIFS({r4("AA")},"CHẠM NGƯỠNG ĐẠI TU")'),
    ]
    _write_check_sheet(w9, "BẢNG ĐỐI CHIẾU CHÉO TOÀN VẸN SỐ LIỆU (99_KIEM_TRA)", checks, infos)

    # ---------------- 00_HUONG_DAN ----------------
    title(ws0, "CÔNG CỤ KIỂM TRA, KIỂM SOÁT GIÁ NHÀ CUNG CẤP SO VỚI GIÁ THỊ TRƯỜNG",
          f"{COMPANY} – Phạm vi: {args.dot or ''} – Lập ngày {dt.date.today():%d/%m/%Y}", 3)
    guide = [
        ("Sheet", "Nội dung", "Thao tác"),
        ("01_THAM_SO", "Ngày kiểm tra, ngưỡng cảnh báo theo nhóm hàng, trọng số nguồn giá, ngưỡng trọng yếu/đại tu, xếp hạng NCC", "Chỉnh ô nền vàng nếu chính sách thay đổi"),
        ("02_GIA_NCC", "Giá NCC chào/đề nghị thanh toán (chưa VAT), mỗi dòng 1 mặt hàng", "Nhập/bổ sung vào dòng trống; bắt buộc có Mã nhóm, Mã hàng"),
        ("03_GIA_THI_TRUONG", "Các nguồn giá tham chiếu thị trường cho từng Mã hàng + bằng chứng", "Mỗi mã hàng ≥ 3 nguồn độc lập; bắt buộc Ngày giá và Link/Số văn bản"),
        ("04_DOI_CHIEU", "Đối chiếu đơn giá NCC với giá TT thấp nhất/cao nhất/chuẩn, mức rủi ro, giá trần, tiền đề nghị giảm trừ", "Chỉ xem/lọc; ghi chú kết quả làm việc với NCC ở cột cuối"),
        ("05_TONG_HOP_NCC", "Tổng hợp, xếp hạng A/B/C/D từng NCC", "Thêm tên NCC mới vào dòng trống nếu có"),
        ("06_TONG_HOP_NHOM", "Tổng hợp theo nhóm hàng (vật liệu, phụ tùng, gia công, sửa chữa...)", "Chỉ xem"),
        ("07_BAO_CAO", "Báo cáo kiểm tra giá in A4 ngang trình ký", "Ctrl+P để in"),
        ("99_KIEM_TRA", "Đối chiếu chéo toàn vẹn số liệu: mọi dòng CHK phải KHỚP (Chênh lệch = 0)", "Nếu LỆCH: sửa dữ liệu trước khi dùng báo cáo"),
        ("", "", ""),
        ("Mức rủi ro", "Điều kiện (so giá chuẩn của nhóm hàng)", "Ý nghĩa"),
        ("ĐỎ - GIÁ CAO", "% so giá chuẩn > ngưỡng Đỏ cao", "Giá cao bất hợp lý – nguy cơ thiệt hại/xuất toán"),
        ("VÀNG - GIÁ CAO", "Ngưỡng Vàng cao < % ≤ ngưỡng Đỏ cao", "Cao hơn thị trường – cần đàm phán"),
        ("XANH - HỢP LÝ", "-Vàng thấp ≤ % ≤ Vàng cao", "Phù hợp thị trường"),
        ("VÀNG - GIÁ THẤP", "-Đỏ thấp ≤ % < -Vàng thấp", "Thấp hơn thị trường – lưu ý chất lượng"),
        ("ĐỎ - GIÁ THẤP BẤT THƯỜNG", "% < -ngưỡng Đỏ thấp", "Nguy cơ hàng giả, kém chất lượng, thiếu khối lượng"),
        ("XÁM - THIẾU GIÁ THAM CHIẾU", "Không có nguồn giá hợp lệ", "Chưa đủ căn cứ kết luận"),
    ]
    for i, (a, b, c) in enumerate(guide):
        rr = 4 + i
        ws0.cell(rr, 1, a)
        ws0.cell(rr, 2, b).alignment = WRAP_L
        ws0.cell(rr, 3, c).alignment = WRAP_L
        if a in ("Sheet", "Mức rủi ro"):
            for cc in range(1, 4):
                ws0.cell(rr, cc).font = F_HDR
                ws0.cell(rr, cc).fill = HDR_FILL
    box(ws0, 5, 12, 1, 3)
    box(ws0, 15, 20, 1, 3)
    risk_cf(ws0, "A15:A20", "$A15")
    for col, wdt in zip("ABC", [30, 90, 60]):
        ws0.column_dimensions[col].width = wdt
    page_setup(ws0)

    for ws in wb.worksheets:
        ws.sheet_view.zoomScale = 90
        for row in ws.iter_rows():
            for cell in row:
                if cell.font is not None and cell.font.name != FONT:
                    f = cell.font
                    cell.font = Font(name=FONT, size=f.size or 11, bold=f.bold, italic=f.italic, color=f.color,
                                     underline=f.underline)
    wb.active = wb.sheetnames.index("04_DOI_CHIEU")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    wb.save(args.out)
    print(f"[OK] Đã dựng file đối chiếu giá: {args.out}")
    print(f"     {len(ncc)} dòng giá NCC (+{spare} dòng trống), {len(ref)} dòng giá tham chiếu, {len(suppliers)} NCC.")
    print("     BƯỚC TIẾP: chạy verify_completion_gate.py --save-recalc rồi kiem_tra_gia.py report.")


# ============================================================================
# 8. LỆNH report
# ============================================================================
def cmd_report(args):
    import pythoncom
    import win32com.client
    path = os.path.abspath(args.file)
    pythoncom.CoInitialize()
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    try:
        wb = xl.Workbooks.Open(path, UpdateLinks=0, ReadOnly=True)
        xl.CalculateFull()
        ws = wb.Worksheets("04_DOI_CHIEU")
        vals = ws.Range("A6:AJ" + str(ws.UsedRange.Row + ws.UsedRange.Rows.Count)).Value
        ws5 = wb.Worksheets("05_TONG_HOP_NCC")
        v5 = ws5.Range("A6:R" + str(ws5.UsedRange.Row + ws5.UsedRange.Rows.Count)).Value
        ws9 = wb.Worksheets("99_KIEM_TRA")
        v9 = ws9.Range("A5:F40").Value
        wb.Close(SaveChanges=False)
    finally:
        xl.Quit()
        pythoncom.CoUninitialize()

    lines = [row for row in vals if row[1] not in (None, "") and str(row[6] or "") not in ("", "TỔNG CỘNG")]
    total = sum(float(r[10] or 0) for r in lines)
    cnt = {k: 0 for k in RISK_NAMES}
    amt = {k: 0.0 for k in RISK_NAMES}
    for r in lines:
        k = r[23]
        if k in cnt:
            cnt[k] += 1
            amt[k] += float(r[10] or 0)
    giam_tru = sum(float(r[29] or 0) for r in lines)
    print("=" * 100)
    print(f"TÓM TẮT KẾT QUẢ KIỂM TRA GIÁ NCC: {os.path.basename(path)}")
    print("=" * 100)
    print(f"Tổng: {len(lines)} dòng | Giá trị NCC: {total:,.0f} đ | Tiền đề nghị giảm trừ: {giam_tru:,.0f} đ "
          f"({(giam_tru / total * 100 if total else 0):.2f}%)")
    print("\n1. PHÂN LOẠI RỦI RO:")
    for k in RISK_NAMES:
        print(f"   - {k:<30}: {cnt[k]:>4} dòng | {amt[k]:>18,.0f} đ")
    print("\n2. XẾP HẠNG NCC:")
    for r in v5:
        if r[1] and str(r[1]) != "TỔNG CỘNG":
            print(f"   - {str(r[1])[:50]:<50} | {r[2]:>3} dòng | {float(r[3] or 0):>15,.0f} đ | giảm trừ {float(r[12] or 0):>13,.0f} đ"
                  f" | Hạng: {r[16]} | {r[17]}")
    ex = [r for r in lines if r[33] == 1]
    sev = {rk[0]: rk[2] for rk in RISKS}
    ex.sort(key=lambda r: (-sev.get(r[23], 0), -float(r[29] or 0), -float(r[10] or 0)))
    print(f"\n3. NGOẠI LỆ CẦN XỬ LÝ ({len(ex)} dòng, hiển thị tối đa {args.top}):")
    for r in ex[:args.top]:
        pct = f"{r[17] * 100:+.1f}%" if isinstance(r[17], float) else "n/a"
        gia_tt = f"{r[15]:,.0f}" if isinstance(r[15], float) else "n/a"
        print(f"   [{r[23]}] {str(r[6])[:60]} | ĐG NCC {float(r[9] or 0):,.0f} vs TT {gia_tt} ({pct}) | "
              f"{r[24]} | {r[25] or ''} {r[26] or ''} | giảm trừ {float(r[29] or 0):,.0f}")
    print("\n4. ĐỐI CHIẾU CHÉO 99_KIEM_TRA:")
    bad = 0
    for r in v9:
        if r[0] and str(r[0]).startswith(("CHK-", "INF-")):
            print(f"   {r[0]} | {r[5]:<9} | {str(r[1])[:80]} | A={r[2]} B={r[3]} Lệch={r[4]}")
            if r[5] == "LỆCH":
                bad += 1
    n_red = cnt["ĐỎ - GIÁ CAO"] + cnt["ĐỎ - GIÁ THẤP BẤT THƯỜNG"] + cnt["LỖI MÃ NHÓM"]
    n_xam = cnt["XÁM - THIẾU GIÁ THAM CHIẾU"]
    print("=" * 100)
    if bad:
        print(f"KẾT LUẬN: [LỖI FILE] {bad} dòng 99_KIEM_TRA bị LỆCH – sửa dữ liệu trước.")
        sys.exit(2)
    if n_red:
        print(f"KẾT LUẬN: [DỪNG - CÓ {n_red} DÒNG ĐỎ] Báo cáo anh danh sách ngoại lệ, chờ chỉ đạo trước khi lập hồ sơ thanh toán.")
        sys.exit(3)
    if n_xam:
        print(f"KẾT LUẬN: [KHÔNG CÓ NGOẠI LỆ ĐỎ - CÒN {n_xam} DÒNG XÁM THIẾU GIÁ THAM CHIẾU] Bổ sung nguồn giá thị trường hoặc xác nhận trước khi duyệt.")
        sys.exit(0)
    print("KẾT LUẬN: [KHÔNG CÓ NGOẠI LỆ ĐỎ] Có thể chuyển bước đối chiếu công nợ (lưu ý các dòng VÀNG nếu có).")
    sys.exit(0)


def main():
    p = argparse.ArgumentParser(description="Kiểm tra, kiểm soát giá NCC so với giá thị trường (Phú Xuân)")
    sp = p.add_subparsers(dest="cmd", required=True)

    a = sp.add_parser("template", help="Tạo file nhập liệu trống")
    a.add_argument("--out", required=True)
    a.set_defaults(func=cmd_template)

    a = sp.add_parser("history", help="Tạo Thư viện giá lịch sử từ các file Báo giá*.xlsx")
    a.add_argument("--root", required=True)
    a.add_argument("--out", required=True)
    a.set_defaults(func=cmd_history)

    a = sp.add_parser("import", help="Chuyển báo giá NCC sang file nhập liệu")
    a.add_argument("--quote", action="append", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--history", default=None)
    a.add_argument("--dot", type=int, default=None, help="Số đợt hiện tại (chỉ lấy giá lịch sử của các đợt trước)")
    a.set_defaults(func=cmd_import)

    a = sp.add_parser("build", help="Dựng file Excel đối chiếu giá")
    a.add_argument("--input", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--dot", default="")
    a.add_argument("--ngay-kiem-tra", default=None)
    a.add_argument("--spare", type=int, default=20)
    a.set_defaults(func=cmd_build)

    a = sp.add_parser("report", help="Tóm tắt rủi ro từ file kết quả (Excel COM)")
    a.add_argument("file")
    a.add_argument("--top", type=int, default=30)
    a.set_defaults(func=cmd_report)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
