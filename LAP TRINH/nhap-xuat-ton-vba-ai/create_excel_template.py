import os
import sys

def create_excel():
    try:
        import openpyxl
    except ImportError:
        print("openpyxl is not installed. Installing it now...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl"])
        import openpyxl

    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    print("Creating Excel workbook...")
    wb = openpyxl.Workbook()
    
    # ----------------------------------------------------
    # STYLING DEFINITIONS (Harmonious Modern Palette)
    # ----------------------------------------------------
    font_family = "Segoe UI"
    
    # Colors
    color_primary = "1E293B"      # Dark Slate Blue (Header background)
    color_secondary = "3B82F6"    # Elegant Blue (Accent)
    color_accent = "F8FAFC"       # Light Slate (Alternate row / Card bg)
    color_border = "E2E8F0"       # Subtle border
    color_white = "FFFFFF"
    color_text_muted = "64748B"   # Muted gray text
    
    # Fonts
    font_title = Font(name=font_family, size=16, bold=True, color="0F172A")
    font_subtitle = Font(name=font_family, size=9, italic=True, color=color_text_muted)
    font_section = Font(name=font_family, size=12, bold=True, color=color_primary)
    font_header = Font(name=font_family, size=10, bold=True, color=color_white)
    font_body = Font(name=font_family, size=10, color="334155")
    font_body_bold = Font(name=font_family, size=10, bold=True, color="334155")
    font_caption = Font(name=font_family, size=9, color=color_text_muted)
    
    # Fills
    fill_header = PatternFill(start_color=color_primary, end_color=color_primary, fill_type="solid")
    fill_accent = PatternFill(start_color=color_accent, end_color=color_accent, fill_type="solid")
    fill_button = PatternFill(start_color="10B981", end_color="10B981", fill_type="solid") # Emerald Green for action button
    fill_config_label = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    
    # Borders
    thin_side = Side(border_style="thin", color=color_border)
    border_all = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    border_bottom_double = Border(bottom=Side(border_style="double", color="0F172A"))
    
    # Alignments
    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    align_right = Alignment(horizontal="right", vertical="center")
    align_button = Alignment(horizontal="center", vertical="center")

    # ====================================================
    # SHEET 1: NhatKy (Materials Log Sheet)
    # ====================================================
    ws_log = wb.active
    ws_log.title = "NhatKy"
    ws_log.views.sheetView[0].showGridLines = True
    
    # Title & Subtitle
    ws_log["B2"] = "NHẬT KÝ NHẬP XUẤT VẬT TƯ - TỰ ĐỘNG BẰNG AI"
    ws_log["B2"].font = font_title
    ws_log["B3"] = "Chọn hình ảnh phiếu vật tư để tự động quét và nhập liệu tức thì"
    ws_log["B3"].font = font_subtitle
    
    # Visual "Button" for user action (users will assign the macro to a Shape, but we style a cell block as a button for aesthetic reference)
    ws_log.merge_cells("I2:K3")
    btn_cell = ws_log["I2"]
    btn_cell.value = "📸 QUÉT ẢNH & NHẬP LIỆU"
    btn_cell.font = Font(name=font_family, size=11, bold=True, color=color_white)
    btn_cell.fill = fill_button
    btn_cell.alignment = align_center
    
    # Style the merged button borders
    for r in range(2, 4):
        for c in range(9, 12):
            cell = ws_log.cell(row=r, column=c)
            cell.border = Border(
                top=Side(style='thin', color='047857'),
                bottom=Side(style='thin', color='047857'),
                left=Side(style='thin', color='047857'),
                right=Side(style='thin', color='047857')
            )
            if (r, c) != (2, 9):
                cell.fill = fill_button

    # Headers (Row 4)
    headers = [
        "STT", "Ngày Phiếu", "Số Phiếu", "Loại GD", 
        "Mã Vật Tư", "Tên Vật Tư", "ĐVT", "Số Lượng", 
        "Đơn Giá", "Thành Tiền", "Ghi Chú", "Đường Dẫn Ảnh", "Trạng Thái"
    ]
    
    for col_idx, header in enumerate(headers, start=1):
        cell = ws_log.cell(row=4, column=col_idx)
        cell.value = header
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = border_all
    
    ws_log.row_dimensions[4].height = 28
    ws_log.row_dimensions[2].height = 20
    ws_log.row_dimensions[3].height = 18

    # Add a sample data row for illustration (Row 5)
    sample_data = [
        "=ROW()-4", "2026-05-31", "PNK-20260531-01", "Nhập",
        "VT-001", "Thép cuộn phi 8", "Kg", 500, 
        15000, "=H5*I5", "Vật tư mẫu nhập kho A", "C:\\Example\\phieu.jpg", "Mẫu (Excel)"
    ]
    
    for col_idx, val in enumerate(sample_data, start=1):
        cell = ws_log.cell(row=5, column=col_idx)
        cell.value = val
        cell.font = font_body
        cell.border = border_all
        
        # Formats
        if col_idx in [1, 2, 3, 4, 5, 7, 13]:
            cell.alignment = align_center
        elif col_idx in [6, 11, 12]:
            cell.alignment = align_left
        elif col_idx in [8, 9, 10]:
            cell.alignment = align_right
            if col_idx in [8, 9, 10]:
                cell.number_format = "#,##0"

    ws_log.row_dimensions[5].height = 22

    # Column Widths Setup for Sheet 1
    widths_log = {
        'A': 6,   # STT
        'B': 14,  # Ngày Phiếu
        'C': 18,  # Số Phiếu
        'D': 11,  # Loại GD
        'E': 14,  # Mã Vật Tư
        'F': 28,  # Tên Vật Tư
        'G': 10,  # ĐVT
        'H': 12,  # Số Lượng
        'I': 14,  # Đơn Giá
        'J': 16,  # Thành Tiền
        'K': 25,  # Ghi Chú
        'L': 25,  # Đường Dẫn Ảnh
        'M': 16   # Trạng Thái
    }
    
    for col_letter, width in widths_log.items():
        ws_log.column_dimensions[col_letter].width = width

    # ====================================================
    # SHEET 2: CauHinh (Configuration Sheet)
    # ====================================================
    ws_config = wb.create_sheet(title="CauHinh")
    ws_config.views.sheetView[0].showGridLines = True
    
    # Title
    ws_config["B2"] = "CẤU HÌNH THÔNG TIN AI (GEMINI)"
    ws_config["B2"].font = font_title
    ws_config["B3"] = "Vui lòng thiết lập khóa kết nối API và Prompt câu lệnh tại đây"
    ws_config["B3"].font = font_subtitle
    
    ws_config.row_dimensions[2].height = 24
    ws_config.row_dimensions[3].height = 18

    # Labels and Values layout
    # Row 5: API Key
    ws_config["B5"] = "Google Gemini API Key:"
    ws_config["B5"].font = font_body_bold
    ws_config["B5"].alignment = align_left
    ws_config["B5"].fill = fill_config_label
    ws_config["B5"].border = border_all
    
    ws_config["C5"] = "Nhập_API_Key_Của_Bạn_Vào_Đây" # Placeholder
    ws_config["C5"].font = Font(name=font_family, size=10, color="1E3A8A", italic=True)
    ws_config["C5"].alignment = align_left
    ws_config["C5"].border = border_all
    ws_config.row_dimensions[5].height = 25
    
    # Row 6: Prompt
    ws_config["B6"] = "Prompt AI Tùy Chỉnh:"
    ws_config["B6"].font = font_body_bold
    ws_config["B6"].alignment = align_left
    ws_config["B6"].fill = fill_config_label
    ws_config["B6"].border = border_all
    
    # Default prompt text
    default_prompt = (
        "Bạn là trợ lý ảo trích xuất dữ liệu vật tư chuyên nghiệp.\n"
        "Nhiệm vụ: Hãy đọc kỹ ảnh chụp phiếu (nhập kho, xuất kho, giao hàng, hóa đơn...) được gửi kèm và trích xuất dữ liệu của phiếu này thành cấu trúc văn bản thuần túy theo định dạng chính xác bên dưới.\n\n"
        "Yêu cầu định dạng đầu ra PHẢI đúng 100% cấu trúc này:\n"
        "[VOUCHER]\n"
        "SoPhieu: [Số phiếu trích xuất được từ ảnh, nếu không thấy thì tự đặt dạng PNK_YYYYMMDD_HHMM hoặc PXK_YYYYMMDD_HHMM tùy theo loại phiếu nhập hay xuất]\n"
        "Ngay: [Ngày lập phiếu dạng YYYY-MM-DD, ví dụ: 2026-05-31. Nếu không thấy ghi rõ năm, hãy giả định năm hiện tại 2026]\n"
        "LoaiGiaoDich: [Nhập hoặc Xuất - Hãy tự phân tích nội dung phiếu: nếu là phiếu giao cho mình, phiếu nhập kho thì ghi 'Nhập', nếu là phiếu xuất kho, phiếu giao hàng cho khách thì ghi 'Xuất']\n"
        "[ITEMS]\n"
        "MaVatTu: [Mã vật tư từ ảnh, nếu không có mã hãy để trống] | TenVatTu: [Tên vật tư A] | DonViTinh: [ĐVT, ví dụ: Kg, Cái, Bao...] | SoLuong: [Chỉ ghi số, ví dụ: 50] | DonGia: [Chỉ ghi số, ví dụ: 12000, nếu không có đơn giá hãy để trống hoặc ghi 0] | GhiChu: [Mô tả thêm nếu có]\n"
        "[END]\n\n"
        "Chú ý:\n"
        "- Không thêm bất cứ lời bình luận, markdown (như ```text), hay văn bản giải thích nào khác ngoài cấu trúc trên.\n"
        "- Nếu phiếu có nhiều dòng vật tư, hãy liệt kê đầy đủ từng dòng dưới thẻ [ITEMS]. Mỗi vật tư trên 1 dòng.\n"
        "- Đảm bảo các số lượng, đơn giá chỉ chứa ký tự số (không có chữ cái hay đơn vị đi kèm, ví dụ: ghi '150', không ghi '150 kg')."
    )
    
    ws_config["C6"] = default_prompt
    ws_config["C6"].font = font_caption
    ws_config["C6"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws_config["C6"].border = border_all
    ws_config.row_dimensions[6].height = 200
    
    # Instructions Box (Rows 8-15)
    ws_config.merge_cells("B8:C8")
    ws_config["B8"] = "💡 HƯỚNG DẪN LẤY GEMINI API KEY MIỄN PHÍ"
    ws_config["B8"].font = Font(name=font_family, size=11, bold=True, color="1E3A8A")
    ws_config["B8"].fill = PatternFill(start_color="EFF6FF", end_color="EFF6FF", fill_type="solid")
    ws_config["B8"].alignment = align_left
    ws_config["B8"].border = Border(top=thin_side, left=thin_side, right=thin_side)
    ws_config.row_dimensions[8].height = 24
    
    instructions = [
        "1. Truy cập trang web: https://aistudio.google.com/ (Đăng nhập bằng tài khoản Gmail của bạn).",
        "2. Click chọn nút 'Get API key' ở góc trên bên trái.",
        "3. Click chọn 'Create API key' -> Chọn dự án sẵn có hoặc tạo mới -> Nhấp 'Create API key in new project'.",
        "4. Copy khóa API vừa được tạo (chuỗi ký tự dài bắt đầu bằng 'AIzaSy...') và dán vào ô C5 ở sheet này.",
        "5. Lưu ý: API Key của Gemini là miễn phí với hạn mức rất rộng (15 yêu cầu/phút), hoàn toàn đủ cho nhu cầu theo dõi nội bộ của bạn.",
        "6. Khi đã hoàn tất: chuyển lại Sheet 'NhatKy', nhấp chuột phải vào nút 'QUÉT ẢNH & NHẬP LIỆU' -> Assign Macro -> Chọn 'BatDauNhapLieuTuAnh'."
    ]
    
    for idx, inst in enumerate(instructions, start=9):
        ws_config.merge_cells(start_row=idx, start_column=2, end_row=idx, end_column=3)
        cell = ws_config.cell(row=idx, column=2)
        cell.value = inst
        cell.font = font_body
        cell.alignment = align_left
        
        # Apply borders to instructions box
        left_border = thin_side if idx == 9 else Side(style=None)
        bottom_border = thin_side if idx == 14 else Side(style=None)
        cell.border = Border(
            left=thin_side, 
            right=thin_side, 
            top=Side(style=None), 
            bottom=bottom_border
        )
        ws_config.row_dimensions[idx].height = 20

    # Column Widths Setup for Sheet 2
    ws_config.column_dimensions['B'].width = 25
    ws_config.column_dimensions['C'].width = 85

    # ----------------------------------------------------
    # SAVE THE WORKBOOK
    # ----------------------------------------------------
    filename = "QuanLyNhapXuatTon_AI.xlsx"
    # Create the folder if it does not exist
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    wb.save(filepath)
    print(f"Workbook saved successfully: {filename}")
    return filepath

if __name__ == "__main__":
    create_excel()
