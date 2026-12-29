"""
Xuất Sổ tay Hướng dẫn Sử dụng Phú Xuân AI Command Center V2.0 Pro ra file Word (.docx) chuẩn in A4.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

APP_DIR = Path(__file__).resolve().parent
OUT_DOCX = APP_DIR / "HUONG_DAN_SU_DUNG_PHU_XUAN_AI_COMMAND_CENTER_V2.docx"

NAVY = RGBColor(0x0F, 0x2C, 0x59)
AMBER = RGBColor(0xB4, 0x53, 0x09)
DARK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number(run) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="3" w:color="F59E0B"/></w:pBdr>'
    )
    pPr.append(pBdr)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Segoe UI"
    r.font.size = Pt(13)
    r.font.color.rgb = NAVY


def add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Segoe UI"
    r.font.size = Pt(11)
    r.font.color.rgb = AMBER


def add_para(doc: Document, text: str, bold_prefix: str = "", space_after: float = 4) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Segoe UI"
        rb.font.size = Pt(10.5)
        rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Segoe UI"
    r.font.size = Pt(10.5)
    r.font.color.rgb = DARK


def add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.18
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Segoe UI"
        rb.font.size = Pt(10.2)
        rb.font.color.rgb = DARK
    r = p.add_run(text)
    r.font.name = "Segoe UI"
    r.font.size = Pt(10.2)
    r.font.color.rgb = DARK


def add_callout(doc: Document, title: str, lines: list[str], fill="FEF3C7", border_color="F59E0B") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.5)
    set_cell_shading(cell, fill)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f"</w:tcBorders>"
        )
    )
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    rt = p.add_run(title)
    rt.bold = True
    rt.font.name = "Segoe UI"
    rt.font.size = Pt(10.5)
    rt.font.color.rgb = NAVY
    for ln in lines:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(2)
        p2.paragraph_format.line_spacing = 1.15
        rl = p2.add_run(ln)
        rl.font.name = "Segoe UI"
        rl.font.size = Pt(10)
        rl.font.color.rgb = DARK
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths_cm: list[float]) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "0F2C59")
        set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Segoe UI"
        r.font.size = Pt(10)
        r.font.color.rgb = WHITE

    # Data rows
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=75, bottom=75, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(9.8)
            if j == 0:
                r.bold = True
                r.font.color.rgb = NAVY
            else:
                r.font.color.rgb = DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def build_docx() -> Path:
    doc = Document()

    # Thiết lập khổ giấy A4 & lề chuẩn đóng gáy
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.3)
        sec.right_margin = Cm(2.0)
        sec.different_first_page_header_footer = True

        # Header các trang sau
        hp = sec.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("SỔ TAY HƯỚNG DẪN SỬ DỤNG — PHÚ XUÂN AI COMMAND CENTER V2.0 PRO")
        hr.font.name = "Segoe UI"
        hr.font.size = Pt(8.5)
        hr.font.color.rgb = MUTED

        # Footer số trang
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr1 = fp.add_run("Hệ thống Điều hành AI Nội bộ Phú Xuân  |  Trang ")
        fr1.font.name = "Segoe UI"
        fr1.font.size = Pt(8.5)
        fr1.font.color.rgb = MUTED
        fr_num = fp.add_run()
        fr_num.font.name = "Segoe UI"
        fr_num.font.size = Pt(8.5)
        fr_num.font.color.rgb = MUTED
        add_page_number(fr_num)

    # Banner tiêu đề đầu trang
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = banner.cell(0, 0)
    bcell.width = Cm(16.7)
    set_cell_shading(bcell, "0F2C59")
    set_cell_margins(bcell, top=180, bottom=180, left=200, right=200)

    bp0 = bcell.paragraphs[0]
    bp0.paragraph_format.space_after = Pt(4)
    br0 = bp0.add_run("CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN — HỆ THỐNG AI AGENT NỘI BỘ")
    br0.font.name = "Segoe UI"
    br0.font.size = Pt(9)
    br0.bold = True
    br0.font.color.rgb = RGBColor(0xFD, 0xE6, 0x8A)

    bp1 = bcell.add_paragraph()
    bp1.paragraph_format.space_after = Pt(4)
    br1 = bp1.add_run("SỔ TAY HƯỚNG DẪN SỬ DỤNG\nPHÚ XUÂN AI COMMAND CENTER (V2.0 PRO)")
    br1.font.name = "Segoe UI"
    br1.font.size = Pt(17)
    br1.bold = True
    br1.font.color.rgb = WHITE

    bp2 = bcell.add_paragraph()
    bp2.paragraph_format.space_after = Pt(0)
    br2 = bp2.add_run(
        f"Trạm Nạp Dữ liệu, Kiểm toán Excel COM & Điều phối Đội ngũ AI Agent Liên hoàn  |  Phiên bản 2.0 Pro ({datetime.now().strftime('%d/%m/%Y')})"
    )
    br2.font.name = "Segoe UI"
    br2.font.size = Pt(9.5)
    br2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    add_callout(
        doc,
        "THÔNG TIN TRUY CẬP NHANH",
        [
            "• Địa chỉ ứng dụng cục bộ: http://127.0.0.1:8787 (chỉ chạy trên máy tính nội bộ, bảo mật tuyệt đối).",
            "• File khởi động 1 chạm: C:\\Users\\QUOC TU\\Documents\\antigravity\\LẬP TRÌNH\\phuxuan_command_app\\KHOI_DONG_COMMAND_APP.bat",
            "• Kho dữ liệu gốc (Master Workspace): C:\\Users\\QUOC TU\\Documents\\antigravity",
        ],
        fill="EFF6FF",
        border_color="0284C7",
    )

    # MỤC 1
    add_heading_1(doc, "1. KHỞI ĐỘNG NHANH TRONG 30 GIÂY")
    add_bullet(doc, "Bước 1 — Khởi chạy: ", "Nhấp đúp vào file KHOI_DONG_COMMAND_APP.bat (nên bấm chuột phải → Send to → Desktop để tạo biểu tượng ngoài màn hình chính).")
    add_bullet(doc, "Bước 2 — Giữ máy chủ chạy nền: ", "Một cửa sổ màu đen sẽ hiện lên. Anh giữ nguyên cửa sổ này (có thể thu nhỏ xuống thanh Taskbar). Khi muốn tắt hẳn ứng dụng, đóng cửa sổ đen hoặc bấm Ctrl + C.")
    add_bullet(doc, "Bước 3 — Sử dụng trên trình duyệt: ", "Trình duyệt tự động mở địa chỉ http://127.0.0.1:8787 với 3 cột làm việc trực quan và nút Chuyển đổi giao diện Sáng / Tối (☀️/🌙).")

    add_heading_2(doc, "Ý nghĩa 4 đèn trạng thái trên thanh tiêu đề")
    add_styled_table(
        doc,
        ["Đèn trạng thái", "Ý nghĩa & Lưu ý vận hành"],
        [
            ["Phú Xuân OS: BẬT (Xanh)", "Plugin phuxuan-finance-os (4 skill Tài chính – Công nợ – Giá thành – Kho & Hook tự động kiểm toán Excel COM) đang hoạt động."],
            ["AI: GEMINI / OLLAMA (Xanh)", "Động cơ AI trực tiếp sẵn sàng chạy ngay trong App. Nếu báo vàng (Chưa có Key), anh vẫn dùng 100% tính năng Nạp file, QA Excel COM offline và Copy lệnh sang Antigravity 2.0."],
            ["Inbox: N file", "Tổng số chứng từ mới đang chờ xử lý trong 3 ngăn hộp thư 00_INBOX_CHUNG_TU."],
            ["Trí nhớ: N lượt", "Số lượt hỏi nối tiếp AI đang ghi nhớ ngữ cảnh. Khi chuyển sang việc/dự án mới, bấm nút [🔄 Phiên mới] để làm sạch ngữ cảnh."],
        ],
        [5.2, 11.5],
    )

    # MỤC 2
    add_heading_1(doc, "2. HƯỚNG DẪN CHI TIẾT 3 CỘT CHỨC NĂNG CHÍNH")

    add_heading_2(doc, "2.1. Cột 1 (Trái): Nạp Dữ liệu & Trình duyệt Kho")
    add_para(doc, "Giúp đưa chứng từ từ máy tính hoặc Zalo vào đúng thư mục chuẩn và bảo vệ tuyệt đối dữ liệu gốc (không bao giờ ghi đè file cũ):")
    add_bullet(doc, "Chọn thư mục đích: ", "Chọn 1 trong 3 ngăn đầu vào chuẩn trong 00_INBOX_CHUNG_TU (khuyên dùng) hoặc chọn trực tiếp 1 trong 11 thư mục BÁO CÁO\\TỔNG HỢP KHO.")
    add_bullet(doc, "Gắn nhãn dự án & Chống ghi đè: ", "Nhập nhãn ngắn (VD: TS2_T11, NamCam). Khi tick [Chống ghi đè], file nạp vào tự động gắn tiền tố YYYYMMDD_HHMMSS_ để giữ nguyên lịch sử bản gốc.")
    add_bullet(doc, "3 cách nạp file siêu tốc: ", "(1) Kéo & thả nhiều file Excel/PDF/Word/Ảnh vào khung nét đứt; (2) Nhấp vào khung để chọn file; (3) Chụp ảnh phiếu giao hàng/hóa đơn từ Zalo rồi quay lại App bấm Ctrl + V — App tự lưu thành file .png và đính kèm sẵn vào khung lệnh!")
    add_bullet(doc, "Duyệt thư mục con & Lọc nhanh: ", "Nhấp vào các dòng thư mục 📁 để đi sâu vào bên trong; bấm [⬆️ Lên] để quay ra; gõ từ khóa vào ô [🔎 Lọc tên file] để tìm tức thì.")
    add_bullet(doc, "Nút thao tác nhanh trên từng file: ", "Tick ô vuông để đính kèm vào câu lệnh AI; bấm [QA] (màu xanh lá ở file Excel) để chạy kiểm toán Excel COM thật; bấm [🗄️] để lưu gọn file đã xong từ Inbox vào 99_DA_XU_LY\\YYYY-MM; bấm [Mở] để mở bằng phần mềm Windows.")

    add_heading_2(doc, "2.2. Cột 2 (Giữa): Điều phối Đội ngũ 6 Vai AI Agent")
    add_styled_table(
        doc,
        ["Vai Agent", "Chuyên môn & Nghiệp vụ phụ trách"],
        [
            ["Commander (Tổng Điều phối)", "Kiểm kê 00_INBOX_CHUNG_TU, phân loại chứng từ đa miền, lập kế hoạch thực thi tổng thể."],
            ["A2. Đối chiếu Công nợ & Vật tư", "Đối chiếu 3 chiều (Biên bản bàn giao ↔ Báo giá dự án ↔ Hóa đơn GTGT 8%/10%), tách Thực tế vs. Thuế, lập PYCVT 0008B/0009B, BB đối chiếu & ĐNTT 04a/KT."],
            ["A3. Kế toán Giá thành & CFO", "Kiểm soát ngưỡng duyệt 50%–75%–100%, ngưỡng đại tu (≥ 4.000 giờ hoặc ≥ 150 triệu), đo dầu ngày 25, hạch toán 621–627/154/335/136/336 theo TT 99/2025/TT-BTC."],
            ["B. Kiểm toán Độc lập (QA)", "Rà soát công thức sống, đối chiếu chéo sheet 99_KIEM_TRA, chạy verify_completion_gate.py bằng Excel COM thật."],
            ["C. Chứng khoán & VN30F1M", "Phân tích BCTC/CANSLIM/VSA, lập kế hoạch điểm mua/bán, cắt lỗ T+2.5 và phái sinh VN30F1M."],
            ["D. Media Growth Studio", "Nghiên cứu trend, viết 3 phương án kịch bản TikTok 60 giây kèm Hook 3 giây đầu, visual/Suno prompt và hashtag."],
        ],
        [5.2, 11.5],
    )

    add_bullet(doc, "3 Mức quyền thực thi an toàn: ", "🔒 Chỉ đọc (Readonly — chỉ đọc/phân tích, an toàn tuyệt đối) · 📝 Làm việc File (Workspace — đọc và tạo/sửa file trong dự án) · ⚡ Toàn quyền Script (Full — chạy script Python và Excel COM).")
    add_bullet(doc, "⚡ Chế độ Liên hoàn 2 bước (Khuyên dùng cho hồ sơ quan trọng): ", "Khi bật công tắc này, Chuyên viên xử lý xong Bước 1 sẽ tự động chuyển kết quả sang một phiên sạch của B. Kiểm toán & CFO phản biện độc lập ở Bước 2 để soi rủi ro thuế/ngưỡng duyệt trước khi chốt.")
    add_bullet(doc, "2 Cách gửi lệnh linh hoạt: ", "Bấm [🚀 Chạy AI Agent Trực tiếp] (hoặc Ctrl + Enter) để chạy ngay trong App; hoặc bấm [📋 Copy sang Antigravity 2.0] để ghép sẵn đường dẫn @[file] và dán sang cửa sổ Antigravity Desktop (dùng gói tài khoản sẵn có không tốn API key rời).")
    add_bullet(doc, "Xuất & chia sẻ kết quả ngay: ", "Bấm [💾 Lưu .md] để lưu biên bản vào 00_AGENT_SYSTEM\\reports_exported\\; bấm [✈️ Telegram] để bắn thẳng báo cáo sang điện thoại; bấm [📋 Copy] để dán sang Word/Zalo.")

    add_heading_2(doc, "2.3. Cột 3 (Phải): Nhật ký Hệ thống (SQLite)")
    add_para(doc, "Tự động lưu bền vững toàn bộ lịch sử lệnh đã chạy (Tab 'Lệnh đã chạy') và danh sách file đã nạp (Tab 'File đã nạp'). Nhấp vào bất kỳ mục cũ nào để xem lại biên bản kết quả đầy đủ hoặc mở nhanh thư mục lưu trữ.")

    # MỤC 3
    add_heading_1(doc, "3. HAI CÔNG CỤ QUẢN TRỊ ĐẶC BIỆT TRÊN BẢN V2.0 PRO")
    add_bullet(doc, "📡 Radar 11 Thư mục Kho: ", "Bấm nút [📡 Radar 11 Kho] trên thanh tiêu đề để quét tức thì toàn bộ 11 thư mục trong BÁO CÁO\\TỔNG HỢP KHO (hiện rõ tổng số file, số file Excel và file mới cập nhật nhất). Bấm vào thẻ nào nhảy thẳng vào thư mục đó ở Cột 1.")
    add_bullet(doc, "✅ Kiểm toán Excel COM Hàng loạt (Batch QA): ", "Tick chọn nhiều file Excel (.xlsx/.xlsm) cùng lúc ở Cột 1 → nút xanh [✅ QA Hàng loạt (N Excel)] sẽ tự hiện ra. Bấm 1 lần để mở từng file bằng Excel thật, kiểm tra 0 lỗi công thức (#REF!, #NAME?, #VALUE!, #DIV/0!, #N/A), đối chiếu sheet 99_KIEM_TRA và xuất Bảng tổng hợp PASS/FAIL cho cả lô.")

    # MỤC 4
    add_heading_1(doc, "4. BA QUY TRÌNH THỰC CHIẾN MẪU HÀNG NGÀY")
    add_styled_table(
        doc,
        ["Nghiệp vụ", "Các bước thao tác chuẩn trên App (30 giây – 2 phút)"],
        [
            [
                "1. Đối chiếu Công nợ &\nLập Hồ sơ Thanh toán",
                "1) Cột 1 chọn [Inbox — 01. Công nợ & Vật tư], gắn nhãn dự án (VD: TS2_Dot42).\n"
                "2) Kéo-thả bảng tổng hợp Excel + PDF hóa đơn + ảnh biên bản (hoặc Ctrl+V ảnh từ Zalo).\n"
                "3) Cột 2 bấm macro [🧾 Đối chiếu Công nợ], bật [⚡ Liên hoàn 2 bước], chọn quyền Full rồi chạy (hoặc bấm Copy sang Antigravity 2.0 khi làm nhiều công ty con song song).\n"
                "4) Bấm [QA] hoặc [✅ QA Hàng loạt] xác nhận PASS 100% → bấm [🗄️] cất chứng từ gốc vào 99_DA_XU_LY.",
            ],
            [
                "2. Đo dầu tồn kho\nđịnh kỳ ngày 25",
                "1) Cột 1 chọn [Inbox — 02. Đo dầu & Nhiên liệu], dán ảnh biên bản bằng Ctrl+V hoặc thả file Excel hiện trường.\n"
                "2) Cột 2 bấm macro [⛽ Đo dầu ngày 25] → nhận bảng so sánh tồn sổ sách vs. thực tế & danh sách đầu máy vượt định mức.\n"
                "3) Bấm [✈️ Telegram] gửi tóm tắt cảnh báo ngay về điện thoại để chỉ đạo hiện trường.",
            ],
            [
                "3. Soát nhanh lô Excel\nnhân viên trình ký",
                "1) Kéo-thả toàn bộ file Excel nhân viên vừa gửi vào Inbox (hoặc mở qua 📡 Radar 11 Kho).\n"
                "2) Tick chọn tất cả các file cần duyệt → bấm [✅ QA Hàng loạt].\n"
                "3) Nhận bảng tổng hợp PASS (đủ điều kiện ký) / FAIL (chỉ rõ sheet & ô lỗi) để trả sửa ngay.",
            ],
        ],
        [4.5, 12.2],
    )

    # MỤC 5
    add_heading_1(doc, "5. CÀI ĐẶT AI ENGINE & TELEGRAM (LÀM 1 LẦN DÙNG LÂU DÀI)")
    add_para(doc, "Bấm nút [⚙️ Cài đặt] ở góc trên bên phải để cấu hình 1 lần (toàn bộ khóa lưu cục bộ tại phuxuan_command_app\\.env, không bao giờ hiển thị lại lên màn hình):")
    add_bullet(doc, "Động cơ AI: ", "Mặc định dùng Google Gemini API (đã tự kế thừa cấu hình sẵn trên máy; có thể đổi model gemini-2.5-flash / gemini-2.5-pro) hoặc chuyển sang Ollama nội bộ để chạy miễn phí 100% offline.")
    add_bullet(doc, "Gửi báo cáo sang Telegram điện thoại: ", "Nhập Telegram Bot Token (từ @BotFather) và Telegram Chat ID của anh → bấm [💾 Lưu cấu hình]. Sau đó chỉ cần bấm nút [✈️ Telegram] là báo cáo tự gửi về điện thoại.")

    # MỤC 6
    add_heading_1(doc, "6. BẢNG XỬ LÝ NHANH CÁC TÌNH HUỐNG THƯỜNG GẶP")
    add_styled_table(
        doc,
        ["Tình huống", "Nguyên nhân & Cách xử lý nhanh"],
        [
            ["Trình duyệt báo Không kết nối được 127.0.0.1:8787", "Cửa sổ đen máy chủ đã bị đóng → nhấp đúp lại file KHOI_DONG_COMMAND_APP.bat."],
            ["Bấm QA Excel báo Timeout hoặc khóa file", "File Excel đó đang mở trên màn hình Windows → đóng file Excel rồi bấm QA lại."],
            ["AI trả lời bị lẫn nội dung của công việc trước", "Bấm nút [🔄 Phiên mới] ở góc trên Cột 2 để xóa trí nhớ phiên cũ."],
            ["Cần chạy tác vụ rất nặng (nhiều công ty con / Swarm)", "Nạp & tick chọn file ở Cột 1 → bấm [📋 Copy sang Antigravity 2.0] rồi dán vào Antigravity Desktop kèm lệnh /teamwork."],
        ],
        [5.8, 10.9],
    )

    add_callout(
        doc,
        "NGUYÊN TẮC VÀNG KHI VẬN HÀNH HỆ THỐNG AI PHÚ XUÂN",
        [
            "1. Tuyệt đối không ghi đè dữ liệu gốc trong 1. Dữ liệu đầu vào / 00_INBOX_CHUNG_TU (luôn bật dấu tick Chống ghi đè).",
            "2. Mọi file Excel trước khi in trình ký bắt buộc phải qua nút [QA] đạt trạng thái PASS (0 ô lỗi, Chênh lệch = 0).",
            "3. Xem lại tài liệu này bất cứ lúc nào ngay trên màn hình App bằng nút [📖 Hướng dẫn] ở thanh tiêu đề.",
        ],
        fill="F0FDF4",
        border_color="16A34A",
    )

    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    out = build_docx()
    print(f"[PASS] Exported Word manual: {out} ({out.stat().st_size} bytes)")
