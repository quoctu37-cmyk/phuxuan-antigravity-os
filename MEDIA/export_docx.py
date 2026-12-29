from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime

def set_cell_background(cell, color_hex):
    """Set cell background color."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

def add_horizontal_line(doc):
    """Add a horizontal separator line."""
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '2E5090')
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p

def create_ree_document():
    doc = Document()

    # ─── PAGE SETUP ───────────────────────────────────────────────────────────
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width  = Cm(21)
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.0)

    # ─── STYLES ───────────────────────────────────────────────────────────────
    styles = doc.styles

    # Normal / body
    normal = styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(13)
    normal.paragraph_format.line_spacing = Pt(22)
    normal.paragraph_format.space_after  = Pt(6)

    # Heading 1
    h1 = styles['Heading 1']
    h1.font.name = 'Times New Roman'
    h1.font.bold = True
    h1.font.size = Pt(14)
    h1.font.color.rgb = RGBColor(0x1A, 0x37, 0x6B)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after  = Pt(6)

    # Heading 2
    h2 = styles['Heading 2']
    h2.font.name = 'Times New Roman'
    h2.font.bold = True
    h2.font.size = Pt(13)
    h2.font.color.rgb = RGBColor(0x2E, 0x50, 0x90)
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after  = Pt(4)

    # Heading 3
    h3 = styles['Heading 3']
    h3.font.name = 'Times New Roman'
    h3.font.bold = True
    h3.font.italic = True
    h3.font.size = Pt(13)
    h3.font.color.rgb = RGBColor(0x1F, 0x6B, 0x4C)
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after  = Pt(3)

    # ─── HEADER ───────────────────────────────────────────────────────────────
    header = doc.sections[0].header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = hp.add_run('BÁO CÁO CHUYÊN GIA ĐẤT HIẾM – BẢO MẬT NỘI BỘ')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x2E, 0x50, 0x90)
    run.font.italic = True

    # ─── FOOTER ───────────────────────────────────────────────────────────────
    footer = doc.sections[0].footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    frun = fp.add_run(f'Tài liệu nội bộ – Biên soạn: {datetime.date.today().strftime("%d/%m/%Y")}')
    frun.font.name = 'Times New Roman'
    frun.font.size = Pt(10)
    frun.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    # ─── TITLE PAGE ───────────────────────────────────────────────────────────
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(60)
    t1 = title_p.add_run('BÁO CÁO CHUYÊN GIA\n')
    t1.font.name = 'Times New Roman'; t1.font.size = Pt(22); t1.font.bold = True
    t1.font.color.rgb = RGBColor(0x1A, 0x37, 0x6B)

    t2 = title_p.add_run('QUY TRÌNH KHAI THÁC VÀ CHẾ BIẾN ĐẤT HIẾM')
    t2.font.name = 'Times New Roman'; t2.font.size = Pt(18); t2.font.bold = True
    t2.font.color.rgb = RGBColor(0x2E, 0x50, 0x90)

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_before = Pt(10)
    s1 = sub_p.add_run('Từ Quặng thô đến Thành phẩm Tinh chế & Ứng dụng Chiến lược')
    s1.font.name = 'Times New Roman'; s1.font.size = Pt(13); s1.font.italic = True
    s1.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    date_p = doc.add_paragraph()
    date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_p.paragraph_format.space_before = Pt(40)
    d1 = date_p.add_run(f'Ngày lập: {datetime.date.today().strftime("%d tháng %m năm %Y")}')
    d1.font.name = 'Times New Roman'; d1.font.size = Pt(13)
    d1.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    doc.add_page_break()

    # ─── INTRODUCTION ─────────────────────────────────────────────────────────
    doc.add_heading('I. TỔNG QUAN VỀ ĐẤT HIẾM (RARE EARTH ELEMENTS – REE)', level=1)
    intro = doc.add_paragraph()
    intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    intro.paragraph_format.first_line_indent = Cm(1.25)
    run = intro.add_run(
        'Đất hiếm bao gồm 17 nguyên tố hóa học gồm 15 nguyên tố nhóm Lanthanide '
        'cùng với Scandium (Sc) và Yttrium (Y). Mặc dù được gọi là "hiếm", chúng không '
        'thực sự khan hiếm về trữ lượng trong lớp vỏ Trái Đất. Tuy nhiên, do các nguyên '
        'tố này phân tán mỏng và có tính chất hóa học cực kỳ giống nhau, việc khai thác '
        'và phân tách chúng đòi hỏi công nghệ luyện kim rất phức tạp và tốn kém.'
    )
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)

    add_horizontal_line(doc)

    # ─── PART 1 ───────────────────────────────────────────────────────────────
    doc.add_heading('II. QUY TRÌNH KHAI THÁC VÀ CHẾ BIẾN ĐẤT HIẾM', level=1)

    steps = [
        (
            'Bước 1: Khai thác Quặng thô (Mining)',
            [
                ('Đặc điểm quặng:', 'Quặng đất hiếm thường tồn tại dưới dạng các khoáng vật chính như '
                 'Bastnaesite (chứa nhiều đất hiếm nhẹ: La, Ce, Nd), Monazite và Xenotime (chứa nhiều '
                 'đất hiếm nặng: Dy, Tb, Er). Quặng thường đi kèm với các nguyên tố phóng xạ nguy hiểm '
                 'như Thorium (Th) và Uranium (U).'),
                ('Phương pháp khai thác:', 'Chủ yếu sử dụng phương pháp khai thác lộ thiên (open-pit). '
                 'Quặng thô được nổ mìn, xúc và vận chuyển về nhà máy nghiền. Hàm lượng đất hiếm trong '
                 'quặng thô thường chỉ đạt từ 1% đến 5%.'),
            ]
        ),
        (
            'Bước 2: Tuyển khoáng (Beneficiation / Milling)',
            [
                ('Mục đích:', 'Tăng hàm lượng đất hiếm từ quặng nghèo (~1-5%) lên mức tinh quặng '
                 '(concentrate) đạt từ 30% đến 70%, loại bỏ bùn đất và các tạp chất cơ học.'),
                ('Phương pháp thực hiện:', 'Quặng thô được đập nhỏ và nghiền thành bột mịn. Sau đó áp '
                 'dụng các phương pháp: (1) Tuyển nổi (Froth Flotation) – dùng hóa chất tạo bọt bám '
                 'dính khoáng vật đất hiếm nổi lên; (2) Tuyển từ; (3) Tuyển trọng lực.'),
            ]
        ),
        (
            'Bước 3: Phân cắt và Hòa tan (Cracking & Leaching)',
            [
                ('Mục đích:', 'Bẻ gãy cấu trúc khoáng vật rắn để chuyển đất hiếm vào dạng dung dịch '
                 'lỏng, đồng thời loại bỏ các tạp chất phóng xạ và kim loại thường (Sắt, Nhôm, Canxi).'),
                ('Phương pháp thực hiện:', 'Tinh quặng được nung với hóa chất mạnh là Acid Sulfuric đặc '
                 'hoặc Xút NaOH ở nhiệt độ cao. Sau đó hòa tan (Leach) bằng nước/acid loãng. '
                 'Đất hiếm tan vào dung dịch, trong khi cặn không tan (chứa chất phóng xạ) được lọc bỏ '
                 'và xử lý an toàn theo quy chuẩn phóng xạ.'),
            ]
        ),
        (
            'Bước 4: Phân tách Nguyên tố (Solvent Extraction Separation) – Trái tim công nghệ',
            [
                ('Mục đích:', 'Tách dung dịch đất hiếm hỗn hợp thành từng nguyên tố riêng lẻ (ví dụ: '
                 'tách Neodymium khỏi Praseodymium). Đây là bước khó nhất vì 17 nguyên tố có kích thước '
                 'nguyên tử và hóa tính gần như y hệt nhau.'),
                ('Phương pháp thực hiện:', 'Sử dụng công nghệ Chiết dung môi (Solvent Extraction): '
                 'Dung dịch nước chứa đất hiếm được trộn với dung môi hữu cơ đặc biệt qua hàng nghìn '
                 'bồn khuấy-lắng (Mixer-Settlers) nối tiếp nhau. Các nguyên tố có độ "ưa" dung môi '
                 'chênh lệch nhau dù rất nhỏ, từ đó được phân tách hoàn toàn. Kết quả thu được là '
                 'bột Oxit đất hiếm tinh khiết đạt độ tinh khiết tới 99.99%.'),
            ]
        ),
        (
            'Bước 5: Khử kim loại / Tinh chế Hợp kim (Metal Reduction)',
            [
                ('Mục đích:', 'Chuyển từ dạng Bột Oxit thành Khối Kim loại Đất hiếm nguyên chất phục '
                 'vụ sản xuất công nghiệp.'),
                ('Phương pháp thực hiện:', '(1) Điện phân nóng chảy (Molten Salt Electrolysis) – dùng '
                 'cho đất hiếm nhẹ (Nd, Pr) ở 1.000°C trong muối nóng chảy; (2) Khử nhiệt kim '
                 '(Metallothermic Reduction) bằng Canxi trong môi trường chân không – dùng cho đất '
                 'hiếm nặng (Dy, Tb). Kim loại sau đó được đúc thành hợp kim từ tính (VD: NdFeB).'),
            ]
        ),
    ]

    for step_title, bullets in steps:
        doc.add_heading(step_title, level=2)
        for label, content in bullets:
            p = doc.add_paragraph(style='List Bullet')
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(1.25)
            bold_run = p.add_run(f'{label} ')
            bold_run.bold = True
            bold_run.font.name = 'Times New Roman'
            bold_run.font.size = Pt(13)
            normal_run = p.add_run(content)
            normal_run.font.name = 'Times New Roman'
            normal_run.font.size = Pt(13)

    add_horizontal_line(doc)

    # ─── PART 2 ───────────────────────────────────────────────────────────────
    doc.add_heading('III. ỨNG DỤNG CỦA ĐẤT HIẾM', level=1)

    doc.add_heading('3.1. Ứng dụng trong Đời sống hiện tại', level=2)
    applications = [
        ('Nam châm vĩnh cửu NdFeB:', 'Là ứng dụng lớn nhất. Nam châm Neodymium có từ tính mạnh gấp '
         'hàng chục lần nam châm thông thường. Là cốt lõi của động cơ xe điện (EV), turbine điện gió, '
         'ổ cứng HDD, loa tai nghe cao cấp và mô-tơ rung trong điện thoại thông minh.'),
        ('Xúc tác lọc hóa dầu:', 'Lanthanum (La) và Cerium (Ce) được dùng trong nhà máy lọc dầu để '
         'chuyển hóa dầu thô thành xăng, tăng hiệu suất và giảm thiểu khí thải độc hại.'),
        ('Công nghệ hiển thị:', 'Europium (Eu), Yttrium (Y), Terbium (Tb) tạo ra màu đỏ và xanh lá cây '
         'chuẩn xác cho màn hình TV, điện thoại (OLED/LED/QD) và đèn huỳnh quang compact.'),
        ('Pin sạc Hybrid:', 'Lanthanum là thành phần chính trong pin NiMH dùng trong xe Hybrid truyền '
         'thống (VD: Toyota Prius). Mỗi chiếc xe cần khoảng 10–15 kg đất hiếm.'),
        ('Hợp kim siêu bền:', 'Thêm Scandium (Sc) vào nhôm tạo ra hợp kim nhẹ và cứng dùng cho khung '
         'máy bay, gậy bóng chày, khung xe đạp đua chuyên nghiệp.'),
    ]
    for label, content in applications:
        p = doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.25)
        bold_run = p.add_run(f'{label} '); bold_run.bold = True
        bold_run.font.name = 'Times New Roman'; bold_run.font.size = Pt(13)
        nr = p.add_run(content); nr.font.name = 'Times New Roman'; nr.font.size = Pt(13)

    doc.add_heading('3.2. Tầm quan trọng trong Tương lai', level=2)
    future = [
        ('Chuyển đổi xanh (Green Transition):', 'Để đạt mục tiêu phát thải ròng bằng 0 vào năm 2050, '
         'nhu cầu về Neodymium, Praseodymium và Dysprosium sẽ tăng gấp 3–6 lần so với hiện nay do '
         'bùng nổ xe điện và điện gió toàn cầu.'),
        ('Quốc phòng và Hàng không vũ trụ:', 'Đất hiếm là thành phần không thể thiếu trong hệ thống '
         'dẫn đường tên lửa thông minh, động cơ máy bay chiến đấu (tiêm kích F-35 cần ~450 kg đất '
         'hiếm/chiếc), radar và hệ thống tác chiến điện tử hiện đại.'),
        ('Robot và Tự động hóa:', 'Các khớp nối Robot AI hình người cần động cơ servo nhỏ nhưng có '
         'lực xoắn cực lớn – điều chỉ nam châm đất hiếm mới đáp ứng được. Đây là nền tảng cho '
         'cuộc cách mạng Robot công nghiệp và dịch vụ.'),
        ('Công nghệ Lượng tử và Viễn thông:', 'Erbium (Er) được dùng làm bộ khuếch đại tín hiệu '
         'quang học (EDFA) trong cáp quang biển dưới đáy đại dương, đảm bảo internet toàn cầu không '
         'bị suy hao tín hiệu qua khoảng cách hàng nghìn km.'),
    ]
    for label, content in future:
        p = doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.25)
        bold_run = p.add_run(f'{label} '); bold_run.bold = True
        bold_run.font.name = 'Times New Roman'; bold_run.font.size = Pt(13)
        nr = p.add_run(content); nr.font.name = 'Times New Roman'; nr.font.size = Pt(13)

    add_horizontal_line(doc)

    # ─── CAUTION BOX ─────────────────────────────────────────────────────────
    doc.add_heading('IV. CẢNH BÁO CHIẾN LƯỢC', level=1)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = 'Table Grid'
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, 'FFF3CD')
    cell.paragraphs[0].clear()
    cp = cell.paragraphs[0]
    cp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    title_r = cp.add_run('⚠  VẤN ĐỀ MÔI TRƯỜNG VÀ ĐỊA CHÍNH TRỊ\n')
    title_r.bold = True; title_r.font.name = 'Times New Roman'; title_r.font.size = Pt(13)
    title_r.font.color.rgb = RGBColor(0xA0, 0x50, 0x00)
    body_r = cp.add_run(
        'Quá trình tinh chế đất hiếm sử dụng hóa chất độc hại và thải ra bùn có tính phóng xạ, '
        'đặt ra thách thức lớn về quản lý môi trường. Về địa chính trị, Trung Quốc đang kiểm soát '
        'khoảng 60% năng lực khai thác và hơn 85% năng lực tinh chế đất hiếm toàn cầu. Việc tự chủ '
        'quy trình phân tách và xây dựng công nghệ tinh chế xanh đang là bài toán an ninh quốc gia '
        'cấp bách của Mỹ, EU, Nhật Bản. Đây cũng là cơ hội chiến lược cho Việt Nam – quốc gia có '
        'trữ lượng đất hiếm lớn thứ 2 thế giới (khoảng 22 triệu tấn).'
    )
    body_r.font.name = 'Times New Roman'; body_r.font.size = Pt(13)

    # ─── CONCLUSION ──────────────────────────────────────────────────────────
    doc.add_heading('V. KẾT LUẬN', level=1)
    conc = doc.add_paragraph()
    conc.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    conc.paragraph_format.first_line_indent = Cm(1.25)
    cr = conc.add_run(
        'Đất hiếm không chỉ là nguyên liệu công nghiệp thông thường – chúng là nền tảng vật chất '
        'không thể thay thế của cuộc cách mạng công nghệ lần thứ tư và quá trình chuyển đổi năng '
        'lượng toàn cầu. Quốc gia nào làm chủ được chuỗi giá trị đất hiếm từ khai thác, tinh chế '
        'đến sản xuất vật liệu chức năng sẽ nắm trong tay đòn bẩy quyền lực chiến lược trong thế '
        'kỷ 21.'
    )
    cr.font.name = 'Times New Roman'; cr.font.size = Pt(13)

    # ─── SAVE ────────────────────────────────────────────────────────────────
    out_path = r'C:\Users\QUOC TU\Documents\antigravity\MEDIA\Bao_Cao_Dat_Hiem_Chuyen_Gia.docx'
    doc.save(out_path)
    print(f'✅ Đã xuất file Word thành công!\n📁 Đường dẫn: {out_path}')

if __name__ == '__main__':
    create_ree_document()
