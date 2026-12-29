#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_word_reports.py
------------------------
Xuất 02 file Word (.docx) trình bày chuẩn văn bản điều hành doanh nghiệp (Times New Roman,
bảng biểu kẻ khung màu Navy chuyên nghiệp, định dạng rõ ràng, dễ in ấn trình ký):
  1. PXHT_BAO_CAO_NGHIEN_CUU_PHAN_TICH_2_VAN_BAN_QUY_DINH_2026.docx
  2. PXHT_BO_CAM_NANG_CFO_KE_TOAN_TRUONG_TAI_CHINH_THANH_TOAN_QUYET_TOAN.docx
Lưu đồng thời tại:
  - 09. TÀI CHÍNH\
  - 09. TÀI CHÍNH\Văn bản công ty\
"""
import os
import shutil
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
WARN_HEX = "FCE4D6"
OK_HEX = "E2EFDA"
ZEBRA_HEX = "F9FAFC"

COLOR_NAVY = RGBColor(0x1F, 0x4E, 0x78)
COLOR_RED = RGBColor(0xC0, 0x00, 0x00)
COLOR_GREEN = RGBColor(0x27, 0x4E, 0x13)
COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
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


def add_styled_paragraph(doc, text="", size_pt=11.5, bold=False, italic=False, color=COLOR_BLACK, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=4, first_line_indent=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(first_line_indent)
    if text:
        r = p.add_run(text)
        format_run(r, size_pt=size_pt, bold=bold, italic=italic, color=color)
    return p


def add_bullet_item(doc, bold_prefix, text_body, size_pt=11.5, prefix_color=COLOR_BLACK):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.2
    r_bul = p.add_run("• ")
    format_run(r_bul, size_pt=size_pt, bold=True, color=COLOR_NAVY)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        format_run(r_pre, size_pt=size_pt, bold=True, color=prefix_color)
    if text_body:
        r_body = p.add_run(text_body)
        format_run(r_body, size_pt=size_pt, bold=False, color=COLOR_BLACK)
    return p


def add_section_heading(doc, text, level=1):
    if level == 1:
        p = add_styled_paragraph(doc, text, size_pt=13, bold=True, color=COLOR_NAVY, space_before=10, space_after=5)
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="4" w:color="{NAVY_HEX}"/></w:pBdr>')
        pPr.append(pBdr)
        return p
    elif level == 2:
        return add_styled_paragraph(doc, text, size_pt=12, bold=True, color=COLOR_NAVY, space_before=8, space_after=4)
    else:
        return add_styled_paragraph(doc, text, size_pt=11.5, bold=True, color=COLOR_BLACK, space_before=6, space_after=3)


def add_styled_table(doc, headers, rows, col_aligns=None, highlight_last_row=False):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    hdr_cells = table.rows[0].cells
    for idx, h_text in enumerate(headers):
        cell = hdr_cells[idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=110, bottom=110, left=120, right=120)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h_text)
        format_run(r, size_pt=10, bold=True, color=COLOR_WHITE)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        is_last = highlight_last_row and (r_idx == len(rows) - 1)
        is_sub_bold = str(row_data[0]).startswith("Cộng") or str(row_data[0]).startswith("TỔNG") or str(row_data[0]).startswith("1.") or str(row_data[0]).startswith("2.") and highlight_last_row
        for c_idx, val in enumerate(row_data):
            cell = row_cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=80, bottom=80, left=110, right=110)
            if is_last:
                set_cell_shading(cell, SUB_HEX)
            elif r_idx % 2 == 1:
                set_cell_shading(cell, ZEBRA_HEX)

            p = cell.paragraphs[0]
            align = WD_ALIGN_PARAGRAPH.LEFT
            if col_aligns and c_idx < len(col_aligns):
                align = col_aligns[c_idx]
            p.alignment = align
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(str(val))
            format_run(r, size_pt=10, bold=(is_last or is_sub_bold), color=COLOR_NAVY if is_last else COLOR_BLACK)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def setup_page(doc, landscape=False):
    section = doc.sections[0]
    if landscape:
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
        section.top_margin = Cm(1.8)
        section.bottom_margin = Cm(1.8)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(1.8)
    else:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.8)


def add_official_header_block(doc, doc_title, doc_subtitle):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = tbl.rows[0].cells
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r0a = p0.add_run("CÔNG TY CỔ PHẦN PHÁT TRIỂN\nHẠ TẦNG PHÚ XUÂN (PXHT)\n")
    format_run(r0a, size_pt=10.5, bold=True, color=COLOR_NAVY)
    r0b = p0.add_run("BAN ĐIỀU HÀNH / PHÒNG TÀI CHÍNH KẾ TOÁN")
    format_run(r0b, size_pt=10, bold=True, color=COLOR_BLACK)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1a = p1.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\n")
    format_run(r1a, size_pt=10.5, bold=True, color=COLOR_BLACK)
    r1b = p1.add_run("Độc lập – Tự do – Hạnh phúc\n")
    format_run(r1b, size_pt=10.5, bold=True, color=COLOR_BLACK)
    r1c = p1.add_run("Ngày 06 tháng 11 năm 2026")
    format_run(r1c, size_pt=10, italic=True, color=COLOR_BLACK)

    add_styled_paragraph(doc, doc_title, size_pt=14, bold=True, color=COLOR_NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12, space_after=4)
    add_styled_paragraph(doc, doc_subtitle, size_pt=11, italic=True, color=COLOR_BLACK, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=10)


def build_doc_1_phan_tich_2_van_ban(out_path):
    doc = Document()
    setup_page(doc, landscape=False)
    add_official_header_block(
        doc,
        "BÁO CÁO NGHIÊN CỨU & PHÂN TÍCH CHUYÊN SÂU\n02 VĂN BẢN QUY ĐỊNH NỘI BỘ MỚI BAN HÀNH CỦA CÔNG TY (PXHT – 2026)",
        "(Góc nhìn Giám đốc Tài chính – CFO & Kế toán Trưởng Đơn vị Phụ thuộc đi Tạm ứng và Quyết toán với Tập đoàn)",
    )

    # MỤC I
    add_section_heading(doc, "I. TỔNG QUAN 02 BỘ VĂN BẢN QUY ĐỊNH NỘI BỘ ĐÃ BAN HÀNH", level=1)
    add_styled_paragraph(
        doc,
        "Công ty Cổ phần Phát triển Hạ tầng Phú Xuân (PXHT / PXI) đã ban hành 02 bộ Tờ trình, Quyết định và Quy định nội bộ (kèm Phụ lục 01, 02, 03) quy định cơ chế quản lý, mua sắm vật tư tiêu hao, sửa chữa thường xuyên và trung tu máy móc thiết bị thi công tại Dự án Nhà máy Điện gió (NMĐG) tại Lào:",
    )

    headers_ov = ["Tiêu chí đối chiếu", "Văn bản 1: Thiết bị Khoan đá nổ mìn (13 trang)", "Văn bản 2: Thiết bị Hạ tầng kỹ thuật – HTKT (11 trang)"]
    rows_ov = [
        ["Tên hồ sơ gốc", "PXHT-TTr phe duyet vat tu tieu hao thiet bi khoan da no min.pdf", "PXHT-TTr phe duyet vat tu tieu hao thiet bi thi cong HTKT.pdf"],
        ["Phạm vi áp dụng", "Máy móc, thiết bị thi công công tác khoan đá nổ mìn (mỏ đá vôi & mỏ đá granite) – Dự án NMĐG tại Lào", "Máy móc, thiết bị thi công hạng mục Hạ tầng kỹ thuật (HTKT) – Dự án NMĐG tại Lào"],
        ["Các Phòng trình ký", "P.KHKT, P.KTXD (Lê Minh), P.Vật tư (Nguyễn Tấn Lập), P.TCKT (Nhâm Thu Lê)", "P.KHKT, P.KTXD (Lê Minh), P.Vật tư (Nguyễn Tấn Lập), P.TCKT (Nhâm Thu Lê)"],
        ["Ban Lãnh đạo phê duyệt", "PTGĐ Thường trực Lê Bảo Trung; Phó CT HĐQT Đoàn Danh Hưng; CT HĐQT Hoàng Thế Thạch ký QĐ", "PTGĐ Thường trực Lê Bảo Trung; Phó CT HĐQT Đoàn Danh Hưng; CT HĐQT Hoàng Thế Thạch ký QĐ"],
        ["Số lượng thiết bị (PXHT)", "10 máy khoan đá (05 máy mỏ đá vôi + 05 máy mỏ đá granite). Ngoài ra bảng trang 5 có 16 máy của PXC", "17 chủng loại = 401 đầu máy/xe (88 máy đào 300-490, 143 xe Howo, 44 máy lu, 36 xe bồn, 28 máy ủi...)"],
        ["Định mức giờ HĐ/năm", "2.800 giờ / năm / máy (~233,33 giờ/tháng)", "3.200 giờ / năm / thiết bị (~266,67 giờ/tháng)"],
        ["Hạn mức Năm (PXHT)", "7.045.500.000 đồng/năm (Nếu tính cả PXC 13.408.500.000 đ là 20.454.000.000 đ/năm)", "34.287.360.000 đồng/năm"],
        ["Hạn mức Quý (1/4 năm)", "1.761.375.000 đồng/quý", "8.571.840.000 đồng/quý"],
        ["Hạn mức Tháng (1/12 năm)", "587.125.000 đồng/tháng", "2.857.280.000 đồng/tháng"],
        ["Tạm ứng 50% đầu tháng", "293.562.500 đồng/tháng", "1.428.640.000 đồng/tháng"],
        ["Trần Ban ĐH duyệt (75%)", "440.343.750 đồng/tháng", "2.142.960.000 đồng/tháng"],
        ["Dự phòng trình BLĐ (25%)", "146.781.250 đồng/tháng", "714.320.000 đồng/tháng"],
    ]
    add_styled_table(doc, headers_ov, rows_ov, [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT], highlight_last_row=False)

    # MỤC II
    add_section_heading(doc, "II. CƠ CHẾ PHÂN CẤP THẨM QUYỀN, TẠM ỨNG, THANH TOÁN & QUYẾT TOÁN CỐT LÕI", level=1)
    add_bullet_item(doc, "1. Lập kế hoạch & Đề nghị tạm ứng (Điều 3.1): ", "Hàng quý, Ban Điều hành Tổng thầu căn cứ khối lượng thi công, số lượng máy móc thiết bị được giao quản lý và định mức chi phí để lập kế hoạch nhu cầu kinh phí và dự trù chi phí tạm ứng thực hiện theo phân cấp.")
    add_bullet_item(doc, "2. Tầng 1 – Kinh phí Công ty phân bổ (Tạm ứng) hàng tháng (50% – Điều 3.3): ", "Hàng tháng, Công ty thực hiện phân bổ 50% giá trị kinh phí được phân bổ cho Ban Điều hành Tổng thầu để tổ chức thực hiện và chủ động thanh toán cho nhà cung cấp (tương đương 1.722.202.500 đ/tháng cho cả 2 hạng mục của PXHT).")
    add_bullet_item(doc, "3. Tầng 2 – Thẩm quyền phê duyệt của Ban Điều hành Tổng thầu (≤ 75% – Điều 3.2): ", "Ban Điều hành Tổng thầu được phân cấp quyết định tổ chức mua sắm và phê duyệt hồ sơ thanh toán đối với các khoản chi không vượt quá 75% giá trị kinh phí được phân bổ hàng tháng (tương đương 2.583.303.750 đ/tháng).")
    add_bullet_item(doc, "4. Tầng 3 – Thẩm quyền phê duyệt của Ban Lãnh đạo Công ty (> 75% – Điều 3.2): ", "Đối với tổng các khoản chi vượt quá 75% giá trị kinh phí được phân bổ hàng tháng (chạm vào 25% còn lại = 861.101.250 đ/tháng), Ban Điều hành Tổng thầu bắt buộc lập hồ sơ thanh toán gửi trình Ban Lãnh đạo Công ty xem xét, phê duyệt trước khi thanh toán.")
    add_bullet_item(doc, "5. Ngưỡng tách riêng Sửa chữa lớn / Đại tu thiết bị (Ghi chú 2 Phụ lục 01): ", "Thiết bị được đưa vào diện đại tu, sửa chữa lớn (lập tờ trình/dự toán riêng, không trừ vào hạn mức thường xuyên 75%) khi thuộc 1 trong 2 trường hợp: (a) Thời gian hoạt động đạt 4.000 giờ; HOẶC (b) Giá trị sửa chữa trên một lần hư hỏng / một hạng mục hư hỏng đạt từ 150.000.000 đồng trở lên.")
    add_bullet_item(doc, "6. Chốt kiểm soát Kho & Thu hồi vật tư cũ (Phụ lục 01 & 02): ", "Mọi Phiếu nhập kho, xuất kho bắt buộc có xác nhận của đủ 03 bộ phận (Kế toán, Vật tư, Thủ kho – Tổng thầu). Khi xuất kho thay thế bắt buộc thu hồi vật tư/phụ tùng cũ để kiểm kê hàng tháng và thanh lý.")
    add_bullet_item(doc, "7. Quyết toán định kỳ 01 quý/lần (Điều 3.3 & Bước 10 Phụ lục 01–02): ", "Phòng Kế toán (C) chủ trì cùng Ban ĐH Tổng thầu tổng hợp hồ sơ quyết toán định kỳ 01 quý/lần trình Ban Lãnh đạo Công ty phê duyệt. Kết quả quyết toán là căn cứ bắt buộc để đánh giá hiệu quả sử dụng kinh phí và xem xét phân bổ kinh phí cho các kỳ tiếp theo.")

    # MỤC III
    add_section_heading(doc, "III. 06 PHÁT HIỆN CHUYÊN SÂU ('ĐIỂM ẨN' & RỦI RO) VÀ ĐỐI SÁCH THAM MƯU CHO ANH", level=1)

    add_section_heading(doc, "1. Phát hiện 1 (Rất quan trọng): Đơn giá Phụ lục 03 Khoan đá nổ mìn (7,0455 tỷ) đã bị cắt giảm ~26% so với Định mức Kỹ thuật gốc ở Trang 5", level=2)
    add_styled_paragraph(
        doc,
        "Khi kiểm toán chéo bảng tính gốc tại Trang 5 (Bảng chi phí vật tư tiêu hao, SCTX và trung tu cho máy móc thiết bị khoan phá đá) với Phụ lục 03 (Trang 13) của văn bản Khoan đá nổ mìn, em phát hiện đơn giá đưa vào Phụ lục 03 chỉ bằng ~73,2% – 74,3% chi phí kỹ thuật gốc:",
    )
    headers_p1 = [
        "Chủng loại máy & Khu vực mỏ", "Chi phí (Tiêu hao+SC)/giờ gốc (Trang 5)",
        "Đơn giá duyệt Phụ lục 03 (đ/giờ)", "Chi phí (Tiêu hao+SC)/md gốc (Trang 5)",
        "Đơn giá duyệt Phụ lục 03 (đ/md)", "Tỷ lệ Duyệt / Gốc"
    ]
    rows_p1 = [
        ["1. Furukawa – Mỏ đá vôi (400 md/ca)", "364.342", "270.000", "7.287", "5.400", "74,11% (Cắt 25,89%)"],
        ["2. Zega – Mỏ đá vôi (200 md/ca)", "183.556", "135.000", "7.422", "5.400", "73,55% (Cắt 26,45%)"],
        ["3. Furukawa – Đá granite (300 md/ca)", "656.434", "487.500", "17.505", "13.000", "74,26% (Cắt 25,74%)"],
        ["4. Zega – Đá granite (150 md/ca)", "332.996", "243.750", "17.760", "13.000", "73,20% (Cắt 26,80%)"],
    ]
    add_styled_table(
        doc, headers_p1, rows_p1,
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER],
    )
    add_bullet_item(
        doc, "Đối sách CFO tham mưu cho anh: ",
        "Vì hạn mức Phụ lục 03 (7.045.500.000 đ/năm) đã bị chiết giảm ~26% ngay từ khâu xây dựng đơn giá, nên ngưỡng 75% tự duyệt của Ban ĐH thực chất chỉ đáp ứng ~55,5% nhu cầu kỹ thuật gốc trên Trang 5. Khi thi công khoan đá (đặc biệt là đá granite cứng) chạm mốc 65%–75% hạn mức tháng, anh dùng ngay số liệu cột '(Tiêu hao+SC)/md khoan' trên Trang 5 (7.287 đ/md đá vôi và 17.505 đ/md đá granite) làm căn cứ kỹ thuật trình BLĐ Công ty phê duyệt giải ngân nốt 25% còn lại!",
        prefix_color=COLOR_RED,
    )

    add_section_heading(doc, "2. Phát hiện 2: Điểm 'vênh' câu chữ giữa Điều 3.2 (75%) và Điều 3.3 (50%) về quy trình trình duyệt", level=2)
    add_bullet_item(doc, "Vấn đề trong văn bản: ", "Điều 3.2 và Phụ lục 02 (Mục 1) giao quyền cho Ban ĐH Tổng thầu phê duyệt hồ sơ thanh toán tối đa ≤ 75% kinh phí tháng (chỉ phần > 75% mới trình BLĐ Công ty phê duyệt trước khi chi). Nhưng Điều 3.3 lại viết Công ty phân bổ 50% hàng tháng cho Ban ĐH, còn 'phạm vi còn lại Ban ĐH lập hồ sơ đề nghị thanh toán trình BLĐ Công ty xem xét, phê duyệt'.")
    add_bullet_item(doc, "Đối sách Kế toán trưởng: ", "Đối với tầng chi phí từ > 50% đến ≤ 75% (tức 25% nằm giữa), khi gửi hồ sơ về Công ty lấy tiền, cần ghi rõ: 'Hồ sơ thuộc thẩm quyền 75% đã được Ban ĐH Tổng thầu phê duyệt theo Điều 3.2 – Đề nghị Phòng TCKT giải ngân bổ sung phần vượt trên 50% tạm ứng đầu kỳ', tránh bị đẩy sang quy trình xin chủ trương BLĐ của phần 25% cuối (> 75%).", prefix_color=COLOR_RED)

    add_section_heading(doc, "3. Phát hiện 3: Dòng STT 17 (Cẩu 25/50T) trên Phụ lục 03 Văn bản HTKT bị để trống Số lượng thiết bị", level=2)
    add_bullet_item(doc, "Vấn đề trong văn bản: ", "Trên Trang 11 của văn bản HTKT, dòng '17. Cẩu 25/50T' có đơn giá 36.000 đ/giờ và 3.200 giờ/năm, nhưng cột Số lượng thiết bị bị bỏ trống làm Chi phí/năm = 0 đồng.")
    add_bullet_item(doc, "Đối sách: ", "Rà soát ngay danh mục thiết bị tại công trường Lào; nếu có Cẩu 25T/50T thuộc PXHT quản lý thì đưa ngay vào Bảng kế hoạch Quý theo đơn giá 36.000 đ/giờ × 3.200 giờ = 115.200.000 đ/xe/năm để có hạn mức thanh toán khi cẩu phát sinh sửa chữa.", prefix_color=COLOR_NAVY)

    add_section_heading(doc, "4. Phát hiện 4: Định mức Săm lốp + Mỡ + Sửa chữa của Xe Howo (143 xe) rất mỏng (6,4 triệu đ/xe/tháng)", level=2)
    add_bullet_item(doc, "Vấn đề thực tế: ", "143 xe Howo 3–4 chân được duyệt 10.982.400.000 đ/năm (= 915.200.000 đ/tháng), tức bình quân chỉ 6.400.000 đ/xe/tháng nhưng phải gánh cả mỡ, săm lốp và phụ tùng sửa chữa. Một xe Howo chỉ cần thay 02 quả lốp trong tháng (~12–14 triệu đ) là vượt gấp đôi định mức tháng của cá nhân xe đó.")
    add_bullet_item(doc, "Đối sách: ", "Khi lập báo cáo quyết toán với Công ty, Kế toán trưởng bắt buộc bảo vệ nguyên tắc 'Kiểm soát hạn mức theo Tổng Đội xe (915,2 triệu/tháng) và Tổng Hạng mục HTKT (2,857 tỷ/tháng)', điều hòa giữa các xe chưa thay lốp và xe đến kỳ thay lốp, tuyệt đối không để cắt chi phí theo từng đầu xe riêng lẻ.", prefix_color=COLOR_NAVY)

    add_section_heading(doc, "5. Phát hiện 5: Phòng Kế toán giữ vai trò Chủ trì (C) tại Bước 8, Bước 10 và Bước 11", level=2)
    add_bullet_item(doc, "Căn cứ Phụ lục 01 & 02: ", "Khác với các bước mua hàng do Ban ĐH Tổng thầu chủ trì (C), ở Bước 8 (Kiểm tra định kỳ hàng tháng/quý), Bước 10 (Quyết toán chi phí định kỳ 01 quý/lần) và Bước 11 (Thanh lý vật tư thu hồi), Phòng Kế toán được giao vai trò Chịu trách nhiệm chính (C).")
    add_bullet_item(doc, "Đối sách: ", "Thiết lập lịch chốt kiểm kê kho vật tư, kiểm kê phụ tùng cũ thu hồi và đo dầu tồn vào đúng ngày 25 hàng tháng để ngày 01–05 đầu Quý mới có sẵn bộ hồ sơ Quyết toán Quý trình BLĐ Công ty, mở khóa ngay nguồn tạm ứng 50% của kỳ tiếp theo.", prefix_color=COLOR_NAVY)

    add_section_heading(doc, "6. Phát hiện 6: Bảo vệ các Đơn hàng Mua sắm Vật tư Tiêu hao Theo Lô (≥ 150 triệu đồng)", level=2)
    add_bullet_item(doc, "Rủi ro bị hiểu nhầm là Đại tu: ", "Ngưỡng Đại tu tại Phụ lục 01 là ≥ 150.000.000 đồng cho 01 lần hư hỏng / 01 hạng mục hư hỏng. Nếu mua 1 lô săm lốp, răng gầu, mũi khoan cho 20–35 đầu máy với hóa đơn 400–700 triệu đồng mà không tách bảng kê đầu máy sẽ dễ bị quy nhầm vào ngưỡng ≥ 150 triệu đồng.")
    add_bullet_item(doc, "Đối sách: ", "Mọi đơn hàng mua theo lô bắt buộc đính kèm 'Bảng phân bổ vật tư cho N đầu máy' (chứng minh chi phí bình quân mỗi đầu máy chỉ 15–35 triệu đồng < 150 triệu đồng) để giữ nguyên quyền tự phê duyệt trong trần 75% của Ban ĐH Tổng thầu.", prefix_color=COLOR_GREEN)

    # MỤC IV: BẢNG TỔNG HỢP PHỤ LỤC 03 ĐẦY ĐỦ
    add_section_heading(doc, "IV. BẢNG TỔNG HỢP CHI TIẾT ĐỊNH MỨC & PHÂN CẤP HẠN MỨC THEO PHỤ LỤC 03", level=1)
    headers_pl = [
        "TT", "Chủng loại máy và thiết bị (Công ty PXHT)", "Đơn giá (đ/giờ)", "SL TB", "Giờ/năm",
        "Hạn mức Năm (VNĐ)", "Hạn mức Tháng (100%)", "Tạm ứng 50%/Tháng", "Trần Ban ĐH (75%)"
    ]
    rows_pl = [
        ["I", "THIẾT BỊ KHOAN ĐÁ NỔ MÌN (PXHT)", "", "10", "2.800", "7.045.500.000", "587.125.000", "293.562.500", "440.343.750"],
        ["1.1", "Máy khoan đá Furukawa (Mỏ đá vôi - 5.400 đ/md)", "270.000", "1", "2.800", "756.000.000", "63.000.000", "31.500.000", "47.250.000"],
        ["1.2", "Máy khoan đá Zega (Mỏ đá vôi - 5.400 đ/md)", "135.000", "4", "2.800", "1.512.000.000", "126.000.000", "63.000.000", "94.500.000"],
        ["2.1", "Máy khoan đá Furukawa (Đá granite - 13.000 đ/md)", "487.500", "2", "2.800", "2.730.000.000", "227.500.000", "113.750.000", "170.625.000"],
        ["2.2", "Máy khoan đá Zega (Đá granite - 13.000 đ/md)", "243.750", "3", "2.800", "2.047.500.000", "170.625.000", "85.312.500", "127.968.750"],
        ["II", "THIẾT BỊ THI CÔNG HẠ TẦNG KỸ THUẬT (PXHT)", "", "401", "3.200", "34.287.360.000", "2.857.280.000", "1.428.640.000", "2.142.960.000"],
        ["1.1", "Máy đào 300-490", "36.000", "88", "3.200", "10.137.600.000", "844.800.000", "422.400.000", "633.600.000"],
        ["1.2", "Máy đào 200", "18.000", "4", "3.200", "230.400.000", "19.200.000", "9.600.000", "14.400.000"],
        ["1.3", "Máy đào bánh lốp, xúc nhỏ", "15.000", "10", "3.200", "480.000.000", "40.000.000", "20.000.000", "30.000.000"],
        ["2", "Xúc lật", "18.000", "8", "3.200", "460.800.000", "38.400.000", "19.200.000", "28.800.000"],
        ["3", "Máy ủi các loại", "30.000", "28", "3.200", "2.688.000.000", "224.000.000", "112.000.000", "168.000.000"],
        ["4", "Máy lu các loại", "24.000", "44", "3.200", "3.379.200.000", "281.600.000", "140.800.000", "211.200.000"],
        ["5", "Xe Howo 3 chân/4 chân", "24.000", "143", "3.200", "10.982.400.000", "915.200.000", "457.600.000", "686.400.000"],
        ["6", "Xe bơm bê tông", "72.000", "1", "3.200", "230.400.000", "19.200.000", "9.600.000", "14.400.000"],
        ["7", "Xe bồn bê tông", "24.000", "36", "3.200", "2.764.800.000", "230.400.000", "115.200.000", "172.800.000"],
        ["8", "Xe tưới nước + hút bụi", "16.800", "4", "3.200", "215.040.000", "17.920.000", "8.960.000", "13.440.000"],
        ["9", "Xe đầu kéo và sơ mi", "19.200", "3", "3.200", "184.320.000", "15.360.000", "7.680.000", "11.520.000"],
        ["10", "Xe tải 8 tấn/5T/1.5-2.5T", "16.800", "21", "3.200", "1.128.960.000", "94.080.000", "47.040.000", "70.560.000"],
        ["11", "Máy khoan cọc nhồi", "72.000", "2", "3.200", "460.800.000", "38.400.000", "19.200.000", "28.800.000"],
        ["12", "Máy san", "30.000", "2", "3.200", "192.000.000", "16.000.000", "8.000.000", "12.000.000"],
        ["13", "Máy rải", "16.000", "3", "3.200", "153.600.000", "12.800.000", "6.400.000", "9.600.000"],
        ["14", "Xe tưới nhựa", "24.000", "1", "3.200", "76.800.000", "6.400.000", "3.200.000", "4.800.000"],
        ["15", "Xe cẩu tự hành", "19.200", "1", "3.200", "61.440.000", "5.120.000", "2.560.000", "3.840.000"],
        ["16", "Cẩu xích + lốp 55T-70T", "72.000", "2", "3.200", "460.800.000", "38.400.000", "19.200.000", "28.800.000"],
        ["17", "Cẩu 25/50T (Đang để trống SL trên PL03)", "36.000", "0", "3.200", "-", "-", "-", "-"],
        ["TỔNG", "TỔNG CỘNG TOÀN CÔNG TY PXHT (I + II)", "", "411", "", "41.332.860.000", "3.444.405.000", "1.722.202.500", "2.583.303.750"],
    ]
    add_styled_table(
        doc, headers_pl, rows_pl,
        [
            WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
        ],
        highlight_last_row=True,
    )

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    doc.save(out_path)
    print(f"[OK] Đã xuất file Word 1: {out_path}")


def build_doc_2_cam_nang_cfo(out_path):
    doc = Document()
    setup_page(doc, landscape=False)
    add_official_header_block(
        doc,
        "CẨM NANG & BỘ SKILL QUẢN TRỊ TÀI CHÍNH – THANH TOÁN – KIỂM SOÁT CHI PHÍ\nDÀNH CHO ĐƠN VỊ PHỤ THUỘC ĐI TẠM ỨNG & QUYẾT TOÁN VỚI TẬP ĐOÀN",
        "(Tài liệu Điều hành Chuẩn của Giám đốc Tài chính – CFO & Kế toán Trưởng – Áp dụng Thông tư 99/2025/TT-BTC & Quy chế PXHT 2026)",
    )

    add_section_heading(doc, "PHẦN I. 10 NGUYÊN TẮC VÀNG BẤT KHẢ XÂM PHẠM CỦA CFO & KẾ TOÁN TRƯỞNG ĐƠN VỊ PHỤ THUỘC", level=1)
    principles = [
        ("1. Không bao giờ để đứt vốn công trường vì chậm quyết toán: ", "Quyết toán Quý trước là điều kiện tiên quyết để Tập đoàn phân bổ và giải ngân tạm ứng Quý sau (Điều 3.3). Phải khóa sổ nội bộ ngày 25 hàng tháng để ngày 01–05 đầu quý mới có sẵn bộ hồ sơ quyết toán trình Tập đoàn."),
        ("2. Tuyệt đối không tự ý chi vượt trần 75% hạn mức tháng khi chưa có phê duyệt của BLĐ Công ty: ", "Mọi khoản chi vượt 75% hạn mức phân bổ tháng mà chưa có bút phê trước của BLĐ Công ty đều có nguy cơ bị xuất toán khi quyết toán Quý."),
        ("3. Tách bạch tuyệt đối 'Sửa chữa thường xuyên/trung tu' và 'Đại tu (≥ 150 triệu hoặc ≥ 4.000 giờ)': ", "Không bao giờ lấy quỹ tiêu hao thường xuyên (75% của Ban ĐH) để chi cho các ca đại tu lớn, phải lập Tờ trình Đại tu riêng xin nguồn riêng từ BLĐ Công ty."),
        ("4. Quy tắc 'Một đổi Một' đối với vật tư/phụ tùng thay thế: ", "Không có biên bản thu hồi phụ tùng cũ hỏng (săm lốp cũ, mũi khoan mòn, cần khoan gãy, ắc quy hỏng...) nhập kho thu hồi = Cấm duyệt thanh toán và cấm trừ công nợ tạm ứng."),
        ("5. Phiếu Nhập – Xuất kho bắt buộc đủ 03 chữ ký (Kế toán – Vật tư – Thủ kho Tổng thầu): ", "Theo Mục 5 Phụ lục 02, thiếu 1 trong 3 chữ ký này thì phiếu kho vô giá trị, không được đưa vào quyết toán."),
        ("6. Chốt số liệu Dầu DO tồn trong thiết bị và kiểm kê kho ngày 25 hàng tháng: ", "Chi phí nhiên liệu đưa vào quyết toán phải là lượng thực đốt (Tồn đầu ngày 25 tháng trước + Nhập - Tồn đo thực tế trong bồn & trong bình máy ngày 25 tháng này)."),
        ("7. Kiểm soát theo 'Tổng Hạn mức Đội xe/Hạng mục' kèm Bảng phân bổ đầu máy: ", "Khi mua vật tư tiêu hao theo lô lớn (≥ 150 triệu đồng cho nhiều xe/máy), bắt buộc đính kèm danh sách phân bổ đầu máy để chứng minh bình quân/máy < 150 triệu đồng."),
        ("8. Cảnh báo sớm từ ngưỡng 65% hạn mức tháng (Early Warning Trigger): ", "Ngay khi chi phí lũy kế cộng đơn hàng đang đặt chạm 65% hạn mức tháng, Kế toán trưởng phải báo động cho Giám đốc Ban ĐH và chuẩn bị trước Tờ trình xin sử dụng 25% dự phòng (nếu dự kiến vượt 75%)."),
        ("9. Chuẩn hóa Hạch toán Nội bộ theo Thông tư 99/2025/TT-BTC: ", "Theo dõi khớp đúng 100% công nợ nội bộ giữa Đơn vị phụ thuộc và Tập đoàn trên TK 1368 / TK 3368.TU, TK 141, TK 152 (bao gồm TK 152.THUHOI) và TK 154."),
        ("10. Kiểm định tự động bằng Excel COM (Completion Gate = PASS) trước khi trình ký: ", "Mọi file bảng kê tạm ứng, thanh toán, quyết toán phải có sheet đối chiếu chéo 99_KIEM_TRA đạt Chênh lệch = 0 và 0 ô lỗi công thức."),
    ]
    for p_bold, p_text in principles:
        add_bullet_item(doc, p_bold, p_text)

    add_section_heading(doc, "PHẦN II. MA TRẬN PHÂN CÔNG TRÁCH NHIỆM (RACI – 11 BƯỚC THEO PHỤ LỤC 01 & 02)", level=1)
    headers_raci = ["STT", "Giai đoạn / Công việc", "BLĐ Công ty", "Ban QLDA", "P.Kế toán TT", "P.Vật tư TT", "Ban ĐH Tổng thầu", "Ban Kiểm soát", "Chốt kiểm soát trọng yếu của Kế toán"]
    rows_raci = [
        ["1", "Đề xuất chi phí vật tư tiêu hao, SCTX & trung tu", "Phê duyệt", "P", "P", "P", "C", "", "Tách rõ phần ≤75% và phần 25% còn lại (>75%)"],
        ["2", "Đề xuất vật tư, thiết bị thay thế", "Phê duyệt", "P", "P", "P", "C", "", "Ghi rõ mã đầu máy, giờ hoạt động, chủng loại"],
        ["3", "Mua hàng (Chào giá, chọn NCC, HĐ, đặt hàng)", "", "P", "P", "P", "C", "", "Đủ báo giá cạnh tranh, dự thảo HĐ rõ điều khoản"],
        ["4", "Giao hàng (Kiểm tra SL, chất lượng, CO/CQ)", "", "", "", "P", "C", "", "Kiểm tra chứng chỉ CO/CQ hợp lệ trước khi nhận"],
        ["5", "Nhận hàng (Nhập kho hệ thống, gắn mã)", "", "P", "P", "P", "C", "", "Phiếu nhập/xuất kho bắt buộc đủ 03 chữ ký"],
        ["6", "Thực hiện công tác thanh toán đơn hàng", "", "P", "P", "P", "C", "", "Kiểm tra 6 chốt gác cổng & thẩm quyền ≤75% / >75%"],
        ["7", "Xuất kho sử dụng tại công trường", "", "P", "P", "P", "C", "", "Bắt buộc thu hồi vật tư cũ đã được thay thế"],
        ["8", "Kiểm tra định kỳ hàng tháng / quý", "", "P", "C", "P", "P", "P", "P.Kế toán chủ trì kiểm tra sổ sách, tồn kho, VT thu hồi"],
        ["9", "Kiểm tra đột xuất theo chỉ đạo của BLĐ", "", "P", "P", "P", "P", "C", "Ban Kiểm soát chủ trì; hồ sơ kho luôn sẵn sàng"],
        ["10", "Quyết toán chi phí định kỳ (01 quý/lần)", "Phê duyệt", "P", "C", "P", "P", "P", "P.Kế toán chủ trì tổng hợp quyết toán trình BLĐ"],
        ["11", "Thanh lý vật tư thu hồi sau sửa chữa", "Phê duyệt", "P", "C", "P", "P", "P", "P.Kế toán chủ trì thanh lý vật tư cũ giảm chi phí"],
    ]
    add_styled_table(
        doc, headers_raci, rows_raci,
        [
            WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
        ],
    )

    add_section_heading(doc, "PHẦN III. 06 CHỐT GÁC CỔNG HỒ SƠ THANH TOÁN (3-WAY MATCHING) & SƠ ĐỒ HẠCH TOÁN NỘI BỘ (TT 99/2025)", level=1)
    add_section_heading(doc, "1. Checklist 06 Chốt Gác Cổng Trước Khi Ký Duyệt Thanh Toán Tại Ban Điều Hành", level=2)
    gates = [
        ("Chốt 1 – Kiểm tra Hạng mục & Trần lũy kế 75%: ", "Xác định khoản chi thuộc Khoan đá nổ mìn (trần 75% = 440.343.750 đ/tháng) hay HTKT (trần 75% = 2.142.960.000 đ/tháng). Nếu vượt 75% mà chưa có phê duyệt của BLĐ Công ty thì dừng thanh toán ngay."),
        ("Chốt 2 – Kiểm tra Ranh giới Đại tu (4.000 giờ / 150 triệu đồng): ", "Nếu máy đã hoạt động ≥ 4.000 giờ hoặc chi phí 1 lần sửa chữa ≥ 150.000.000 đ/đầu máy thì tách sang Tờ trình Đại tu riêng trình BLĐ Công ty."),
        ("Chốt 3 – Kiểm tra Hồ sơ Lựa chọn Nhà cung cấp: ", "Có Đề xuất được Ban QLDA xác nhận + Biên bản so sánh báo giá / Hợp đồng nguyên tắc hợp lệ."),
        ("Chốt 4 – Kiểm tra Chữ ký 03 Bộ phận trên Phiếu Nhập / Xuất kho: ", "Bắt buộc có đủ chữ ký của (1) Kế toán, (2) Vật tư, (3) Thủ kho – Tổng thầu kèm Biên bản giao nhận và CO/CQ."),
        ("Chốt 5 – Kiểm tra Thu hồi Vật tư / Phụ tùng Cũ: ", "Đối chiếu số lượng vật tư mới xuất thay thế với Phiếu nhập kho vật tư cũ thu hồi (TK 152.THUHOI)."),
        ("Chốt 6 – Kiểm tra Hóa đơn, Thuế & Chứng từ Thanh toán: ", "Hóa đơn GTGT hợp lệ (hoặc Invoice hợp pháp tại Lào kèm bảng quy đổi tỷ giá ngoại tệ LAK/USD/VND), thanh toán chuyển khoản không dùng tiền mặt."),
    ]
    for g_bold, g_text in gates:
        add_bullet_item(doc, g_bold, g_text)

    add_section_heading(doc, "2. Bảng Hệ thống Định khoản Kế toán Nội bộ Đơn vị Phụ thuộc ↔ Tập đoàn (Thông tư 99/2025/TT-BTC)", level=2)
    headers_acc = ["STT", "Nghiệp vụ Kinh tế Phát sinh tại Đơn vị Phụ thuộc", "TK Nợ", "TK Có", "Căn cứ Chứng từ Bắt buộc"]
    rows_acc = [
        ["1", "Nhận kinh phí phân bổ / tạm ứng 50% đầu tháng từ Công ty mẹ", "TK 112 / 111", "TK 3368.TU", "Kế hoạch kinh phí Quý/Tháng + Báo Có ngân hàng"],
        ["2", "Mua vật tư tiêu hao, phụ tùng sửa chữa nhập kho công trường", "TK 152, 1331", "TK 331 (NCC)", "Hợp đồng, Hóa đơn, CO/CQ, Phiếu nhập kho đủ 03 chữ ký"],
        ["3a", "Ban ĐH trực tiếp thanh toán cho NCC từ nguồn 50% đã nhận tạm ứng", "TK 331 (NCC)", "TK 112 / 111", "Đề nghị thanh toán (Ban ĐH duyệt ≤75%) + Ủy nhiệm chi"],
        ["3b", "Công ty mẹ giải ngân thanh toán thẳng cho NCC (phần >50% đến ≤75% hoặc >75%)", "TK 331 (NCC)", "TK 3368.TU", "Hồ sơ thanh toán gửi Công ty + Thông báo chi hộ nội bộ"],
        ["4", "Xuất kho vật tư tiêu hao, phụ tùng sửa chữa thường xuyên & trung tu máy", "TK 6233 / 6237 (hoặc 242)", "TK 152.VTTH / 152.PT", "Phiếu xuất kho đủ 03 chữ ký + Biên bản thu hồi vật tư cũ"],
        ["5", "Nhập kho vật tư/phụ tùng cũ thu hồi sau thay thế & Thanh lý phế liệu", "TK 152.THUHOI / 111, 112", "TK 623 / 154", "Phiếu nhập kho thu hồi + Quyết định duyệt thanh lý của BLĐ"],
        ["6", "Chốt đo dầu DO tồn thực tế ngày 25 hàng tháng & ghi nhận dầu thực tiêu hao", "TK 6232 (Nhiên liệu máy)", "TK 152.NL", "Biên bản đo dầu tồn trong bồn & trong bình thiết bị ngày 25"],
        ["7", "Kết chuyển chi phí cuối Quý & Tất toán công nợ tạm ứng khi BLĐ duyệt Quyết toán", "TK 3368.TU / 1368", "TK 154 (Khoan / HTKT)", "Tờ trình & Quyết định phê duyệt Quyết toán Quý của BLĐ Công ty"],
    ]
    add_styled_table(
        doc, headers_acc, rows_acc,
        [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
    )

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    doc.save(out_path)
    print(f"[OK] Đã xuất file Word 2: {out_path}")


def main():
    ws_root = r"c:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO\09. TÀI CHÍNH"
    vb_dir = os.path.join(ws_root, "Văn bản công ty")

    f1_vb = os.path.join(vb_dir, "PXHT_BAO_CAO_NGHIEN_CUU_PHAN_TICH_2_VAN_BAN_QUY_DINH_2026.docx")
    f2_vb = os.path.join(vb_dir, "PXHT_BO_CAM_NANG_CFO_KE_TOAN_TRUONG_TAI_CHINH_THANH_TOAN_QUYET_TOAN.docx")

    f1_root = os.path.join(ws_root, "PXHT_BAO_CAO_NGHIEN_CUU_PHAN_TICH_2_VAN_BAN_QUY_DINH_2026.docx")
    f2_root = os.path.join(ws_root, "PXHT_BO_CAM_NANG_CFO_KE_TOAN_TRUONG_TAI_CHINH_THANH_TOAN_QUYET_TOAN.docx")

    build_doc_1_phan_tich_2_van_ban(f1_vb)
    build_doc_2_cam_nang_cfo(f2_vb)

    shutil.copy2(f1_vb, f1_root)
    shutil.copy2(f2_vb, f2_root)
    print(f"[OK] Đã đồng bộ cả 02 file Word ra thư mục gốc: {ws_root}")


if __name__ == "__main__":
    main()
