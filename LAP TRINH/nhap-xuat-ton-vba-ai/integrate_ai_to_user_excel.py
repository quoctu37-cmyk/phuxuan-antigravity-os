import openpyxl
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

def integrate_excel():
    user_file = r"c:\Users\QUOC TU\Documents\antigravity\LẬP TRÌNH\XNT_Vật tư.xlsx"
    output_file = r"c:\Users\QUOC TU\Documents\antigravity\LẬP TRÌNH\XNT_Vật tư_AI.xlsx"
    
    if not os.path.exists(user_file):
        print(f"Error: File not found at {user_file}")
        return

    print("Loading user workbook (XNT_Vật tư.xlsx)...")
    wb = openpyxl.load_workbook(user_file)
    
    # Check if CauHinh sheet already exists
    if "CauHinh" in wb.sheetnames:
        print("Removing existing CauHinh sheet...")
        del wb["CauHinh"]
        
    print("Creating beautifully styled CauHinh sheet...")
    ws_config = wb.create_sheet(title="CauHinh")
    ws_config.views.sheetView[0].showGridLines = True
    
    # ----------------------------------------------------
    # STYLING DEFINITIONS (Harmonious Modern Palette)
    # ----------------------------------------------------
    font_family = "Segoe UI"
    color_primary = "1E293B"      # Dark Slate Blue (Header background)
    color_secondary = "3B82F6"    # Elegant Blue (Accent)
    color_accent = "F8FAFC"       # Light Slate (Alternate row / Card bg)
    color_border = "E2E8F0"       # Subtle border
    color_white = "FFFFFF"
    color_text_muted = "64748B"   # Muted gray text
    
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    
    font_title = Font(name=font_family, size=16, bold=True, color="0F172A")
    font_subtitle = Font(name=font_family, size=9, italic=True, color=color_text_muted)
    font_body = Font(name=font_family, size=10, color="334155")
    font_body_bold = Font(name=font_family, size=10, bold=True, color="334155")
    font_caption = Font(name=font_family, size=9, color=color_text_muted)
    
    fill_button = PatternFill(start_color="10B981", end_color="10B981", fill_type="solid") # Emerald Green
    fill_config_label = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    
    thin_side = Side(border_style="thin", color=color_border)
    border_all = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    
    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    align_right = Alignment(horizontal="right", vertical="center")

    # Title in CauHinh sheet
    ws_config["B2"] = "CẤU HÌNH THÔNG TIN AI (GEMINI)"
    ws_config["B2"].font = font_title
    ws_config["B3"] = "Vui lòng thiết lập khóa kết nối API và Prompt câu lệnh tại đây"
    ws_config["B3"].font = font_subtitle
    
    ws_config.row_dimensions[2].height = 24
    ws_config.row_dimensions[3].height = 18

    # Row 5: API Key Config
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
    
    # Row 6: Prompt Config
    ws_config["B6"] = "Prompt AI Tùy Chỉnh:"
    ws_config["B6"].font = font_body_bold
    ws_config["B6"].alignment = align_left
    ws_config["B6"].fill = fill_config_label
    ws_config["B6"].border = border_all
    
    # Structured Prompt specifically tailored to user's NHẬP LIỆU sheet columns
    default_prompt = (
        "Bạn là trợ lý ảo trích xuất dữ liệu vật tư chuyên nghiệp.\n"
        "Nhiệm vụ: Hãy đọc kỹ ảnh chụp phiếu (nhập kho, xuất kho, giao hàng, hóa đơn...) được gửi kèm và trích xuất dữ liệu của phiếu này thành cấu trúc văn bản thuần túy theo định dạng chính xác bên dưới.\n\n"
        "Yêu cầu định dạng đầu ra PHẢI đúng 100% cấu trúc này:\n"
        "[VOUCHER]\n"
        "SoPhieu: [Số chứng từ trích xuất từ ảnh, ví dụ: N0012 hoặc X0256. Nếu không thấy số chứng từ, hãy tự đánh mã theo dạng N_YYYYMMDD_HHMM hoặc X_YYYYMMDD_HHMM tùy theo loại phiếu nhập hay xuất]\n"
        "Ngay: [Ngày tháng chứng từ dạng YYYY-MM-DD, ví dụ: 2025-01-06. Nếu không có năm, giả định năm hiện tại 2025]\n"
        "NguoiGiaoNhan: [Tên người hoặc đơn vị giao nhận hàng hóa, ví dụ: Nguyễn Quốc Việt]\n"
        "DienGiai: [Tóm tắt nội dung giao dịch ngắn gọn, ví dụ: Nhập kho vật tư, Xuất cho đội sửa chữa...]\n"
        "MaHangMuc: [Mã hạng mục nếu có, ví dụ: HM002. Nếu không có để trống]\n"
        "TenHangMuc: [Tên hạng mục nếu có, ví dụ: Vật tư sửa chữa. Nếu không có để trống]\n"
        "[ITEMS]\n"
        "MaVatTu: [Mã hàng hóa từ ảnh, ví dụ: t30, loc1183, P8813. Nếu không có mã thì hãy để trống] | TenVatTu: [Tên hàng hóa chính xác, ví dụ: Dầu cầu t30] | DonViTinh: [ĐVT, ví dụ: Lít, Cái, Bộ, Kg...] | SoLuong: [Chỉ ghi số lượng dạng số, ví dụ: 20] | GhiChu: [Mô tả thêm nếu có]\n"
        "[END]\n\n"
        "Chú ý:\n"
        "- Không thêm bất cứ lời bình luận, markdown (như ```text), hay văn bản giải thích nào khác ngoài cấu trúc trên.\n"
        "- Nếu phiếu có nhiều dòng vật tư, hãy liệt kê đầy đủ từng dòng dưới thẻ [ITEMS]. Mỗi vật tư trên 1 dòng.\n"
        "- Đảm bảo số lượng chỉ chứa số thuần túy (ví dụ: ghi '20', không ghi '20 Lít').\n"
        "- Hãy tự phân tích tính chất của phiếu: nếu là phiếu nhập kho, phiếu giao hàng của NCC giao cho đơn vị thì SoPhieu có tiền tố N. Nếu là phiếu xuất kho, phiếu cấp phát vật tư cho đội sửa chữa thì SoPhieu có tiền tố X."
    )
    
    ws_config["C6"] = default_prompt
    ws_config["C6"].font = font_caption
    ws_config["C6"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws_config["C6"].border = border_all
    ws_config.row_dimensions[6].height = 240
    
    # Instructions Box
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
        "5. Lưu ý: API Key của Gemini là hoàn toàn miễn phí và cực kỳ nhanh với mô hình Gemini 2.5 Flash.",
        "6. Khi đã hoàn tất: chuyển lại Sheet 'NHẬP LIỆU', nhấp chuột phải vào nút 'QUÉT ẢNH & NHẬP LIỆU' -> Assign Macro -> Chọn 'BatDauNhapLieuTuAnh'."
    ]
    
    for idx, inst in enumerate(instructions, start=9):
        ws_config.merge_cells(start_row=idx, start_column=2, end_row=idx, end_column=3)
        cell = ws_config.cell(row=idx, column=2)
        cell.value = inst
        cell.font = font_body
        cell.alignment = align_left
        bottom_border = thin_side if idx == 14 else Side(style=None)
        cell.border = Border(left=thin_side, right=thin_side, top=Side(style=None), bottom=bottom_border)
        ws_config.row_dimensions[idx].height = 20

    ws_config.column_dimensions['B'].width = 25
    ws_config.column_dimensions['C'].width = 85

    # ----------------------------------------------------
    # ADD ACTION BUTTON REFERENCE TO NHẬP LIỆU SHEET
    # ----------------------------------------------------
    print("Adding action button reference in NHẬP LIỆU sheet...")
    ws_data = wb["NHẬP LIỆU"]
    
    # We will merge cells N2:P3 in the NHẬP LIỆU sheet to style a beautiful green reference button cell block
    ws_data.merge_cells("N2:P3")
    btn_cell = ws_data["N2"]
    btn_cell.value = "📸 QUÉT ẢNH & NHẬP LIỆU"
    btn_cell.font = Font(name=font_family, size=11, bold=True, color=color_white)
    btn_cell.fill = fill_button
    btn_cell.alignment = align_center
    
    # Style the button borders in NHẬP LIỆU sheet
    for r in range(2, 4):
        for c in range(14, 17): # Columns N (14), O (15), P (16)
            cell = ws_data.cell(row=r, column=c)
            cell.border = Border(
                top=Side(style='thin', color='047857'),
                bottom=Side(style='thin', color='047857'),
                left=Side(style='thin', color='047857'),
                right=Side(style='thin', color='047857')
            )
            if (r, c) != (2, 14):
                cell.fill = fill_button
                
    # Save the file
    print("Saving modified workbook...")
    wb.save(output_file)
    print("Workbook integration completed successfully!")

if __name__ == "__main__":
    integrate_excel()
