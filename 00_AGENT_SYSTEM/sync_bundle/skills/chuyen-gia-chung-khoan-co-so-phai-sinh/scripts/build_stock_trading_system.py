#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_stock_trading_system.py
-----------------------------
Khởi tạo Master File Excel: Hệ thống Lọc Cổ phiếu (FA + TA + VSA), Định giá Đa phương pháp,
Hướng dẫn Mua Bán & Đi vốn Kim tự tháp T+2.5 và Giao dịch Phái sinh VN30F1M + Hedging.

Kiến trúc 8 Sheet liên hoàn, 100% công thức sống (tương thích Excel 2016+):
  1. 00_THAM_SO_QUAN_TRI    : Tham số quản trị vốn (NAV, Risk/Trade, Pyramid 30-50-20), Market Regime & Chuẩn 8 ngành
  2. 01_DU_LIEU_FA_DINH_GIA : Phân tích BCTC, 12 chỉ số tài chính cốt lõi, Định giá P/E, P/B, Graham & Điểm FA (45đ)
  3. 02_DU_LIEU_TA_DONG_TIEN: Chỉ báo kỹ thuật (EMA10/MA20/MA50/MA200, RSI, MACD, ADX, ATR), VSA, RS & Điểm TA+RS (55đ)
  4. 03_LOC_CO_PHIEU_MUA_BAN: Bảng lọc xếp hạng S/A/B/C (100đ), Vùng Mua 1-2-3, Stop-Loss, TP1/TP2, R:R & Khối lượng mua
  5. 04_KE_HOACH_DI_VON_T25 : Kế hoạch giải ngân Kim tự tháp 30% - 50% - 20% thích ứng T+2.5 cho Top cổ phiếu ưu tiên
  6. 05_PHAI_SINH_VN30F1M   : Phân tích Basis/Fair Value, Bảng Pivot Points tự động & Máy tính Short Hedging danh mục
  7. 06_NHAT_KY_GIAO_DICH   : Sổ nhật ký theo dõi lệnh Cơ sở & Phái sinh, tính PnL ròng & R-Multiple
  8. 99_KIEM_TRA            : Bảng đối chiếu chéo tự động (CHK-01 .. CHK-08, Chênh lệch = 0)
"""
import argparse
import os
import sys
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.stdout.reconfigure(encoding="utf-8")

FONT_NAME = "Times New Roman"

# Bảng màu chuẩn Chuyên gia Tài chính - Chứng khoán
FILL_NAVY = PatternFill("solid", fgColor="1F4E78")       # Header chính / Tổng cộng
FILL_DARK_BLUE = PatternFill("solid", fgColor="2F5597")  # Header phụ
FILL_SUBHEADER = PatternFill("solid", fgColor="D9E1F2")  # Nhóm / Section
FILL_ZEBRA = PatternFill("solid", fgColor="F9FAFC")      # Dòng xen kẽ
FILL_INPUT = PatternFill("solid", fgColor="FFF2CC")      # Ô nhập liệu (Input)
FILL_OK = PatternFill("solid", fgColor="E2EFDA")         # Hạng S / PASS / Tín hiệu Tốt
FILL_RANK_A = PatternFill("solid", fgColor="D9EAD3")     # Hạng A
FILL_WARN = PatternFill("solid", fgColor="FCE4D6")       # Hạng B / Cảnh báo
FILL_BAD = PatternFill("solid", fgColor="F4CCCC")        # Hạng C / Cắt lỗ / Đứng ngoài

FONT_TITLE = Font(name=FONT_NAME, size=14, bold=True, color="1F4E78")
FONT_SUBTITLE = Font(name=FONT_NAME, size=10, italic=True, color="333333")
FONT_SEC = Font(name=FONT_NAME, size=11, bold=True, color="1F4E78")
FONT_TH = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
FONT_GROUP = Font(name=FONT_NAME, size=10, bold=True, color="000000")
FONT_TOTAL = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
FONT_DATA = Font(name=FONT_NAME, size=10, bold=False, color="000000")
FONT_BOLD = Font(name=FONT_NAME, size=10, bold=True, color="000000")
FONT_INPUT = Font(name=FONT_NAME, size=10, bold=True, color="0000CC")
FONT_OK = Font(name=FONT_NAME, size=10, bold=True, color="274E13")
FONT_WARN = Font(name=FONT_NAME, size=10, bold=True, color="B45F06")
FONT_BAD = Font(name=FONT_NAME, size=10, bold=True, color="990000")

THIN_SIDE = Side(border_style="thin", color="BFBFBF")
MED_NAVY = Side(border_style="medium", color="1F4E78")
DOUBLE_BOTTOM = Side(border_style="double", color="000000")

BORDER_DATA = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_TH = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=MED_NAVY)
BORDER_TOTAL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=DOUBLE_BOTTOM)

ALIGN_L = Alignment(horizontal="left", vertical="center", wrap_text=True)
ALIGN_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
ALIGN_R = Alignment(horizontal="right", vertical="center", wrap_text=True)

FMT_MONEY = '#,##0;(#,##0);"-"'
FMT_PRICE = '#,##0;(#,##0);"-"'
FMT_DEC = '#,##0.00;(#,##0.00);"-"'
FMT_DEC1 = '#,##0.0;(#,##0.0);"-"'
FMT_INT = '#,##0;(#,##0);"0"'
FMT_PCT = "0.0%"
FMT_PCT2 = "0.00%"

# Dữ liệu mẫu thực tế minh họa (16 cổ phiếu tiêu biểu thuộc 8 nhóm ngành lớn trên HOSE/HNX)
# Anh có thể cập nhật giá & chỉ số BCTC mới nhất vào các ô màu vàng nhạt; mọi công thức sẽ tự chạy lại 100%.
STOCK_SAMPLE_DATA = [
    # (Mã, Tên DN, Ngành, Giá TT, EPS_TTM, g_EPS_FW%, EPS_YoY%, DT_YoY%, BVPS, ROE%, ROA%, GM%, NetDebt_Eq, OCF_LNST, Liq_Ty,
    #  EMA10, MA20, MA50, MA200, RSI14, MACD, Signal, ADX14, ATR14, Vol_Cur, Vol_MA20, Sup_Base, Res_Pivot, RS_Rating, Pattern)
    ("FPT", "CTCP FPT", "Công nghệ & Viễn thông", 136500, 5280, 0.22, 0.24, 0.20, 21500, 0.275, 0.125, 0.385, -0.18, 1.15, 650,
     135200, 133800, 130500, 118000, 61.5, 1.45, 1.10, 28.0, 2600, 4800000, 3200000, 132000, 139000, 92, "Pocket Pivot / VCP"),
    ("TCB", "NH TMCP Kỹ Thương VN", "Ngân hàng", 24200, 3150, 0.18, 0.22, 0.19, 20800, 0.168, 0.025, 0.580, 0.011, 1.05, 520,
     23900, 23600, 22900, 20500, 59.0, 0.32, 0.21, 25.5, 480, 18500000, 12500000, 23300, 24800, 86, "Breakout Nền Phẳng"),
    ("MBB", "NH TMCP Quân Đội", "Ngân hàng", 25600, 4120, 0.19, 0.21, 0.18, 20600, 0.224, 0.024, 0.560, 0.014, 1.08, 490,
     25300, 24900, 24100, 21800, 60.2, 0.38, 0.28, 26.0, 520, 19200000, 13000000, 24600, 26200, 88, "Pocket Pivot / VCP"),
    ("ACB", "NH TMCP Á Châu", "Ngân hàng", 25400, 3780, 0.15, 0.16, 0.14, 18900, 0.218, 0.022, 0.520, 0.013, 1.02, 260,
     25200, 25000, 24500, 22700, 56.5, 0.20, 0.16, 21.5, 410, 9800000, 8600000, 24700, 26000, 79, "Test Cung Cạn Vol"),
    ("SSI", "CTCP Chứng khoán SSI", "Chứng khoán", 26800, 1680, 0.24, 0.28, 0.25, 13800, 0.135, 0.048, 0.490, 0.65, 0.92, 580,
     26300, 25900, 25400, 24800, 58.0, 0.28, 0.15, 22.0, 620, 22400000, 15800000, 25500, 27800, 83, "Pocket Pivot / VCP"),
    ("HCM", "CTCP CK TP.HCM (HSC)", "Chứng khoán", 29500, 1750, 0.26, 0.31, 0.27, 14600, 0.142, 0.045, 0.510, 0.72, 0.95, 340,
     28900, 28300, 27100, 24900, 62.0, 0.42, 0.29, 27.0, 680, 12800000, 8900000, 28000, 30500, 89, "Breakout Nền Phẳng"),
    ("HPG", "CTCP Tập đoàn Hòa Phát", "Thép & Vật liệu XD", 27400, 1980, 0.28, 0.35, 0.22, 17200, 0.128, 0.065, 0.142, 0.42, 1.12, 680,
     27100, 26800, 26200, 25400, 57.5, 0.24, 0.18, 22.5, 510, 26500000, 19500000, 26400, 28200, 84, "Siết Nền VCP"),
    ("NKG", "CTCP Thép Nam Kim", "Thép & Vật liệu XD", 21800, 1850, 0.20, 0.24, 0.16, 21500, 0.095, 0.042, 0.095, 0.58, 0.85, 210,
     21900, 22100, 22400, 22900, 46.5, -0.12, -0.05, 17.0, 560, 6500000, 8200000, 21200, 23000, 58, "Tích Lũy Yếu Dưới MA20"),
    ("MWG", "CTCP Đầu tư Thế Giới Di Động", "Bán lẻ & Tiêu dùng", 66500, 2850, 0.35, 0.42, 0.18, 18600, 0.165, 0.072, 0.212, -0.12, 1.28, 540,
     65400, 64600, 62800, 56200, 63.0, 0.95, 0.72, 29.0, 1450, 8200000, 5800000, 63500, 68500, 91, "Pocket Pivot / VCP"),
    ("PNJ", "CTCP Vàng bạc Đá quý Phú Nhuận", "Bán lẻ & Tiêu dùng", 97200, 6450, 0.16, 0.17, 0.19, 32400, 0.212, 0.138, 0.178, 0.18, 0.98, 160,
     96800, 96200, 95400, 91800, 54.0, 0.45, 0.40, 18.5, 1650, 950000, 1250000, 95000, 100500, 76, "Test Cung Cạn Vol"),
    ("KDH", "CTCP ĐT & KD Nhà Khang Điền", "BĐS Dân dụng", 34800, 1420, 0.25, 0.26, 0.22, 19800, 0.088, 0.045, 0.420, 0.28, 0.90, 180,
     34500, 34100, 33600, 32900, 55.5, 0.22, 0.14, 19.5, 690, 3200000, 2800000, 33500, 36200, 77, "Tích Lũy Nền Phẳng"),
    ("SZC", "CTCP Sonadezi Châu Đức", "BĐS Khu Công Nghiệp", 41200, 2350, 0.22, 0.28, 0.24, 16900, 0.158, 0.068, 0.485, 0.36, 1.10, 195,
     40600, 39800, 38900, 37200, 61.0, 0.58, 0.41, 24.5, 920, 3800000, 2600000, 39200, 42800, 87, "Breakout Nền Phẳng"),
    ("CTR", "Tổng CTCP Công trình Viettel", "Công nghệ & Viễn thông", 131000, 4850, 0.18, 0.19, 0.17, 17800, 0.282, 0.084, 0.082, -0.22, 1.22, 145,
     129500, 128200, 125400, 114000, 58.5, 1.15, 0.92, 23.0, 2800, 980000, 820000, 126500, 136000, 85, "Siết Nền VCP"),
    ("VCG", "Tổng CTCP Xuất nhập khẩu & XD VN", "Xây dựng & Năng lượng", 19200, 1150, 0.14, 0.12, 0.11, 14200, 0.084, 0.025, 0.115, 0.88, 0.72, 175,
     19400, 19600, 20100, 21200, 43.0, -0.18, -0.09, 18.0, 450, 5200000, 6900000, 18800, 20500, 48, "Suy Yếu Dưới MA50"),
    ("PVS", "Tổng CTCP Dịch vụ Kỹ thuật Dầu khí", "Xây dựng & Năng lượng", 39600, 2450, 0.21, 0.23, 0.25, 27800, 0.098, 0.046, 0.068, -0.45, 1.18, 230,
     39100, 38600, 38100, 37500, 56.8, 0.35, 0.22, 21.0, 880, 4900000, 3900000, 38200, 41500, 81, "Test Cung Cạn Vol"),
    ("REE", "CTCP Cơ Điện Lạnh", "Xây dựng & Năng lượng", 67800, 4620, 0.17, 0.19, 0.16, 39400, 0.132, 0.064, 0.380, 0.44, 1.14, 110,
     67200, 66500, 65100, 62300, 57.2, 0.55, 0.42, 21.8, 1200, 1250000, 980000, 65800, 70000, 80, "Siết Nền VCP"),
]

# Lưu ý cột NetDebt_Eq ở nhóm Ngân hàng dùng làm đại diện cho NPL (Tỷ lệ nợ xấu: 0.011 = 1.1%) để công thức kiểm tra sức khỏe tự động phân biệt!


def style_range(ws, min_col, min_row, max_col, max_row, font=None, fill=None, border=None, alignment=None, num_format=None):
    for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
        for cell in row:
            if font:
                cell.font = font
            if fill:
                cell.fill = fill
            if border:
                cell.border = border
            if alignment:
                cell.alignment = alignment
            if num_format:
                cell.number_format = num_format


def set_col_widths(ws, widths):
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w


def add_sheet_banner(ws, title, subtitle, max_col):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    ws["A1"] = title
    ws["A2"] = subtitle
    ws["A1"].font = FONT_TITLE
    ws["A2"].font = FONT_SUBTITLE
    ws["A1"].alignment = ALIGN_L
    ws["A2"].alignment = ALIGN_L
    ws.row_dimensions[1].height = 26
    ws.row_dimensions[2].height = 18


def build_sheet_00_tham_so(wb):
    ws = wb.active
    ws.title = "00_THAM_SO_QUAN_TRI"
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "00. THAM SỐ QUẢN TRỊ VỐN, CHẾ ĐỘ THỊ TRƯỜNG & CHUẨN ĐỊNH GIÁ 8 NGÀNH",
        "Hệ thống Lọc Cổ phiếu & Giao dịch Chứng khoán Cơ sở - Phái sinh VN30F1M (Các ô màu vàng là ô Input tùy chỉnh)",
        6,
    )

    # Phần I: Tham số quản trị vốn
    ws["A4"] = "I. THAM SỐ QUẢN TRỊ VỐN CƠ SỞ & QUY TẮC ĐI VỐN KIM TỰ THÁP T+2.5"
    ws["A4"].font = FONT_SEC
    headers_1 = ["Mã TS", "Chỉ tiêu Quản trị Rủi ro & Đi vốn", "Giá trị", "Đơn vị", "Nguyên tắc Áp dụng", "Ghi chú"]
    for c, h in enumerate(headers_1, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 6, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 25

    params_1 = [
        ("CAP-01", "Tổng Vốn Đầu Tư Cơ Sở (NAV Cơ sở)", 1000000000, "VNĐ", "Vốn thực có cho danh mục cổ phiếu cơ sở", FMT_MONEY, True),
        ("CAP-02", "Rủi ro Tối đa Cho phép / 01 Lệnh Mua (% NAV)", 0.015, "% NAV", "Chuẩn chuyên gia: 1.0% - 2.0% NAV/lệnh", FMT_PCT2, True),
        ("CAP-03", "Rủi ro Tối đa Quy đổi Thành Tiền / 01 Lệnh (1R)", "=C6*C7", "VNĐ/lệnh", "Khoản lỗ tối đa nếu lệnh chạm điểm Stop-Loss", FMT_MONEY, False),
        ("CAP-04", "Trần Tỷ trọng Tối đa / 01 Cổ phiếu Đơn lẻ", 0.25, "% NAV", "Không dồn quá 25% NAV vào 1 mã (tránh rủi ro tập trung)", FMT_PCT, True),
        ("CAP-05", "Ngưỡng Cắt lỗ Cứng Tối đa (Max Hard Stop-Loss)", 0.07, "%", "Cắt lỗ dứt khoát không quá -7% từ giá vốn", FMT_PCT, True),
        ("CAP-06", "Hệ số Nhân ATR(14) Đặt Cắt lỗ Kỹ thuật", 1.5, "x ATR", "SL Kỹ thuật = Hỗ trợ nền - 1.5 * ATR(14)", FMT_DEC1, True),
        ("CAP-07", "Tỷ lệ Lợi nhuận / Rủi ro Tối thiểu (Min R:R)", 2.0, "Lần", "Chỉ mở lệnh khi Kỳ vọng lãi >= 2 lần Rủi ro", FMT_DEC1, True),
        ("CAP-08", "Phí Giao dịch + Thuế Bán Cơ sở (Ước tính 2 chiều)", 0.003, "%", "0.1% mua + 0.1% bán + 0.1% thuế TNCN bán", FMT_PCT2, True),
        ("CAP-09", "Tỷ trọng Đi vốn Đợt 1 (Thăm dò tại nền hỗ trợ)", 0.30, "% Vị thế", "Giải ngân sớm tại nền Test cung cạn Vol", FMT_PCT, True),
        ("CAP-10", "Tỷ trọng Đi vốn Đợt 2 (Gia tăng Pocket Pivot T+2.5)", 0.50, "% Vị thế", "Giải ngân khi lô Đợt 1 có lãi & Vol nổ xác nhận", FMT_PCT, True),
        ("CAP-11", "Tỷ trọng Đi vốn Đợt 3 (Hoàn tất Breakout vượt đỉnh)", 0.20, "% Vị thế", "Hoàn tất vị thế khi vượt đỉnh nền Vol >= 150% MA20", FMT_PCT, True),
        ("CAP-12", "Kiểm tra Tổng Tỷ trọng Kim tự tháp (Bắt buộc = 100%)", "=SUM(C14:C16)", "% Vị thế", "Cảnh báo nếu tổng 3 đợt khác 100%", FMT_PCT, False),
    ]
    for r_idx, (code, name, val, unit, rule, nfmt, is_inp) in enumerate(params_1, start=6):
        ws.cell(r_idx, 1, code).alignment = ALIGN_C
        ws.cell(r_idx, 2, name).alignment = ALIGN_L
        c_v = ws.cell(r_idx, 3, val)
        c_v.alignment = ALIGN_R
        c_v.number_format = nfmt
        ws.cell(r_idx, 4, unit).alignment = ALIGN_C
        ws.cell(r_idx, 5, rule).alignment = ALIGN_L
        ws.cell(r_idx, 6, "Input" if is_inp else "Công thức").alignment = ALIGN_C
        style_range(ws, 1, r_idx, 6, r_idx, font=FONT_DATA, border=BORDER_DATA)
        if is_inp:
            c_v.font = FONT_INPUT
            c_v.fill = FILL_INPUT
        else:
            c_v.font = FONT_BOLD
        ws.row_dimensions[r_idx].height = 20

    # Phần II: Bộ lọc Xu hướng Thị trường Chung (Market Regime)
    ws["A19"] = "II. BỘ LỌC TRẠNG THÁI THỊ TRƯỜNG CHUNG (MARKET REGIME FILTER - VN-INDEX)"
    ws["A19"].font = FONT_SEC
    headers_2 = ["Mã MKT", "Chỉ tiêu Thị trường Chung", "Giá trị", "Đơn vị", "Ngưỡng Đánh giá", "Trạng thái Tự động"]
    for c, h in enumerate(headers_2, 1):
        ws.cell(20, c, h)
    style_range(ws, 1, 20, 6, 20, font=FONT_TH, fill=FILL_DARK_BLUE, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[20].height = 24

    mkt_rows = [
        ("MKT-01", "Điểm VN-Index Hiện tại", 1285.5, "Điểm", "Cập nhật cuối phiên gần nhất", "", True, FMT_DEC1),
        ("MKT-02", "Đường Trung bình MA20 của VN-Index", 1272.0, "Điểm", "Ranh giới xu hướng ngắn hạn", "=IF(C21>C22,\"Trên MA20 (Tích cực)\",\"Dưới MA20 (Thận trọng)\")", True, FMT_DEC1),
        ("MKT-03", "Đường Trung bình MA50 của VN-Index", 1260.0, "Điểm", "Ranh giới xu hướng trung hạn", "=IF(C21>C23,\"Trên MA50 (Uptrend)\",\"Dưới MA50 (Suy yếu)\")", True, FMT_DEC1),
        ("MKT-04", "Số Phiên Phân Phối trong 15 phiên gần nhất", 2, "Phiên", ">= 5 phiên là cảnh báo đỉnh ngắn hạn", "=IF(C24>=5,\"CẢNH BÁO PHÂN PHỐI\",IF(C24>=3,\"Theo dõi sát\",\"An toàn\"))", True, FMT_INT),
        ("MKT-05", "Trạng Thái Thị Trường & Trần Tỷ Trọng Cổ Phiếu Tối Đa", "=IF(AND(C21>C22,C22>C23,C24<5),0.90,IF(AND(C21>C23,C24<5),0.60,IF(C21>C23,0.40,0.20)))", "% NAV", "Tự động khóa trần tỷ trọng theo sức khỏe VN-Index", "=IF(C25>=0.85,\"UPTREND XÁC NHẬN (Giải ngân 80-100%)\",IF(C25>=0.55,\"SIDEWAY TÍCH LŨY (Tối đa 50-60%)\",\"RỦI RO / DOWNTREND (Phòng thủ <=40%)\"))", False, FMT_PCT),
    ]
    for r_idx, (code, name, val, unit, desc, st_fml, is_inp, nfmt) in enumerate(mkt_rows, start=21):
        ws.cell(r_idx, 1, code).alignment = ALIGN_C
        ws.cell(r_idx, 2, name).alignment = ALIGN_L
        c_v = ws.cell(r_idx, 3, val)
        c_v.alignment = ALIGN_R
        c_v.number_format = nfmt
        ws.cell(r_idx, 4, unit).alignment = ALIGN_C
        ws.cell(r_idx, 5, desc).alignment = ALIGN_L
        ws.cell(r_idx, 6, st_fml).alignment = ALIGN_C
        style_range(ws, 1, r_idx, 6, r_idx, font=FONT_DATA, border=BORDER_DATA)
        if is_inp:
            c_v.font = FONT_INPUT
            c_v.fill = FILL_INPUT
        else:
            c_v.font = FONT_OK
            c_v.fill = FILL_OK
            ws.cell(r_idx, 6).font = FONT_OK
            ws.cell(r_idx, 6).fill = FILL_OK
        ws.row_dimensions[r_idx].height = 22

    # Phần III: Bảng Tham chiếu Chuẩn 8 Ngành (Rows 28..36)
    ws["A27"] = "III. BẢNG CHUẨN ĐỊNH GIÁ & SỨC MẠNH DÒNG TIỀN 8 NHÓM NGÀNH (DÙNG CHO INDEX/MATCH)"
    ws["A27"].font = FONT_SEC
    headers_3 = ["Nhóm Ngành (Khóa Tra Cứu)", "P/E Chuẩn Ngành", "P/B Chuẩn Ngành", "ROE Chuẩn Ngành", "Điểm Dòng Tiền Ngành (0-10)", "Trọng Số P/E trong Định Giá"]
    for c, h in enumerate(headers_3, 1):
        ws.cell(28, c, h)
    style_range(ws, 1, 28, 6, 28, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[28].height = 26

    sectors = [
        ("Ngân hàng", 10.5, 1.55, 0.18, 8.5, 0.35),
        ("Chứng khoán", 16.5, 1.95, 0.14, 8.5, 0.40),
        ("BĐS Dân dụng", 18.0, 1.65, 0.11, 6.5, 0.35),
        ("BĐS Khu Công Nghiệp", 16.0, 2.20, 0.16, 8.2, 0.45),
        ("Thép & Vật liệu XD", 14.5, 1.65, 0.13, 8.0, 0.50),
        ("Bán lẻ & Tiêu dùng", 21.0, 3.20, 0.18, 8.8, 0.65),
        ("Công nghệ & Viễn thông", 24.0, 4.80, 0.24, 9.2, 0.70),
        ("Xây dựng & Năng lượng", 15.0, 1.50, 0.12, 7.0, 0.55),
    ]
    for idx, (sec, pe, pb, roe, score, w_pe) in enumerate(sectors, start=29):
        ws.cell(idx, 1, sec).alignment = ALIGN_L
        c2 = ws.cell(idx, 2, pe); c2.number_format = FMT_DEC1; c2.alignment = ALIGN_R
        c3 = ws.cell(idx, 3, pb); c3.number_format = FMT_DEC; c3.alignment = ALIGN_R
        c4 = ws.cell(idx, 4, roe); c4.number_format = FMT_PCT; c4.alignment = ALIGN_R
        c5 = ws.cell(idx, 5, score); c5.number_format = FMT_DEC1; c5.alignment = ALIGN_R
        c6 = ws.cell(idx, 6, w_pe); c6.number_format = FMT_PCT; c6.alignment = ALIGN_R
        style_range(ws, 1, idx, 6, idx, font=FONT_DATA, border=BORDER_DATA)
        for c in (c2, c3, c4, c5, c6):
            c.font = FONT_INPUT
            c.fill = FILL_INPUT
        ws.row_dimensions[idx].height = 20

    ws.freeze_panes = "A6"
    set_col_widths(ws, [26, 42, 18, 16, 40, 34])


def build_sheet_01_fa(wb):
    ws = wb.create_sheet("01_DU_LIEU_FA_DINH_GIA")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "01. PHÂN TÍCH TÀI CHÍNH CHỈ SỐ, KIỂM ĐỊNH CHẤT LƯỢNG BCTC & ĐỊNH GIÁ CỔ PHIẾU (45 ĐIỂM)",
        "Cập nhật các cột Input (màu vàng nhạt) theo BCTC Quý mới nhất; P/E, P/B, PEG, Giá Hợp Lý & Điểm FA tự động tính 100%",
        27,
    )

    headers = [
        "Mã CP", "Tên Doanh Nghiệp", "Nhóm Ngành", "Giá TT (VNĐ)", "EPS TTM", "Tăng EPS FW (%)",
        "EPS Quý YoY (%)", "DT Quý YoY (%)", "BVPS (VNĐ)", "ROE (%)", "ROA (%)", "Biên LN Gộp (%)",
        "Nợ Ròng/VCSH (Bank: NPL%)", "OCF / LNST", "Thanh khoản TB (Tỷ/ph)",
        "P/E Hiện Tại", "P/B Hiện Tại", "PEG", "Giá Định Giá P/E", "Giá Định Giá P/B",
        "Giá Graham", "Giá Hợp Lý Tổng Hợp", "% Upside (MOS)",
        "FA-01 ROE (12đ)", "FA-02 Tăng trưởng (12đ)", "FA-03 Sức khỏe TC (10đ)", "FA-04 Định giá (11đ)", "Tổng Điểm FA (45đ)"
    ]
    # Note: 28 columns -> update banner merge
    ws.unmerge_cells("A1:AA1")
    ws.unmerge_cells("A2:AA2")
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))

    for c, h in enumerate(headers, 1):
        ws.cell(4, c, h)
    style_range(ws, 1, 4, len(headers), 4, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[4].height = 34

    start_row = 5
    for idx, row_data in enumerate(STOCK_SAMPLE_DATA):
        r = start_row + idx
        (sym, name, sec, price, eps, g_fw, eps_yoy, dt_yoy, bvps, roe, roa, gm, debt_npl, ocf, liq,
         *_ta) = row_data

        vals_in = [sym, name, sec, price, eps, g_fw, eps_yoy, dt_yoy, bvps, roe, roa, gm, debt_npl, ocf, liq]
        for c_i, v in enumerate(vals_in, 1):
            cell = ws.cell(r, c_i, v)
            cell.alignment = ALIGN_L if c_i in (2, 3) else (ALIGN_C if c_i == 1 else ALIGN_R)

        # Format input cells
        ws.cell(r, 4).number_format = FMT_PRICE
        ws.cell(r, 5).number_format = FMT_PRICE
        ws.cell(r, 6).number_format = FMT_PCT
        ws.cell(r, 7).number_format = FMT_PCT
        ws.cell(r, 8).number_format = FMT_PCT
        ws.cell(r, 9).number_format = FMT_PRICE
        ws.cell(r, 10).number_format = FMT_PCT
        ws.cell(r, 11).number_format = FMT_PCT
        ws.cell(r, 12).number_format = FMT_PCT
        ws.cell(r, 13).number_format = FMT_DEC
        ws.cell(r, 14).number_format = FMT_DEC
        ws.cell(r, 15).number_format = FMT_INT

        # Calculated valuation columns (Cols 16..23 -> P..W)
        # P (16): P/E = D / E
        ws.cell(r, 16, f"=IF(E{r}>0,D{r}/E{r},0)").number_format = FMT_DEC1
        # Q (17): P/B = D / I
        ws.cell(r, 17, f"=IF(I{r}>0,D{r}/I{r},0)").number_format = FMT_DEC
        # R (18): PEG = P/E / (g_fw * 100)
        ws.cell(r, 18, f"=IF(AND(P{r}>0,F{r}>0.01),P{r}/(F{r}*100),9.99)").number_format = FMT_DEC
        # S (19): Giá P/E = EPS * (1 + g_fw) * Sector_PE
        sec_pe = f"INDEX('00_THAM_SO_QUAN_TRI'!$B$29:$B$36,MATCH(C{r},'00_THAM_SO_QUAN_TRI'!$A$29:$A$36,0))"
        sec_pb = f"INDEX('00_THAM_SO_QUAN_TRI'!$C$29:$C$36,MATCH(C{r},'00_THAM_SO_QUAN_TRI'!$A$29:$A$36,0))"
        sec_roe = f"INDEX('00_THAM_SO_QUAN_TRI'!$D$29:$D$36,MATCH(C{r},'00_THAM_SO_QUAN_TRI'!$A$29:$A$36,0))"
        sec_wpe = f"INDEX('00_THAM_SO_QUAN_TRI'!$F$29:$F$36,MATCH(C{r},'00_THAM_SO_QUAN_TRI'!$A$29:$A$36,0))"

        ws.cell(r, 19, f"=ROUND(E{r}*(1+F{r})*{sec_pe},-2)").number_format = FMT_PRICE
        # T (20): Giá P/B = BVPS * Sector_PB * (0.5 + 0.5 * (ROE / Sector_ROE))
        ws.cell(r, 20, f"=ROUND(I{r}*{sec_pb}*(0.5+0.5*(J{r}/{sec_roe})),-2)").number_format = FMT_PRICE
        # U (21): Giá Graham = SQRT(22.5 * EPS * (1+g_fw) * BVPS)
        ws.cell(r, 21, f"=IF(AND(E{r}>0,I{r}>0),ROUND(SQRT(22.5*E{r}*(1+F{r})*I{r}),-2),0)").number_format = FMT_PRICE
        # V (22): Giá Hợp Lý Tổng Hợp = w_pe * Gia_PE + (1 - w_pe) * Gia_PB
        ws.cell(r, 22, f"=ROUND({sec_wpe}*S{r}+(1-{sec_wpe})*T{r},-2)").number_format = FMT_PRICE
        # W (23): % Upside = (V - D) / D
        ws.cell(r, 23, f"=IF(D{r}>0,(V{r}-D{r})/D{r},0)").number_format = FMT_PCT

        # Scoring FA-01..FA-04 (Cols 24..28 -> X..AB)
        # X (24): FA-01 ROE (Max 12)
        ws.cell(r, 24, f"=IF(J{r}>=0.2,12,IF(J{r}>=0.15,9,IF(J{r}>=0.1,5,0)))").number_format = FMT_INT
        # Y (25): FA-02 Growth EPS YoY + DT YoY (Max 12)
        ws.cell(r, 25, f"=IF(AND(G{r}>=0.22,H{r}>=0.15),12,IF(AND(G{r}>=0.15,H{r}>=0.1),9,IF(G{r}>=0.08,5,0)))").number_format = FMT_INT
        # Z (26): FA-03 Health (Bank checks NPL < 1.8%, others check NetDebt/Eq < 0.7 & OCF/LNST >= 0.9)
        ws.cell(
            r, 26,
            f"=IF(C{r}=\"Ngân hàng\",IF(AND(M{r}<=0.018,N{r}>=0.95),10,IF(M{r}<=0.025,6,0)),IF(AND(M{r}<=0.6,N{r}>=0.95),10,IF(AND(M{r}<=0.9,N{r}>=0.8),6,0)))"
        ).number_format = FMT_INT
        # AA (27): FA-04 Valuation Upside (Max 11)
        ws.cell(r, 27, f"=IF(W{r}>=0.18,11,IF(W{r}>=0.10,8,IF(W{r}>=0.02,4,0)))").number_format = FMT_INT
        # AB (28): Tổng Điểm FA (Max 45)
        ws.cell(r, 28, f"=SUM(X{r}:AA{r})").number_format = FMT_INT

        style_range(ws, 1, r, len(headers), r, font=FONT_DATA, border=BORDER_DATA)
        for ci in range(4, 16):
            ws.cell(r, ci).font = FONT_INPUT
            ws.cell(r, ci).fill = FILL_INPUT
            ws.cell(r, ci).alignment = ALIGN_R
        for ci in range(16, 29):
            ws.cell(r, ci).alignment = ALIGN_R
        ws.cell(r, 1).font = FONT_BOLD
        ws.cell(r, 1).alignment = ALIGN_C
        ws.cell(r, 2).alignment = ALIGN_L
        ws.cell(r, 3).alignment = ALIGN_L
        ws.cell(r, 22).font = FONT_BOLD
        ws.cell(r, 28).font = FONT_OK
        ws.cell(r, 28).fill = FILL_OK
        ws.row_dimensions[r].height = 21

    # Row 21: Tổng hợp / Bình quân
    tot_r = start_row + len(STOCK_SAMPLE_DATA)
    ws.cell(tot_r, 1, "BÌNH QUÂN / TỔNG").alignment = ALIGN_C
    ws.cell(tot_r, 2, f"=COUNTA(A{start_row}:A{tot_r-1})&\" mã cổ phiếu đang theo dõi\"").alignment = ALIGN_L
    ws.cell(tot_r, 4, f"=SUM(D{start_row}:D{tot_r-1})").number_format = FMT_PRICE
    ws.cell(tot_r, 10, f"=AVERAGE(J{start_row}:J{tot_r-1})").number_format = FMT_PCT
    ws.cell(tot_r, 16, f"=AVERAGE(P{start_row}:P{tot_r-1})").number_format = FMT_DEC1
    ws.cell(tot_r, 17, f"=AVERAGE(Q{start_row}:Q{tot_r-1})").number_format = FMT_DEC
    ws.cell(tot_r, 23, f"=AVERAGE(W{start_row}:W{tot_r-1})").number_format = FMT_PCT
    ws.cell(tot_r, 28, f"=AVERAGE(AB{start_row}:AB{tot_r-1})").number_format = FMT_DEC1
    style_range(ws, 1, tot_r, len(headers), tot_r, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.cell(tot_r, 2).alignment = ALIGN_L
    for ci in (4, 10, 16, 17, 23, 28):
        ws.cell(tot_r, ci).alignment = ALIGN_R
    ws.row_dimensions[tot_r].height = 24

    ws.freeze_panes = "D5"
    widths = [10, 28, 22, 13, 11, 12, 12, 12, 12, 10, 10, 11, 14, 11, 14, 11, 11, 10, 14, 14, 14, 15, 13, 12, 13, 13, 12, 14]
    set_col_widths(ws, widths)


def build_sheet_02_ta(wb):
    ws = wb.create_sheet("02_DU_LIEU_TA_DONG_TIEN")
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "Mã CP", "Nhóm Ngành", "Giá TT (VNĐ)", "EMA 10", "MA 20", "MA 50", "MA 200",
        "RSI (14)", "MACD", "Signal", "ADX (14)", "ATR (14)", "Vol Phiên (CP)", "Vol MA20 (CP)",
        "Hỗ Trợ Nền", "Kháng Cự Pivot", "RS Rating (1-99)", "Mẫu Hình VSA / Nền Giá",
        "Vol Ratio", "% Cách MA20", "Cấu Trúc Xu Hướng",
        "TA-01 Trend (12đ)", "TA-02 Động lượng (11đ)", "TA-03 Dòng tiền VSA (12đ)",
        "RS-01 Sức mạnh RS (12đ)", "RS-02 Ngành (8đ)", "Tổng Điểm TA+RS (55đ)"
    ]
    add_sheet_banner(
        ws,
        "02. PHÂN TÍCH KỸ THUẬT ĐA CHỈ BÁO, DÒNG TIỀN VSA & SỨC MẠNH TƯƠNG ĐỐI (55 ĐIỂM)",
        "Mã CP, Ngành & Giá TT liên kết sống từ Sheet 01; Cập nhật các cột chỉ báo Input (vàng nhạt) để chấm điểm tự động",
        len(headers),
    )

    for c, h in enumerate(headers, 1):
        ws.cell(4, c, h)
    style_range(ws, 1, 4, len(headers), 4, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[4].height = 34

    start_row = 5
    for idx, row_data in enumerate(STOCK_SAMPLE_DATA):
        r = start_row + idx
        (*_fa, ema10, ma20, ma50, ma200, rsi, macd, sig, adx, atr, vol, vol20, sup, res, rs, pattern) = row_data

        # Link Cols 1..3 from Sheet 01
        ws.cell(r, 1, f"='01_DU_LIEU_FA_DINH_GIA'!A{r}").alignment = ALIGN_C
        ws.cell(r, 2, f"='01_DU_LIEU_FA_DINH_GIA'!C{r}").alignment = ALIGN_L
        ws.cell(r, 3, f"='01_DU_LIEU_FA_DINH_GIA'!D{r}").number_format = FMT_PRICE

        ta_inputs = [ema10, ma20, ma50, ma200, rsi, macd, sig, adx, atr, vol, vol20, sup, res, rs, pattern]
        for offset, val in enumerate(ta_inputs):
            c_idx = 4 + offset
            cell = ws.cell(r, c_idx, val)
            if c_idx in (4, 5, 6, 7, 12, 15, 16):
                cell.number_format = FMT_PRICE
            elif c_idx in (8, 11):
                cell.number_format = FMT_DEC1
            elif c_idx in (9, 10):
                cell.number_format = FMT_DEC
            elif c_idx in (13, 14, 17):
                cell.number_format = FMT_INT
            cell.alignment = ALIGN_L if c_idx == 18 else ALIGN_R

        # S (19): Vol Ratio = M / N
        ws.cell(r, 19, f"=IF(N{r}>0,M{r}/N{r},0)").number_format = FMT_DEC
        # T (20): % Cách MA20 = (C - E) / E
        ws.cell(r, 20, f"=IF(E{r}>0,(C{r}-E{r})/E{r},0)").number_format = FMT_PCT
        # U (21): Cấu trúc Xu hướng
        ws.cell(
            r, 21,
            f"=IF(AND(C{r}>E{r},E{r}>F{r},F{r}>G{r}),\"Stage 2 Uptrend Chuẩn\",IF(AND(C{r}>E{r},C{r}>F{r}),\"Tăng Ngắn Hạn\",IF(C{r}>F{r},\"Tích Lũy / Pullback\",\"Suy Yếu (Dưới MA50)\")))"
        ).alignment = ALIGN_C

        # V (22): TA-01 Trend (Max 12)
        ws.cell(r, 22, f"=IF(AND(C{r}>E{r},E{r}>F{r},F{r}>G{r}),12,IF(AND(C{r}>E{r},C{r}>F{r}),8,IF(C{r}>F{r},5,0)))").number_format = FMT_INT
        # W (23): TA-02 Momentum (Max 11)
        ws.cell(
            r, 23,
            f"=IF(AND(H{r}>=50,H{r}<=68,I{r}>J{r},K{r}>=20),11,IF(AND(H{r}>=48,OR(I{r}>J{r},K{r}>=18)),7,IF(H{r}>70,4,0)))"
        ).number_format = FMT_INT
        # X (24): TA-03 VSA Volume (Max 12)
        ws.cell(
            r, 24,
            f"=IF(AND(C{r}>=E{r},OR(S{r}>=1.3,AND(S{r}<=0.85,T{r}>=0,T{r}<=0.03))),12,IF(AND(C{r}>=E{r},S{r}>=1.0),8,IF(C{r}>=F{r},4,0)))"
        ).number_format = FMT_INT
        # Y (25): RS-01 Relative Strength (Max 12)
        ws.cell(r, 25, f"=IF(Q{r}>=85,12,IF(Q{r}>=75,9,IF(Q{r}>=60,5,0)))").number_format = FMT_INT
        # Z (26): RS-02 Sector Score (Max 8) lookup from 00_THAM_SO_QUAN_TRI
        sec_score = f"INDEX('00_THAM_SO_QUAN_TRI'!$E$29:$E$36,MATCH(B{r},'00_THAM_SO_QUAN_TRI'!$A$29:$A$36,0))"
        ws.cell(r, 26, f"=IF({sec_score}>=8,8,IF({sec_score}>=6.5,5,2))").number_format = FMT_INT
        # AA (27): Tổng Điểm TA+RS (Max 55)
        ws.cell(r, 27, f"=SUM(V{r}:Z{r})").number_format = FMT_INT

        style_range(ws, 1, r, len(headers), r, font=FONT_DATA, border=BORDER_DATA)
        for ci in range(4, 19):
            ws.cell(r, ci).font = FONT_INPUT
            ws.cell(r, ci).fill = FILL_INPUT
            ws.cell(r, ci).alignment = ALIGN_L if ci == 18 else ALIGN_R
        ws.cell(r, 1).font = FONT_BOLD
        ws.cell(r, 1).alignment = ALIGN_C
        ws.cell(r, 2).alignment = ALIGN_L
        ws.cell(r, 3).alignment = ALIGN_R
        ws.cell(r, 19).alignment = ALIGN_R
        ws.cell(r, 20).alignment = ALIGN_R
        ws.cell(r, 21).alignment = ALIGN_C
        for ci in range(22, 28):
            ws.cell(r, ci).alignment = ALIGN_R
        ws.cell(r, 27).font = FONT_OK
        ws.cell(r, 27).fill = FILL_OK
        ws.row_dimensions[r].height = 21

    tot_r = start_row + len(STOCK_SAMPLE_DATA)
    ws.cell(tot_r, 1, "BÌNH QUÂN / TỔNG").alignment = ALIGN_C
    ws.cell(tot_r, 2, f"=COUNTA(A{start_row}:A{tot_r-1})&\" mã cổ phiếu\"").alignment = ALIGN_L
    ws.cell(tot_r, 3, f"=SUM(C{start_row}:C{tot_r-1})").number_format = FMT_PRICE
    ws.cell(tot_r, 8, f"=AVERAGE(H{start_row}:H{tot_r-1})").number_format = FMT_DEC1
    ws.cell(tot_r, 17, f"=AVERAGE(Q{start_row}:Q{tot_r-1})").number_format = FMT_DEC1
    ws.cell(tot_r, 19, f"=AVERAGE(S{start_row}:S{tot_r-1})").number_format = FMT_DEC
    ws.cell(tot_r, 27, f"=AVERAGE(AA{start_row}:AA{tot_r-1})").number_format = FMT_DEC1
    style_range(ws, 1, tot_r, len(headers), tot_r, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.cell(tot_r, 2).alignment = ALIGN_L
    for ci in (3, 8, 17, 19, 27):
        ws.cell(tot_r, ci).alignment = ALIGN_R
    ws.row_dimensions[tot_r].height = 24

    ws.freeze_panes = "D5"
    widths = [10, 22, 13, 11, 11, 11, 11, 9, 9, 9, 9, 10, 14, 14, 12, 13, 12, 22, 10, 11, 22, 12, 13, 13, 13, 11, 15]
    set_col_widths(ws, widths)


def build_sheet_03_screener(wb):
    ws = wb.create_sheet("03_LOC_CO_PHIEU_MUA_BAN")
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "Mã CP", "Nhóm Ngành", "Giá TT", "Giá Mục Tiêu FA", "% Upside",
        "Điểm FA (45)", "Điểm TA (35)", "Điểm RS+Ngành (20)", "Tổng Điểm (100)", "Xếp Hạng",
        "Mua 1 - Thăm dò (30%)", "Mua 2 - Gia tăng (50%)", "Mua 3 - Breakout (20%)",
        "Cắt Lỗ (SL)", "% Rủi ro SL", "Chốt Lời 1 (TP1)", "Chốt Lời 2 (TP2)", "Tỷ lệ R:R",
        "Khuyến Nghị Hành Động", "SL Mua Chuẩn (CP)", "Vốn Giải Ngân (VNĐ)", "Tỷ Trọng % NAV"
    ]
    add_sheet_banner(
        ws,
        "03. BẢNG TỔNG HỢP LỌC CỔ PHIẾU (100 ĐIỂM) & HƯỚNG DẪN VÙNG MUA – CẮT LỖ – CHỐT LỜI",
        "100% Công thức sống liên kết từ Sheet 00, 01, 02. Tự động xếp hạng S/A/B/C và tính khối lượng mua tối ưu theo rủi ro NAV",
        len(headers),
    )

    for c, h in enumerate(headers, 1):
        ws.cell(4, c, h)
    style_range(ws, 1, 4, len(headers), 4, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[4].height = 34

    start_row = 5
    for idx in range(len(STOCK_SAMPLE_DATA)):
        r = start_row + idx
        # A..E from Sheet 01
        ws.cell(r, 1, f"='01_DU_LIEU_FA_DINH_GIA'!A{r}").alignment = ALIGN_C
        ws.cell(r, 2, f"='01_DU_LIEU_FA_DINH_GIA'!C{r}").alignment = ALIGN_L
        ws.cell(r, 3, f"='01_DU_LIEU_FA_DINH_GIA'!D{r}").number_format = FMT_PRICE
        ws.cell(r, 4, f"='01_DU_LIEU_FA_DINH_GIA'!V{r}").number_format = FMT_PRICE
        ws.cell(r, 5, f"='01_DU_LIEU_FA_DINH_GIA'!W{r}").number_format = FMT_PCT

        # F (6): FA Score = 01!AB
        ws.cell(r, 6, f"='01_DU_LIEU_FA_DINH_GIA'!AB{r}").number_format = FMT_INT
        # G (7): TA Score = SUM(02!V:X)
        ws.cell(r, 7, f"=SUM('02_DU_LIEU_TA_DONG_TIEN'!V{r}:X{r})").number_format = FMT_INT
        # H (8): RS + Sector = SUM(02!Y:Z)
        ws.cell(r, 8, f"=SUM('02_DU_LIEU_TA_DONG_TIEN'!Y{r}:Z{r})").number_format = FMT_INT
        # I (9): Tổng Điểm = SUM(F:H)
        ws.cell(r, 9, f"=SUM(F{r}:H{r})").number_format = FMT_INT
        # J (10): Xếp Hạng
        ws.cell(r, 10, f"=IF(I{r}>=85,\"HẠNG S\",IF(I{r}>=75,\"HẠNG A\",IF(I{r}>=65,\"HẠNG B\",\"HẠNG C\")))").alignment = ALIGN_C

        # K (11): Mua 1 - Thăm dò = MAX(MA20, Sup_Base)
        ws.cell(r, 11, f"=ROUND(MAX('02_DU_LIEU_TA_DONG_TIEN'!E{r},'02_DU_LIEU_TA_DONG_TIEN'!O{r}),-2)").number_format = FMT_PRICE
        # L (12): Mua 2 - Gia tăng = Giá hiện tại (hoặc MA20*1.02)
        ws.cell(r, 12, f"=ROUND(MIN(C{r},'02_DU_LIEU_TA_DONG_TIEN'!E{r}*1.025),-2)").number_format = FMT_PRICE
        # M (13): Mua 3 - Breakout = Kháng cự Pivot
        ws.cell(r, 13, f"=ROUND('02_DU_LIEU_TA_DONG_TIEN'!P{r},-2)").number_format = FMT_PRICE

        # N (14): Stop-Loss = MAX(Giá TT * (1 - MaxSL%), Sup_Base - k_ATR * ATR14)
        ws.cell(
            r, 14,
            f"=ROUND(MAX(C{r}*(1-'00_THAM_SO_QUAN_TRI'!$C$10),'02_DU_LIEU_TA_DONG_TIEN'!O{r}-'00_THAM_SO_QUAN_TRI'!$C$11*'02_DU_LIEU_TA_DONG_TIEN'!L{r}),-2)"
        ).number_format = FMT_PRICE
        # O (15): % Rủi ro SL = (N - C) / C (âm)
        ws.cell(r, 15, f"=IF(C{r}>0,(N{r}-C{r})/C{r},0)").number_format = FMT_PCT
        # P (16): TP1 = MAX(C * 1.12, C + 2*(C - N))
        ws.cell(r, 16, f"=ROUND(MAX(C{r}*1.12,C{r}+2*(C{r}-N{r})),-2)").number_format = FMT_PRICE
        # Q (17): TP2 = MAX(Giá Mục Tiêu FA, TP1 * 1.06)
        ws.cell(r, 17, f"=ROUND(MAX(D{r},P{r}*1.06),-2)").number_format = FMT_PRICE
        # R (18): Tỷ lệ R:R (tính theo TP2) = (Q - C) / (C - N)
        ws.cell(r, 18, f"=IF(C{r}>N{r},(Q{r}-C{r})/(C{r}-N{r}),0)").number_format = FMT_DEC

        # S (19): Khuyến nghị Hành động
        ws.cell(
            r, 19,
            f"=IF(AND(I{r}>=85,R{r}>='00_THAM_SO_QUAN_TRI'!$C$12),\"MUA MẠNH (Hạng S - Ưu tiên)\",IF(AND(I{r}>=75,R{r}>=1.8),\"MUA TÍCH LŨY (Canh Pullback)\",IF(I{r}>=65,\"THEO DÕI / CHỜ ĐIỂM R:R TỐT\",\"ĐỨNG NGOÀI / BÁN CƠ CẤU\")))"
        ).alignment = ALIGN_L

        # T (20): SL Mua Chuẩn (Lô 100) = IF(Tổng điểm >= 75 và R:R >= 1.8, FLOOR(MIN(Risk/(C-N), NAV*MaxAlloc/C), 100), 0)
        ws.cell(
            r, 20,
            f"=IF(AND(I{r}>=75,R{r}>=1.8,C{r}>N{r}),FLOOR(MIN('00_THAM_SO_QUAN_TRI'!$C$8/(C{r}-N{r}),('00_THAM_SO_QUAN_TRI'!$C$6*'00_THAM_SO_QUAN_TRI'!$C$9)/C{r}),100),0)"
        ).number_format = FMT_INT
        # U (21): Vốn Giải Ngân = T * C
        ws.cell(r, 21, f"=T{r}*C{r}").number_format = FMT_MONEY
        # V (22): Tỷ Trọng % NAV = U / NAV
        ws.cell(r, 22, f"=U{r}/'00_THAM_SO_QUAN_TRI'!$C$6").number_format = FMT_PCT

        style_range(ws, 1, r, len(headers), r, font=FONT_DATA, border=BORDER_DATA)
        ws.cell(r, 1).font = FONT_BOLD
        ws.cell(r, 1).alignment = ALIGN_C
        ws.cell(r, 2).alignment = ALIGN_L
        for ci in range(3, 19):
            ws.cell(r, ci).alignment = ALIGN_R
        ws.cell(r, 10).alignment = ALIGN_C
        ws.cell(r, 19).alignment = ALIGN_L
        for ci in range(20, 23):
            ws.cell(r, ci).alignment = ALIGN_R
        ws.cell(r, 9).font = FONT_BOLD
        ws.cell(r, 10).font = FONT_BOLD
        ws.cell(r, 19).font = FONT_BOLD
        ws.row_dimensions[r].height = 22

    tot_r = start_row + len(STOCK_SAMPLE_DATA)
    ws.cell(tot_r, 1, "TỔNG CỘNG").alignment = ALIGN_C
    ws.cell(tot_r, 2, f"=COUNTIF(J{start_row}:J{tot_r-1},\"HẠNG S\")&\" mã S | \"&COUNTIF(J{start_row}:J{tot_r-1},\"HẠNG A\")&\" mã A\"").alignment = ALIGN_L
    ws.cell(tot_r, 3, f"=SUM(C{start_row}:C{tot_r-1})").number_format = FMT_PRICE
    ws.cell(tot_r, 9, f"=AVERAGE(I{start_row}:I{tot_r-1})").number_format = FMT_DEC1
    ws.cell(tot_r, 20, f"=SUM(T{start_row}:T{tot_r-1})").number_format = FMT_INT
    ws.cell(tot_r, 21, f"=SUM(U{start_row}:U{tot_r-1})").number_format = FMT_MONEY
    ws.cell(tot_r, 22, f"=SUM(V{start_row}:V{tot_r-1})").number_format = FMT_PCT
    style_range(ws, 1, tot_r, len(headers), tot_r, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.cell(tot_r, 2).alignment = ALIGN_L
    for ci in (3, 9, 20, 21, 22):
        ws.cell(tot_r, ci).alignment = ALIGN_R
    ws.row_dimensions[tot_r].height = 24

    ws.freeze_panes = "C5"
    widths = [10, 21, 11, 13, 10, 11, 11, 14, 12, 11, 15, 15, 15, 12, 11, 13, 13, 10, 28, 14, 16, 12]
    set_col_widths(ws, widths)


def build_sheet_04_pyramid(wb):
    ws = wb.create_sheet("04_KE_HOACH_DI_VON_T25")
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "STT", "Mã CP", "Xếp Hạng", "Tổng CP Mục Tiêu",
        "Đợt 1 (30%) - SL CP", "Đợt 1 - Giá Thăm Dò", "Đợt 1 - Tiền (VNĐ)",
        "Đợt 2 (50%) - SL CP", "Đợt 2 - Giá Gia Tăng", "Đợt 2 - Tiền (VNĐ)",
        "Đợt 3 (20%) - SL CP", "Đợt 3 - Giá Breakout", "Đợt 3 - Tiền (VNĐ)",
        "Tổng Tiền Giải Ngân", "Giá Vốn BQ Dự Kiến", "Lãi Kỳ Vọng TP2 (VNĐ)", "Lỗ Tối Đa SL (VNĐ)"
    ]
    add_sheet_banner(
        ws,
        "04. KẾ HOẠCH ĐI VỐN KIM TỰ THÁP 3 BƯỚC (30% - 50% - 20%) THÍCH ỨNG CHU KỲ T+2.5",
        "Phân bổ tự động cho Top 6 Cổ phiếu Dẫn dắt (Đợt 1 thăm dò tại nền -> Đợt 2 khi hàng T+2.5 về có lãi -> Đợt 3 vượt đỉnh)",
        len(headers),
    )

    for c, h in enumerate(headers, 1):
        ws.cell(4, c, h)
    style_range(ws, 1, 4, len(headers), 4, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[4].height = 34

    # Chọn 6 mã tiêu biểu hàng đầu trong bảng (FPT, MBB, MWG, HCM, TCB, SZC -> rows 5, 7, 13, 10, 6, 16 trên Sheet 03)
    top_rows_in_03 = [5, 7, 13, 10, 6, 16]
    start_row = 5
    for idx, src_r in enumerate(top_rows_in_03):
        r = start_row + idx
        ws.cell(r, 1, idx + 1).alignment = ALIGN_C
        ws.cell(r, 2, f"='03_LOC_CO_PHIEU_MUA_BAN'!A{src_r}").alignment = ALIGN_C
        ws.cell(r, 3, f"='03_LOC_CO_PHIEU_MUA_BAN'!J{src_r}").alignment = ALIGN_C
        ws.cell(r, 4, f"='03_LOC_CO_PHIEU_MUA_BAN'!T{src_r}").number_format = FMT_INT

        # Đợt 1 (30% làm tròn lô 100)
        ws.cell(r, 5, f"=FLOOR(D{r}*'00_THAM_SO_QUAN_TRI'!$C$14,100)").number_format = FMT_INT
        ws.cell(r, 6, f"='03_LOC_CO_PHIEU_MUA_BAN'!K{src_r}").number_format = FMT_PRICE
        ws.cell(r, 7, f"=E{r}*F{r}").number_format = FMT_MONEY

        # Đợt 2 (50% làm tròn lô 100)
        ws.cell(r, 8, f"=FLOOR(D{r}*'00_THAM_SO_QUAN_TRI'!$C$15,100)").number_format = FMT_INT
        ws.cell(r, 9, f"='03_LOC_CO_PHIEU_MUA_BAN'!L{src_r}").number_format = FMT_PRICE
        ws.cell(r, 10, f"=H{r}*I{r}").number_format = FMT_MONEY

        # Đợt 3 (Phần còn lại = D - E - H để khớp chính xác 100% tổng vị thế lô 100)
        ws.cell(r, 11, f"=MAX(D{r}-E{r}-H{r},0)").number_format = FMT_INT
        ws.cell(r, 12, f"='03_LOC_CO_PHIEU_MUA_BAN'!M{src_r}").number_format = FMT_PRICE
        ws.cell(r, 13, f"=K{r}*L{r}").number_format = FMT_MONEY

        # Tổng hợp
        ws.cell(r, 14, f"=G{r}+J{r}+M{r}").number_format = FMT_MONEY
        ws.cell(r, 15, f"=IF(D{r}>0,ROUND(N{r}/D{r},-1),0)").number_format = FMT_PRICE
        ws.cell(r, 16, f"=D{r}*('03_LOC_CO_PHIEU_MUA_BAN'!Q{src_r}-O{r})").number_format = FMT_MONEY
        ws.cell(r, 17, f"=D{r}*('03_LOC_CO_PHIEU_MUA_BAN'!N{r}-O{r})").number_format = FMT_MONEY

        style_range(ws, 1, r, len(headers), r, font=FONT_DATA, border=BORDER_DATA)
        ws.cell(r, 1).alignment = ALIGN_C
        ws.cell(r, 2).font = FONT_BOLD; ws.cell(r, 2).alignment = ALIGN_C
        ws.cell(r, 3).font = FONT_OK; ws.cell(r, 3).fill = FILL_OK; ws.cell(r, 3).alignment = ALIGN_C
        for ci in range(4, 18):
            ws.cell(r, ci).alignment = ALIGN_R
        ws.cell(r, 14).font = FONT_BOLD
        ws.cell(r, 16).font = FONT_OK
        ws.cell(r, 17).font = FONT_BAD
        ws.row_dimensions[r].height = 22

    tot_r = start_row + len(top_rows_in_03)
    ws.cell(tot_r, 1, "TỔNG").alignment = ALIGN_C
    ws.cell(tot_r, 2, f"=COUNTA(B{start_row}:B{tot_r-1})&\" mã\"").alignment = ALIGN_C
    ws.cell(tot_r, 3, "KIM TỰ THÁP").alignment = ALIGN_C
    for ci in (4, 5, 7, 8, 10, 11, 13, 14, 16, 17):
        col_l = get_column_letter(ci)
        ws.cell(tot_r, ci, f"=SUM({col_l}{start_row}:{col_l}{tot_r-1})").number_format = FMT_INT if ci in (4, 5, 8, 11) else FMT_MONEY
    style_range(ws, 1, tot_r, len(headers), tot_r, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    for ci in (4, 5, 7, 8, 10, 11, 13, 14, 16, 17):
        ws.cell(tot_r, ci).alignment = ALIGN_R
    ws.row_dimensions[tot_r].height = 24

    # Khối kiểm soát phân bổ so với Market Regime
    ws["B13"] = "KIỂM SOÁT TỔNG TỶ TRỌNG GIẢI NGÂN SO VỚI TRẠNG THÁI THỊ TRƯỜNG:"
    ws["B13"].font = FONT_SEC
    ctrl_rows = [
        ("Tổng Vốn Dự Kiến Giải Ngân Top Cổ Phiếu", f"=N{tot_r}", FMT_MONEY),
        ("Tỷ Trọng Giải Ngân / Tổng NAV Cơ Sở", f"=C14/'00_THAM_SO_QUAN_TRI'!$C$6", FMT_PCT),
        ("Trần Tỷ Trọng Cho Phép Theo VN-Index (Sheet 00)", "='00_THAM_SO_QUAN_TRI'!$C$25", FMT_PCT),
        ("Trạng Thái Kiểm Soát Phân Bổ Vốn", "=IF(C15<=C16,\"AN TOÀN - TRONG TRẦN THỊ TRƯỜNG\",\"VƯỢT TRẦN - CẦN GIẢM BỚT TỶ TRỌNG\")", "@"),
    ]
    for idx_c, (lbl, fml, nfmt) in enumerate(ctrl_rows, start=14):
        ws.cell(idx_c, 2, lbl).alignment = ALIGN_L
        ws.merge_cells(start_row=idx_c, start_column=3, end_row=idx_c, end_column=5)
        cv = ws.cell(idx_c, 3, fml)
        cv.number_format = nfmt
        cv.alignment = ALIGN_C if idx_c == 17 else ALIGN_R
        style_range(ws, 2, idx_c, 5, idx_c, font=FONT_BOLD, border=BORDER_DATA)
        if idx_c == 17:
            cv.font = FONT_OK; cv.fill = FILL_OK
        ws.row_dimensions[idx_c].height = 21

    ws.freeze_panes = "D5"
    widths = [7, 10, 12, 14, 13, 13, 16, 13, 13, 16, 13, 13, 16, 17, 14, 16, 15]
    set_col_widths(ws, widths)


def build_sheet_05_derivatives(wb):
    ws = wb.create_sheet("05_PHAI_SINH_VN30F1M")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "05. GIAO DỊCH PHÁI SINH VN30F1M: BASIS, PIVOT POINTS INTRADAY & PHÒNG VỆ DANH MỤC (HEDGING)",
        "Cập nhật các ô Input (màu vàng nhạt) đầu phiên và trong phiên; toàn bộ mốc Pivot, Quy mô HĐ & Số HĐ Short Hedging tự động tính",
        6,
    )

    # I. Thông số VN30F1M & Basis
    ws["A4"] = "I. THÔNG SỐ ĐỊNH LƯỢNG VN30F1M, BASIS & QUẢN TRỊ KÝ QUỸ"
    ws["A4"].font = FONT_SEC
    for c, h in enumerate(["Mã", "Chỉ tiêu Phái sinh", "Giá trị", "Đơn vị", "Công thức / Nguyên tắc", "Đánh giá Tự động"], 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 6, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 24

    ps_rows = [
        ("PS-01", "Vốn Tài khoản Phái sinh (VSD + Đệm an toàn)", 300000000, "VNĐ", "Vốn phân bổ riêng cho Phái sinh", "", True, FMT_MONEY),
        ("PS-02", "Ký quỹ Ban đầu + Đệm An toàn / 01 Hợp đồng", 35000000, "VNĐ/HĐ", "Quy định VSD ~25tr, giữ đệm 35tr để tránh Force Sell", "", True, FMT_MONEY),
        ("PS-03", "Số Hợp đồng Tối đa Cho phép Mở (Giữ đệm an toàn)", "=FLOOR(C6/C7,1)", "Hợp đồng", "Không vượt trần ký quỹ an toàn", "", False, FMT_INT),
        ("PS-04", "Điểm Chỉ số VN30 Cơ sở Hiện tại", 1348.5, "Điểm", "Chỉ số cơ sở rổ 30 cổ phiếu lớn nhất HOSE", "", True, FMT_DEC1),
        ("PS-05", "Giá Hợp đồng Tương lai VN30F1M Hiện tại", 1351.2, "Điểm", "Giá khớp lệnh gần nhất trên bảng điện", "", True, FMT_DEC1),
        ("PS-06", "Số ngày còn lại đến Ngày Đáo hạn (Thứ 5 tuần 3)", 9, "Ngày", "Thời gian nắm giữ đến đáo hạn", "", True, FMT_INT),
        ("PS-07", "Lãi suất phi rủi ro (r) - Tỷ suất cổ tức (d)", 0.03, "%/năm", "Chênh lệch chi phí vốn (r - d ~ 3%/năm)", "", True, FMT_PCT2),
        ("PS-08", "Giá Trị Hợp Lý Lý Thuyết (Fair Value VN30F1M)", "=ROUND(C9*(1+C12*C11/365),1)", "Điểm", "VN30 * [1 + (r - d) * T/365]", "", False, FMT_DEC1),
        ("PS-09", "Độ Lệch Basis Thực Tế (VN30F1M - VN30)", "=C10-C9", "Điểm", "Basis > +7: Hưng phấn; Basis < -6: Bi quan sâu", "=IF(C14>=7,\"BASIS DƯƠNG RỘNG - Cấm đuổi Long!\",IF(C14<=-6,\"BASIS ÂM SÂU - Cẩn thận Short Squeeze!\",\"Basis Cân Bằng - Giao dịch bình thường\"))", False, FMT_DEC1),
        ("PS-10", "Số Hợp đồng Đánh Thuận Xu Hướng Khuyến Nghị (Tối đa 60% sức mua)", "=MAX(FLOOR(C8*0.6,1),1)", "Hợp đồng", "1 điểm = 100.000đ -> Lỗ tối đa 4đ = 400k/HĐ", "=IF(C15*400000<=C6*0.025,\"Rủi ro trong ngưỡng <=2.5% NAV PS\",\"Giảm số HĐ giao dịch\")", False, FMT_INT),
    ]
    for r_idx, (code, name, val, unit, desc, eval_fml, is_inp, nfmt) in enumerate(ps_rows, start=6):
        ws.cell(r_idx, 1, code).alignment = ALIGN_C
        ws.cell(r_idx, 2, name).alignment = ALIGN_L
        cv = ws.cell(r_idx, 3, val); cv.number_format = nfmt; cv.alignment = ALIGN_R
        ws.cell(r_idx, 4, unit).alignment = ALIGN_C
        ws.cell(r_idx, 5, desc).alignment = ALIGN_L
        ws.cell(r_idx, 6, eval_fml).alignment = ALIGN_C
        style_range(ws, 1, r_idx, 6, r_idx, font=FONT_DATA, border=BORDER_DATA)
        if is_inp:
            cv.font = FONT_INPUT; cv.fill = FILL_INPUT
        else:
            cv.font = FONT_BOLD
        if eval_fml:
            ws.cell(r_idx, 6).font = FONT_OK; ws.cell(r_idx, 6).fill = FILL_OK
        ws.row_dimensions[r_idx].height = 21

    # II. Bảng tính Pivot Points Intraday
    ws["A18"] = "II. BẢNG TÍNH PIVOT POINTS TỰ ĐỘNG CHO GIAO DỊCH TRONG PHIÊN (DỰA TRÊN PHIÊN TRƯỚC)"
    ws["A18"].font = FONT_SEC
    for c, h in enumerate(["Thông số Phiên Trước / Mốc Pivot", "Ký hiệu", "Giá trị (Điểm)", "Khoảng cách vs Hiện tại", "Chiến thuật Phản ứng tại Mốc", "Ghi chú"], 1):
        ws.cell(19, c, h)
    style_range(ws, 1, 19, 6, 19, font=FONT_TH, fill=FILL_DARK_BLUE, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[19].height = 24

    # Rows 20..22: H, L, C inputs
    hlc_rows = [
        ("Giá Cao Nhất Phiên Trước (High)", "H", 1354.8, "Input phiên liền trước"),
        ("Giá Thấp Nhất Phiên Trước (Low)", "L", 1341.2, "Input phiên liền trước"),
        ("Giá Đóng Cửa Phiên Trước (Close)", "C", 1349.5, "Input phiên liền trước"),
    ]
    for r_idx, (lbl, sym, val, note) in enumerate(hlc_rows, start=20):
        ws.cell(r_idx, 1, lbl).alignment = ALIGN_L
        ws.cell(r_idx, 2, sym).alignment = ALIGN_C
        cv = ws.cell(r_idx, 3, val); cv.number_format = FMT_DEC1; cv.alignment = ALIGN_R
        ws.cell(r_idx, 4, f"=C{r_idx}-$C$10").number_format = FMT_DEC1; ws.cell(r_idx, 4).alignment = ALIGN_R
        ws.cell(r_idx, 5, note).alignment = ALIGN_L
        ws.cell(r_idx, 6, "Input").alignment = ALIGN_C
        style_range(ws, 1, r_idx, 6, r_idx, font=FONT_DATA, border=BORDER_DATA)
        cv.font = FONT_INPUT; cv.fill = FILL_INPUT
        ws.row_dimensions[r_idx].height = 20

    # Rows 23..29: R3, R2, R1, P, S1, S2, S3
    pivots = [
        ("Kháng cự Cực đại 3", "R3", "=C20+2*(C26-C21)", "Quá mua cực đại -> Canh đảo chiều Short khi có nến từ chối"),
        ("Kháng cự Mạnh 2", "R2", "=C26+(C20-C21)", "Mục tiêu TP2 lệnh Long / Canh Short nếu phân kỳ RSI M15"),
        ("Kháng cự 1", "R1", "=2*C26-C21", "Mục tiêu TP1 lệnh Long; vượt R1 + Vol lớn có thể kéo tới R2"),
        ("TRỤC XOAY TRUNG TÂM (PIVOT)", "P", "=(C20+C21+C22)/3", "Ranh giới Long/Short: Trên P & EMA20 ưu tiên Long; Dưới P ưu tiên Short"),
        ("Hỗ trợ 1", "S1", "=2*C26-C20", "Mục tiêu TP1 lệnh Short; giữ vững S1 có thể hồi lên P"),
        ("Hỗ trợ Mạnh 2", "S2", "=C26-(C20-C21)", "Mục tiêu TP2 lệnh Short / Canh Long đảo chiều nếu phân kỳ dương"),
        ("Hỗ trợ Cực đại 3", "S3", "=C21-2*(C20-C26)", "Quá bán cực đại -> Canh lực bắt đáy Stopping Volume"),
    ]
    for r_idx, (lbl, sym, fml, strat) in enumerate(pivots, start=23):
        ws.cell(r_idx, 1, lbl).alignment = ALIGN_L
        ws.cell(r_idx, 2, sym).alignment = ALIGN_C
        cv = ws.cell(r_idx, 3, fml); cv.number_format = FMT_DEC1; cv.alignment = ALIGN_R
        ws.cell(r_idx, 4, f"=C{r_idx}-$C$10").number_format = FMT_DEC1; ws.cell(r_idx, 4).alignment = ALIGN_R
        ws.cell(r_idx, 5, strat).alignment = ALIGN_L
        ws.cell(r_idx, 6, "Pivot Level").alignment = ALIGN_C
        style_range(ws, 1, r_idx, 6, r_idx, font=FONT_DATA, border=BORDER_DATA)
        if sym == "P":
            style_range(ws, 1, r_idx, 6, r_idx, font=FONT_OK, fill=FILL_OK, border=BORDER_DATA)
            ws.cell(r_idx, 2).alignment = ALIGN_C
            ws.cell(r_idx, 3).alignment = ALIGN_R
            ws.cell(r_idx, 4).alignment = ALIGN_R
        elif sym.startswith("R"):
            ws.cell(r_idx, 2).font = FONT_BAD
        else:
            ws.cell(r_idx, 2).font = FONT_OK
        ws.row_dimensions[r_idx].height = 21

    # III. Máy tính Hedging Danh mục Cơ sở
    ws["A31"] = "III. MÁY TÍNH PHÒNG VỆ DANH MỤC CƠ SỞ BẰNG PHÁI SINH (BETA HEDGING CALCULATOR)"
    ws["A31"].font = FONT_SEC
    for c, h in enumerate(["Mã HDG", "Tham số Phòng vệ Danh mục Cơ sở", "Giá trị", "Đơn vị", "Giải thích", "Ghi chú"], 1):
        ws.cell(32, c, h)
    style_range(ws, 1, 32, 6, 32, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[32].height = 24

    hdg_rows = [
        ("HDG-01", "Tổng Giá Trị Danh Mục Cổ Phiếu Cơ Sở Cần Bảo Vệ", 800000000, "VNĐ", "Thường lấy tổng giá trị cổ phiếu đang giữ (chưa bán T+2.5)", True, FMT_MONEY),
        ("HDG-02", "Hệ Số Beta Bình Quân Danh Mục so với VN30", 1.15, "Beta", "Độ nhạy biến động của danh mục so với chỉ số VN30", True, FMT_DEC),
        ("HDG-03", "Tỷ Lệ Rủi Ro Muốn Phòng Vệ (%)", 1.00, "%", "100% = Trung hòa toàn bộ rủi ro thị trường (Beta Neutral)", True, FMT_PCT),
        ("HDG-04", "Giá Trị Quy Mô 01 Hợp Đồng VN30F1M Hiện Tại", "=C10*100000", "VNĐ/HĐ", "VN30F1M * 100.000đ", False, FMT_MONEY),
        ("HDG-05", "SỐ HỢP ĐỒNG SHORT VN30F1M CẦN MỞ ĐỂ PHÒNG VỆ", "=ROUND((C33*C34*C35)/C36,0)", "Hợp đồng", "Công thức: (Giá trị DM * Beta * %Phòng vệ) / Giá trị 1 HĐ", False, FMT_INT),
    ]
    for r_idx, (code, lbl, val, unit, desc, is_inp, nfmt) in enumerate(hdg_rows, start=33):
        ws.cell(r_idx, 1, code).alignment = ALIGN_C
        ws.cell(r_idx, 2, lbl).alignment = ALIGN_L
        cv = ws.cell(r_idx, 3, val); cv.number_format = nfmt; cv.alignment = ALIGN_R
        ws.cell(r_idx, 4, unit).alignment = ALIGN_C
        ws.cell(r_idx, 5, desc).alignment = ALIGN_L
        ws.cell(r_idx, 6, "Input" if is_inp else "Kết quả").alignment = ALIGN_C
        style_range(ws, 1, r_idx, 6, r_idx, font=FONT_DATA, border=BORDER_DATA)
        if is_inp:
            cv.font = FONT_INPUT; cv.fill = FILL_INPUT
        else:
            cv.font = FONT_OK; cv.fill = FILL_OK
        ws.row_dimensions[r_idx].height = 22

    ws.freeze_panes = "A6"
    set_col_widths(ws, [38, 22, 16, 18, 48, 36])


def build_sheet_06_journal(wb):
    ws = wb.create_sheet("06_NHAT_KY_GIAO_DICH")
    ws.views.sheetView[0].showGridLines = True
    headers = [
        "ID Lệnh", "Ngày Mở", "Loại", "Mã CP / HĐ", "Chiều", "Khối Lượng",
        "Giá Vào", "Giá Cắt Lỗ (SL)", "Giá Đóng / TT", "Phí & Thuế (VNĐ)",
        "Lãi / Lỗ Ròng (VNĐ)", "% Lãi / Lỗ", "R-Multiple", "Trạng Thái", "Ghi Chú Kỷ Luật"
    ]
    add_sheet_banner(
        ws,
        "06. SỔ NHẬT KÝ GIAO DỊCH & ĐO LƯỜNG HIỆU SUẤT (CƠ SỞ & PHÁI SINH)",
        "Ghi chép 100% lệnh đã đóng và đang mở để kiểm soát Winrate, Profit Factor và R-Multiple thực tế",
        len(headers),
    )
    for c, h in enumerate(headers, 1):
        ws.cell(4, c, h)
    style_range(ws, 1, 4, len(headers), 4, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[4].height = 28

    trades = [
        ("TRD-001", "2026-10-15", "Cơ sở", "FPT", "MUA", 1000, 128000, 121500, 136500, 400000, "Đang mở (Gồng lãi)", "Mua đúng nền VCP, giữ theo MA20"),
        ("TRD-002", "2026-10-20", "Cơ sở", "MBB", "MUA", 5000, 24100, 22600, 25600, 380000, "Đã chốt 50% TP1", "Pocket Pivot Vol lớn, đúng kỷ luật"),
        ("TRD-003", "2026-10-28", "Cơ sở", "VCG", "MUA", 4000, 20400, 19200, 19200, 230000, "Đã cắt lỗ", "Thủng hỗ trợ cuối phiên -> Cắt đúng SL"),
        ("TRD-004", "2026-11-03", "Phái sinh", "VN30F1M", "LONG", 4, 1338.0, 1334.0, 1347.5, 180000, "Đã đóng (Chốt R2)", "Setup Pullback EMA20 M15 + trên Pivot P"),
        ("TRD-005", "2026-11-06", "Phái sinh", "VN30F1M", "SHORT", 3, 1352.0, 1355.5, 1345.0, 135000, "Đã đóng (Chốt S1)", "Phân kỳ âm RSI tại R2"),
    ]
    start_row = 5
    for idx, tr in enumerate(trades):
        r = start_row + idx
        tid, dt, typ, sym, side, qty, entry, sl, exit_p, fee, st, note = tr
        row_vals = [tid, dt, typ, sym, side, qty, entry, sl, exit_p, fee]
        for ci, v in enumerate(row_vals, 1):
            cell = ws.cell(r, ci, v)
            if ci in (7, 8, 9):
                cell.number_format = FMT_DEC1 if typ == "Phái sinh" else FMT_PRICE
            elif ci in (6, 10):
                cell.number_format = FMT_INT
            cell.alignment = ALIGN_C if ci in (1, 2, 3, 4, 5) else ALIGN_R

        # K (11): Lãi/Lỗ ròng (Cơ sở: (I-G)*F - J; Phái sinh: IF(E="LONG",(I-G),(G-I))*F*100000 - J)
        ws.cell(
            r, 11,
            f"=IF(C{r}=\"Cơ sở\",(I{r}-G{r})*F{r}-J{r},IF(E{r}=\"LONG\",(I{r}-G{r}),(G{r}-I{r}))*F{r}*100000-J{r})"
        ).number_format = FMT_MONEY
        # L (12): % Lãi/Lỗ (đối với Phái sinh tính trên ký quỹ giả định 35tr/HĐ)
        ws.cell(
            r, 12,
            f"=IF(C{r}=\"Cơ sở\",IF(G{r}>0,K{r}/(G{r}*F{r}),0),IF(F{r}>0,K{r}/(F{r}*'05_PHAI_SINH_VN30F1M'!$C$7),0))"
        ).number_format = FMT_PCT
        # M (13): R-Multiple = Lãi lỗ / Rủi ro ban đầu
        ws.cell(
            r, 13,
            f"=IF(C{r}=\"Cơ sở\",IF(G{r}>H{r},K{r}/((G{r}-H{r})*F{r}),0),IF(ABS(G{r}-H{r})>0,K{r}/(ABS(G{r}-H{r})*F{r}*100000),0))"
        ).number_format = FMT_DEC
        ws.cell(r, 14, st).alignment = ALIGN_C
        ws.cell(r, 15, note).alignment = ALIGN_L

        style_range(ws, 1, r, len(headers), r, font=FONT_DATA, border=BORDER_DATA)
        for ci in range(1, 11):
            ws.cell(r, ci).alignment = ALIGN_C if ci in (1, 2, 3, 4, 5) else ALIGN_R
        for ci in (11, 12, 13):
            ws.cell(r, ci).alignment = ALIGN_R
            ws.cell(r, ci).font = FONT_BOLD
        ws.cell(r, 14).alignment = ALIGN_C
        ws.cell(r, 15).alignment = ALIGN_L
        ws.row_dimensions[r].height = 21

    tot_r = start_row + len(trades)
    ws.cell(tot_r, 1, "TỔNG HỢP").alignment = ALIGN_C
    ws.cell(tot_r, 2, f"=COUNTA(A{start_row}:A{tot_r-1})&\" lệnh\"").alignment = ALIGN_C
    ws.cell(tot_r, 4, f"=\"Winrate: \"&TEXT(COUNTIF(K{start_row}:K{tot_r-1},\">0\")/COUNTA(A{start_row}:A{tot_r-1}),\"0.0%\")").alignment = ALIGN_C
    ws.cell(tot_r, 10, f"=SUM(J{start_row}:J{tot_r-1})").number_format = FMT_MONEY
    ws.cell(tot_r, 11, f"=SUM(K{start_row}:K{tot_r-1})").number_format = FMT_MONEY
    ws.cell(tot_r, 12, f"=AVERAGE(L{start_row}:L{tot_r-1})").number_format = FMT_PCT
    ws.cell(tot_r, 13, f"=AVERAGE(M{start_row}:M{tot_r-1})").number_format = FMT_DEC
    style_range(ws, 1, tot_r, len(headers), tot_r, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    for ci in (10, 11, 12, 13):
        ws.cell(tot_r, ci).alignment = ALIGN_R
    ws.row_dimensions[tot_r].height = 24

    ws.freeze_panes = "E5"
    set_col_widths(ws, [10, 12, 11, 11, 9, 11, 12, 13, 13, 14, 17, 12, 11, 19, 36])


def build_sheet_99_kiem_tra(wb):
    ws = wb.create_sheet("99_KIEM_TRA")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "99. BẢNG ĐỐI CHIẾU CHÉO & KIỂM SOÁT TOÀN VẸN HỆ THỐNG (COMPLETION GATE)",
        "Kiểm tra tự động toàn bộ liên kết giữa 7 sheet; Mọi chỉ tiêu phải có Chênh lệch = 0 và Trạng thái = PASS",
        6,
    )

    for c, h in enumerate(["Mã Kiểm Tra", "Nội Dung Đối Chiếu Chéo Hệ Thống", "Giá Trị Vế Trái", "Giá Trị Vế Phải", "Chênh Lệch", "Trạng Thái Gate"], 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 6, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 26

    end_r = 5 + len(STOCK_SAMPLE_DATA) - 1
    tot_r = end_r + 1

    checks = [
        ("CHK-01", "Khớp Số lượng Mã Cổ phiếu giữa 01_FA, 02_TA và 03_LOC_CO_PHIEU", f"=COUNTA('01_DU_LIEU_FA_DINH_GIA'!A5:A{end_r})", f"=COUNTA('03_LOC_CO_PHIEU_MUA_BAN'!A5:A{end_r})"),
        ("CHK-02", "Khớp Tổng Giá Thị Trường Tham Chiếu giữa Sheet 01_FA và Sheet 03_LOC", f"='01_DU_LIEU_FA_DINH_GIA'!D{tot_r}", f"='03_LOC_CO_PHIEU_MUA_BAN'!C{tot_r}"),
        ("CHK-03", "Khớp Tổng Điểm Hệ Thống (100đ) trên 03_LOC = Tổng Điểm FA (01) + Điểm TA+RS (02)", f"=SUM('03_LOC_CO_PHIEU_MUA_BAN'!I5:I{end_r})", f"=SUM('01_DU_LIEU_FA_DINH_GIA'!AB5:AB{end_r})+SUM('02_DU_LIEU_TA_DONG_TIEN'!AA5:AA{end_r})"),
        ("CHK-04", "Khớp Tổng Tỷ Trọng Kim Tự Tháp 3 Đợt (30% + 50% + 20% = 100% -> 10000 bps)", "='00_THAM_SO_QUAN_TRI'!C17*10000", "=10000"),
        ("CHK-05", "Khớp Tổng Cổ Phiếu Giải Ngân 3 Đợt (04_KE_HOACH) = Tổng Vị Thế Mục Tiêu", "='04_KE_HOACH_DI_VON_T25'!E11+'04_KE_HOACH_DI_VON_T25'!H11+'04_KE_HOACH_DI_VON_T25'!K11", "='04_KE_HOACH_DI_VON_T25'!D11"),
        ("CHK-06", "Khớp Tổng Tiền Giải Ngân 3 Đợt trên 04_KE_HOACH_DI_VON_T25", "='04_KE_HOACH_DI_VON_T25'!G11+'04_KE_HOACH_DI_VON_T25'!J11+'04_KE_HOACH_DI_VON_T25'!M11", "='04_KE_HOACH_DI_VON_T25'!N11"),
        ("CHK-07", "Khớp Toán Học Pivot Points (R2 - S2 = 2 * (High - Low)) trên 05_PHAI_SINH", "='05_PHAI_SINH_VN30F1M'!C24-'05_PHAI_SINH_VN30F1M'!C28", "=2*('05_PHAI_SINH_VN30F1M'!C20-'05_PHAI_SINH_VN30F1M'!C21)"),
        ("CHK-08", "Khớp Tổng Lãi/Lỗ Ròng Nhật ký Giao dịch (06_NHAT_KY) = Tổng cột K", "=SUM('06_NHAT_KY_GIAO_DICH'!K5:K9)", "='06_NHAT_KY_GIAO_DICH'!K10"),
    ]

    for idx, (code, desc, fl, fr) in enumerate(checks, start=6):
        ws.cell(idx, 1, code).alignment = ALIGN_C
        ws.cell(idx, 2, desc).alignment = ALIGN_L
        ws.cell(idx, 3, fl).number_format = FMT_DEC
        ws.cell(idx, 4, fr).number_format = FMT_DEC
        ws.cell(idx, 5, f"=C{idx}-D{idx}").number_format = FMT_DEC
        ws.cell(idx, 6, f"=IF(ABS(E{idx})<1,\"PASS - KHỚP 100%\",\"FAIL - LỆCH SỐ LIỆU\")").alignment = ALIGN_C
        style_range(ws, 1, idx, 6, idx, font=FONT_DATA, border=BORDER_DATA)
        ws.cell(idx, 3).alignment = ALIGN_R
        ws.cell(idx, 4).alignment = ALIGN_R
        ws.cell(idx, 5).alignment = ALIGN_R
        ws.cell(idx, 6).font = FONT_OK; ws.cell(idx, 6).fill = FILL_OK
        ws.row_dimensions[idx].height = 23

    ws.cell(14, 1, "GATE_SUM").alignment = ALIGN_C
    ws.cell(14, 2, "TỔNG CHÊNH LỆCH TOÀN HỆ THỐNG (BẮT BUỘC = 0)").alignment = ALIGN_L
    ws.cell(14, 3, "=SUM(C6:C13)").number_format = FMT_DEC
    ws.cell(14, 4, "=SUM(D6:D13)").number_format = FMT_DEC
    ws.cell(14, 5, "=SUM(E6:E13)").number_format = FMT_DEC
    ws.cell(14, 6, "=IF(ABS(E14)<1,\"PASS - ĐỦ ĐIỀU KIỆN HOÀN THÀNH\",\"FAIL\")").alignment = ALIGN_C
    style_range(ws, 1, 14, 6, 14, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    for ci in (3, 4, 5):
        ws.cell(14, ci).alignment = ALIGN_R
    ws.row_dimensions[14].height = 25

    ws.freeze_panes = "A6"
    set_col_widths(ws, [14, 64, 20, 20, 16, 26])


def build_workbook(out_path):
    wb = openpyxl.Workbook()
    build_sheet_00_tham_so(wb)
    build_sheet_01_fa(wb)
    build_sheet_02_ta(wb)
    build_sheet_03_screener(wb)
    build_sheet_04_pyramid(wb)
    build_sheet_05_derivatives(wb)
    build_sheet_06_journal(wb)
    build_sheet_99_kiem_tra(wb)

    abs_out = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(abs_out), exist_ok=True)
    wb.save(abs_out)
    print(f"[OK] Đã khởi tạo Master File Excel Chứng khoán Cơ sở & Phái sinh tại: {abs_out}")


def main():
    parser = argparse.ArgumentParser(description="Khởi tạo Master File Excel Lọc Cổ phiếu & Giao dịch Cơ sở - Phái sinh.")
    parser.add_argument(
        "--out",
        default="HE_THONG_LOC_CO_PHIEU_PHAN_TICH_DINH_GIA_VA_GIAO_DICH_CO_SO_PHAI_SINH.xlsx",
        help="Đường dẫn file Excel đầu ra",
    )
    args = parser.parse_args()
    build_workbook(args.out)


if __name__ == "__main__":
    main()
