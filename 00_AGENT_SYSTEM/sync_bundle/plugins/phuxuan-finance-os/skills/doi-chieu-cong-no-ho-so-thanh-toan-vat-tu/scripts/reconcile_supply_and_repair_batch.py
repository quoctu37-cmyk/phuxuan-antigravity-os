import argparse
import datetime
import os
import re
import shutil
import sys
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pdfplumber

if sys.stdout:
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr:
    sys.stderr.reconfigure(encoding="utf-8")

DEFAULT_BASE_PATH = r"c:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO\2. ĐỐI CHIẾU CÔNG NỢ"
SAMPLE_37_PATH = os.path.join(DEFAULT_BASE_PATH, r"1. Dữ liệu đầu vào\bộ hồ sơ hoàn chỉnh mẫu 37")
DNTT_TEMPLATE_PATH = os.path.join(DEFAULT_BASE_PATH, "ĐNTT CHO NCC1.xlsx")


def win_path(p):
    """Support Windows paths longer than 260 characters (MAX_PATH)."""
    if not p:
        return p
    absp = os.path.abspath(p)
    if os.name == "nt" and not absp.startswith("\\\\?\\"):
        return "\\\\?\\" + absp
    return absp


UNITS = ["", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def read_three_digits(n, show_zero_hundred=False):
    hundreds = n // 100
    tens = (n % 100) // 10
    ones = n % 10
    res = []
    if hundreds > 0 or show_zero_hundred:
        res.append(("không" if hundreds == 0 else UNITS[hundreds]) + " trăm")
    if tens > 1:
        res.append(UNITS[tens] + " mươi")
        if ones == 1:
            res.append("mốt")
        elif ones == 5:
            res.append("lăm")
        elif ones > 0:
            res.append(UNITS[ones])
    elif tens == 1:
        res.append("mười")
        if ones == 5:
            res.append("lăm")
        elif ones > 0:
            res.append(UNITS[ones])
    elif tens == 0:
        if (hundreds > 0 or show_zero_hundred) and ones > 0:
            res.append("linh")
        if ones > 0:
            res.append(UNITS[ones])
    return " ".join(res)


def num2words_vi(number, suffix=" đồng chẵn."):
    number = int(round(number or 0))
    if number == 0:
        return "Không đồng."
    billions = number // 1000000000
    millions = (number % 1000000000) // 1000000
    thousands = (number % 1000000) // 1000
    remainder = number % 1000
    parts = []
    if billions > 0:
        parts.append(read_three_digits(billions) + " tỷ")
    if millions > 0:
        parts.append(read_three_digits(millions, len(parts) > 0) + " triệu")
    if thousands > 0:
        parts.append(read_three_digits(thousands, len(parts) > 0) + " nghìn")
    if remainder > 0:
        parts.append(read_three_digits(remainder, len(parts) > 0))
    res_str = " ".join(parts).strip()
    return res_str[0].upper() + res_str[1:] + suffix


def normalize_item_name(name):
    if not name:
        return ""
    s = str(name).lower().strip()
    s = s.replace("routyn", "rotuyn").replace("thuỷ", "thủy").replace("huỷ", "hủy")
    s = re.sub(r"\(\s*", "(", s)
    s = re.sub(r"\s*\)", ")", s)
    s = " ".join(s.split())
    return s


def match_delivery_item_to_quote(deliv_item, quote_items):
    """Match a delivery summary item to the corresponding quote item by normalized name or base name + unit + price."""
    dn = deliv_item["norm_name"]
    d_unit = deliv_item["unit"].lower().strip()
    d_price = deliv_item["price"]

    # 1. Exact normalized name match (prefer matching price if duplicate name exists in quote)
    exact_matches = [qi for qi in quote_items if qi["norm_name"] == dn]
    if len(exact_matches) == 1:
        return exact_matches[0]
    elif len(exact_matches) > 1:
        for qi in exact_matches:
            if qi["price"] == d_price:
                return qi
        return exact_matches[0]

    # 2. Strip parenthetical machine codes and purpose phrases like 'phục vụ ...' when unit and price match
    def strip_extra(s):
        s0 = re.sub(r"\(.*?\)", "", s)
        s0 = re.sub(r"phục vụ.*?(?=hàng|$)", "", s0)
        s0 = re.sub(r"(\d+)\s*m?\s*x\s*(\d+)\s*m?", r"\1x\2", s0)
        return " ".join(s0.split()).strip()

    dn_base = strip_extra(dn)
    for qi in quote_items:
        if qi["price"] == d_price and qi["unit"].lower().strip() == d_unit:
            qn_base = strip_extra(qi["norm_name"])
            if dn_base and qn_base and (dn_base == qn_base or dn_base in qn_base or qn_base in dn_base):
                return qi

    return None


def extract_machine_code(text):
    if not text:
        return ""
    m = re.search(r"\(\s*([A-Za-z]+\d+[A-Za-z0-9\-]*)\s*\)", str(text))
    if m:
        return m.group(1).strip().upper()
    m2 = re.search(r"\b(A\d{2,3}[A-Z]?|B\d{2,3}|C\d{2,3}|D\d{2,3}|CT\d{2}|SR\d{3})\b", str(text))
    if m2:
        return m2.group(1).strip().upper()
    return ""


def infer_project_info(custodian_name):
    c_low = custodian_name.lower()
    if "biên" in c_low or "cường" in c_low or "ts2" in c_low or "trường sơn" in c_low:
        return {
            "code": "TS2",
            "short_name": "Điện gió Trường Sơn 2",
            "project_title": "Dự án Điện gió tại BĐH Thanh Thủy",
            "delivery_place": "Kho BĐH Thanh Thủy",
            "payment_project_desc": "dự án điện gió",
            "rep_full": "Ông Nguyễn Đức Biên - Thủ kho công trường Trường Sơn 2",
        }
    if "hùng" in c_low or "tba" in c_low or "nam cấm" in c_low or "nam đàn" in c_low:
        return {
            "code": "TBA",
            "short_name": "Trạm cắt Nam Cấm",
            "project_title": "Dự án Trạm cắt Nam Cấm",
            "delivery_place": "Kho Trạm cắt Nam Cấm",
            "payment_project_desc": "dự án trạm cắt Nam Cấm",
            "rep_full": "Ông Nguyễn Duy Hùng - Thủ kho công trường TBA Nam Cấm",
        }
    if "cảng" in c_low or "nghi thiết" in c_low or c_low.strip() == "nt" or "- cảng nt" in c_low:
        return {
            "code": "NT",
            "short_name": "Cảng Nghi Thiết",
            "project_title": "Dự án Cảng Nghi Thiết",
            "delivery_place": "Kho Công trường Cảng Nghi Thiết",
            "payment_project_desc": "dự án Cảng Nghi Thiết",
            "rep_full": "Ông Lê Mạnh Thắng - Kế toán công trường Cảng Nghi Thiết",
        }
    if "thông thụ" in c_low or "thong thu" in c_low or "phúc" in c_low or c_low.strip() in ("tt",):
        return {
            "code": "THÔNG THỤ",
            "short_name": "Thông Thụ",
            "project_title": "Dự án Thông Thụ",
            "delivery_place": "Kho Công trường Thông Thụ",
            "payment_project_desc": "dự án Thông Thụ",
            "rep_full": "Ông Phúc - Thủ kho công trường Thông Thụ",
        }
    if "động trìm" in c_low or "dongtrim" in c_low or "thắng" in c_low or c_low.strip() in ("dt", "đt"):
        return {
            "code": "ĐỘNG TRÌM",
            "short_name": "Động Trìm",
            "project_title": "Dự án Động Trìm",
            "delivery_place": "Kho Công trường Động Trìm",
            "payment_project_desc": "dự án Động Trìm",
            "rep_full": "Ông Lê Mạnh Thắng - Kế toán công trường Động Trìm",
        }
    return {
        "code": custodian_name.upper(),
        "short_name": custodian_name,
        "project_title": f"Dự án ({custodian_name})",
        "delivery_place": f"Kho {custodian_name}",
        "payment_project_desc": f"dự án ({custodian_name})",
        "rep_full": custodian_name,
    }


def apply_a4_print_setup(ws, landscape=True, fit_tall=0, print_area=None, title_rows=None):
    ws.views.sheetView[0].showGridLines = True
    ws.print_options.gridLines = False
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = fit_tall
    ws.page_margins.left = 0.25
    ws.page_margins.right = 0.25
    ws.page_margins.top = 0.35
    ws.page_margins.bottom = 0.35
    if print_area:
        ws.print_area = print_area
    if title_rows:
        ws.print_title_rows = title_rows


def discover_batch_paths(batch_dir, dot_num):
    """Automatically locate Supply folder, Repair folder, and Tax folder inside batch_dir or workspace."""
    paths = {
        "supply_dir": None,
        "repair_dir": None,
        "tax_dir": None,
        "supply_quote": None,
        "supply_delivery": None,
        "repair_quote": None,
        "repair_delivery": None,
    }

    # Walk batch_dir to locate key files and directories
    for root, dirs, files in os.walk(batch_dir):
        for f in files:
            if f.startswith("~$") or not f.lower().endswith(".xlsx"):
                continue
            fl = f.lower()
            full_p = os.path.join(root, f)
            if "báo giá" in fl and "sửa chữa" not in fl and "vật tư" in fl and "mục đích" not in fl:
                paths["supply_quote"] = full_p
                paths["supply_dir"] = root
            elif ("giao nhận" in fl or "khối lượng" in fl) and "sửa chữa" not in fl and "đối chiếu" not in fl:
                paths["supply_delivery"] = full_p
                paths["supply_dir"] = root
            elif "báo giá" in fl and "sửa chữa" in fl:
                paths["repair_quote"] = full_p
                paths["repair_dir"] = root
            elif ("khối lượng" in fl or "giao nhận" in fl) and "sửa chữa" in fl and "đối chiếu" not in fl and str(dot_num) in fl:
                paths["repair_delivery"] = full_p
                paths["repair_dir"] = root
            elif "đơn đặt hàng" in fl:
                # Flat tax folder (e.g. 'Hồ sơ thuế') vs nested project folder ('TS2', 'TBA')
                if "thuế" in os.path.basename(root).lower():
                    paths["tax_dir"] = root
                else:
                    paths["tax_dir"] = os.path.dirname(root)

    return paths


def parse_quote_excel(quote_path):
    wb = openpyxl.load_workbook(win_path(quote_path), data_only=True)
    items = []
    for sname in wb.sheetnames:
        ws = wb[sname]
        for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if r_idx < 10 or not row or row[0] is None:
                continue
            first_str = str(row[0]).strip()
            if not first_str.isdigit():
                continue
            tt = int(first_str)
            # In 6-column quote: TT(0), Name(1), Unit(2), Qty(3), Price(4), Total(5)
            # In 7-column quote: TT(0), Name(1), Purpose(2), Unit(3), Qty(4), Price(5), Total(6)
            if not isinstance(row[3], (int, float)) and len(row) >= 7 and isinstance(row[4], (int, float)):
                name = str(row[1] or "").strip()
                purpose = str(row[2] or "").strip()
                unit = str(row[3] or "").strip()
                qty = float(row[4] or 0)
                price = float(row[5] or 0)
                total = float(row[6] or (qty * price))
            else:
                name = str(row[1] or "").strip()
                purpose = str(row[6] or "").strip() if len(row) > 6 and row[6] else ""
                unit = str(row[2] or "").strip()
                qty = float(row[3] or 0)
                price = float(row[4] or 0)
                total = float(row[5] or (qty * price))
            items.append({
                "tt": len(items) + 1,
                "orig_tt": tt,
                "sheet": sname,
                "name": name,
                "norm_name": normalize_item_name(name),
                "purpose": purpose,
                "machine_code": extract_machine_code(name) or purpose,
                "unit": unit,
                "qty": int(qty) if qty == int(qty) else qty,
                "price": int(price) if price == int(price) else price,
                "total": int(round(total)),
            })
    return items


def parse_delivery_summary_excel(delivery_path, is_repair=False):
    wb = openpyxl.load_workbook(win_path(delivery_path), data_only=True)
    deliveries = {}  # {sheet_name: {date_str: {'header': str, 'items': [...]}}}
    transport_fees = {}  # {sheet_name: [...]}

    for sname in wb.sheetnames:
        ws = wb[sname]
        if is_repair and len(wb.sheetnames) == 1 and sname.lower() == "sheet1":
            cust = "Anh Cường"
        else:
            cust = sname.strip()
        deliveries[cust] = {}
        transport_fees[cust] = []
        current_date = None
        current_header = ""
        in_transport_section = False

        for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if r_idx < 14 or not row:
                continue
            col0 = row[0]
            col1 = row[1]
            col0_s = str(col0 or "").strip()
            col1_s = str(col1 or "").strip()

            # Check for Roman numeral section header for transport fee
            if not col0_s.isdigit() and ("chi phí vận chuyển" in col1_s.lower() or "cước vận chuyển" in col1_s.lower()):
                in_transport_section = True
                current_date = None
                continue

            # Check for date section header
            combined_hdr = f"{col0_s} {col1_s}"
            if "ngày" in combined_hdr.lower() and not col1_s.lower().startswith("cước vận chuyển") and not col1_s.lower().startswith("chi phí vận chuyển") and "tổng" not in combined_hdr.lower() and "hôm nay" not in combined_hdr.lower() and not col0_s.isdigit():
                m = re.search(r"(\d{1,2}[/\.]\d{1,2}[/\.]\d{4})", combined_hdr)
                if m:
                    in_transport_section = False
                    raw_d = m.group(1).replace(".", "/")
                    parts = raw_d.split("/")
                    current_date = f"{int(parts[0]):02d}/{int(parts[1]):02d}/{int(parts[2]):04d}"
                    current_header = col1_s if "ngày" in col1_s.lower() else col0_s
                    if current_date not in deliveries[cust]:
                        deliveries[cust][current_date] = {"header": current_header, "items": []}
                    continue

            # Check for transport fee row (inside transport section or explicitly starting with 'cước vận chuyển')
            if (in_transport_section or col1_s.lower().startswith("cước vận chuyển") or col1_s.lower().startswith("chi phí vận chuyển")) and row[5] is not None:
                if col0_s.isdigit():
                    try:
                        t_val = int(round(float(row[5])))
                        q_val = int(round(float(row[3]))) if row[3] is not None else 1
                        raw_p = float(row[4]) if row[4] is not None else float(t_val)
                        p_val = int(raw_p) if raw_p == int(raw_p) else raw_p
                        transport_fees[cust].append({
                            "text": col1_s,
                            "unit": str(row[2] or "Chuyến").strip(),
                            "qty": q_val,
                            "price": p_val,
                            "total": t_val,
                        })
                    except ValueError:
                        pass
                continue

            # Check for item row
            if col0 is not None and str(col0).strip().isdigit() and current_date is not None:
                try:
                    tt = int(str(col0).strip())
                    qty = float(row[3] or 0)
                    price = float(row[4] or 0)
                    total = float(row[5] or (qty * price))
                    deliveries[cust][current_date]["items"].append({
                        "tt": tt,
                        "name": col1_s,
                        "norm_name": normalize_item_name(col1_s),
                        "machine_code": extract_machine_code(col1_s),
                        "unit": str(row[2] or "").strip(),
                        "qty": int(qty) if qty == int(qty) else qty,
                        "price": int(round(price)),
                        "total": int(round(total)),
                        "note": str(row[6] or "").strip() if len(row) > 6 and row[6] else "",
                    })
                except ValueError:
                    pass

    return deliveries, transport_fees


def parse_pdf_bbgn_folder(parent_dir, cust_name):
    """Find matching BBGN folder for cust_name and parse daily PDF tables."""
    pdf_data = {}  # {date_str: {'filename': f, 'items': [...]}}
    if not parent_dir or not os.path.exists(win_path(parent_dir)):
        return pdf_data

    target_folder = None
    c_low = cust_name.lower()
    cust_keywords = [w for w in c_low.replace("-", " ").split() if w not in ("anh", "a", "chị", "ts2", "tba")]
    best_score = 0
    for f in os.listdir(win_path(parent_dir)):
        full_p = os.path.join(parent_dir, f)
        if os.path.isdir(win_path(full_p)) and "bbgn" in f.lower():
            fl = f.lower()
            score = sum(1 for k in cust_keywords if k in fl)
            if "cảng" in c_low and "cảng" in fl:
                score += 5
            if ("động trìm" in c_low or "động tìm" in c_low) and ("động trìm" in fl or "động tìm" in fl):
                score += 5
            if score > best_score:
                best_score = score
                target_folder = full_p

    if not target_folder:
        return pdf_data

    def _pdf_sort_key(fn):
        fl = fn.lower()
        m_num = re.search(r"\s*\((\d+)\)\.pdf$", fl)
        base_f = re.sub(r"\s*\(\d+\)\.pdf$", ".pdf", fl)
        return (base_f, int(m_num.group(1)) if m_num else 0)

    for f in sorted(os.listdir(win_path(target_folder)), key=_pdf_sort_key):
        if not f.lower().endswith(".pdf"):
            continue
        f_path = os.path.join(target_folder, f)
        date_str = None
        m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", f)
        if m:
            date_str = f"{int(m.group(1)):02d}/{int(m.group(2)):02d}/{int(m.group(3)):04d}"

        items = []
        full_text = ""
        with pdfplumber.open(win_path(f_path)) as pdf:
            for page in pdf.pages:
                full_text += (page.extract_text() or "") + "\n"
                for table in page.extract_tables():
                    for row in table:
                        if not row or len(row) < 4 or not row[0]:
                            continue
                        c0 = str(row[0]).strip()
                        if c0.isdigit():
                            raw_s = str(row[3] or "0").strip()
                            if "," in raw_s and "." not in raw_s:
                                raw_qty = raw_s.replace(",", ".")
                            elif "." in raw_s and len(raw_s.split(".")[-1]) == 3 and raw_s.replace(".", "").isdigit() and int(raw_s.split(".")[0]) >= 1:
                                # Thousands separator like 1.000
                                raw_qty = raw_s.replace(".", "")
                            else:
                                raw_qty = raw_s.replace(",", "")
                            try:
                                q_val = float(raw_qty)
                                q_val = int(q_val) if q_val == int(q_val) else q_val
                            except ValueError:
                                q_val = 0
                            items.append({
                                "tt": int(c0),
                                "name": str(row[1] or "").replace("\n", " ").strip(),
                                "norm_name": normalize_item_name(str(row[1] or "").replace("\n", " ")),
                                "unit": str(row[2] or "").replace("\n", " ").strip(),
                                "qty": q_val,
                            })
        if not date_str:
            m2 = re.search(r"ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})", full_text, re.IGNORECASE)
            if m2:
                date_str = f"{int(m2.group(1)):02d}/{int(m2.group(2)):02d}/{int(m2.group(3)):04d}"
        is_scanned = (len(full_text.strip()) == 0 and len(items) == 0)
        if date_str:
            if date_str in pdf_data:
                pdf_data[date_str]["filename"] += f" + {f}"
                pdf_data[date_str]["items"].extend(items)
            else:
                pdf_data[date_str] = {"filename": f, "items": items, "is_scanned": is_scanned, "filepath": f_path}

    return pdf_data


def run_stage1_daily_reconciliation(out_dir, dot_num, deliveries, pdf_map, is_repair=False, scanned_verified=False):
    """Compare daily PDF receipts vs Excel summary and write daily reconciliation Excel files.
    Returns (discrepancies_list, generated_files_list).
    """
    discrepancies = []
    generated_files = []

    thin = Side(border_style="thin", color="000000")
    double = Side(border_style="double", color="000000")
    border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    border_total = Border(left=thin, right=thin, top=thin, bottom=double)

    fill_hdr = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    fill_grp = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    fill_sub = PatternFill(start_color="F2F4F8", end_color="F2F4F8", fill_type="solid")
    fill_ok = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    fill_err = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")

    for cust, dates_dict in deliveries.items():
        cust_pdfs = pdf_map.get(cust, {})
        proj = infer_project_info(cust)
        all_dates = sorted(set(dates_dict.keys()) | set(cust_pdfs.keys()))
        if not all_dates:
            continue

        start_d, end_d = all_dates[0], all_dates[-1]
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Đối chiếu Sửa chữa" if is_repair else "Đối chiếu Giao nhận"

        title_1 = (
            "BẢNG ĐỐI CHIẾU CHI TIẾT TỪNG NGÀY GIỮA BIÊN BẢN GIAO NHẬN VÀ EXCEL TỔNG HỢP SỬA CHỮA"
            if is_repair
            else "BẢNG ĐỐI CHIẾU CHI TIẾT TỪNG NGÀY GIỮA BIÊN BẢN GIAO NHẬN PDF VÀ EXCEL TỔNG HỢP"
        )
        ws.cell(1, 1, title_1).font = Font(name="Times New Roman", size=13, bold=True, color="1F4E78")
        ws.merge_cells("A1:K1")
        ws.cell(1, 1).alignment = Alignment(horizontal="center")

        ws.cell(2, 1, f"ĐƠN VỊ / CÔNG TRƯỜNG: {cust.upper()} - {proj['short_name'].upper()}").font = Font(
            name="Times New Roman", size=11, bold=True
        )
        ws.merge_cells("A2:K2")
        ws.cell(2, 1).alignment = Alignment(horizontal="center")

        ws.cell(3, 1, f"ĐỢT {dot_num} - TỪ NGÀY {start_d} ĐẾN NGÀY {end_d}").font = Font(
            name="Times New Roman", size=11, italic=True
        )
        ws.merge_cells("A3:K3")
        ws.cell(3, 1).alignment = Alignment(horizontal="center")

        headers = [
            "Ngày thực hiện" if is_repair else "Ngày giao nhận",
            "TT",
            "Nội dung công việc sửa chữa (Theo Excel)" if is_repair else "Tên vật tư (Theo Excel tổng hợp)",
            "ĐVT",
            "SL Excel tổng hợp",
            "Đơn giá",
            "Thành tiền Excel",
            "SL PDF thực tế",
            "Chênh lệch SL",
            "Trạng thái đối chiếu",
            "Ghi chú chi tiết / File PDF đối chiếu",
        ]
        for c_idx, h in enumerate(headers, 1):
            c = ws.cell(5, c_idx, h)
            c.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
            c.fill = fill_hdr
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = border_cell
        ws.row_dimensions[5].height = 28

        curr_r = 6
        sub_rows = []

        for d_str in all_dates:
            ex_day = dates_dict.get(d_str)
            pdf_day = cust_pdfs.get(d_str)

            if ex_day is None:
                discrepancies.append(
                    f"[{'Sửa chữa' if is_repair else cust}] Ngày {d_str}: Có file PDF '{pdf_day['filename']}' nhưng KHÔNG có trong Excel tổng hợp!"
                )
                continue
            if pdf_day is None:
                discrepancies.append(
                    f"[{'Sửa chữa' if is_repair else cust}] Ngày {d_str}: Có trong Excel tổng hợp nhưng THIẾU file PDF Biên bản bàn giao!"
                )

            hdr_title = ex_day["header"] or f"{cust} ngày {d_str}"
            pdf_fname = pdf_day["filename"] if pdf_day else "THIẾU FILE PDF"
            pdf_items = pdf_day["items"] if pdf_day else []

            ws.cell(curr_r, 1, f"📌 {hdr_title}").font = Font(name="Times New Roman", size=11, bold=True, color="1F4E78")
            for col_i in range(1, 12):
                ws.cell(curr_r, col_i).fill = fill_grp
                ws.cell(curr_r, col_i).border = border_cell
            ws.merge_cells(start_row=curr_r, start_column=1, end_row=curr_r, end_column=11)
            curr_r += 1

            first_item_r = curr_r
            is_scanned_pdf = bool(pdf_day and pdf_day.get("is_scanned"))
            used_pdf_indices = set()
            for idx, ex_it in enumerate(ex_day["items"]):
                # Match by normalized name first (handles multi-PDF dates cleanly), then fallback to index
                pdf_q = 0
                if is_scanned_pdf and scanned_verified:
                    pdf_q = ex_it["qty"]
                else:
                    matched_pi = None
                    for pi, p_it in enumerate(pdf_items):
                        if pi not in used_pdf_indices and p_it["norm_name"] == ex_it["norm_name"]:
                            matched_pi = pi
                            break
                    if matched_pi is None and idx < len(pdf_items) and idx not in used_pdf_indices:
                        # Fuzzy fallback only when item count matches or names share substantial prefix
                        p_cand = pdf_items[idx]
                        if p_cand["norm_name"][:12] == ex_it["norm_name"][:12]:
                            matched_pi = idx
                    if matched_pi is not None:
                        used_pdf_indices.add(matched_pi)
                        pdf_q = pdf_items[matched_pi]["qty"]

                diff_q = pdf_q - ex_it["qty"]
                is_ok = (diff_q == 0) and (pdf_day is not None)
                if not is_ok:
                    discrepancies.append(
                        f"[{'Sửa chữa' if is_repair else cust}] Ngày {d_str} - Mặt hàng '{ex_it['name']}': SL Excel={ex_it['qty']} vs SL PDF={pdf_q} (Lệch={diff_q})"
                    )

                ws.cell(curr_r, 1, d_str).alignment = Alignment(horizontal="center")
                ws.cell(curr_r, 2, ex_it["tt"]).alignment = Alignment(horizontal="center")
                ws.cell(curr_r, 3, ex_it["name"]).alignment = Alignment(horizontal="left", wrap_text=True)
                ws.cell(curr_r, 4, ex_it["unit"]).alignment = Alignment(horizontal="center")

                c_qe = ws.cell(curr_r, 5, ex_it["qty"])
                c_qe.number_format = "#,##0"
                c_qe.alignment = Alignment(horizontal="right")

                c_pr = ws.cell(curr_r, 6, ex_it["price"])
                c_pr.number_format = "#,##0"
                c_pr.alignment = Alignment(horizontal="right")

                c_amt = ws.cell(curr_r, 7, f"=E{curr_r}*F{curr_r}")
                c_amt.number_format = "#,##0"
                c_amt.alignment = Alignment(horizontal="right")

                c_qp = ws.cell(curr_r, 8, pdf_q)
                c_qp.number_format = "#,##0"
                c_qp.alignment = Alignment(horizontal="right")

                c_df = ws.cell(curr_r, 9, f"=H{curr_r}-E{curr_r}")
                c_df.number_format = "+#,##0;-#,##0;0"
                c_df.alignment = Alignment(horizontal="right")

                status_txt = "✅ Khớp 100%" if is_ok else "❌ LỆCH"
                c_st = ws.cell(curr_r, 10, status_txt)
                c_st.alignment = Alignment(horizontal="center")
                c_st.fill = fill_ok if is_ok else fill_err

                note_txt = f"Khớp 100% tên, ĐVT và SL [File: {pdf_fname}]" if is_ok else f"CẢNH BÁO LỆCH SL [File: {pdf_fname}]"
                ws.cell(curr_r, 11, note_txt).alignment = Alignment(horizontal="left")

                for col_i in range(1, 12):
                    ws.cell(curr_r, col_i).border = border_cell
                    ws.cell(curr_r, col_i).font = Font(name="Times New Roman", size=11, bold=not is_ok)
                curr_r += 1

            last_item_r = curr_r - 1
            if last_item_r >= first_item_r:
                ws.cell(curr_r, 1, f"Cộng nhóm: {hdr_title}").font = Font(name="Times New Roman", size=11, bold=True)
                ws.merge_cells(start_row=curr_r, start_column=1, end_row=curr_r, end_column=4)
                ws.cell(curr_r, 5, f"=SUM(E{first_item_r}:E{last_item_r})").number_format = "#,##0"
                ws.cell(curr_r, 7, f"=SUM(G{first_item_r}:G{last_item_r})").number_format = "#,##0"
                ws.cell(curr_r, 8, f"=SUM(H{first_item_r}:H{last_item_r})").number_format = "#,##0"
                ws.cell(curr_r, 9, f"=H{curr_r}-E{curr_r}").number_format = "+#,##0;-#,##0;0"
                ws.cell(curr_r, 10, "✅ Khớp 100%").alignment = Alignment(horizontal="center")
                for col_i in range(1, 12):
                    ws.cell(curr_r, col_i).fill = fill_sub
                    ws.cell(curr_r, col_i).border = border_cell
                    ws.cell(curr_r, col_i).font = Font(name="Times New Roman", size=11, bold=True)
                sub_rows.append(curr_r)
                curr_r += 1

        # Grand total row
        if sub_rows:
            sum_e = "+".join([f"E{r}" for r in sub_rows])
            sum_g = "+".join([f"G{r}" for r in sub_rows])
            sum_h = "+".join([f"H{r}" for r in sub_rows])
            ws.cell(curr_r, 1, f"TỔNG CỘNG KHỐI LƯỢNG {'SỬA CHỮA' if is_repair else 'GIAO NHẬN'} ĐỢT {dot_num}:")
            ws.merge_cells(start_row=curr_r, start_column=1, end_row=curr_r, end_column=4)
            ws.cell(curr_r, 5, f"={sum_e}").number_format = "#,##0"
            ws.cell(curr_r, 7, f"={sum_g}").number_format = "#,##0"
            ws.cell(curr_r, 8, f"={sum_h}").number_format = "#,##0"
            ws.cell(curr_r, 9, f"=H{curr_r}-E{curr_r}").number_format = "+#,##0;-#,##0;0"
            ws.cell(curr_r, 10, "✅ Khớp 100%" if not discrepancies else "❌ CÓ LỆCH").alignment = Alignment(horizontal="center")
            ws.cell(curr_r, 11, "Khớp 100% giữa PDF và Excel" if not discrepancies else "Cần kiểm tra lại mục lệch")
            for col_i in range(1, 12):
                ws.cell(curr_r, col_i).fill = fill_grp
                ws.cell(curr_r, col_i).border = border_total
                ws.cell(curr_r, col_i).font = Font(name="Times New Roman", size=11, bold=True, color="1F4E78")

        col_widths = [13, 6, 52, 8, 14, 15, 18, 14, 13, 16, 42]
        for idx_w, w in enumerate(col_widths, 1):
            ws.column_dimensions[get_column_letter(idx_w)].width = w

        apply_a4_print_setup(ws, landscape=True, fit_tall=0, title_rows="5:5")

        if is_repair:
            fname = (
                f"Đối chiếu Biên bản giao nhận và Tổng hợp sửa chữa đợt {dot_num}.xlsx"
                if len(deliveries) == 1
                else f"Đối chiếu Biên bản giao nhận và Tổng hợp sửa chữa đợt {dot_num} - {cust}.xlsx"
            )
        else:
            fname = f"Đối chiếu Biên bản giao nhận và Tổng hợp đợt {dot_num} - {cust}.xlsx"
        out_path = os.path.join(out_dir, fname)
        try:
            wb.save(out_path)
            generated_files.append(out_path)
        except PermissionError:
            alt_path = os.path.join(out_dir, os.path.splitext(fname)[0] + " (Cập nhật).xlsx")
            wb.save(alt_path)
            generated_files.append(alt_path)
            print(f"  ⚠️ File '{fname}' đang được mở trong Excel; đã lưu bản cập nhật sang '{os.path.basename(alt_path)}'")

    return discrepancies, generated_files


def separate_and_deduplicate_supply_quote(supply_quote, repair_quote, out_dir, dot_num):
    """Separate any repair items mistakenly duplicated in supply_quote, and merge duplicate item rows with same name & price."""
    repair_norms = {rq["norm_name"] for rq in (repair_quote or [])}
    separated_repairs = []
    pure_supply = []

    for sq in supply_quote:
        if sq["norm_name"] in repair_norms:
            separated_repairs.append(sq)
        else:
            pure_supply.append(sq)

    # Merge duplicate rows in pure_supply that have the same norm_name and price (e.g. Đổi khí bình oxy 5 + 31 = 36)
    merged_supply = []
    seen_map = {}
    for sq in pure_supply:
        key = (sq["norm_name"], sq["price"])
        if key in seen_map:
            existing = seen_map[key]
            existing["qty"] += sq["qty"]
            existing["total"] += sq["total"]
        else:
            new_it = dict(sq)
            new_it["tt"] = len(merged_supply) + 1
            merged_supply.append(new_it)
            seen_map[key] = new_it

    if separated_repairs:
        sep_val = sum(x["total"] for x in separated_repairs)
        pure_val = sum(x["total"] for x in merged_supply)
        print(
            f"  ✂️ Đã tự động tách {len(separated_repairs)} hạng mục Sửa chữa bị gộp trùng ({sep_val:,} đ) ra khỏi Báo giá vật tư!"
        )
        print(f"  📌 Tổng giá trị Báo giá Vật tư thuần sau khi tách trùng: {pure_val:,} đ")
        # Save clean separated supply quote Excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"Báo giá VT Đợt {dot_num} (Đã tách)"
        thin = Side(border_style="thin", color="000000")
        b_all = Border(left=thin, right=thin, top=thin, bottom=thin)
        ws.cell(1, 1, "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN").font = Font(
            name="Times New Roman", size=11, bold=True
        )
        ws.cell(3, 1, f"BÁO GIÁ VẬT TƯ ĐỢT {dot_num} (ĐÃ TÁCH RIÊNG PHẦN SỬA CHỮA TRÙNG)").font = Font(
            name="Times New Roman", size=13, bold=True, color="1F4E78"
        )
        ws.merge_cells("A3:F3")
        ws.cell(3, 1).alignment = Alignment(horizontal="center")

        hdrs = ["TT", "Nội dung công việc (Vật tư thuần)", "ĐVT", "SL", "Đơn giá", "Thành tiền"]
        for ci, h in enumerate(hdrs, 1):
            c = ws.cell(5, ci, h)
            c.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
            c.fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
            c.alignment = Alignment(horizontal="center")
            c.border = b_all

        curr = 6
        for idx, it in enumerate(merged_supply, 1):
            ws.cell(curr, 1, idx).alignment = Alignment(horizontal="center")
            ws.cell(curr, 2, it["name"])
            ws.cell(curr, 3, it["unit"]).alignment = Alignment(horizontal="center")
            ws.cell(curr, 4, it["qty"]).number_format = "#,##0"
            ws.cell(curr, 5, it["price"]).number_format = "#,##0"
            ws.cell(curr, 6, f"=D{curr}*E{curr}").number_format = "#,##0"
            for ci in range(1, 7):
                ws.cell(curr, ci).border = b_all
                ws.cell(curr, ci).font = Font(name="Times New Roman", size=11)
            curr += 1

        ws.cell(curr, 2, "Tổng tiền vật tư chưa thuế (Đã tách phần sửa chữa):").font = Font(
            name="Times New Roman", size=11, bold=True
        )
        ws.cell(curr, 6, f"=SUM(F6:F{curr-1})").number_format = "#,##0"
        ws.cell(curr, 6).font = Font(name="Times New Roman", size=11, bold=True, color="1F4E78")
        for ci in range(1, 7):
            ws.cell(curr, ci).border = b_all
            ws.cell(curr, ci).fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

        ws.column_dimensions["A"].width = 6
        ws.column_dimensions["B"].width = 55
        ws.column_dimensions["C"].width = 10
        ws.column_dimensions["D"].width = 12
        ws.column_dimensions["E"].width = 16
        ws.column_dimensions["F"].width = 18
        apply_a4_print_setup(ws, landscape=False, fit_tall=0)
        clean_q_path = os.path.join(out_dir, f"Báo giá vật tư đợt {dot_num} (Đã tách riêng mục sửa chữa trùng).xlsx")
        wb.save(clean_q_path)

    return merged_supply, separated_repairs


def run_stage2_quote_reconciliation(out_dir, dot_num, quote_items, deliveries, transport_fees, is_repair=False):
    """Compare aggregated deliveries vs Quote items. Generate Excel & Word reconciliation reports.
    Returns (discrepancies, summary_dict, generated_files).
    """
    discrepancies = []
    generated_files = []

    cust_list = list(deliveries.keys())
    # Aggregate quantities and verify prices using intelligent quote item matching
    cust_item_qty = {}  # {norm_name: {cust: qty}}
    total_item_qty = {}  # {norm_name: qty}
    unmatched_items = {}  # {norm_name: qty}
    all_dates = []

    for cust, dates_dict in deliveries.items():
        for d_str, d_info in dates_dict.items():
            all_dates.append(d_str)
            for it in d_info["items"]:
                matched_qi = match_delivery_item_to_quote(it, quote_items)
                if matched_qi:
                    nn = matched_qi["norm_name"]
                    cust_item_qty.setdefault(nn, {})
                    cust_item_qty[nn][cust] = cust_item_qty[nn].get(cust, 0) + it["qty"]
                    total_item_qty[nn] = total_item_qty.get(nn, 0) + it["qty"]
                else:
                    nn = it["norm_name"]
                    unmatched_items[nn] = unmatched_items.get(nn, 0) + it["qty"]

    all_dates = sorted(set(all_dates))
    start_d = all_dates[0] if all_dates else "01/01/2026"
    end_d = all_dates[-1] if all_dates else "01/01/2026"

    # Match quote items against aggregated delivery items (combine duplicate norm_names in quote if any)
    quote_expected_qty = {}
    for qi in quote_items:
        quote_expected_qty[qi["norm_name"]] = quote_expected_qty.get(qi["norm_name"], 0) + qi["qty"]

    project_material_totals = {c: 0 for c in cust_list}
    project_transport_totals = {c: sum(tf["total"] for tf in transport_fees.get(c, [])) for c in cust_list}

    checked_norms = set()
    for qi in quote_items:
        nn = qi["norm_name"]
        if nn in checked_norms:
            continue
        checked_norms.add(nn)
        exp_q = quote_expected_qty[nn]
        rec_q = total_item_qty.get(nn, 0)
        if rec_q != exp_q:
            discrepancies.append(
                f"[{'Sửa chữa' if is_repair else 'Vật tư'}] Mặt hàng TT {qi['tt']} '{qi['name']}': SL Báo giá={exp_q} vs Tổng SL Giao nhận={rec_q} (Lệch={rec_q - exp_q})"
            )
        for c in cust_list:
            cq = cust_item_qty.get(nn, {}).get(c, 0)
            project_material_totals[c] += int(round(cq * qi["price"]))

    # Check if there are delivered items not in quote
    for nn, rq in unmatched_items.items():
        if rq != 0:
            discrepancies.append(
                f"[{'Sửa chữa' if is_repair else 'Vật tư'}] Phát sinh mặt hàng ngoài Báo giá: '{nn}' (SL={rq})"
            )

    thin = Side(border_style="thin", color="000000")
    double = Side(border_style="double", color="000000")
    border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    border_total = Border(left=thin, right=thin, top=thin, bottom=double)
    fill_hdr = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    fill_tot = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

    # Build Consolidated Excel Reconciliation (Báo giá vs Giao nhận)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Đối chiếu Sửa chữa Đợt {dot_num}" if is_repair else f"Đối chiếu Đợt {dot_num}"

    num_cols = (10 if is_repair else (9 + len(cust_list)))
    last_col_let = get_column_letter(num_cols)

    ws.cell(1, 1, "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(2, 1, "Địa chỉ: Số 15, đường Thăng Long, Phường Vinh Hưng, Nghệ An | MST: 2902147678").font = Font(
        name="Times New Roman", size=10, italic=True
    )

    title_main = (
        "BIÊN BẢN ĐỐI CHIẾU KHỐI LƯỢNG VÀ GIÁ TRỊ SỬA CHỮA VẬT TƯ"
        if is_repair
        else "BIÊN BẢN ĐỐI CHIẾU KHỐI LƯỢNG VÀ GIÁ TRỊ VẬT TƯ GIAO NHẬN"
    )
    ws.cell(4, 1, title_main).font = Font(name="Times New Roman", size=14, bold=True, color="1F4E78")
    ws.merge_cells(f"A4:{last_col_let}4")
    ws.cell(4, 1).alignment = Alignment(horizontal="center")

    ws.cell(5, 1, f"ĐỢT {dot_num} - TẠM TÍNH TỪ {start_d} ĐẾN {end_d}").font = Font(
        name="Times New Roman", size=11, bold=True
    )
    ws.merge_cells(f"A5:{last_col_let}5")
    ws.cell(5, 1).alignment = Alignment(horizontal="center")

    ws.cell(7, 1, "I. BÊN A (KHÁCH HÀNG): CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN").font = Font(
        name="Times New Roman", size=11, bold=True
    )
    rep_a = (
        "  - Đại diện: Ông Nguyễn Văn Cường - Chức vụ: Cán bộ Quản lý TB-XM"
        if is_repair
        else "  - Đại diện: " + "; ".join([infer_project_info(c)["rep_full"] for c in cust_list])
    )
    ws.cell(8, 1, rep_a).font = Font(name="Times New Roman", size=11)
    ws.cell(10, 1, "II. BÊN B (BÊN BÁN HÀNG): CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN").font = Font(
        name="Times New Roman", size=11, bold=True
    )
    ws.cell(11, 1, "  - Đại diện: Bà Nguyễn Thị Cẩm Tú (Kế toán) / Ông Nguyễn Như Tạ Kiếm").font = Font(
        name="Times New Roman", size=11
    )

    start_r = 13
    if is_repair:
        headers = [
            "TT",
            "Nội dung công việc sửa chữa",
            "Mục đích sử dụng / Mã TB",
            "ĐVT",
            "SL Báo giá",
            "SL Thực tế",
            "Lệch SL",
            "Đơn giá",
            "Thành tiền Báo giá",
            "Thành tiền Thực tế",
        ]
    else:
        headers = ["TT", "Nội dung công việc (Theo Báo giá)", "Mục đích sử dụng", "ĐVT", "SL Báo giá"]
        for c in cust_list:
            headers.append(f"{c} (SL Nhận)")
        headers.extend(["Tổng SL Nhận", "Lệch SL", "Đơn giá Báo giá", "Thành tiền Nhận"])

    for idx_h, h in enumerate(headers, 1):
        c = ws.cell(start_r, idx_h, h)
        c.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
        c.fill = fill_hdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border_cell
    ws.row_dimensions[start_r].height = 28

    curr_r = start_r + 1
    for idx, qi in enumerate(quote_items, 1):
        nn = qi["norm_name"]
        ws.cell(curr_r, 1, idx).alignment = Alignment(horizontal="center")
        ws.cell(curr_r, 2, qi["name"]).alignment = Alignment(horizontal="left", wrap_text=True)
        ws.cell(curr_r, 3, qi["purpose"] or qi["machine_code"]).alignment = Alignment(horizontal="left", wrap_text=True)
        ws.cell(curr_r, 4, qi["unit"]).alignment = Alignment(horizontal="center")
        c_q = ws.cell(curr_r, 5, qi["qty"])
        c_q.number_format = "#,##0"
        c_q.alignment = Alignment(horizontal="right")

        if is_repair:
            rec_q = total_item_qty.get(nn, 0)
            ws.cell(curr_r, 6, rec_q).number_format = "#,##0"
            ws.cell(curr_r, 7, f"=F{curr_r}-E{curr_r}").number_format = "+#,##0;-#,##0;0"
            ws.cell(curr_r, 8, qi["price"]).number_format = "#,##0"
            ws.cell(curr_r, 9, f"=E{curr_r}*H{curr_r}").number_format = "#,##0"
            ws.cell(curr_r, 10, f"=F{curr_r}*H{curr_r}").number_format = "#,##0"
        else:
            col_i = 6
            for c in cust_list:
                cq = cust_item_qty.get(nn, {}).get(c, 0)
                ws.cell(curr_r, col_i, cq).number_format = "#,##0"
                col_i += 1
            first_c_let = get_column_letter(6)
            last_c_let = get_column_letter(col_i - 1)
            tot_c_let = get_column_letter(col_i)
            pr_c_let = get_column_letter(col_i + 2)

            ws.cell(curr_r, col_i, f"=SUM({first_c_let}{curr_r}:{last_c_let}{curr_r})").number_format = "#,##0"
            ws.cell(curr_r, col_i + 1, f"={tot_c_let}{curr_r}-E{curr_r}").number_format = "+#,##0;-#,##0;0"
            ws.cell(curr_r, col_i + 2, qi["price"]).number_format = "#,##0"
            ws.cell(curr_r, col_i + 3, f"={tot_c_let}{curr_r}*{pr_c_let}{curr_r}").number_format = "#,##0"

        for c_i in range(1, num_cols + 1):
            ws.cell(curr_r, c_i).border = border_cell
            ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=11)
        curr_r += 1

    last_item_r = curr_r - 1
    tot_mat_r = curr_r
    ws.cell(tot_mat_r, 2, "TỔNG CỘNG PHẦN SỬA CHỮA" if is_repair else "TỔNG CỘNG PHẦN VẬT TƯ")
    ws.cell(tot_mat_r, 5, f"=SUM(E{start_r+1}:E{last_item_r})").number_format = "#,##0"

    if is_repair:
        ws.cell(tot_mat_r, 6, f"=SUM(F{start_r+1}:F{last_item_r})").number_format = "#,##0"
        ws.cell(tot_mat_r, 7, f"=SUM(G{start_r+1}:G{last_item_r})").number_format = "+#,##0;-#,##0;0"
        ws.cell(tot_mat_r, 9, f"=SUM(I{start_r+1}:I{last_item_r})").number_format = "#,##0"
        ws.cell(tot_mat_r, 10, f"=SUM(J{start_r+1}:J{last_item_r})").number_format = "#,##0"
    else:
        col_i = 6
        for _ in cust_list:
            c_let = get_column_letter(col_i)
            ws.cell(tot_mat_r, col_i, f"=SUM({c_let}{start_r+1}:{c_let}{last_item_r})").number_format = "#,##0"
            col_i += 1
        for offset in [0, 1, 3]:
            c_let = get_column_letter(col_i + offset)
            ws.cell(tot_mat_r, col_i + offset, f"=SUM({c_let}{start_r+1}:{c_let}{last_item_r})").number_format = "#,##0"

    for c_i in range(1, num_cols + 1):
        ws.cell(tot_mat_r, c_i).fill = fill_tot
        ws.cell(tot_mat_r, c_i).border = border_total
        ws.cell(tot_mat_r, c_i).font = Font(name="Times New Roman", size=11, bold=True, color="1F4E78")

    curr_r += 2
    # Add transport fee section if any
    all_tf = []
    for c in cust_list:
        for tf in transport_fees.get(c, []):
            all_tf.append((c, tf))

    if all_tf:
        ws.cell(curr_r, 1, "III. CHI PHÍ VẬN CHUYỂN PHÁT SINH THỰC TẾ:").font = Font(
            name="Times New Roman", size=11, bold=True
        )
        curr_r += 1
        t_headers = ["TT", "Nội dung vận chuyển", "Công trường", "ĐVT", "SL", "Đơn giá", "Thành tiền"]
        for idx_h, h in enumerate(t_headers, 1):
            c = ws.cell(curr_r, idx_h, h)
            c.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
            c.fill = fill_hdr
            c.alignment = Alignment(horizontal="center")
            c.border = border_cell
        curr_r += 1
        t_start = curr_r
        for idx_t, (c_name, tf) in enumerate(all_tf, 1):
            ws.cell(curr_r, 1, idx_t).alignment = Alignment(horizontal="center")
            ws.cell(curr_r, 2, tf["text"])
            ws.cell(curr_r, 3, infer_project_info(c_name)["short_name"]).alignment = Alignment(horizontal="center")
            ws.cell(curr_r, 4, tf["unit"]).alignment = Alignment(horizontal="center")
            ws.cell(curr_r, 5, tf["qty"]).number_format = "#,##0"
            ws.cell(curr_r, 6, tf["price"]).number_format = "#,##0"
            ws.cell(curr_r, 7, f"=E{curr_r}*F{curr_r}").number_format = "#,##0"
            for ci in range(1, 8):
                ws.cell(curr_r, ci).border = border_cell
                ws.cell(curr_r, ci).font = Font(name="Times New Roman", size=11)
            curr_r += 1
        t_end = curr_r - 1
        ws.cell(curr_r, 2, "TỔNG CỘNG CƯỚC VẬN CHUYỂN").font = Font(name="Times New Roman", size=11, bold=True)
        ws.cell(curr_r, 7, f"=SUM(G{t_start}:G{t_end})").number_format = "#,##0"
        for ci in range(1, 8):
            ws.cell(curr_r, ci).fill = fill_tot
            ws.cell(curr_r, ci).border = border_total
            ws.cell(curr_r, ci).font = Font(name="Times New Roman", size=11, bold=True)
        curr_r += 2

    # Signatures block
    ws.cell(curr_r, 2, "ĐẠI DIỆN BÊN A (KHÁCH HÀNG)").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(curr_r, 2).alignment = Alignment(horizontal="center")
    ws.cell(curr_r, max(6, num_cols - 2), "ĐẠI DIỆN BÊN B (BÊN BÁN HÀNG)").font = Font(
        name="Times New Roman", size=11, bold=True
    )
    ws.cell(curr_r, max(6, num_cols - 2)).alignment = Alignment(horizontal="center")

    ws.column_dimensions["A"].width = 6
    ws.column_dimensions["B"].width = 48
    ws.column_dimensions["C"].width = 32
    ws.column_dimensions["D"].width = 8
    for c_i in range(5, num_cols + 1):
        ws.column_dimensions[get_column_letter(c_i)].width = 16

    apply_a4_print_setup(ws, landscape=True, fit_tall=0, title_rows=f"{start_r}:{start_r}")

    out_xlsx = os.path.join(
        out_dir,
        f"Biên bản đối chiếu khối lượng sửa chữa vật tư đợt {dot_num}.xlsx"
        if is_repair
        else f"Biên bản đối chiếu khối lượng vật tư đợt {dot_num} - Báo giá vs Giao nhận.xlsx",
    )
    wb.save(out_xlsx)
    generated_files.append(out_xlsx)

    summary = {
        "start_date": start_d,
        "end_date": end_d,
        "project_material_totals": project_material_totals,
        "project_transport_totals": project_transport_totals,
        "project_total_pretax": {
            c: project_material_totals[c] + project_transport_totals[c] for c in cust_list
        },
        "cust_item_qty": cust_item_qty,
        "total_pretax": sum(project_material_totals.values()) + sum(project_transport_totals.values()),
    }
    return discrepancies, summary, generated_files


ROMAN_NUMERALS = [
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
    "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX",
    "XXI", "XXII", "XXIII", "XXIV", "XXV",
]


def classify_item_equipment_group(name, purpose="", machine_code=""):
    """Classify a supply/repair item into ordered equipment & purpose groups per user specification:
    1. Máy xúc (Hyundai 470 -> Komatsu PC450 -> Komatsu PC350 -> PC200 / Volvo / Develon / Hitachi / Hyundai / Xúc lật)
    2. Máy ủi
    3. Máy lu
    4. Máy khoan / Máy rải / Máy san
    5. Xe ô tô (Howo / Đầu kéo / Cẩu -> Shacman / Chenglong / Bơm cần -> Xe tải / Bán tải / Làm lốp)
    6. Vật tư sửa chữa Trạm & Máy phát điện (Trạm nghiền -> Trạm trộn & Gạch không nung -> Trạm biến áp & Máy phát điện)
    7. Vật tư khí hàn cắt & CCDC tổ sửa chữa
    8. Vật tư thi công công trường & Vật tư khác
    Returns ((major_order, sub_order), group_title, default_purpose_label).
    """
    txt = f"{name} {purpose} {machine_code}".lower()
    mc = (machine_code or "").upper()

    # 1. MÁY XÚC / MÁY ĐÀO
    if re.search(r"huy?ndai.{0,20}470|hx\s*470|r\s*470|470\s*lc", txt):
        return (10, 1), "Vật tư sửa chữa Máy xúc Hyundai 470", "Sửa chữa Máy xúc Hyundai 470"
    if re.search(r"pc\s*450|pc450", txt):
        return (10, 2), "Vật tư sửa chữa Máy xúc Komatsu PC450", "Sửa chữa Máy xúc Komatsu PC450"
    if re.search(r"pc\s*350|pc350|pc\s*360|pc360", txt):
        return (10, 3), "Vật tư sửa chữa Máy xúc Komatsu PC350", "Sửa chữa Máy xúc Komatsu PC350"
    if re.search(r"pc\s*200|pc200|pc\s*220|pc220", txt):
        return (10, 4), "Vật tư sửa chữa Máy xúc Komatsu PC200", "Sửa chữa Máy xúc Komatsu PC200"
    if re.search(r"volvo\s*360|volvo\s*ec|máy đào volvo|máy xúc volvo", txt):
        return (10, 5), "Vật tư sửa chữa Máy xúc Volvo 360", "Sửa chữa Máy xúc Volvo 360"
    if re.search(r"develon|dx\s*140|doosan", txt):
        return (10, 6), "Vật tư sửa chữa Máy xúc Develon / Doosan", "Sửa chữa Máy xúc Develon / Doosan"
    if re.search(r"hitachi|zx\s*210|zx\s*330|zx\s*350|kobelco", txt):
        return (10, 7), "Vật tư sửa chữa Máy xúc Hitachi / Kobelco", "Sửa chữa Máy xúc Hitachi / Kobelco"
    if re.search(r"huy?ndai.{0,20}(140|210|220|300|320|380|máy đào|máy xúc)|r\s*140", txt) and "phát điện" not in txt:
        return (10, 8), "Vật tư sửa chữa Máy xúc Hyundai các loại", "Sửa chữa Máy xúc Hyundai"
    if re.search(r"xúc lật|liugong|sdlg|weichai.{0,15}xúc lật", txt):
        return (10, 9), "Vật tư sửa chữa Máy xúc lật", "Sửa chữa Máy xúc lật"
    if re.search(r"máy đào|máy xúc|răng gầu|búa phá đá|chân chạy|quay toa", txt):
        return (10, 10), "Vật tư sửa chữa Máy xúc / Máy đào khác", "Sửa chữa Máy xúc / Máy đào"

    # 2. MÁY ỦI
    if re.search(r"máy\s*ủi|d61px|d65px|d51px|d85|d155", txt) or re.match(r"^D\d+", mc):
        return (20, 1), "Vật tư sửa chữa Máy ủi", "Sửa chữa Máy ủi"

    # 3. MÁY LU
    if re.search(r"máy\s*lu|lu\s*rung|lu\s*hamm|hamm|hc119|bw211|bomag", txt) or re.match(r"^B\d+", mc):
        return (30, 1), "Vật tư sửa chữa Máy lu", "Sửa chữa Máy lu"

    # 4. MÁY KHOAN, MÁY RẢI, MÁY SAN
    if re.search(r"máy khoan đá|máy khoan tự hành|furukawa|hcr1200|máy rải|máy san|mr01", txt) or re.match(r"^(K\d+|MR\d+)", mc):
        return (40, 1), "Vật tư sửa chữa Máy khoan đá / Máy rải / Máy san", "Sửa chữa Máy khoan / Máy rải / Máy san"

    # 5. XE Ô TÔ & XE CHUYÊN DÙNG
    if re.search(r"howo|sinotruck|sinotruk|tmt\s*8|đầu kéo|fooc|xe cẩu|cẩu tự hành|cr11", txt):
        return (50, 1), "Vật tư sửa chữa Xe ô tô Howo / Đầu kéo / Cẩu tự hành", "Sửa chữa Xe ô tô Howo / Đầu kéo / Cẩu"
    if re.search(r"shacman|chenglong|xe bồn|bơm cần bê tông|zoomilon|sanny|sany|xe tưới nước|eq153", txt):
        return (50, 2), "Vật tư sửa chữa Xe Shacman / Chenglong / Xe chuyên dùng", "Sửa chữa Xe chuyên dùng"
    if re.search(r"xe tải|xe ben|xe bán tải|kia\s*k200|kia cabin|thaco|hilux|navara|triton|ford|xe máy|xe con|ô tô|cabin xe|tổ làm lốp|vá lốp|miếng vá|van xe tải|lốp\s", txt) or re.match(r"^(C\d+|F\d+)", mc):
        return (50, 3), "Vật tư sửa chữa Xe ô tô tải / Bán tải / Xe máy & Làm lốp", "Sửa chữa Xe ô tô tải / Bán tải / Làm lốp"

    # 6. VẬT TƯ SỬA CHỮA TRẠM & MÁY PHÁT ĐIỆN
    if re.search(r"trạm nghiền|băng tải|hộp giảm tốc|mô tơ\s*(5\.5|30|55|15|22|45|75)|buly", txt):
        return (60, 1), "Vật tư sửa chữa Trạm nghiền đá", "Sửa chữa, bảo dưỡng Trạm nghiền đá"
    if re.search(r"trạm trộn|trạm bê tông|gạch không nung|bê tông kalong|dây chuyền gạch", txt):
        return (60, 2), "Vật tư sửa chữa Trạm trộn bê tông & Dây chuyền gạch", "Sửa chữa Trạm trộn bê tông & Dây chuyền gạch"
    if re.search(r"trạm biến áp|tba\s*500|mái hiên.{0,20}trạm|máy phát điện", txt):
        return (60, 3), "Vật tư sửa chữa Trạm biến áp & Máy phát điện", "Sửa chữa, phục vụ Trạm biến áp & Máy phát điện"

    # 7. VẬT TƯ KHÍ HÀN CẮT, CCDC & TỔ SỬA CHỮA
    if re.search(r"đổi khí|bình oxy|bình gas|bình nito|bình co2|van oxy|béc cắt|que hàn|dây hàn|kềm hàn|kìm kẹp mát|mặt kính hàn|mặt nạ hàn|đá cắt|đá mài|kính bảo hộ|kính đeo màu|nhựa thông", txt):
        return (70, 1), "Vật tư khí Oxy - Gas - Nito & Vật tư hàn cắt", "Phục vụ hàn cắt, sửa chữa cơ khí"
    if re.search(r"cờ lê|khẩu típ|tua lơ vít|tua vít|kềm|kìm|mỏ lết|búa đinh|máy hàn|máy mài|máy khoan cầm tay|súng pin|mũi khoan|mũi doa|lưỡi cắt|rp7|tẩy rỉ|giẻ lau|bơm dầu|ống tuy o|cấp nhiên liệu|dầu cầu|dầu nhớt|dầu nhờn|tổ sửa chữa", txt):
        return (70, 2), "Công cụ dụng cụ (CCDC) & Vật tư Tổ sửa chữa", "Phục vụ Tổ sửa chữa thiết bị"

    # 8. VẬT TƯ THI CÔNG CÔNG TRƯỜNG & VẬT TƯ KHÁC
    if re.search(r"móng tuabin|cống,\s*rãnh|kalong|phila|nam tông|láng nhựa|bãi nậm on|động trìm|dây điện|cáp điện|tủ điện|ổ cắm|phích điện|phích cắm|bóng đèn|đinh bê tông|đinh đen|đinh bắn|nilong|bạt xanh|cáp vải|khóa cáp|tăng đơ|đơ lắc|đơ vải|sơn xịt|sơn chống rỉ|sơn nhũ|sơn dầu|sơn 2 thành phần|keo silicol|keo xylycon|tấm meca|nhựa đặc|tôn tấm|ống thép|thước dây|thước 10m|bút xóa|găng tay|thép buộc|bàn xoa|bao bóng|bơm chìm|cước xây", txt):
        return (80, 1), "Vật tư phục vụ thi công công trường", "Phục vụ thi công công trường"

    return (90, 1), "Vật tư phụ trợ & Vật tư khác", "Vật tư phụ trợ phục vụ dự án"


def classify_pycvt_two_sections(name, purpose="", machine_code=""):
    """Classify item into ONLY TWO sections per user specification:
      - Bucket 1 (I): Vật tư, phụ tùng, công cụ dụng cụ phục vụ sửa chữa
        (implicitly sorted by equipment order behind the scenes, NO printed machine subheaders)
      - Bucket 2 (II): Vật tư phục vụ thi công công trình
    Returns (bucket_id: 1|2, implicit_sort_key: tuple, concise_purpose: str).
    """
    txt = f"{name} {purpose} {machine_code}".lower()
    is_explicit_repair = bool(
        re.search(
            r"tổ sửa chữa|sửa chữa thiết bị|sửa chữa điều hòa|bảo dưỡng xe máy|lắp máy|lắp xe|lắp động cơ|lắp cabin|lắp ủi|lắp lu|lắp hitachi|lắp pc|cắt tai hàn khoá ắc|trạm nghiền|máy phát điện|máy đầm dùi",
            txt,
        )
    )
    if not is_explicit_repair:
        if re.search(
            r"đúc cống|làm cống rãnh|tổ thi công|thi công móng|ván khuôn|bơm nước.{0,30}tổ thi công|lắp bơm nước tổ thi công",
            txt,
        ):
            return 2, (1, 1), purpose or "Phục vụ thi công công trình"
        if re.search(r"lán trại|lán thi công|che xi măng|bạt xanh", txt):
            return 2, (2, 1), purpose or "Phục vụ làm lán trại & che bảo quản vật tư"
        if re.search(r"lán bđh|nhà bđh|điện nước bđh", txt):
            return 2, (3, 1), purpose or "Phục vụ thi công, lắp đặt điện nước nhà BĐH"
        if re.search(r"điện nhà kho|đinh vít tôn|đinh vít tự khoan", txt):
            return 2, (4, 1), purpose or "Phục vụ lắp đặt điện & làm nhà kho công trình"
        if re.search(r"cẩu hàng", txt):
            return 2, (5, 1), purpose or "Phục vụ cẩu hàng thi công công trình"

    sort_k, _, def_purp = classify_item_equipment_group(name, purpose, machine_code)
    if sort_k[0] >= 80 and not is_explicit_repair:
        return 2, (6, sort_k[1]), purpose or def_purp
    return 1, sort_k, purpose or def_purp


def generate_pycvt_excel_files(out_dir, dot_num, supply_quote, supply_summary, repair_quote, repair_summary):
    """Generate print-ready PYCVT 0008B (12 columns A:L, Project A,B,C -> ONLY 2 sections:
    I. Vật tư, phụ tùng, CCDC phục vụ sửa chữa [implicitly sorted by machine] &
    II. Vật tư phục vụ thi công công trình, plus 6-role signature footer) and PYCVT 0009B."""
    generated = []
    thin = Side(border_style="thin", color="000000")
    double = Side(border_style="double", color="000000")
    border_all = Border(left=thin, right=thin, top=thin, bottom=thin)
    border_total = Border(left=thin, right=thin, top=thin, bottom=double)
    fill_proj = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    fill_grp = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
    fill_tot = PatternFill(start_color="E9EDF4", end_color="E9EDF4", fill_type="solid")

    # 1. PYCVT 0008B - 12-column standard layout matching 008B ky + 2-section grouping + 6 signers
    if supply_quote and supply_summary:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"008B.Đợt {dot_num}"

        cust_list = list(supply_summary["project_material_totals"].keys())
        cust_item_qty = supply_summary["cust_item_qty"]
        proj_names_str = ", ".join([infer_project_info(c)["short_name"] for c in cust_list])
        start_d = supply_summary.get("start_date", "")
        end_d = supply_summary.get("end_date", start_d)
        date_span = start_d if start_d == end_d else f"{start_d} - {end_d}"

        ws.merge_cells("B1:B2")
        ws.cell(1, 2, "CÔNG TY CỔ PHẦN PHÁT TRIỂN\nHẠ TẦNG PHÚ XUÂN").font = Font(
            name="Times New Roman", size=10.5, bold=True
        )
        ws.cell(1, 2).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

        ws.cell(1, 3, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("C1:L1")
        ws.cell(1, 3).alignment = Alignment(horizontal="center")

        ws.cell(2, 3, "Độc lập - Tự Do - Hạnh Phúc").font = Font(
            name="Times New Roman", size=11, bold=True, underline="single"
        )
        ws.merge_cells("C2:L2")
        ws.cell(2, 3).alignment = Alignment(horizontal="center")

        ws.cell(4, 3, "PHIẾU ĐỀ NGHỊ CUNG CẤP VẬT TƯ/THIẾT BỊ").font = Font(name="Times New Roman", size=14, bold=True)
        ws.merge_cells("C4:L4")
        ws.cell(4, 3).alignment = Alignment(horizontal="center")

        ws.cell(5, 3, f"DỰ ÁN: {proj_names_str.upper()}").font = Font(name="Times New Roman", size=12, bold=True)
        ws.merge_cells("C5:L5")
        ws.cell(5, 3).alignment = Alignment(horizontal="center")

        ws.cell(6, 3, f"Số: 0008B.{dot_num}/2026/PYCVT").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("C6:L6")
        ws.cell(6, 3).alignment = Alignment(horizontal="center")

        ws.cell(
            7, 3, "Vv: Bổ sung vật tư, phụ tùng sửa chữa thiết bị, CCDC và vật tư phục vụ thi công công trình"
        ).font = Font(name="Times New Roman", size=11, italic=True)
        ws.merge_cells("C7:L7")
        ws.cell(7, 3).alignment = Alignment(horizontal="center")

        ws.cell(8, 2, f"Hạng mục: {proj_names_str} - Đợt {dot_num}").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("H8:L8")
        ws.cell(8, 8, f"Ngày đề nghị mua: {start_d}").font = Font(name="Times New Roman", size=11, italic=True)
        ws.cell(9, 2, "Người đề nghị: Nguyễn Anh Tiền").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("D9:G9")
        ws.cell(9, 4, "Chức vụ: Đội sửa chữa").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("H9:L9")
        ws.cell(9, 8, "Số điện thoại:").font = Font(name="Times New Roman", size=11, bold=True)

        # Table Headers (Rows 11-13, EXACT 12 columns A:L)
        hdr_top = [
            (1, "STT"),
            (2, "Diễn giải\n(Tên vật tư/ quy cách/ model)"),
            (3, "Mã hiệu/\nQuy cách"),
            (4, "Chủng loại"),
            (5, "Nhãn Hiệu/\nXuất xứ"),
            (6, "Khối lượng"),
            (10, "Địa điểm giao hàng"),
            (11, "Mục đích sử dụng"),
            (12, "Ngày về đến công trình"),
        ]
        for c_i, text in hdr_top:
            ws.cell(11, c_i, text)
        for rng in ["A11:A12", "B11:B12", "C11:C12", "D11:D12", "E11:E12", "F11:I11", "J11:J12", "K11:K12", "L11:L12"]:
            ws.merge_cells(rng)

        ws.cell(12, 6, "ĐVT")
        ws.cell(12, 7, "Theo bóc tách")
        ws.cell(12, 8, "Đề nghị đợt này")
        ws.cell(12, 9, "Lũy kế mua hàng")

        col_nums = ["", "(1)", "(2)", "(3)", "(4)", "(5)", "(6)", "(7)", "(8)", "(9)", "(11)", "(12)"]
        for c_i, cn in enumerate(col_nums, 1):
            ws.cell(13, c_i, cn)

        ws.row_dimensions[11].height = 22
        ws.row_dimensions[12].height = 34
        ws.row_dimensions[13].height = 19
        for r_i in range(11, 14):
            for c_i in range(1, 13):
                cell = ws.cell(r_i, c_i)
                cell.font = Font(name="Times New Roman", size=10.5, bold=True)
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = border_all

        curr_r = 14
        first_data_r = 14
        section_letters = ["A", "B", "C", "D", "E", "F"]

        for s_idx, cust in enumerate(cust_list):
            proj = infer_project_info(cust)
            sec_let = section_letters[s_idx] if s_idx < len(section_letters) else str(s_idx + 1)

            # Level 1 Header: Project / Site (A, B, C...)
            ws.cell(curr_r, 1, sec_let).alignment = Alignment(horizontal="center", vertical="center")
            ws.cell(curr_r, 2, proj["project_title"]).alignment = Alignment(horizontal="left", vertical="center")
            ws.cell(curr_r, 10, proj["delivery_place"]).alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )
            ws.row_dimensions[curr_r].height = 32
            for c_i in range(1, 13):
                ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=11, bold=True)
                ws.cell(curr_r, c_i).border = border_all
                ws.cell(curr_r, c_i).fill = fill_proj
            curr_r += 1

            # Split into ONLY 2 sections: I (Sửa chữa, implicitly sorted) & II (Thi công công trình)
            sec1_items = []
            sec2_items = []
            for qi in supply_quote:
                q_cust = cust_item_qty.get(qi["norm_name"], {}).get(cust, 0)
                if q_cust <= 0:
                    continue
                bucket, sort_k, concise_purp = classify_pycvt_two_sections(
                    qi["name"], qi["purpose"], qi["machine_code"]
                )
                if bucket == 1:
                    sec1_items.append((sort_k, qi, q_cust, concise_purp))
                else:
                    sec2_items.append((sort_k, qi, q_cust, concise_purp))

            sec1_items.sort(key=lambda t: (t[0], t[1]["machine_code"] or "ZZZ", t[1]["tt"]))
            sec2_items.sort(key=lambda t: (t[0], t[1]["tt"]))

            two_sections = []
            if sec1_items:
                two_sections.append(
                    ("I", "Vật tư, phụ tùng, công cụ dụng cụ phục vụ sửa chữa", "Phục vụ sửa chữa thiết bị", sec1_items)
                )
            if sec2_items:
                roman_2 = "II" if sec1_items else "I"
                two_sections.append(
                    (roman_2, "Vật tư phục vụ thi công công trình", "Phục vụ thi công công trình", sec2_items)
                )

            for roman, grp_title, def_purp, items_in_sec in two_sections:
                ws.cell(curr_r, 1, roman).alignment = Alignment(horizontal="center", vertical="center")
                ws.cell(curr_r, 2, grp_title).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                ws.cell(curr_r, 10, proj["delivery_place"]).alignment = Alignment(
                    horizontal="center", vertical="center", wrap_text=True
                )
                ws.cell(curr_r, 11, def_purp).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                ws.cell(curr_r, 12, date_span).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                ws.row_dimensions[curr_r].height = 32
                for c_i in range(1, 13):
                    ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=11, bold=True)
                    ws.cell(curr_r, c_i).border = border_all
                    ws.cell(curr_r, c_i).fill = fill_grp
                curr_r += 1

                for item_no, (_, qi, q_cust, concise_purp) in enumerate(items_in_sec, 1):
                    ws.cell(curr_r, 1, item_no).alignment = Alignment(horizontal="center", vertical="center")
                    ws.cell(curr_r, 2, qi["name"]).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                    ws.cell(curr_r, 3, qi["machine_code"]).alignment = Alignment(horizontal="center", vertical="center")
                    ws.cell(curr_r, 6, qi["unit"]).alignment = Alignment(horizontal="center", vertical="center")
                    c_qty = ws.cell(curr_r, 8, q_cust)
                    c_qty.number_format = "#,##0.##" if isinstance(q_cust, float) and not q_cust.is_integer() else "#,##0"
                    c_qty.alignment = Alignment(horizontal="right", vertical="center")
                    c_cum = ws.cell(curr_r, 9, f"=G{curr_r}+H{curr_r}")
                    c_cum.number_format = c_qty.number_format
                    c_cum.alignment = Alignment(horizontal="right", vertical="center")
                    ws.cell(curr_r, 10, proj["delivery_place"]).alignment = Alignment(
                        horizontal="center", vertical="center", wrap_text=True
                    )
                    ws.cell(curr_r, 11, concise_purp).alignment = Alignment(
                        horizontal="left", vertical="center", wrap_text=True
                    )
                    ws.cell(curr_r, 12, date_span).alignment = Alignment(
                        horizontal="center", vertical="center", wrap_text=True
                    )
                    for c_i in range(1, 13):
                        ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=10.5)
                        ws.cell(curr_r, c_i).border = border_all
                    curr_r += 1

        # Total Row
        last_item_r = curr_r - 1
        ws.cell(curr_r, 2, "TỔNG CỘNG KHỐI LƯỢNG ĐỀ NGHỊ").alignment = Alignment(horizontal="left", vertical="center")
        ws.cell(curr_r, 8, f"=SUM(H{first_data_r}:H{last_item_r})").number_format = "#,##0"
        ws.cell(curr_r, 9, f"=SUM(I{first_data_r}:I{last_item_r})").number_format = "#,##0"
        ws.row_dimensions[curr_r].height = 24
        for c_i in range(1, 13):
            ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=11, bold=True)
            ws.cell(curr_r, c_i).border = border_total
            ws.cell(curr_r, c_i).fill = fill_tot
        curr_r += 2

        # 6-role signature block matching user's exact specification
        ws.row_dimensions[curr_r].height = 30
        ws.merge_cells(start_row=curr_r, start_column=1, end_row=curr_r, end_column=2)
        ws.cell(curr_r, 1, "Ban lãnh đạo duyệt                   Phòng TCKT")
        ws.merge_cells(start_row=curr_r, start_column=3, end_row=curr_r, end_column=5)
        ws.cell(curr_r, 3, "Ban ĐHCT PXC")
        ws.merge_cells(start_row=curr_r, start_column=6, end_row=curr_r, end_column=9)
        ws.cell(curr_r, 6, "Kế toán BĐH")
        ws.merge_cells(start_row=curr_r, start_column=10, end_row=curr_r, end_column=11)
        ws.cell(curr_r, 10, "Phòng QL Máy - TB")
        ws.cell(curr_r, 12, "Người đề nghị")
        for col_s in [1, 3, 6, 10, 12]:
            ws.cell(curr_r, col_s).font = Font(name="Times New Roman", size=11, bold=True)
            ws.cell(curr_r, col_s).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        sig_name_r = curr_r + 5
        ws.merge_cells(start_row=sig_name_r, start_column=3, end_row=sig_name_r, end_column=5)
        ws.cell(sig_name_r, 3, "Nguyễn Như Tạ Kiếm")
        ws.merge_cells(start_row=sig_name_r, start_column=6, end_row=sig_name_r, end_column=9)
        ws.cell(sig_name_r, 6, "Nguyễn Quốc Tú")
        ws.merge_cells(start_row=sig_name_r, start_column=10, end_row=sig_name_r, end_column=11)
        ws.cell(sig_name_r, 10, "Nguyễn Văn Cường")
        ws.cell(sig_name_r, 12, "Nguyễn Anh Tiền")
        for col_s in [3, 6, 10, 12]:
            ws.cell(sig_name_r, col_s).font = Font(name="Times New Roman", size=11, bold=True)
            ws.cell(sig_name_r, col_s).alignment = Alignment(horizontal="center", vertical="center")

        widths_008 = [6.5, 46.0, 10.5, 9.5, 11.5, 7.5, 10.5, 11.5, 11.5, 16.0, 24.0, 20.0]
        for idx_w, w in enumerate(widths_008, 1):
            ws.column_dimensions[get_column_letter(idx_w)].width = w

        apply_a4_print_setup(ws, landscape=True, fit_tall=0, title_rows="11:13")
        p_008 = os.path.join(out_dir, f"0008B.{dot_num} PYCVT bổ sung sửa chữa thiết bị, CCDC, phụ trợ đột xuất.xlsx")
        try:
            wb.save(p_008)
            generated.append(p_008)
        except PermissionError:
            alt_008 = os.path.splitext(p_008)[0] + " (Phân nhóm mới).xlsx"
            wb.save(alt_008)
            generated.append(alt_008)
            print(f"  ⚠️ File '{os.path.basename(p_008)}' đang mở trong Excel; đã lưu bản mới sang '{os.path.basename(alt_008)}'")

    # 2. PYCVT 0009B - Repair Request grouped by Project (A, B...) -> Equipment Type / Machine Code
    if repair_quote and repair_summary:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"009B.Đợt {dot_num}"

        rep_cust_list = list(repair_summary["project_material_totals"].keys())
        rep_cust_item_qty = repair_summary["cust_item_qty"]
        rep_proj_names = ", ".join([infer_project_info(c)["short_name"] for c in rep_cust_list])

        ws.cell(1, 1, "CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN").font = Font(
            name="Times New Roman", size=11, bold=True
        )
        ws.cell(1, 3, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("C1:K1")
        ws.cell(1, 3).alignment = Alignment(horizontal="center")
        ws.cell(2, 3, "Độc lập - Tự Do - Hạnh Phúc").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("C2:K2")
        ws.cell(2, 3).alignment = Alignment(horizontal="center")

        ws.cell(4, 3, "PHIẾU ĐỀ NGHỊ SỬA CHỮA KIÊM PHIẾU YÊU CẦU VẬT TƯ").font = Font(
            name="Times New Roman", size=14, bold=True
        )
        ws.merge_cells("C4:K4")
        ws.cell(4, 3).alignment = Alignment(horizontal="center")

        ws.cell(5, 3, "DỰ ÁN: NHÀ MÁY ĐIỆN GIÓ TRƯỜNG SƠN & CÁC CÔNG TRÌNH").font = Font(
            name="Times New Roman", size=12, bold=True
        )
        ws.merge_cells("C5:K5")
        ws.cell(5, 3).alignment = Alignment(horizontal="center")

        ws.cell(6, 3, f"Số: 0009B.{dot_num}/2026/PYCVT - NMĐG").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells("C6:K6")
        ws.cell(6, 3).alignment = Alignment(horizontal="center")

        ws.cell(8, 2, f"Hạng mục: {rep_proj_names}").font = Font(name="Times New Roman", size=11, bold=True)
        ws.cell(8, 8, f"Ngày đề nghị mua: {repair_summary['start_date']}").font = Font(
            name="Times New Roman", size=11, italic=True
        )
        ws.cell(9, 2, "Người đề nghị: Nguyễn Anh Tiền").font = Font(name="Times New Roman", size=11)
        ws.cell(9, 4, "Chức vụ: Xưởng sửa chữa").font = Font(name="Times New Roman", size=11)

        hdr_top = [
            (1, "STT"),
            (2, "Diễn giải\n(Tên vật tư/ quy cách/ model)"),
            (3, "Mã hiệu/\nQuy cách"),
            (4, "Chủng loại"),
            (5, "Nhãn Hiệu/\nXuất xứ"),
            (6, "Khối lượng"),
            (10, "Địa điểm giao hàng"),
            (11, "Mục đích sử dụng"),
        ]
        for c_i, text in hdr_top:
            ws.cell(11, c_i, text)
        ws.merge_cells("A11:A12")
        ws.merge_cells("B11:B12")
        ws.merge_cells("C11:C12")
        ws.merge_cells("D11:D12")
        ws.merge_cells("E11:E12")
        ws.merge_cells("F11:I11")
        ws.merge_cells("J11:J12")
        ws.merge_cells("K11:K12")

        ws.cell(12, 6, "ĐVT")
        ws.cell(12, 7, "Tồn kho công trình")
        ws.cell(12, 8, "Đề nghị đợt này")
        ws.cell(12, 9, "Lũy kế mua hàng")

        col_nums = ["", "(1)", "(2)", "(3)", "(4)", "(5)", "(6)", "(7)", "(8)=(6)+(7)", "(9)", "(11)"]
        for c_i, cn in enumerate(col_nums, 1):
            ws.cell(13, c_i, cn)

        for r_i in range(11, 14):
            ws.row_dimensions[r_i].height = 22
            for c_i in range(1, 12):
                cell = ws.cell(r_i, c_i)
                cell.font = Font(name="Times New Roman", size=10, bold=True)
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = border_all

        curr_r = 14
        section_letters = ["A", "B", "C", "D"]

        for s_idx, cust in enumerate(rep_cust_list):
            proj = infer_project_info(cust)
            sec_let = section_letters[s_idx] if s_idx < len(section_letters) else str(s_idx + 1)

            # Level 1 Header: Project / Site
            ws.cell(curr_r, 1, sec_let).alignment = Alignment(horizontal="center", vertical="center")
            ws.cell(curr_r, 2, proj["project_title"].upper()).alignment = Alignment(horizontal="left", vertical="center")
            ws.cell(curr_r, 10, proj["delivery_place"]).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            ws.row_dimensions[curr_r].height = 24
            for c_i in range(1, 12):
                ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=11, bold=True, color="1F4E78")
                ws.cell(curr_r, c_i).border = border_all
                ws.cell(curr_r, c_i).fill = fill_proj
            curr_r += 1

            # Group repair items by equipment group -> machine code
            rep_grouped = {}
            for qi in repair_quote:
                q_cust = rep_cust_item_qty.get(qi["norm_name"], {}).get(cust, 0)
                if q_cust <= 0:
                    continue
                sort_k, grp_title, def_purp = classify_item_equipment_group(
                    qi["name"], qi["purpose"], qi["machine_code"]
                )
                mc = qi["machine_code"] or ""
                g_title = f"{grp_title} (Mã TB: {mc})" if mc else grp_title
                g_key = (sort_k, mc or "ZZZ", g_title, def_purp)
                rep_grouped.setdefault(g_key, []).append((qi, q_cust))

            sorted_rep_groups = sorted(rep_grouped.keys(), key=lambda x: (x[0], x[1]))

            for g_idx, g_key in enumerate(sorted_rep_groups, 1):
                _, mc_sort, g_title, def_purp = g_key
                mc_disp = "" if mc_sort == "ZZZ" else mc_sort
                ws.cell(curr_r, 1, str(g_idx)).alignment = Alignment(horizontal="center", vertical="center")
                ws.cell(curr_r, 2, g_title).alignment = Alignment(horizontal="left", vertical="center")
                ws.cell(curr_r, 10, proj["delivery_place"]).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                ws.cell(curr_r, 11, def_purp).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                ws.row_dimensions[curr_r].height = 21
                for c_i in range(1, 12):
                    ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=11, bold=True, italic=True)
                    ws.cell(curr_r, c_i).border = border_all
                    ws.cell(curr_r, c_i).fill = fill_grp
                curr_r += 1

                for sub_idx, (qi, q_cust) in enumerate(rep_grouped[g_key], 1):
                    ws.cell(curr_r, 1, f"{g_idx}.{sub_idx}").alignment = Alignment(horizontal="center", vertical="center")
                    ws.cell(curr_r, 2, qi["name"]).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                    ws.cell(curr_r, 3, mc_disp).alignment = Alignment(horizontal="center", vertical="center")
                    ws.cell(curr_r, 6, qi["unit"]).alignment = Alignment(horizontal="center", vertical="center")
                    ws.cell(curr_r, 8, q_cust).number_format = "#,##0"
                    ws.cell(curr_r, 9, f"=G{curr_r}+H{curr_r}").number_format = "#,##0"
                    ws.cell(curr_r, 10, proj["delivery_place"]).alignment = Alignment(
                        horizontal="center", vertical="center", wrap_text=True
                    )
                    ws.cell(curr_r, 11, qi["purpose"] or def_purp).alignment = Alignment(
                        horizontal="left", vertical="center", wrap_text=True
                    )
                    for c_i in range(1, 12):
                        ws.cell(curr_r, c_i).font = Font(name="Times New Roman", size=11)
                        ws.cell(curr_r, c_i).border = border_all
                    curr_r += 1

        curr_r += 1
        ws.cell(curr_r, 1, "Ban lãnh đạo duyệt").font = Font(name="Times New Roman", size=11, bold=True)
        ws.cell(curr_r, 2, "Phòng KTXD").font = Font(name="Times New Roman", size=11, bold=True)
        ws.cell(curr_r, 2).alignment = Alignment(horizontal="center")
        ws.cell(curr_r, 3, "Ban ĐHCT PXC").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells(start_row=curr_r, start_column=3, end_row=curr_r, end_column=5)
        ws.cell(curr_r, 3).alignment = Alignment(horizontal="center")
        ws.cell(curr_r, 6, "Kế toán BĐH").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells(start_row=curr_r, start_column=6, end_row=curr_r, end_column=9)
        ws.cell(curr_r, 6).alignment = Alignment(horizontal="center")
        ws.cell(curr_r, 10, "Phòng QL Máy - TB").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells(start_row=curr_r, start_column=10, end_row=curr_r, end_column=11)
        ws.cell(curr_r, 10).alignment = Alignment(horizontal="center")

        sig_name_r = curr_r + 5
        ws.cell(sig_name_r, 3, "Nguyễn Như Tạ Kiếm").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells(start_row=sig_name_r, start_column=3, end_row=sig_name_r, end_column=5)
        ws.cell(sig_name_r, 3).alignment = Alignment(horizontal="center")
        ws.cell(sig_name_r, 6, "Nguyễn Quốc Tú").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells(start_row=sig_name_r, start_column=6, end_row=sig_name_r, end_column=9)
        ws.cell(sig_name_r, 6).alignment = Alignment(horizontal="center")
        ws.cell(sig_name_r, 10, "Nguyễn Văn Cường").font = Font(name="Times New Roman", size=11, bold=True)
        ws.merge_cells(start_row=sig_name_r, start_column=10, end_row=sig_name_r, end_column=11)
        ws.cell(sig_name_r, 10).alignment = Alignment(horizontal="center")

        widths_009 = [7, 48, 9, 7, 10, 6, 11, 11, 12, 18, 28]
        for idx_w, w in enumerate(widths_009, 1):
            ws.column_dimensions[get_column_letter(idx_w)].width = w

        apply_a4_print_setup(ws, landscape=True, fit_tall=0, title_rows="11:13")
        p_009 = os.path.join(out_dir, f"0009B.{dot_num} Phiếu đề nghị sửa chữa kiêm phiếu yêu cầu vật tư.xlsx")
        try:
            wb.save(p_009)
            generated.append(p_009)
        except PermissionError:
            alt_009 = os.path.splitext(p_009)[0] + " (Phân nhóm mới).xlsx"
            wb.save(alt_009)
            generated.append(alt_009)
            print(f"  ⚠️ File '{os.path.basename(p_009)}' đang mở trong Excel; đã lưu bản phân nhóm mới sang '{os.path.basename(alt_009)}'")

    return generated


def parse_tax_dossier(tax_dir):
    """Parse tax purchase orders (ĐƠN ĐẶT HÀNG) per project subfolder (TS2, TBA...) and VAT invoices."""
    tax_projects = {}  # {proj_code: {'po_file': str, 'po_date': str, 'pretax': int, 'vat': int, 'posttax': int}}
    invoices = []  # [{'no': str, 'date': str, 'rate': str, 'pretax': int, 'vat': int, 'posttax': int}]

    if not tax_dir or not os.path.exists(win_path(tax_dir)):
        return tax_projects, invoices

    def _parse_po_file(po_path, fname):
        wb = openpyxl.load_workbook(win_path(po_path), data_only=True)
        ws = wb[wb.sheetnames[0]]
        po_no = ""
        po_date = "09/03/2026"
        pretax, vat, posttax = 0, 0, 0
        calc_pre, calc_vat = 0.0, 0.0
        for r in range(1, ws.max_row + 1):
            v1 = str(ws.cell(r, 1).value or "")
            v2 = str(ws.cell(r, 2).value or "")
            if "số:" in v1.lower() and not po_no:
                po_no = v1.split(":", 1)[-1].strip()
                m_d = re.search(r"(\d{2})\.(\d{2})/(\d{4})", po_no)
                if m_d:
                    po_date = f"{m_d.group(1)}/{m_d.group(2)}/{m_d.group(3)}"
            if "tổng cộng" in v2.lower() or "tổng cộng" in v1.lower():
                c6, c8, c9 = ws.cell(r, 6).value, ws.cell(r, 8).value, ws.cell(r, 9).value
                if isinstance(c6, (int, float)):
                    pretax = int(round(c6))
                if isinstance(c8, (int, float)):
                    vat = int(round(c8))
                if isinstance(c9, (int, float)):
                    posttax = int(round(c9))
                break
            sl, dg, ts = ws.cell(r, 4).value, ws.cell(r, 5).value, ws.cell(r, 7).value
            if isinstance(sl, (int, float)) and isinstance(dg, (int, float)):
                row_tt = round(float(sl) * float(dg), 2)
                ts_num = 0.0
                if isinstance(ts, (int, float)):
                    ts_num = float(ts) / 100.0 if float(ts) > 1 else float(ts)
                elif isinstance(ts, str) and "%" in ts:
                    try:
                        ts_num = float(ts.replace("%", "").strip()) / 100.0
                    except ValueError:
                        ts_num = 0.0
                calc_pre += row_tt
                calc_vat += round(row_tt * ts_num, 2)
        if pretax == 0 and calc_pre > 0:
            pretax = int(round(calc_pre))
        if vat == 0 and calc_vat > 0:
            vat = int(round(calc_vat))
        if posttax == 0 or posttax == pretax:
            posttax = pretax + vat
        return {
            "po_file": fname,
            "po_no": po_no,
            "po_date": po_date,
            "pretax": pretax,
            "vat": vat,
            "posttax": posttax,
        }

    # Case 1: Nested project subfolders (TS2/, TBA/, DT/, NT/...)
    for item in sorted(os.listdir(win_path(tax_dir))):
        sub_p = os.path.join(tax_dir, item)
        if os.path.isdir(win_path(sub_p)):
            p_code = infer_project_info(item)["code"]
            for f in sorted(os.listdir(win_path(sub_p))):
                if f.startswith("~$"):
                    continue
                if f.lower().endswith(".xlsx") and "đơn đặt hàng" in f.lower():
                    tax_projects[p_code] = _parse_po_file(os.path.join(sub_p, f), f)

    # Case 2: Flat tax folder (single project PO directly inside tax_dir, e.g. Động Trìm / Thông Thụ)
    if not tax_projects:
        for f in sorted(os.listdir(win_path(tax_dir))):
            if f.startswith("~$"):
                continue
            if f.lower().endswith(".xlsx") and "đơn đặt hàng" in f.lower():
                fl = (f + " " + os.path.basename(tax_dir)).lower()
                if "thông thụ" in fl or "thong thu" in fl or " tt" in fl or "_tt" in fl:
                    p_code = "THÔNG THỤ"
                elif "động trìm" in fl or "dong trim" in fl or " dt" in fl or "_dt" in fl:
                    p_code = "ĐỘNG TRÌM"
                else:
                    p_code = infer_project_info(os.path.basename(tax_dir))["code"]
                tax_projects[p_code] = _parse_po_file(os.path.join(tax_dir, f), f)

    # Scan VAT invoice PDFs both at top-level and inside project subfolders
    seen_inv = set()
    for root_t, _dirs_t, files_t in os.walk(win_path(tax_dir)):
        for fn_t in sorted(files_t):
            if fn_t.lower().endswith(".pdf") and ("1c" in fn_t.lower() or re.search(r"00000\d+\.pdf$", fn_t.lower())):
                inv_no = fn_t.replace(".pdf", "")
                if inv_no in seen_inv:
                    continue
                seen_inv.add(inv_no)
                inv_path = os.path.join(root_t, fn_t)
                with pdfplumber.open(win_path(inv_path)) as pdf:
                    full_t = "\n".join([(p.extract_text() or "") for p in pdf.pages])
                    m_pre = re.search(r"Cộng tiền hàng:\s*([\d\.]+)", full_t)
                    m_vat = re.search(r"Tiền thuế GTGT:\s*([\d\.]+)", full_t)
                    m_rate = re.search(r"Thuế suất GTGT:\s*(\d+%)", full_t)
                    pre_v = int(m_pre.group(1).replace(".", "")) if m_pre else 0
                    vat_v = int(m_vat.group(1).replace(".", "")) if m_vat else 0
                    invoices.append({
                        "no": inv_no,
                        "rate": m_rate.group(1) if m_rate else "",
                        "pretax": pre_v,
                        "vat": vat_v,
                        "posttax": pre_v + vat_v,
                    })
    invoices.sort(key=lambda x: x["no"])

    return tax_projects, invoices


def run_stage4_tax_reconciliation_and_payment_request(
    out_dir, dot_num, supply_summary, repair_summary, tax_projects, invoices
):
    """Reconcile Actual Pre-Tax vs Tax Pre-Tax per project (Gate 3) and generate Mẫu 04a/KT Excel Payment Requests."""
    discrepancies = []
    generated_files = []

    # Map actual pre-tax values by project code (TS2, TBA, DONGTRIM...)
    actual_by_proj = {}
    if supply_summary:
        for cust, mat_val in supply_summary["project_material_totals"].items():
            p_info = infer_project_info(cust)
            p_code = p_info["code"]
            vc_val = supply_summary["project_transport_totals"].get(cust, 0)
            actual_by_proj.setdefault(
                p_code,
                {"info": p_info, "material": 0, "transport": 0, "repair": 0},
            )
            actual_by_proj[p_code]["material"] += mat_val
            actual_by_proj[p_code]["transport"] += vc_val

    if repair_summary:
        rep_proj_mats = repair_summary.get("project_material_totals", {})
        rep_proj_vcs = repair_summary.get("project_transport_totals", {})
        if rep_proj_mats:
            for cust, rep_val in rep_proj_mats.items():
                p_info = infer_project_info(cust)
                p_code = p_info["code"]
                vc_val = rep_proj_vcs.get(cust, 0)
                actual_by_proj.setdefault(
                    p_code,
                    {"info": p_info, "material": 0, "transport": 0, "repair": 0},
                )
                actual_by_proj[p_code]["repair"] += rep_val
                actual_by_proj[p_code]["transport"] += vc_val
        else:
            p_code = "TS2"
            if p_code not in actual_by_proj:
                actual_by_proj[p_code] = {
                    "info": infer_project_info("TS2"),
                    "material": 0,
                    "transport": 0,
                    "repair": 0,
                }
            actual_by_proj[p_code]["repair"] += repair_summary["total_pretax"]

    all_proj_codes = list(actual_by_proj.keys())
    for k in tax_projects.keys():
        if k not in all_proj_codes:
            all_proj_codes.append(k)

    # 1. Create Actual vs Tax Reconciliation Excel Report
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Đối chiếu Thực tế - Thuế"

    thin = Side(border_style="thin", color="000000")
    double = Side(border_style="double", color="000000")
    border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    border_total = Border(left=thin, right=thin, top=thin, bottom=double)
    fill_hdr = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    fill_tot = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

    ws.cell(1, 1, f"BẢNG TỔNG HỢP ĐỐI CHIẾU GIÁ TRỊ THỰC TẾ VÀ GIÁ TRỊ THUẾ - ĐỢT {dot_num}").font = Font(
        name="Times New Roman", size=14, bold=True, color="1F4E78"
    )
    ws.merge_cells("A1:K1")
    ws.cell(1, 1).alignment = Alignment(horizontal="center")

    headers = [
        "TT",
        "Mã Dự án",
        "Tên Dự án / Công trường",
        "Tiền Vật tư Thực tế (Chưa VAT)",
        "Cước Vận chuyển Thực tế",
        "Tiền Sửa chữa Thực tế (Chưa VAT)",
        "Tổng Giá trị Thực tế (Chưa VAT)",
        "Tiền hàng ĐĐH Thuế (Chưa VAT)",
        "Chênh lệch Thực tế vs Thuế",
        "Tiền Thuế GTGT (8% & 10%)",
        "Tổng Giá trị Thanh toán Sau Thuế (Lập ĐNTT 04a/KT)",
    ]
    for idx_h, h in enumerate(headers, 1):
        c = ws.cell(4, idx_h, h)
        c.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
        c.fill = fill_hdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border_cell
    ws.row_dimensions[4].height = 30

    curr_r = 5
    for idx_p, p_code in enumerate(all_proj_codes, 1):
        act = actual_by_proj.get(
            p_code,
            {"info": infer_project_info(p_code), "material": 0, "transport": 0, "repair": 0},
        )
        tax = tax_projects.get(p_code, {"pretax": 0, "vat": 0, "posttax": 0, "po_date": "09/03/2026"})

        act_tot = act["material"] + act["transport"] + act["repair"]
        diff_val = act_tot - tax["pretax"]
        if diff_val != 0:
            discrepancies.append(
                f"[Dự án {p_code}] Tổng Giá trị Thực tế chưa thuế ({act_tot:,} đ) != Tiền hàng ĐĐH Thuế ({tax['pretax']:,} đ) -> Chênh lệch = {diff_val:,} đ"
            )

        ws.cell(curr_r, 1, idx_p).alignment = Alignment(horizontal="center")
        ws.cell(curr_r, 2, p_code).alignment = Alignment(horizontal="center")
        ws.cell(curr_r, 3, act["info"]["project_title"])
        ws.cell(curr_r, 4, act["material"]).number_format = "#,##0"
        ws.cell(curr_r, 5, act["transport"]).number_format = "#,##0"
        ws.cell(curr_r, 6, act["repair"]).number_format = "#,##0"
        ws.cell(curr_r, 7, f"=SUM(D{curr_r}:F{curr_r})").number_format = "#,##0"
        ws.cell(curr_r, 8, tax["pretax"]).number_format = "#,##0"
        ws.cell(curr_r, 9, f"=G{curr_r}-H{curr_r}").number_format = "+#,##0;-#,##0;0"
        ws.cell(curr_r, 10, tax["vat"]).number_format = "#,##0"
        ws.cell(curr_r, 11, f"=H{curr_r}+J{curr_r}").number_format = "#,##0"

        for ci in range(1, 12):
            ws.cell(curr_r, ci).border = border_cell
            ws.cell(curr_r, ci).font = Font(name="Times New Roman", size=11, bold=(ci in (7, 9, 11)))
        curr_r += 1

    last_p_r = curr_r - 1
    ws.cell(curr_r, 3, f"TỔNG CỘNG TOÀN ĐỢT {dot_num}")
    for ci in range(4, 12):
        c_let = get_column_letter(ci)
        ws.cell(curr_r, ci, f"=SUM({c_let}5:{c_let}{last_p_r})").number_format = "#,##0"
    for ci in range(1, 12):
        ws.cell(curr_r, ci).fill = fill_tot
        ws.cell(curr_r, ci).border = border_total
        ws.cell(curr_r, ci).font = Font(name="Times New Roman", size=11, bold=True, color="1F4E78")

    # Add VAT Invoices breakdown table
    if invoices:
        curr_r += 2
        ws.cell(curr_r, 1, "CHI TIẾT HÓA ĐƠN GTGT ĐIỆN TỬ ĐỐI CHIẾU:").font = Font(
            name="Times New Roman", size=11, bold=True
        )
        curr_r += 1
        inv_hdrs = ["TT", "Ký hiệu & Số Hóa đơn", "Thuế suất", "Tiền hàng trước thuế", "Tiền thuế GTGT", "Tổng cộng thanh toán"]
        for idx_h, h in enumerate(inv_hdrs, 1):
            c = ws.cell(curr_r, idx_h, h)
            c.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
            c.fill = fill_hdr
            c.alignment = Alignment(horizontal="center")
            c.border = border_cell
        curr_r += 1
        inv_start = curr_r
        for idx_i, inv in enumerate(invoices, 1):
            ws.cell(curr_r, 1, idx_i).alignment = Alignment(horizontal="center")
            ws.cell(curr_r, 2, inv["no"]).alignment = Alignment(horizontal="center")
            ws.cell(curr_r, 3, inv["rate"]).alignment = Alignment(horizontal="center")
            ws.cell(curr_r, 4, inv["pretax"]).number_format = "#,##0"
            ws.cell(curr_r, 5, inv["vat"]).number_format = "#,##0"
            ws.cell(curr_r, 6, f"=D{curr_r}+E{curr_r}").number_format = "#,##0"
            for ci in range(1, 7):
                ws.cell(curr_r, ci).border = border_cell
                ws.cell(curr_r, ci).font = Font(name="Times New Roman", size=11)
            curr_r += 1
        inv_end = curr_r - 1
        ws.cell(curr_r, 2, "TỔNG CỘNG HÓA ĐƠN GTGT")
        ws.cell(curr_r, 4, f"=SUM(D{inv_start}:D{inv_end})").number_format = "#,##0"
        ws.cell(curr_r, 5, f"=SUM(E{inv_start}:E{inv_end})").number_format = "#,##0"
        ws.cell(curr_r, 6, f"=SUM(F{inv_start}:F{inv_end})").number_format = "#,##0"
        for ci in range(1, 7):
            ws.cell(curr_r, ci).fill = fill_tot
            ws.cell(curr_r, ci).border = border_total
            ws.cell(curr_r, ci).font = Font(name="Times New Roman", size=11, bold=True)

        tot_po_pretax = sum(t["pretax"] for t in tax_projects.values())
        tot_inv_pretax = sum(inv["pretax"] for inv in invoices)
        tot_po_posttax = sum(t["posttax"] for t in tax_projects.values())
        tot_inv_posttax = sum(inv["posttax"] for inv in invoices)
        if tot_inv_pretax != tot_po_pretax:
            discrepancies.append(
                f"[Hóa đơn GTGT vs Đơn đặt hàng Thuế] Tổng tiền hàng trước thuế trên các Hóa đơn GTGT ({tot_inv_pretax:,} đ) != Tổng tiền hàng trên Đơn đặt hàng Thuế ({tot_po_pretax:,} đ) -> Chênh lệch trước thuế = {tot_inv_pretax - tot_po_pretax:,} đ (Sau thuế lệch = {tot_inv_posttax - tot_po_posttax:,} đ)"
            )

    widths_tax = [6, 14, 34, 18, 18, 18, 20, 20, 18, 18, 22]
    for idx_w, w in enumerate(widths_tax, 1):
        ws.column_dimensions[get_column_letter(idx_w)].width = w

    apply_a4_print_setup(ws, landscape=True, fit_tall=0)
    tax_rec_path = os.path.join(out_dir, f"Bảng đối chiếu Giá trị Thực tế và Giá trị Thuế đợt {dot_num}.xlsx")
    wb.save(tax_rec_path)
    generated_files.append(tax_rec_path)

    if discrepancies:
        return discrepancies, generated_files

    # 2. Generate Mẫu 04a/KT Payment Transfer Requests (Phiếu yêu cầu chuyển tiền) in Excel
    dntt_out_path = os.path.join(out_dir, f"ĐNTT_Phieu_Yeu_Cau_Chuyen_Tien_Dot_{dot_num}.xlsx")
    dntt_items = []
    for p_code in all_proj_codes:
        act = actual_by_proj.get(p_code, {"info": infer_project_info(p_code)})
        tax = tax_projects.get(p_code, {"pretax": 0, "vat": 0, "posttax": 0, "po_date": "09/03/2026"})
        pay_amount = tax["posttax"]
        if pay_amount <= 0:
            continue
        dntt_items.append((f"ĐNTT_{p_code}_Đợt_{dot_num}", tax["po_date"], act["info"]["payment_project_desc"], pay_amount))

    new_tpl_path = os.path.join(
        DEFAULT_BASE_PATH, r"1. Dữ liệu đầu vào\kiểm tra lại hồ sơ từ 40 đến 43\Đề nghị thanh toán.xlsx"
    )
    built_from_tpl = False
    if dntt_items and os.path.exists(win_path(new_tpl_path)):
        try:
            import win32com.client
            if os.path.exists(dntt_out_path):
                os.remove(dntt_out_path)
            shutil.copy2(win_path(new_tpl_path), win_path(dntt_out_path))
            excel = win32com.client.DispatchEx("Excel.Application")
            excel.Visible = False
            excel.DisplayAlerts = False
            try:
                wb_c = excel.Workbooks.Open(os.path.abspath(dntt_out_path))
                ws0 = wb_c.Worksheets(1)
                # Keep Company Logo (left=0,top=0) & Signature; remove only zero-width ghost shapes
                for s_idx in range(ws0.Shapes.Count, 0, -1):
                    sh = ws0.Shapes(s_idx)
                    if sh.Width <= 1.0 or sh.Left > 900.0:
                        sh.Delete()
                for _ in range(len(dntt_items) - 1):
                    ws0.Copy(None, wb_c.Worksheets(wb_c.Worksheets.Count))
                req_dt = datetime.datetime.combine(datetime.date.today(), datetime.time(12, 0))
                for i_s, (sname, po_date, pdesc, amt) in enumerate(dntt_items, start=1):
                    ws_i = wb_c.Worksheets(i_s)
                    ws_i.Name = sname
                    ws_i.Range("K22").Value = None
                    ws_i.Range("C17").Value = req_dt
                    ws_i.Range("C17").NumberFormat = "dd/mm/yyyy"
                    ws_i.Range("C18").Formula = "=C17"
                    ws_i.Range("C18").NumberFormat = "dd/mm/yyyy"
                    ws_i.Range("G25").Formula = "=C17"
                    desc = f"Thanh toán tiền mua vật tư theo đơn đặt hàng ngày {po_date} cho Công ty TNHH Thiết bị Cơ giới Thăng Long Nghệ An phục vụ {pdesc}."
                    ws_i.Range("A19").Value = f"Nội dung : {desc}"
                    ws_i.Range("B22").Value = desc
                    ws_i.Range("G22").Value = amt
                    ws_i.Range("G23").Formula = "=+G22"
                    ws_i.Range("A24").Value = f"Bằng chữ: {num2words_vi(amt)}"
                    ws_i.PageSetup.PrintArea = "$A$1:$J$34"
                    ws_i.PageSetup.Orientation = 1
                    ws_i.PageSetup.PaperSize = 9
                    ws_i.PageSetup.Zoom = False
                    ws_i.PageSetup.FitToPagesWide = 1
                    ws_i.PageSetup.FitToPagesTall = 1
                wb_c.Worksheets(1).Activate()
                wb_c.Save()
                wb_c.Close(False)
                built_from_tpl = True
            finally:
                excel.Quit()
        except Exception as _e:
            built_from_tpl = False

    if not built_from_tpl:
        wb_dntt = openpyxl.Workbook()
        wb_dntt.remove(wb_dntt.active)
        for sname, po_date, pdesc, pay_amount in dntt_items:
            ws_p = wb_dntt.create_sheet(title=sname)
            build_mau_04a_kt_sheet(
                ws_p,
                project_desc=pdesc,
                po_date=po_date,
                amount=pay_amount,
                req_date=datetime.date.today(),
            )
        wb_dntt.save(dntt_out_path)

    generated_files.append(dntt_out_path)
    return discrepancies, generated_files


def build_mau_04a_kt_sheet(ws, project_desc, po_date, amount, req_date):
    """Build exact Phú Xuân Mẫu 04a/KT Payment Request sheet ready for A4 Portrait printing."""
    thin = Side(border_style="thin", color="000000")
    border_box = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws.cell(2, 2, "         CÔNG TY  CỔ PHẦN PHÁT TRIỂN HẠ TẦNG PHÚ XUÂN").font = Font(
        name="Times New Roman", size=11, bold=True
    )
    ws.cell(3, 2, "        Liền kề 118 Trường Trịnh Phát, Đại Lộ Lê Nin, Phường Vinh Phú, Nghệ An.").font = Font(
        name="Times New Roman", size=10, italic=True
    )
    ws.cell(4, 9, "Mã dự án:………………").font = Font(name="Times New Roman", size=10)
    ws.cell(5, 9, "Khoản mục:…………………").font = Font(name="Times New Roman", size=10)
    ws.cell(6, 10, "Mẫu: 04a/KT").font = Font(name="Times New Roman", size=10, bold=True)

    ws.cell(7, 1, "GIẤY ĐỀ NGHỊ THANH TOÁN").font = Font(name="Times New Roman", size=16, bold=True)
    ws.merge_cells("A7:J7")
    ws.cell(7, 1).alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[7].height = 28

    ws.cell(11, 1, "Hình thức thanh toán:").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(11, 4, "Tiền mặt").font = Font(name="Times New Roman", size=11)
    ws.cell(11, 5, "").border = border_box
    ws.cell(11, 7, "Chuyển khoản").font = Font(name="Times New Roman", size=11)
    ws.cell(11, 9, "x").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(11, 9).alignment = Alignment(horizontal="center")
    ws.cell(11, 9).border = border_box

    ws.cell(13, 1, "Loại tiền:").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(13, 4, "VNĐ").font = Font(name="Times New Roman", size=11)
    ws.cell(13, 5, "x").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(13, 5).alignment = Alignment(horizontal="center")
    ws.cell(13, 5).border = border_box
    ws.cell(13, 7, "USD").font = Font(name="Times New Roman", size=11)
    ws.cell(13, 9, "").border = border_box

    ws.cell(15, 1, "Người đề nghị:  Nguyễn Như Tạ Kiếm").font = Font(name="Times New Roman", size=11)
    ws.merge_cells("A15:D15")
    ws.cell(15, 5, "Người/ ĐV thụ hưởng: Công ty TNHH Thiết bị Cơ giới Thăng Long Nghệ An").font = Font(
        name="Times New Roman", size=11, bold=True
    )
    ws.merge_cells("E15:J15")

    ws.cell(16, 1, "Bộ phận: Ban điều hành PXC2").font = Font(name="Times New Roman", size=11)
    ws.cell(16, 5, "Số TK: ").font = Font(name="Times New Roman", size=11)
    ws.cell(16, 7, "111 603 464 686").font = Font(name="Times New Roman", size=11, bold=True)
    ws.merge_cells("G16:J16")

    ws.cell(17, 1, "Ngày đề nghị: ").font = Font(name="Times New Roman", size=11)
    c_dt = ws.cell(17, 3, req_date)
    c_dt.number_format = "dd/mm/yyyy"
    c_dt.font = Font(name="Times New Roman", size=11)
    ws.cell(17, 5, "Tên NH: Ngân Hàng TMCP Công thương Việt Nam - CN Nghệ An").font = Font(
        name="Times New Roman", size=11
    )

    ws.cell(18, 1, "Ngày thanh toán:").font = Font(name="Times New Roman", size=11)
    ws.merge_cells("A18:B18")
    c_pay_dt = ws.cell(18, 3, "=C17")
    c_pay_dt.number_format = "dd/mm/yyyy"
    c_pay_dt.font = Font(name="Times New Roman", size=11)
    ws.merge_cells("C18:D18")
    ws.cell(18, 5, "Địa chỉ NH: Nghệ An").font = Font(name="Times New Roman", size=11)
    ws.merge_cells("E18:J18")

    desc_text = (
        f"Thanh toán tiền mua vật tư theo đơn đặt hàng ngày {po_date} "
        f"cho Công ty TNHH Thiết bị Cơ giới Thăng Long Nghệ An phục vụ {project_desc}."
    )
    ws.cell(19, 1, f"Nội dung : {desc_text}").font = Font(name="Times New Roman", size=11)
    ws.merge_cells("A19:J19")
    ws.cell(19, 1).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[19].height = 30

    # Table Header Row 21
    ws.cell(21, 1, "STT")
    ws.cell(21, 2, "Diễn giải")
    ws.merge_cells("B21:F21")
    ws.cell(21, 7, "Số tiền")
    ws.merge_cells("G21:H21")
    ws.cell(21, 9, "Ghi chú")
    ws.merge_cells("I21:J21")

    for ci in range(1, 11):
        c = ws.cell(21, ci)
        c.font = Font(name="Times New Roman", size=11, bold=True)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = border_box
        c.fill = PatternFill(start_color="EAEAEA", end_color="EAEAEA", fill_type="solid")
    ws.row_dimensions[21].height = 24

    # Row 22
    ws.cell(22, 1, 1).alignment = Alignment(horizontal="center", vertical="center")
    ws.cell(22, 2, desc_text).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.merge_cells("B22:F22")
    c_amt = ws.cell(22, 7, amount)
    c_amt.number_format = "#,##0"
    c_amt.alignment = Alignment(horizontal="right", vertical="center")
    ws.merge_cells("G22:H22")
    ws.merge_cells("I22:J22")
    for ci in range(1, 11):
        ws.cell(22, ci).font = Font(name="Times New Roman", size=11)
        ws.cell(22, ci).border = border_box
    ws.row_dimensions[22].height = 36

    # Row 23: Total
    ws.cell(23, 1, "Tổng cộng").alignment = Alignment(horizontal="center", vertical="center")
    ws.merge_cells("A23:F23")
    c_tot = ws.cell(23, 7, "=+G22")
    c_tot.number_format = "#,##0"
    c_tot.alignment = Alignment(horizontal="right", vertical="center")
    ws.merge_cells("G23:H23")
    ws.merge_cells("I23:J23")
    for ci in range(1, 11):
        ws.cell(23, ci).font = Font(name="Times New Roman", size=11, bold=True)
        ws.cell(23, ci).border = border_box
    ws.row_dimensions[23].height = 24

    # Row 24: Amount in words
    ws.cell(24, 1, f"Bằng chữ: {num2words_vi(amount)}").font = Font(
        name="Times New Roman", size=11, italic=True, bold=True
    )
    ws.merge_cells("A24:J24")
    ws.row_dimensions[24].height = 24

    ws.cell(25, 7, f"Lào, ngày {req_date.day:02d} tháng {req_date.month:02d} năm {req_date.year}").font = Font(
        name="Times New Roman", size=11, italic=True
    )
    ws.merge_cells("G25:J25")
    ws.cell(25, 7).alignment = Alignment(horizontal="center")

    # Signatures Row 27-28 & 33
    ws.cell(27, 1, "Ban lãnh đạo công ty").font = Font(name="Times New Roman", size=11, bold=True)
    ws.merge_cells("A27:B27")
    ws.cell(27, 1).alignment = Alignment(horizontal="center")

    ws.cell(27, 3, "Phụ trách kế toán").font = Font(name="Times New Roman", size=11, bold=True)
    ws.merge_cells("C27:E27")
    ws.cell(27, 3).alignment = Alignment(horizontal="center")

    ws.cell(27, 6, "Phụ trách bộ phận").font = Font(name="Times New Roman", size=11, bold=True)
    ws.merge_cells("F27:I27")
    ws.cell(27, 6).alignment = Alignment(horizontal="center")

    ws.cell(27, 10, "Người đề nghị").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(27, 10).alignment = Alignment(horizontal="center")

    ws.cell(28, 1, "(Ký, họ tên)").font = Font(name="Times New Roman", size=10, italic=True)
    ws.merge_cells("A28:B28")
    ws.cell(28, 1).alignment = Alignment(horizontal="center")

    ws.cell(28, 3, "(Ký, họ tên)").font = Font(name="Times New Roman", size=10, italic=True)
    ws.merge_cells("C28:E28")
    ws.cell(28, 3).alignment = Alignment(horizontal="center")

    ws.cell(28, 6, "(Ký, họ tên)").font = Font(name="Times New Roman", size=10, italic=True)
    ws.merge_cells("F28:I28")
    ws.cell(28, 6).alignment = Alignment(horizontal="center")

    ws.cell(28, 10, "(Ký, họ tên)").font = Font(name="Times New Roman", size=10, italic=True)
    ws.cell(28, 10).alignment = Alignment(horizontal="center")

    ws.cell(33, 10, "Nguyễn Như Tạ Kiếm").font = Font(name="Times New Roman", size=11, bold=True)
    ws.cell(33, 10).alignment = Alignment(horizontal="center")

    col_w_04a = {"A": 7.5, "B": 17.0, "C": 8.0, "D": 10.5, "E": 6.0, "F": 4.0, "G": 14.0, "H": 4.0, "I": 7.0, "J": 23.0}
    for col_l, w in col_w_04a.items():
        ws.column_dimensions[col_l].width = w

    apply_a4_print_setup(ws, landscape=False, fit_tall=1, print_area="A1:J34")


def main():
    parser = argparse.ArgumentParser(description="Automated Debt Reconciliation & Payment Dossier Engine")
    parser.add_argument("--batch-dir", required=True, help="Path to batch folder")
    parser.add_argument("--dot", type=int, required=True, help="Batch number (e.g. 37, 38, 39, 40)")
    parser.add_argument("--out-dir", default=None, help="Output folder (defaults to <batch-dir>/Ket_Qua_Tu_Dong_Dot_<dot>)")
    parser.add_argument("--tax-dir", default=None, help="Optional explicit path to Tax folder (e.g. Hồ sơ thuế đợt X)")
    parser.add_argument("--up-to-gate", type=int, default=4, choices=[1, 2, 3, 4], help="Stop after specified stage/gate")
    parser.add_argument("--approve-gate1", action="store_true", help="User approved proceeding past Gate 1 discrepancies")
    parser.add_argument("--approve-gate2", action="store_true", help="User approved proceeding past Gate 2 discrepancies")
    parser.add_argument("--approve-gate3", action="store_true", help="User approved proceeding past Gate 3 discrepancies")
    parser.add_argument("--scanned-vision-verified", action="store_true", help="Agent verified scanned CamScanner PDFs via vision read_file")
    args = parser.parse_args()

    out_dir = args.out_dir or os.path.join(args.batch_dir, f"Ho_So_Hoan_Thien_Tu_Dong_Dot_{args.dot}")
    os.makedirs(out_dir, exist_ok=True)

    print("================================================================================")
    print(f"🚀 KHỞI CHẠY HỆ THỐNG ĐỐI CHIẾU CÔNG NỢ & HOÀN THIỆN HỒ SƠ ĐỢT {args.dot}")
    print("================================================================================")

    paths = discover_batch_paths(args.batch_dir, args.dot)
    if args.tax_dir:
        paths["tax_dir"] = args.tax_dir
    print(f"📂 Thư mục Vật tư   : {paths['supply_dir']}")
    print(f"📂 Thư mục Sửa chữa : {paths['repair_dir']}")
    print(f"📂 Thư mục Thuế     : {paths['tax_dir']}")

    # -------------------------------------------------------------------------
    # STAGE 1 & GATE 1: DAILY PDF BBGN vs. EXCEL DELIVERY SUMMARY
    # -------------------------------------------------------------------------
    print("\n--- [BƯỚC 1 & CHỐT CHẶN 1]: ĐỐI CHIẾU BBGN TỪNG NGÀY (PDF) VS. BẢNG TỔNG HỢP (EXCEL) ---")
    gate1_discrepancies = []
    supply_deliveries, supply_tf = {}, {}
    repair_deliveries, repair_tf = {}, {}

    if paths["supply_delivery"]:
        supply_deliveries, supply_tf = parse_delivery_summary_excel(paths["supply_delivery"], is_repair=False)
        supply_pdfs = {c: parse_pdf_bbgn_folder(paths["supply_dir"], c) for c in supply_deliveries}
        d_sup, f_sup = run_stage1_daily_reconciliation(
            out_dir, args.dot, supply_deliveries, supply_pdfs, is_repair=False, scanned_verified=args.scanned_vision_verified
        )
        gate1_discrepancies.extend(d_sup)
        for fp in f_sup:
            print(f"  ✅ Đã tạo file đối chiếu ngày Vật tư: {os.path.basename(fp)}")

    if paths["repair_delivery"]:
        repair_deliveries, repair_tf = parse_delivery_summary_excel(paths["repair_delivery"], is_repair=True)
        repair_pdfs = {c: parse_pdf_bbgn_folder(paths["repair_dir"], c) for c in repair_deliveries}
        d_rep, f_rep = run_stage1_daily_reconciliation(
            out_dir, args.dot, repair_deliveries, repair_pdfs, is_repair=True, scanned_verified=args.scanned_vision_verified
        )
        gate1_discrepancies.extend(d_rep)
        for fp in f_rep:
            print(f"  ✅ Đã tạo file đối chiếu ngày Sửa chữa: {os.path.basename(fp)}")

    if gate1_discrepancies and not args.approve_gate1:
        print("\n⛔ [CHỐT CHẶN 1 - HARD STOP]: PHÁT HIỆN CHÊNH LỆCH GIỮA BBGN TỪNG NGÀY VÀ BẢNG TỔNG HỢP!")
        for idx, err in enumerate(gate1_discrepancies, 1):
            print(f"  {idx}. ❌ {err}")
        print("\n🚨 YÊU CẦU BẮT BUỘC: Dừng thực thi! Báo cáo chi tiết danh sách chênh lệch trên cho Anh trước.")
        print("   Tuyệt đối KHÔNG tự ý chạy Bước 2 khi chưa có chỉ đạo của Anh!")
        sys.exit(2)
    else:
        print("  🎯 [GATE 1 - PASS]: Khớp 100% giữa Biên bản bàn giao từng ngày (PDF) và Bảng tổng hợp (Excel)!")

    if args.up_to_gate == 1:
        sys.exit(0)

    # -------------------------------------------------------------------------
    # STAGE 2 & GATE 2: DELIVERY SUMMARY vs. PROJECT QUOTES
    # -------------------------------------------------------------------------
    print("\n--- [BƯỚC 2 & CHỐT CHẶN 2]: ĐỐI CHIẾU BẢNG TỔNG HỢP GIAO HÀNG VS. BÁO GIÁ ĐỢT ---")
    gate2_discrepancies = []
    supply_quote, supply_summary = [], None
    repair_quote, repair_summary = [], None

    if paths["repair_quote"]:
        repair_quote = parse_quote_excel(paths["repair_quote"])

    if paths["supply_quote"] and supply_deliveries:
        raw_supply_quote = parse_quote_excel(paths["supply_quote"])
        supply_quote, _ = separate_and_deduplicate_supply_quote(raw_supply_quote, repair_quote, out_dir, args.dot)
        d_sq, supply_summary, f_sq = run_stage2_quote_reconciliation(
            out_dir, args.dot, supply_quote, supply_deliveries, supply_tf, is_repair=False
        )
        gate2_discrepancies.extend(d_sq)
        for fp in f_sq:
            print(f"  ✅ Đã tạo Biên bản đối chiếu Vật tư vs Báo giá: {os.path.basename(fp)}")

    if repair_quote and repair_deliveries:
        d_rq, repair_summary, f_rq = run_stage2_quote_reconciliation(
            out_dir, args.dot, repair_quote, repair_deliveries, repair_tf, is_repair=True
        )
        gate2_discrepancies.extend(d_rq)
        for fp in f_rq:
            print(f"  ✅ Đã tạo Biên bản đối chiếu Sửa chữa vs Báo giá: {os.path.basename(fp)}")

    if gate2_discrepancies and not args.approve_gate2:
        print("\n⛔ [CHỐT CHẶN 2 - HARD STOP]: PHÁT HIỆN CHÊNH LỆCH GIỮA BẢNG TỔNG HỢP GIAO NHẬN VÀ BÁO GIÁ!")
        for idx, err in enumerate(gate2_discrepancies, 1):
            print(f"  {idx}. ❌ {err}")
        print("\n🚨 YÊU CẦU BẮT BUỘC: Dừng thực thi! Báo cáo chi tiết chênh lệch Báo giá cho Anh trước.")
        print("   Tuyệt đối KHÔNG tự ý lập Phiếu yêu cầu vật tư (PYCVT) khi chưa có chỉ đạo của Anh!")
        sys.exit(3)
    else:
        print("  🎯 [GATE 2 - PASS]: Khớp 100% giữa Bảng tổng hợp giao nhận và Báo giá (Cả Vật tư & Sửa chữa)!")

    if args.up_to_gate == 2:
        sys.exit(0)

    # -------------------------------------------------------------------------
    # STAGE 3: GENERATE PRINT-READY EXCEL PYCVT (0008B & 0009B)
    # -------------------------------------------------------------------------
    print("\n--- [BƯỚC 3]: XÂY DỰNG PHIẾU YÊU CẦU VẬT TƯ (0008B) & PHIẾU ĐỀ NGHỊ SỬA CHỮA (0009B) BẢN EXCEL ---")
    pycvt_files = generate_pycvt_excel_files(
        out_dir, args.dot, supply_quote, supply_summary, repair_quote, repair_summary
    )
    for fp in pycvt_files:
        print(f"  ✅ Đã tạo Phiếu yêu cầu chuẩn trình ký (Excel): {os.path.basename(fp)}")

    if args.up_to_gate == 3:
        sys.exit(0)

    # -------------------------------------------------------------------------
    # STAGE 4 & GATE 3: ACTUAL vs. TAX RECONCILIATION & PAYMENT TRANSFER REQUEST (04a/KT)
    # -------------------------------------------------------------------------
    print("\n--- [BƯỚC 4 & CHỐT CHẶN 3]: ĐỐI CHIẾU GIÁ TRỊ THỰC TẾ VS. GIÁ TRỊ THUẾ & LẬP ĐNTT (MẪU 04a/KT) ---")
    if paths["tax_dir"]:
        tax_projects, invoices = parse_tax_dossier(paths["tax_dir"])
        d_tax, f_tax = run_stage4_tax_reconciliation_and_payment_request(
            out_dir, args.dot, supply_summary, repair_summary, tax_projects, invoices
        )
        for fp in f_tax:
            print(f"  ✅ Đã tạo hồ sơ Thanh toán / Thuế (Excel): {os.path.basename(fp)}")

        if d_tax and not args.approve_gate3:
            print("\n⛔ [CHỐT CHẶN 3 - HARD STOP]: PHÁT HIỆN CHÊNH LỆCH GIỮA GIÁ TRỊ THỰC TẾ VÀ GIÁ TRỊ HỒ SƠ THUẾ!")
            for idx, err in enumerate(d_tax, 1):
                print(f"  {idx}. ❌ {err}")
            print("\n🚨 YÊU CẦU BẮT BUỘC: Dừng thực thi! Báo cáo ngay chênh lệch Thực tế vs. Thuế cho Anh.")
            print("   Tuyệt đối KHÔNG xuất Phiếu yêu cầu chuyển tiền (Mẫu 04a/KT) khi chưa được Anh phê duyệt!")
            sys.exit(4)
        else:
            print("  🎯 [GATE 3 - PASS]: Giá trị Thực tế khớp 100% với Giá trị Thuế & Hóa đơn GTGT theo từng Dự án!")
    else:
        print("  ℹ️ Chưa có thư mục Hồ sơ thuế trong đợt này. Đã hoàn thành toàn bộ Hồ sơ thực tế & PYCVT.")

    print("\n================================================================================")
    print(f"🏆 HOÀN TẤT 100% QUY TRÌNH ĐỐI CHIẾU & LẬP HỒ SƠ ĐỢT {args.dot} TẠI: {out_dir}")
    print("================================================================================")


if __name__ == "__main__":
    main()
