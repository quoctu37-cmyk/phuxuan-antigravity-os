#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_stock_guide_word.py
----------------------------
Xuất file Word (.docx) Cẩm nang Toàn tập: Phân tích Tài chính Chỉ số, Phân tích Kỹ thuật VSA,
Hệ thống Chấm điểm Lọc Cổ phiếu 100 điểm & Hướng dẫn Giao dịch Cơ sở - Phái sinh VN30F1M.
"""
import argparse
import os
import sys
import docx
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

sys.stdout.reconfigure(encoding="utf-8")

NAVY_HEX = "1F4E78"
SUB_HEX = "D9E1F2"
OK_HEX = "E2EFDA"
WARN_HEX = "FCE4D6"
ZEBRA_HEX = "F9FAFC"

COLOR_NAVY = RGBColor(0x1F, 0x4E, 0x78)
COLOR_GREEN = RGBColor(0x27, 0x4E, 0x13)
COLOR_RED = RGBColor(0x99, 0x00, 0x00)
COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def format_run(run, font_name="Times New Roman", size_pt=11, bold=False, italic=False, color=COLOR_BLACK):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def add_p(doc, text="", size_pt=11, bold=False, italic=False, color=COLOR_BLACK, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=4):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    if text:
        r = p.add_run(text)
        format_run(r, size_pt=size_pt, bold=bold, italic=italic, color=color)
    return p


def add_bullet(doc, prefix, body, size_pt=11, prefix_color=COLOR_NAVY):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.2
    r0 = p.add_run("• ")
    format_run(r0, size_pt=size_pt, bold=True, color=COLOR_NAVY)
    if prefix:
        r1 = p.add_run(prefix)
        format_run(r1, size_pt=size_pt, bold=True, color=prefix_color)
    if body:
        r2 = p.add_run(body)
        format_run(r2, size_pt=size_pt, bold=False, color=COLOR_BLACK)
    return p


def add_heading(doc, text, level=1):
    if level == 1:
        p = add_p(doc, text, size_pt=13, bold=True, color=COLOR_NAVY, space_before=10, space_after=4)
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="2" w:color="{NAVY_HEX}"/></w:pBdr>')
        pPr.append(pBdr)
    else:
        add_p(doc, text, size_pt=11.5, bold=True, color=COLOR_NAVY, space_before=7, space_after=3)


def add_callout(doc, title, lines, bg_hex=OK_HEX, border_hex="274E13"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=160)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:color="{border_hex}"/>'
        f'<w:left w:val="single" w:sz="18" w:color="{border_hex}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:color="{border_hex}"/>'
        f'<w:right w:val="single" w:sz="6" w:color="{border_hex}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    r_t = p.add_run(title)
    format_run(r_t, size_pt=11, bold=True, color=COLOR_NAVY)
    for ln in lines:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_before = Pt(1)
        p2.paragraph_format.space_after = Pt(2)
        p2.paragraph_format.line_spacing = 1.15
        r_l = p2.add_run(ln)
        format_run(r_l, size_pt=10.5, bold=False, color=COLOR_BLACK)
    add_p(doc, "", space_before=0, space_after=3)


def add_table(doc, headers, rows, col_widths_cm, alignments=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="8" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:color="{NAVY_HEX}"/>'
        f'<w:left w:val="single" w:sz="4" w:color="BFBFBF"/>'
        f'<w:right w:val="single" w:sz="4" w:color="BFBFBF"/>'
        f'<w:insideH w:val="single" w:sz="4" w:color="D9D9D9"/>'
        f'<w:insideV w:val="single" w:sz="4" w:color="D9D9D9"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

    # Header
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].width = Cm(col_widths_cm[i])
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(hdr_cells[i], NAVY_HEX)
        set_cell_margins(hdr_cells[i], top=80, bottom=80, left=90, right=90)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        format_run(r, size_pt=10, bold=True, color=COLOR_WHITE)

    # Rows
    for r_idx, row in enumerate(rows):
        cells = tbl.rows[r_idx + 1].cells
        bg = ZEBRA_HEX if r_idx % 2 == 1 else None
        for c_idx, val in enumerate(row):
            cells[c_idx].width = Cm(col_widths_cm[c_idx])
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cells[c_idx], top=65, bottom=65, left=90, right=90)
            if bg:
                set_cell_shading(cells[c_idx], bg)
            p = cells[c_idx].paragraphs[0]
            p.alignment = alignments[c_idx] if alignments else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            format_run(r, size_pt=10, bold=(c_idx == 0), color=COLOR_BLACK)

    add_p(doc, "", space_before=0, space_after=4)


def setup_doc():
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(1.8)
        sec.bottom_margin = Cm(1.8)
        sec.left_margin = Cm(1.8)
        sec.right_margin = Cm(1.5)
    return doc


def build_word_handbook(out_path):
    doc = setup_doc()

    # Title Banner
    add_p(doc, "BỘ KỸ NĂNG & CẨM NANG CHUYÊN GIA CHỨNG KHOÁN CƠ SỞ – PHÁI SINH", size_pt=15, bold=True, color=COLOR_NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2)
    add_p(doc, "Hệ thống Phân tích Tài chính Chỉ số, Phân tích Kỹ thuật VSA, Tool Lọc Cổ phiếu 100 điểm & Hướng dẫn Giao dịch T+2.5", size_pt=11, italic=True, color=COLOR_BLACK, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8)

    add_callout(
        doc,
        "KIẾN TRÚC TƯ DUY ĐẦU TƯ TOÀN DIỆN (FA + TA + QUẢN TRỊ RỦI RO)",
        [
            "1. Phân tích Tài chính (FA): Trả lời câu hỏi 'Mua cổ phiếu nào, chất lượng BCTC có thật không và Giá mục tiêu bao nhiêu?'",
            "2. Phân tích Kỹ thuật & VSA (TA): Trả lời câu hỏi 'Mua tại mức giá nào, khi nào dòng tiền lớn vào và khi nào thoát ra?'",
            "3. Giao dịch Phái sinh VN30F1M: Giao dịch thuận xu hướng trong phiên theo Pivot/EMA20 và Short Hedging bảo vệ danh mục cơ sở.",
            "4. Kỷ luật Vốn: Rủi ro tối đa 1.5% NAV/lệnh; Cắt lỗ cứng <= -7%; R:R tối thiểu >= 2.0; Đi vốn Kim tự tháp 30% - 50% - 20%.",
        ],
    )

    # PHẦN I
    add_heading(doc, "PHẦN I. HỆ THỐNG PHÂN TÍCH TÀI CHÍNH CHỈ SỐ & ĐỊNH GIÁ CỔ PHIẾU (45 ĐIỂM)", 1)
    add_p(doc, "Bộ công cụ đánh giá sức khỏe tài chính doanh nghiệp qua 5 trụ cột: Khả năng sinh lời (ROE/ROA/ROIC), Tăng trưởng cốt lõi (EPS/Doanh thu YoY), Chất lượng dòng tiền (OCF/LNST), Sức khỏe bảng cân đối (Nợ ròng/VCSH hoặc NPL đối với Ngân hàng) và Định giá đa phương pháp.")

    add_table(
        doc,
        ["Nhóm Ngành", "Chỉ Số Đặc Thù Quyết Định", "Phương Pháp Định Giá Chính", "Ngưỡng Hấp Dẫn"],
        [
            ["Ngân hàng", "NIM >= 3.5%, CASA >= 20%, NPL < 2.0%, Bao phủ LLR >= 80%", "Justified P/B (gắn ROE) + P/E", "P/B < 1.4x với ROE >= 18%"],
            ["Chứng khoán", "Dư nợ Margin/VCSH, Danh mục tự doanh FVTPL, Thanh khoản HOSE", "P/B theo chu kỳ thanh khoản", "P/B vùng 1.1x - 1.5x"],
            ["BĐS Dân dụng & KCN", "Người mua trả tiền trước, Quỹ đất sạch pháp lý, Đòn bẩy thấp", "RNAV + P/B + EV/EBITDA", "Chiết khấu >= 25% vs RNAV"],
            ["Thép & Vật liệu XD", "Chu kỳ giá HRC, Hàng tồn kho giá rẻ, Mở rộng công suất", "P/B đáy chu kỳ & Forward P/E", "Forward P/E < 12x, PEG < 1.0"],
            ["Bán lẻ & Công nghệ", "SSSG, Tốc độ mở chuỗi, Backlog ký mới nước ngoài (FPT/CTR)", "Forward P/E + PEG + SOTP", "PEG < 1.2, ROE >= 20%"],
            ["Xây dựng & Năng lượng", "Backlog hợp đồng trúng thầu, Giá thuê giàn/Hiệu suất nhà máy", "EV/EBITDA + Forward P/E", "Upside >= 15% - 20%"],
        ],
        [3.6, 6.2, 4.4, 3.5],
    )

    # PHẦN II
    add_heading(doc, "PHẦN II. PHÂN TÍCH KỸ THUẬT ĐA KHUNG & HÀNH VI GIÁ – KHỐI LƯỢNG (35Đ TA + 20Đ RS)", 1)
    add_bullet(doc, "Cấu trúc Xu hướng Stage 2 (12đ): ", "Cổ phiếu mạnh bắt buộc thỏa mãn Giá > EMA10 >= MA20 > MA50 > MA200. Tuyệt đối tránh cổ phiếu nằm dưới MA200 đang dốc xuống.")
    add_bullet(doc, "Động lượng & Cường độ (11đ): ", "Vùng mua vàng RSI(14) từ 52 đến 68; MACD cắt lên Signal và nằm trên trục 0; ADX(14) >= 20 xác nhận có xu hướng rõ ràng.")
    add_bullet(doc, "Tín hiệu VSA / Wyckoff (12đ): ", "Tìm điểm Test cung cạn Volume (< 65% MA20 Vol) ở nhịp siết nền VCP cuối cùng, mua gia tăng tại Pocket Pivot (Vol > 130% MA20) và hoàn tất khi Breakout (Vol >= 150% MA20).")
    add_bullet(doc, "Sức mạnh Tương đối RS & Ngành (20đ): ", "Ưu tiên cổ phiếu có RS Rating >= 80 (Top 20% khỏe nhất thị trường) thuộc nhóm ngành dẫn dắt sóng.")

    # PHẦN III
    add_heading(doc, "PHẦN III. HƯỚNG DẪN MUA – BÁN & ĐI VỐN KIM TỰ THÁP T+2.5 (30% – 50% – 20%)", 1)
    add_table(
        doc,
        ["Xếp Hạng", "Tổng Điểm", "Điều Kiện Bắt Buộc", "Hướng Dẫn Hành Động & Đi Vốn"],
        [
            ["HẠNG S", ">= 85 điểm", "FA >= 36đ, TA >= 28đ, R:R >= 2.0", "MUA MẠNH (20-25% NAV): Chia 3 bước 30% Thăm dò -> 50% Pocket Pivot -> 20% Breakout."],
            ["HẠNG A", "75 - 84 điểm", "Giá > MA50, Upside >= 10%, R:R >= 1.8", "MUA TÍCH LŨY (15-20% NAV): Canh nhịp chỉnh Pullback về EMA10/MA20 cạn Vol để giải ngân."],
            ["HẠNG B", "65 - 74 điểm", "FA khá nhưng TA đang tích lũy/quá mua", "THEO DÕI / NẮM GIỮ: Không mua đuổi; chờ giá chiết khấu về hỗ trợ để đủ R:R >= 2.0."],
            ["HẠNG C", "< 65 điểm", "FA suy giảm hoặc gãy MA50", "ĐỨNG NGOÀI / BÁN CƠ CẤU: Bảo toàn vốn, chuyển sang cổ phiếu Hạng S/A."],
        ],
        [2.6, 2.6, 4.8, 7.7],
        [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    add_callout(
        doc,
        "QUY TẮC VÀNG CẮT LỖ & CHỐT LỜI BẢO VỆ LỢI NHUẬN",
        [
            "• Công thức Khối lượng Mua Chuẩn: Q = FLOOR(MIN((NAV * 1.5%) / (Giá Mua - SL), (NAV * 25%) / Giá Mua), 100).",
            "• Điểm Cắt lỗ (SL): MAX(Giá Mua * 93%, Hỗ trợ Nền - 1.5 * ATR14). Đóng cửa gãy SL -> Bán dứt khoát không trung bình giá xuống.",
            "• Chốt lời TP1 (40-50% hàng): Tại mức +12%..15% hoặc R:R = 2.0, đồng thời kéo SL phần còn lại về Giá Vốn (lệnh bất bại).",
            "• Chốt lời TP2 & Gồng lãi (Trailing Stop): Chốt tiếp 30% tại Giá Hợp Lý FA (TP2), giữ 20-30% cuối trượt theo MA20.",
        ],
        bg_hex=WARN_HEX,
        border_hex="B45F06",
    )

    # PHẦN IV
    add_heading(doc, "PHẦN IV. CHIẾN LƯỢC PHÁI SINH VN30F1M & HEDGING DANH MỤC CƠ SỞ", 1)
    add_bullet(doc, "1. Đọc Basis & Open Interest đầu phiên: ", "Basis = VN30F1M - VN30. Nếu Basis > +7 điểm -> Cấm đuổi Long; nếu Basis < -6 điểm -> Thận trọng Short Squeeze.")
    add_bullet(doc, "2. Giao dịch theo Pivot Points & EMA20(M15): ", "Giữ trên trục P = (H+L+C)/3 và EMA20(M15) -> Ưu tiên Long khi test lại P/EMA20, mục tiêu R1/R2. Gãy dưới P -> Ưu tiên Short mục tiêu S1/S2.")
    add_bullet(doc, "3. Quản trị Ký quỹ Phái sinh: ", "Giữ 35 - 40 triệu đồng vốn thực cho 01 HĐ mở (chỉ dùng tối đa 60% sức mua), đặt sẵn Stop-Loss tự động 3.5 - 4.5 điểm; thua 2 lệnh liên tiếp -> Nghỉ phiên đó.")
    add_bullet(doc, "4. Công thức Short Hedging Danh mục Cơ sở: ", "Số HĐ Short = ROUND((Giá trị Danh mục Cơ sở * Beta * %Phòng vệ) / (VN30F1M * 100.000), 0).")

    abs_out = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(abs_out), exist_ok=True)
    doc.save(abs_out)
    print(f"[OK] Đã xuất Cẩm nang Word Chứng khoán Cơ sở & Phái sinh tại: {abs_out}")


def main():
    parser = argparse.ArgumentParser(description="Xuất Cẩm nang Word Chứng khoán Cơ sở & Phái sinh.")
    parser.add_argument(
        "--out",
        default="CAM_NANG_PHAN_TICH_CHUNG_KHOAN_CO_SO_VA_PHAI_SINH_TOAN_TAP.docx",
        help="Đường dẫn file Word đầu ra",
    )
    args = parser.parse_args()
    build_word_handbook(args.out)


if __name__ == "__main__":
    main()
