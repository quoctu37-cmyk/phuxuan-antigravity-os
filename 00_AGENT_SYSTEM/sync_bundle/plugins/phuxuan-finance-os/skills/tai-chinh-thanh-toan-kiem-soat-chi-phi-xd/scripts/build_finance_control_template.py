#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_finance_control_template.py
---------------------------------
Khởi tạo Hệ thống File Excel Master Quản trị Tài chính - Tạm ứng - Kiểm soát Thanh toán -
Quyết toán Nội bộ với Tập đoàn dành cho Đơn vị phụ thuộc (Ban Điều hành Tổng thầu - PXHT).

Kiến trúc 8 Sheet liên hoàn, công thức sống 100%, nạp sẵn định mức chuẩn theo
Quyết định nội bộ Công ty CP Phát triển Hạ tầng Phú Xuân (PXHT) năm 2026:
  1. 00_THAM_SO_QUY_CHE     : Tham số phân cấp (50% - 75% - 100%, Đại tu 4.000h / 150 triệu, 3 chữ ký kho)
  2. 01_DINH_MUC_THIET_BI   : Định mức năm/quý/tháng TB Khoan đá nổ mìn (7,0455 tỷ) & HTKT (34,28736 tỷ) & SX đá
  3. 02_KE_HOACH_TAM_UNG    : Kế hoạch nhu cầu kinh phí & Đề nghị tạm ứng 50% đầu kỳ gửi Tập đoàn
  4. 03_SO_THEO_DOI_TAM_UNG : Sổ theo dõi nhận tạm ứng, giải ngân & công nợ nội bộ (TK 3368 / 141)
  5. 04_KIEM_SOAT_THANH_TOAN: Sổ Gác cổng Thanh toán (3-Way Matching, lọc Đại tu, kiểm tra 3 chữ ký & thu hồi VT cũ)
  6. 05_THU_HOI_THANH_LY_VT : Sổ theo dõi thu hồi phụ tùng/vật tư cũ sau thay thế & thanh lý phế liệu
  7. 06_QUYET_TOAN_TAP_DOAN : Bảng tổng hợp Quyết toán kinh phí trình Ban Lãnh đạo Tập đoàn phê duyệt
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

# Bảng màu chuẩn CFO & Kế toán trưởng
FILL_NAVY = PatternFill("solid", fgColor="1F4E78")       # Header chính / Tổng cộng lớn
FILL_SUBHEADER = PatternFill("solid", fgColor="D9E1F2")  # Header nhóm A, B, C
FILL_ACCENT = PatternFill("solid", fgColor="EDEDED")     # Dòng phụ
FILL_INPUT = PatternFill("solid", fgColor="FFF2CC")      # Ô tham số / nhập liệu
FILL_OK = PatternFill("solid", fgColor="E2EFDA")         # Trạng thái PASS / OK
FILL_WARN = PatternFill("solid", fgColor="FCE4D6")       # Cảnh báo / Đại tu / Chờ bổ sung

FONT_TITLE = Font(name=FONT_NAME, size=14, bold=True, color="1F4E78")
FONT_SUBTITLE = Font(name=FONT_NAME, size=10, italic=True, color="333333")
FONT_SEC = Font(name=FONT_NAME, size=11, bold=True, color="1F4E78")
FONT_TH = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
FONT_GROUP = Font(name=FONT_NAME, size=10, bold=True, color="000000")
FONT_TOTAL = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
FONT_DATA = Font(name=FONT_NAME, size=10, bold=False, color="000000")
FONT_INPUT = Font(name=FONT_NAME, size=10, bold=True, color="0000CC")
FONT_OK = Font(name=FONT_NAME, size=10, bold=True, color="274E13")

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
FMT_QTY = '#,##0;(#,##0);"-"'
FMT_DEC = '#,##0.00;(#,##0.00);"-"'
FMT_PCT = "0.00%"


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
    ws.title = "00_THAM_SO_QUY_CHE"
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "00. THAM SỐ HỆ THỐNG & QUY CHẾ PHÂN CẤP TÀI CHÍNH - TẠM ỨNG - QUYẾT TOÁN VỚI TẬP ĐOÀN",
        "Đơn vị: Ban Điều hành Tổng thầu / Công ty CP Phát triển Hạ tầng Phú Xuân (PXHT) - Dự án NMĐG tại Lào",
        5,
    )

    ws["A4"] = "I. CÁC NGƯỠNG KIỂM SOÁT TÀI CHÍNH & PHÂN CẤP THẨM QUYỀN BẮT BUỘC (THEO QUYẾT ĐỊNH NỘI BỘ 2026)"
    ws["A4"].font = FONT_SEC

    headers_1 = ["Mã TS", "Tên tham số / Quy định kiểm soát nội bộ", "Giá trị", "Đơn vị", "Căn cứ Quy chế / Văn bản Công ty"]
    for c, h in enumerate(headers_1, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 5, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 26

    params = [
        ("TS-01", "Năm tài chính kế hoạch", 2026, "Năm", "Quyết định số .../2026/QĐ-PXI của Chủ tịch HĐQT", FMT_QTY, True),
        ("TS-02", "Số kỳ quyết toán định kỳ trong năm (01 quý/lần)", 4, "Quý/năm", "Điều 3.3 Quy định: Quyết toán chi phí định kỳ 01 quý/lần", FMT_QTY, True),
        ("TS-03", "Số kỳ phân bổ kinh phí hàng tháng trong năm", 12, "Tháng/năm", "Điều 3.3 Quy định: Công ty phân bổ kinh phí hàng tháng", FMT_QTY, True),
        ("TS-04", "Tỷ lệ Công ty phân bổ tạm ứng đầu tháng cho Ban ĐH Tổng thầu", 0.50, "% Hạn mức", "Điều 3.3: Hàng tháng Công ty phân bổ 50% kinh phí cho Ban ĐH", FMT_PCT, True),
        ("TS-05", "Trần thẩm quyền Ban ĐH Tổng thầu tự phê duyệt hồ sơ thanh toán", 0.75, "% Hạn mức", "Điều 3.2: Ban ĐH phê duyệt thanh toán các khoản chi <= 75% kinh phí tháng", FMT_PCT, True),
        ("TS-06", "Biên độ giải ngân bổ sung trong thẩm quyền Ban ĐH (từ >50% đến 75%)", "=C10-C9", "% Hạn mức", "Ban ĐH phê duyệt và lập hồ sơ gửi Công ty giải ngân tiếp", FMT_PCT, False),
        ("TS-07", "Tỷ lệ kinh phí phải trình BLĐ Công ty phê duyệt trước khi chi (>75%)", "=1-C10", "% Hạn mức", "Điều 3.2: Tổng chi vượt 75% phải trình BLĐ Công ty duyệt trước khi chi", FMT_PCT, False),
        ("TS-08", "Ngưỡng cảnh báo sớm của CFO / Kế toán trưởng đơn vị", 0.65, "% Hạn mức", "Chốt chặn quản trị nội bộ: Chạm 65% phải chuẩn bị tờ trình dự phòng", FMT_PCT, True),
        ("TS-09", "Ngưỡng giờ máy hoạt động chuyển sang diện Sửa chữa lớn / Đại tu", 4000, "Giờ máy", "Phụ lục 01 (Mục II.2): Thời gian hoạt động đạt 4.000 giờ", FMT_QTY, True),
        ("TS-10", "Ngưỡng giá trị 1 lần hư hỏng chuyển sang diện Sửa chữa lớn / Đại tu", 150000000, "VNĐ/lần", "Phụ lục 01 (Mục II.2): Giá trị sửa chữa >= 150.000.000 đồng/lần", FMT_MONEY, True),
        ("TS-11", "Số bộ phận bắt buộc ký xác nhận trên Phiếu Nhập / Xuất kho", 3, "Bộ phận", "Phụ lục 02 (Mục 5): Đủ 03 bộ phận Kế toán, Vật tư, Thủ kho - Tổng thầu", FMT_QTY, True),
        ("TS-12", "Ngày chốt đo dầu tồn kho & kiểm kê vật tư định kỳ hàng tháng", 25, "Ngày", "Quy định chốt số liệu kiểm kê kho & đo dầu thiết bị ngày 25 hàng tháng", FMT_QTY, True),
    ]

    for idx, (code, name, val, unit, ref, num_fmt, is_input) in enumerate(params, start=6):
        ws.cell(idx, 1, code).alignment = ALIGN_C
        ws.cell(idx, 2, name).alignment = ALIGN_L
        c_val = ws.cell(idx, 3, val)
        c_val.alignment = ALIGN_R
        c_val.number_format = num_fmt
        ws.cell(idx, 4, unit).alignment = ALIGN_C
        ws.cell(idx, 5, ref).alignment = ALIGN_L
        style_range(ws, 1, idx, 5, idx, font=FONT_DATA, border=BORDER_DATA)
        if is_input:
            c_val.font = FONT_INPUT
            c_val.fill = FILL_INPUT
        else:
            c_val.font = FONT_GROUP
        ws.row_dimensions[idx].height = 21

    ws["A19"] = "II. DANH MỤC HẠNG MỤC & TRẦN NGÂN SÁCH NĂM ĐƯỢC BAN LÃNH ĐẠO PHÊ DUYỆT (PHỤ LỤC 03)"
    ws["A19"].font = FONT_SEC

    headers_2 = ["Mã Hạng mục", "Tên Hạng mục / Phạm vi quản lý", "Trần Ngân sách Năm theo QĐ (VNĐ)", "Số giờ ĐM/năm", "Căn cứ Pháp lý Nội bộ"]
    for c, h in enumerate(headers_2, 1):
        ws.cell(20, c, h)
    style_range(ws, 1, 20, 5, 20, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[20].height = 26

    hm_rows = [
        ("HM_KHOAN_PXHT", "Vật tư tiêu hao, SCTX & trung tu TB Khoan đá nổ mìn - Công ty PXHT (10 máy)", 7045500000, 2800, "Phụ lục 03 - QĐ Khoan đá nổ mìn (PXHT không vượt quá 7.045.500.000 đ/năm)"),
        ("HM_HTKT_PXHT", "Vật tư tiêu hao, SCTX & trung tu TB thi công HTKT - Công ty PXHT (398 máy/xe)", 34287360000, 3200, "Phụ lục 03 - QĐ Hạng mục HTKT (PXHT không vượt quá 34.287.360.000 đ/năm)"),
        ("HM_KHOAN_PXC", "Vật tư tiêu hao, SCTX & trung tu TB Khoan đá nổ mìn - Công ty PXC (16 máy - Tham chiếu)", 13408500000, 2800, "Bảng chi phí đính kèm Tờ trình Khoan đá nổ mìn (PXC: 13.408.500.000 đ/năm)"),
    ]
    for idx, (code, name, cap, hrs, ref) in enumerate(hm_rows, start=21):
        ws.cell(idx, 1, code).alignment = ALIGN_C
        ws.cell(idx, 2, name).alignment = ALIGN_L
        c_cap = ws.cell(idx, 3, cap)
        c_cap.alignment = ALIGN_R
        c_cap.number_format = FMT_MONEY
        c_hrs = ws.cell(idx, 4, hrs)
        c_hrs.alignment = ALIGN_R
        c_hrs.number_format = FMT_QTY
        ws.cell(idx, 5, ref).alignment = ALIGN_L
        style_range(ws, 1, idx, 5, idx, font=FONT_DATA, border=BORDER_DATA)
        c_cap.font = FONT_INPUT
        c_cap.fill = FILL_INPUT
        ws.row_dimensions[idx].height = 22

    # Row 24: Cộng PXHT
    ws.cell(24, 1, "TONG_PXHT").alignment = ALIGN_C
    ws.cell(24, 2, "Cộng Hạn mức Năm của Công ty PXHT (Khoan đá nổ mìn + HTKT)").alignment = ALIGN_L
    ws.cell(24, 3, "=SUM(C21:C22)").number_format = FMT_MONEY
    ws.cell(24, 3).alignment = ALIGN_R
    ws.cell(24, 4, "").alignment = ALIGN_C
    ws.cell(24, 5, "Tổng hạn mức chi phí thường xuyên & trung tu năm của PXHT").alignment = ALIGN_L
    style_range(ws, 1, 24, 5, 24, font=FONT_GROUP, fill=FILL_SUBHEADER, border=BORDER_TOTAL)
    ws.row_dimensions[24].height = 23

    # Row 25: Cộng toàn tổ hợp (PXHT + PXC)
    ws.cell(25, 1, "TONG_TOAN_BO").alignment = ALIGN_C
    ws.cell(25, 2, "Tổng cộng toàn tổ hợp (Bao gồm cả PXHT và PXC)").alignment = ALIGN_L
    ws.cell(25, 3, "=SUM(C21:C23)").number_format = FMT_MONEY
    ws.cell(25, 3).alignment = ALIGN_R
    ws.cell(25, 4, "").alignment = ALIGN_C
    ws.cell(25, 5, "Tổng hạn mức toàn dự án (PXHT + PXC)").alignment = ALIGN_L
    style_range(ws, 1, 25, 5, 25, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.row_dimensions[25].height = 24

    ws.freeze_panes = "A6"
    set_col_widths(ws, [18, 52, 22, 16, 56])


def build_sheet_01_dinh_muc(wb):
    ws = wb.create_sheet("01_DINH_MUC_THIET_BI")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "01. BẢNG ĐỊNH MỨC & HẠN MỨC CHI PHÍ VẬT TƯ TIÊU HAO, SỬA CHỮA THƯỜNG XUYÊN VÀ TRUNG TU THIẾT BỊ",
        "Căn cứ Phụ lục 03 Quyết định ban hành Quy định nội bộ của Công ty CP Phát triển Hạ tầng Phú Xuân (PXHT)",
        15,
    )

    # BẢNG I: KHOAN ĐÁ NỔ MÌN
    ws["A4"] = "I. BẢNG CHI PHÍ VẬT TƯ TIÊU HAO, SỬA CHỮA THƯỜNG XUYÊN & TRUNG TU THIẾT BỊ KHOAN ĐÁ NỔ MÌN (PHỤ LỤC 03)"
    ws["A4"].font = FONT_SEC

    headers_k = [
        "Mã ĐM", "Mã Hạng mục", "Loại máy và thiết bị (Theo loại mỏ đá)", "Năng suất (md/ca)",
        "Đơn giá (đ/giờ)", "Đơn giá (đ/md khoan)", "Số giờ HĐ 1 năm",
        "SL TB (PXHT)", "Thành tiền/năm PXHT (VNĐ)", "Hạn mức Quý PXHT (VNĐ)", "Hạn mức Tháng PXHT (VNĐ)",
        "SL TB (PXC)", "Thành tiền/năm PXC (VNĐ)", "Tổng SL TB", "Tổng Thành tiền/năm (VNĐ)"
    ]
    for c, h in enumerate(headers_k, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 15, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 30

    khoan_rows = [
        ("KHOAN-01", "HM_KHOAN_PXHT", "1.1. Máy khoan đá (Furukawa) - Sản xuất đá (mỏ đá vôi)", 400, 270000, 5400, 2800, 1, 4),
        ("KHOAN-02", "HM_KHOAN_PXHT", "1.2. Máy khoan đá (Zega) - Sản xuất đá (mỏ đá vôi)", 200, 135000, 5400, 2800, 4, 4),
        ("KHOAN-03", "HM_KHOAN_PXHT", "2.1. Máy khoan đá (Furukawa) - Sản xuất đá (mỏ đá granite)", 300, 487500, 13000, 2800, 2, 5),
        ("KHOAN-04", "HM_KHOAN_PXHT", "2.2. Máy khoan đá (Zega) - Sản xuất đá (mỏ đá granite)", 150, 243750, 13000, 2800, 3, 3),
    ]
    for r, (code, hm, name, ns, dg_h, dg_md, hrs, sl_pxht, sl_pxc) in enumerate(khoan_rows, start=6):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, hm).alignment = ALIGN_C
        ws.cell(r, 3, name).alignment = ALIGN_L
        ws.cell(r, 4, ns).number_format = FMT_QTY
        ws.cell(r, 5, dg_h).number_format = FMT_MONEY
        ws.cell(r, 6, dg_md).number_format = FMT_MONEY
        ws.cell(r, 7, hrs).number_format = FMT_QTY
        ws.cell(r, 8, sl_pxht).number_format = FMT_QTY
        ws.cell(r, 9, f"=E{r}*G{r}*H{r}").number_format = FMT_MONEY
        ws.cell(r, 10, f"=I{r}/'00_THAM_SO_QUY_CHE'!$C$7").number_format = FMT_MONEY
        ws.cell(r, 11, f"=I{r}/'00_THAM_SO_QUY_CHE'!$C$8").number_format = FMT_MONEY
        ws.cell(r, 12, sl_pxc).number_format = FMT_QTY
        ws.cell(r, 13, f"=E{r}*G{r}*L{r}").number_format = FMT_MONEY
        ws.cell(r, 14, f"=H{r}+L{r}").number_format = FMT_QTY
        ws.cell(r, 15, f"=I{r}+M{r}").number_format = FMT_MONEY

        style_range(ws, 1, r, 15, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in range(4, 16):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 21

    # Row 10: Cộng Khoan đá
    ws.cell(10, 1, "CONG_KHOAN").alignment = ALIGN_C
    ws.cell(10, 2, "HM_KHOAN_PXHT").alignment = ALIGN_C
    ws.cell(10, 3, "Cộng thiết bị Khoan đá nổ mìn").alignment = ALIGN_L
    for c_idx in (8, 9, 10, 11, 12, 13, 14, 15):
        col_let = get_column_letter(c_idx)
        cell = ws.cell(10, c_idx, f"=SUM({col_let}6:{col_let}9)")
        cell.alignment = ALIGN_R
        cell.number_format = FMT_QTY if c_idx in (8, 12, 14) else FMT_MONEY
    style_range(ws, 1, 10, 15, 10, font=FONT_GROUP, fill=FILL_SUBHEADER, border=BORDER_TOTAL)
    ws.row_dimensions[10].height = 23

    # BẢNG II: THIẾT BỊ THI CÔNG HTKT (PXHT)
    ws["A13"] = "II. BẢNG CHI PHÍ VẬT TƯ TIÊU HAO, SỬA CHỮA THƯỜNG XUYÊN & TRUNG TU THIẾT BỊ THI CÔNG HẠM MỤC HTKT - CÔNG TY PXHT (PHỤ LỤC 03)"
    ws["A13"].font = FONT_SEC

    headers_h = [
        "Mã ĐM", "Mã Hạng mục", "Loại máy và thiết bị thi công HTKT", "Nhóm Quản trị",
        "Đơn giá (đ/giờ)", "Số lượng thiết bị", "Số giờ HĐ/năm",
        "Chi phí/năm PXHT (VNĐ)", "Hạn mức Quý (VNĐ)", "Hạn mức Tháng (VNĐ)",
        "Tạm ứng 50%/Tháng (VNĐ)", "Bổ sung trong trần 75% (25%)", "Trần Ban ĐH duyệt 75%/Tháng",
        "Dự phòng trình BLĐ 25%/Tháng", "Kiểm tra Ngang (Chênh lệch)"
    ]
    for c, h in enumerate(headers_h, 1):
        ws.cell(14, c, h)
    style_range(ws, 1, 14, 15, 14, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[14].height = 30

    htkt_rows = [
        ("HTKT-01A", "HM_HTKT_PXHT", "1.1. Máy đào 300-490", "NHOM_MAY_DAO", 36000, 88, 3200),
        ("HTKT-01B", "HM_HTKT_PXHT", "1.2. Máy đào 200", "NHOM_MAY_DAO", 18000, 4, 3200),
        ("HTKT-01C", "HM_HTKT_PXHT", "1.3. Máy đào bánh lốp, xúc nhỏ", "NHOM_MAY_DAO", 15000, 10, 3200),
        ("HTKT-02", "HM_HTKT_PXHT", "2. Xúc lật", "NHOM_UI_LU_XUC", 18000, 8, 3200),
        ("HTKT-03", "HM_HTKT_PXHT", "3. Máy ủi các loại", "NHOM_UI_LU_XUC", 30000, 28, 3200),
        ("HTKT-04", "HM_HTKT_PXHT", "4. Máy lu các loại", "NHOM_UI_LU_XUC", 24000, 44, 3200),
        ("HTKT-05", "HM_HTKT_PXHT", "5. Xe Howo 3 chân/4 chân", "NHOM_VAN_TAI", 24000, 143, 3200),
        ("HTKT-06", "HM_HTKT_PXHT", "6. Xe bơm bê tông", "NHOM_CHUYEN_DUNG", 72000, 1, 3200),
        ("HTKT-07", "HM_HTKT_PXHT", "7. Xe bồn bê tông", "NHOM_CHUYEN_DUNG", 24000, 36, 3200),
        ("HTKT-08", "HM_HTKT_PXHT", "8. Xe tưới nước+hút bụi", "NHOM_CHUYEN_DUNG", 16800, 4, 3200),
        ("HTKT-09", "HM_HTKT_PXHT", "9. Xe đầu kéo và sơ mi", "NHOM_VAN_TAI", 19200, 3, 3200),
        ("HTKT-10", "HM_HTKT_PXHT", "10. Xe tải 8 tấn/5T/1.5-2.5T", "NHOM_VAN_TAI", 16800, 21, 3200),
        ("HTKT-11", "HM_HTKT_PXHT", "11. Máy khoan cọc nhồi", "NHOM_CHUYEN_DUNG", 72000, 2, 3200),
        ("HTKT-12", "HM_HTKT_PXHT", "12. Máy san", "NHOM_CHUYEN_DUNG", 30000, 2, 3200),
        ("HTKT-13", "HM_HTKT_PXHT", "13. Máy rải", "NHOM_CHUYEN_DUNG", 16000, 3, 3200),
        ("HTKT-14", "HM_HTKT_PXHT", "14. Xe tưới nhựa", "NHOM_CHUYEN_DUNG", 24000, 1, 3200),
        ("HTKT-15", "HM_HTKT_PXHT", "15. Xe cẩu tự hành", "NHOM_CHUYEN_DUNG", 19200, 1, 3200),
        ("HTKT-16", "HM_HTKT_PXHT", "16. Cẩu xích+lốp 55T-70T", "NHOM_CHUYEN_DUNG", 72000, 2, 3200),
        ("HTKT-17", "HM_HTKT_PXHT", "17. Cẩu 25/50T", "NHOM_CHUYEN_DUNG", 36000, 0, 3200),
    ]

    for r, (code, hm, name, grp, dg_h, sl, hrs) in enumerate(htkt_rows, start=15):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, hm).alignment = ALIGN_C
        ws.cell(r, 3, name).alignment = ALIGN_L
        ws.cell(r, 4, grp).alignment = ALIGN_C
        ws.cell(r, 5, dg_h).number_format = FMT_MONEY
        ws.cell(r, 6, sl).number_format = FMT_QTY
        ws.cell(r, 7, hrs).number_format = FMT_QTY
        ws.cell(r, 8, f"=E{r}*F{r}*G{r}").number_format = FMT_MONEY
        ws.cell(r, 9, f"=H{r}/'00_THAM_SO_QUY_CHE'!$C$7").number_format = FMT_MONEY
        ws.cell(r, 10, f"=H{r}/'00_THAM_SO_QUY_CHE'!$C$8").number_format = FMT_MONEY
        ws.cell(r, 11, f"=J{r}*'00_THAM_SO_QUY_CHE'!$C$9").number_format = FMT_MONEY
        ws.cell(r, 12, f"=J{r}*'00_THAM_SO_QUY_CHE'!$C$11").number_format = FMT_MONEY
        ws.cell(r, 13, f"=K{r}+L{r}").number_format = FMT_MONEY
        ws.cell(r, 14, f"=J{r}*'00_THAM_SO_QUY_CHE'!$C$12").number_format = FMT_MONEY
        ws.cell(r, 15, f"=J{r}-(K{r}+L{r}+N{r})").number_format = FMT_MONEY

        style_range(ws, 1, r, 15, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in range(5, 16):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 20

    # Row 34: Cộng HTKT
    ws.cell(34, 1, "CONG_HTKT").alignment = ALIGN_C
    ws.cell(34, 2, "HM_HTKT_PXHT").alignment = ALIGN_C
    ws.cell(34, 3, "Tổng cộng chi phí dự kiến/năm hạng mục HTKT (PXHT)").alignment = ALIGN_L
    ws.cell(34, 4, "ALL_HTKT").alignment = ALIGN_C
    ws.cell(34, 6, "=SUM(F15:F33)").number_format = FMT_QTY
    ws.cell(34, 6).alignment = ALIGN_R
    for c_idx in range(8, 16):
        col_let = get_column_letter(c_idx)
        cell = ws.cell(34, c_idx, f"=SUM({col_let}15:{col_let}33)")
        cell.alignment = ALIGN_R
        cell.number_format = FMT_MONEY
    style_range(ws, 1, 34, 15, 34, font=FONT_GROUP, fill=FILL_SUBHEADER, border=BORDER_TOTAL)
    ws.row_dimensions[34].height = 23

    # Row 35: TỔNG CỘNG TOÀN CÔNG TY PXHT (KHOAN ĐÁ + HTKT)
    ws.cell(35, 1, "TONG_PXHT").alignment = ALIGN_C
    ws.cell(35, 2, "PXHT_ALL").alignment = ALIGN_C
    ws.cell(35, 3, "TỔNG CỘNG HẠN MỨC NĂM CÔNG TY PXHT (I + II)").alignment = ALIGN_L
    ws.cell(35, 6, "=H10+F34").number_format = FMT_QTY
    ws.cell(35, 6).alignment = ALIGN_R
    ws.cell(35, 8, "=I10+H34").number_format = FMT_MONEY
    ws.cell(35, 8).alignment = ALIGN_R
    ws.cell(35, 9, "=J10+I34").number_format = FMT_MONEY
    ws.cell(35, 9).alignment = ALIGN_R
    ws.cell(35, 10, "=K10+J34").number_format = FMT_MONEY
    ws.cell(35, 10).alignment = ALIGN_R
    ws.cell(35, 11, "=J35*'00_THAM_SO_QUY_CHE'!$C$9").number_format = FMT_MONEY
    ws.cell(35, 11).alignment = ALIGN_R
    ws.cell(35, 12, "=J35*'00_THAM_SO_QUY_CHE'!$C$11").number_format = FMT_MONEY
    ws.cell(35, 12).alignment = ALIGN_R
    ws.cell(35, 13, "=K35+L35").number_format = FMT_MONEY
    ws.cell(35, 13).alignment = ALIGN_R
    ws.cell(35, 14, "=J35*'00_THAM_SO_QUY_CHE'!$C$12").number_format = FMT_MONEY
    ws.cell(35, 14).alignment = ALIGN_R
    ws.cell(35, 15, "=J35-(K35+L35+N35)").number_format = FMT_MONEY
    ws.cell(35, 15).alignment = ALIGN_R
    style_range(ws, 1, 35, 15, 35, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.row_dimensions[35].height = 25

    # BẢNG III: ĐỊNH MỨC CHI PHÍ SẢN XUẤT ĐÁ (ĐỒNG / 100M3)
    ws["A38"] = "III. ĐỊNH MỨC CHI PHÍ SẢN XUẤT ĐÁ NGUYÊN KHAI (ĐỒNG / 100 M3) - CƠ SỞ KIỂM SOÁT GIÁ THÀNH MỎ ĐÁ"
    ws["A38"].font = FONT_SEC

    headers_da = [
        "Mã ĐM Đá", "Loại mỏ đá", "Chủng loại máy khoan", "Năng suất (m3/ca)",
        "Vật liệu khoan (đ/100m3)", "Vật liệu nổ (đ/100m3)", "Cộng Vật liệu (đ/100m3)",
        "Nhân công (đ/100m3)", "Nhiên liệu (đ/100m3)", "Khấu hao (đ/100m3)",
        "Sửa chữa (đ/100m3)", "Chi phí khác (đ/100m3)", "Tổng giá thành (đ/100m3)",
        "Đơn giá quy đổi (đ/m3)", "(Tiêu hao+SC)/giờ khoan"
    ]
    for c, h in enumerate(headers_da, 1):
        ws.cell(39, c, h)
    style_range(ws, 1, 39, 15, 39, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[39].height = 28

    da_rows = [
        ("SXDA-01", "Sản xuất đá (mỏ đá vôi)", "Máy khoan đá (Furukawa)", 3673, 53280, 1374147, 170249, 330782, 145007, 26076, 9923, 364342),
        ("SXDA-02", "Sản xuất đá (mỏ đá vôi)", "Máy khoan đá (Zega)", 1836, 53280, 1374147, 184907, 352159, 154554, 27551, 10565, 183556),
        ("SXDA-03", "Sản xuất đá (mỏ đá granite)", "Máy khoan đá (Furukawa)", 2681, 165000, 1851677, 197409, 407024, 176097, 30877, 12211, 656434),
        ("SXDA-04", "Sản xuất đá (mỏ đá granite)", "Máy khoan đá (Zega)", 1339, 165000, 1851677, 227977, 451605, 196008, 33952, 13548, 332996),
    ]
    for r, (code, mo, may, ns, vlk, vln, nc, nl, kh, sc, khac, th_sc_gio) in enumerate(da_rows, start=40):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, mo).alignment = ALIGN_L
        ws.cell(r, 3, may).alignment = ALIGN_L
        ws.cell(r, 4, ns).number_format = FMT_QTY
        ws.cell(r, 5, vlk).number_format = FMT_MONEY
        ws.cell(r, 6, vln).number_format = FMT_MONEY
        ws.cell(r, 7, f"=E{r}+F{r}").number_format = FMT_MONEY
        ws.cell(r, 8, nc).number_format = FMT_MONEY
        ws.cell(r, 9, nl).number_format = FMT_MONEY
        ws.cell(r, 10, kh).number_format = FMT_MONEY
        ws.cell(r, 11, sc).number_format = FMT_MONEY
        ws.cell(r, 12, khac).number_format = FMT_MONEY
        ws.cell(r, 13, f"=G{r}+SUM(H{r}:L{r})").number_format = FMT_MONEY
        ws.cell(r, 14, f"=M{r}/100").number_format = FMT_DEC
        ws.cell(r, 15, th_sc_gio).number_format = FMT_MONEY
        style_range(ws, 1, r, 15, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in range(4, 16):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 21

    ws.freeze_panes = "D6"
    set_col_widths(ws, [13, 17, 36, 17, 16, 16, 16, 18, 18, 18, 18, 18, 18, 18, 18])


def build_sheet_02_ke_hoach_tam_ung(wb):
    ws = wb.create_sheet("02_KE_HOACH_TAM_UNG")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "02. BẢNG KẾ HOẠCH NHU CẦU KINH PHÍ QUÝ & ĐỀ NGHỊ TẠM ỨNG HÀNG THÁNG TRÌNH TẬP ĐOÀN",
        "Căn cứ Điều 3.1, 3.2 & 3.3 Quy định nội bộ PXHT: Phân bổ 50% đầu tháng | Ban ĐH duyệt <=75% | Trình BLĐ Công ty >75%",
        12,
    )

    ws["A4"] = "BẢNG TỔNG HỢP KẾ HOẠCH KINH PHÍ & PHÂN CẤP HẠN MỨC TẠM ỨNG - THANH TOÁN (ĐƠN VỊ: CÔNG TY PXHT)"
    ws["A4"].font = FONT_SEC

    headers = [
        "Mã KH", "Mã Hạng mục", "Nhóm Thiết bị / Nội dung Kinh phí", "Số lượng TB",
        "Hạn mức Năm (VNĐ)", "Hạn mức Quý (VNĐ)", "Hạn mức Phân bổ Tháng (100%)",
        "Tạm ứng Đầu tháng (50%)", "Bổ sung trong trần 75% (25%)",
        "Trần Ban ĐH Tự duyệt (75%)", "Dự phòng trình BLĐ (>75% = 25%)", "Checking Cân đối Ngang"
    ]
    for c, h in enumerate(headers, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 12, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 30

    rows_kh = [
        ("KH-01", "HM_KHOAN_PXHT", "Thiết bị Khoan đá nổ mìn - Mỏ đá vôi (Furukawa + Zega)", "='01_DINH_MUC_THIET_BI'!H6+'01_DINH_MUC_THIET_BI'!H7", "='01_DINH_MUC_THIET_BI'!I6+'01_DINH_MUC_THIET_BI'!I7"),
        ("KH-02", "HM_KHOAN_PXHT", "Thiết bị Khoan đá nổ mìn - Mỏ đá granite (Furukawa + Zega)", "='01_DINH_MUC_THIET_BI'!H8+'01_DINH_MUC_THIET_BI'!H9", "='01_DINH_MUC_THIET_BI'!I8+'01_DINH_MUC_THIET_BI'!I9"),
        ("KH-03", "HM_HTKT_PXHT", "Nhóm Máy đào HTKT (Máy đào 300-490, Máy đào 200, Bánh lốp)", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_MAY_DAO\", '01_DINH_MUC_THIET_BI'!$F$15:$F$33)", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_MAY_DAO\", '01_DINH_MUC_THIET_BI'!$H$15:$H$33)"),
        ("KH-04", "HM_HTKT_PXHT", "Nhóm Thiết bị San đắp HTKT (Xúc lật, Máy ủi, Máy lu các loại)", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_UI_LU_XUC\", '01_DINH_MUC_THIET_BI'!$F$15:$F$33)", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_UI_LU_XUC\", '01_DINH_MUC_THIET_BI'!$H$15:$H$33)"),
        ("KH-05", "HM_HTKT_PXHT", "Nhóm Xe vận chuyển HTKT (Xe Howo 3-4 chân, Đầu kéo, Xe tải)", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_VAN_TAI\", '01_DINH_MUC_THIET_BI'!$F$15:$F$33)", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_VAN_TAI\", '01_DINH_MUC_THIET_BI'!$H$15:$H$33)"),
        ("KH-06", "HM_HTKT_PXHT", "Nhóm Thiết bị Bê tông, Cọc nhồi, Mặt đường & Cẩu chuyên dùng", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_CHUYEN_DUNG\", '01_DINH_MUC_THIET_BI'!$F$15:$F$33)", "=SUMIF('01_DINH_MUC_THIET_BI'!$D$15:$D$33, \"NHOM_CHUYEN_DUNG\", '01_DINH_MUC_THIET_BI'!$H$15:$H$33)"),
    ]

    for r, (code, hm, desc, f_sl, f_nam) in enumerate(rows_kh, start=6):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, hm).alignment = ALIGN_C
        ws.cell(r, 3, desc).alignment = ALIGN_L
        ws.cell(r, 4, f_sl).number_format = FMT_QTY
        ws.cell(r, 5, f_nam).number_format = FMT_MONEY
        ws.cell(r, 6, f"=E{r}/'00_THAM_SO_QUY_CHE'!$C$7").number_format = FMT_MONEY
        ws.cell(r, 7, f"=E{r}/'00_THAM_SO_QUY_CHE'!$C$8").number_format = FMT_MONEY
        ws.cell(r, 8, f"=G{r}*'00_THAM_SO_QUY_CHE'!$C$9").number_format = FMT_MONEY
        ws.cell(r, 9, f"=G{r}*'00_THAM_SO_QUY_CHE'!$C$11").number_format = FMT_MONEY
        ws.cell(r, 10, f"=H{r}+I{r}").number_format = FMT_MONEY
        ws.cell(r, 11, f"=G{r}*'00_THAM_SO_QUY_CHE'!$C$12").number_format = FMT_MONEY
        ws.cell(r, 12, f"=G{r}-(H{r}+I{r}+K{r})").number_format = FMT_MONEY

        style_range(ws, 1, r, 12, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in range(4, 13):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 22

    # Row 12: TỔNG CỘNG
    ws.cell(12, 1, "TONG_KH").alignment = ALIGN_C
    ws.cell(12, 2, "ALL").alignment = ALIGN_C
    ws.cell(12, 3, "TỔNG CỘNG KẾ HOẠCH KINH PHÍ & HẠN MỨC TẠM ỨNG (PXHT)").alignment = ALIGN_L
    for c_idx in range(4, 13):
        col_let = get_column_letter(c_idx)
        cell = ws.cell(12, c_idx, f"=SUM({col_let}6:{col_let}11)")
        cell.alignment = ALIGN_R
        cell.number_format = FMT_QTY if c_idx == 4 else FMT_MONEY
    style_range(ws, 1, 12, 12, 12, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.row_dimensions[12].height = 25

    ws.freeze_panes = "D6"
    set_col_widths(ws, [12, 18, 44, 13, 18, 18, 18, 18, 18, 18, 18, 18])


def build_sheet_03_so_tam_ung(wb):
    ws = wb.create_sheet("03_SO_THEO_DOI_TAM_UNG")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "03. SỔ THEO DÕI TẠM ỨNG, GIẢI NGÂN & CÔNG NỢ NỘI BỘ VỚI TẬP ĐOÀN (TK 3368.TU & TK 141)",
        "Theo dõi luồng tiền Tập đoàn cấp tạm ứng 50% đầu kỳ, giải ngân bổ sung và bù trừ quyết toán hoàn ứng",
        11,
    )

    ws["A4"] = "BẢNG THEO DÕI CÔNG NỢ TẠM ỨNG NỘI BỘ GIỮA BAN ĐIỀU HÀNH TỔNG THẦU VÀ CÔNG TY (KỲ THÁNG HIỆN TẠI)"
    ws["A4"].font = FONT_SEC

    headers = [
        "Mã Đợt TU", "Mã Hạng mục", "Nội dung Tạm ứng / Giải ngân từ Công ty", "Tài khoản Nội bộ",
        "Dư Tạm ứng Đầu kỳ (VNĐ)", "Tạm ứng 50% Đầu tháng (VNĐ)", "Giải ngân Bổ sung trong kỳ (VNĐ)",
        "Tổng Tạm ứng Nhận trong kỳ (VNĐ)", "Giá trị Đủ ĐK Quyết toán trong kỳ (VNĐ)",
        "Dư Tạm ứng Cuối kỳ / (Phải cấp bù) (VNĐ)", "Trạng thái Đối chiếu Nội bộ"
    ]
    for c, h in enumerate(headers, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 11, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 30

    rows_tu = [
        ("TU-KHOAN-T1", "HM_KHOAN_PXHT", "Kinh phí tạm ứng 50% tháng - Thiết bị Khoan đá nổ mìn (PXHT)", "3368.TU_KHOAN", 0, "=SUMIF('02_KE_HOACH_TAM_UNG'!$B$6:$B$11, \"HM_KHOAN_PXHT\", '02_KE_HOACH_TAM_UNG'!$H$6:$H$11)", 0),
        ("TU-HTKT-T1", "HM_HTKT_PXHT", "Kinh phí tạm ứng 50% tháng - Thiết bị Thi công HTKT (PXHT)", "3368.TU_HTKT", 0, "=SUMIF('02_KE_HOACH_TAM_UNG'!$B$6:$B$11, \"HM_HTKT_PXHT\", '02_KE_HOACH_TAM_UNG'!$H$6:$H$11)", 0),
    ]

    for r, (code, hm, desc, tk, du_dk, f_tu50, bs) in enumerate(rows_tu, start=6):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, hm).alignment = ALIGN_C
        ws.cell(r, 3, desc).alignment = ALIGN_L
        ws.cell(r, 4, tk).alignment = ALIGN_C
        ws.cell(r, 5, du_dk).number_format = FMT_MONEY
        ws.cell(r, 6, f_tu50).number_format = FMT_MONEY
        ws.cell(r, 7, bs).number_format = FMT_MONEY
        ws.cell(r, 8, f"=F{r}+G{r}").number_format = FMT_MONEY
        ws.cell(r, 9, f"=SUMIFS('04_KIEM_SOAT_THANH_TOAN'!$J$6:$J$15, '04_KIEM_SOAT_THANH_TOAN'!$B$6:$B$15, B{r})").number_format = FMT_MONEY
        ws.cell(r, 10, f"=E{r}+H{r}-I{r}").number_format = FMT_MONEY
        ws.cell(r, 11, f"=IF(J{r}<0, \"CÔNG TY CẤP BÙ TIẾP (TRONG HẠN MỨC)\", \"CÒN DƯ TẠM ỨNG CHUYỂN KỲ SAU\")").alignment = ALIGN_C

        style_range(ws, 1, r, 11, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in range(5, 11):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 23

    # Row 8: Tổng cộng
    ws.cell(8, 1, "TONG_TU").alignment = ALIGN_C
    ws.cell(8, 2, "ALL").alignment = ALIGN_C
    ws.cell(8, 3, "TỔNG CỘNG TẠM ỨNG & QUYẾT TOÁN NỘI BỘ TRONG KỲ").alignment = ALIGN_L
    ws.cell(8, 4, "TK 3368").alignment = ALIGN_C
    for c_idx in range(5, 11):
        col_let = get_column_letter(c_idx)
        cell = ws.cell(8, c_idx, f"=SUM({col_let}6:{col_let}7)")
        cell.alignment = ALIGN_R
        cell.number_format = FMT_MONEY
    ws.cell(8, 11, "=IF(E8+H8-I8-J8=0, \"OK - CÂN ĐỐI\", \"LỆCH\")").alignment = ALIGN_C
    style_range(ws, 1, 8, 11, 8, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.row_dimensions[8].height = 25

    ws.freeze_panes = "D6"
    set_col_widths(ws, [16, 18, 42, 16, 18, 18, 18, 18, 20, 20, 28])


def build_sheet_04_kiem_soat_thanh_toan(wb):
    ws = wb.create_sheet("04_KIEM_SOAT_THANH_TOAN")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "04. SỔ GÁC CỔNG HỒ SƠ MUA SẮM & ĐỀ NGHỊ THANH TOÁN (PAYMENT GATEKEEPER - 3-WAY MATCHING)",
        "Tự động lọc Đại tu (>=4.000h hoặc >=150 triệu đ), kiểm tra 03 chữ ký Phiếu kho (Kế toán - Vật tư - Thủ kho) & Thu hồi vật tư cũ",
        15,
    )

    ws["A4"] = "DANH SÁCH HỒ SƠ MUA SẮM, XUẤT KHO & ĐỀ NGHỊ THANH TOÁN TRONG KỲ (KIỂM SOÁT TRƯỚC KHI CHI & TRƯỚC KHI QUYẾT TOÁN)"
    ws["A4"].font = FONT_SEC

    headers = [
        "Mã Hồ sơ", "Mã Hạng mục", "Nội dung Mua sắm / Sửa chữa Thiết bị (Kèm số đầu máy)", "Mã Thiết bị / Đội",
        "Số giờ máy đã HĐ", "Giá trị Đề nghị Trước VAT (VNĐ)", "Phân loại Thường xuyên vs Đại tu",
        "Phiếu Kho đủ 03 Chữ ký?", "Thu hồi Vật tư cũ?", "Giá trị Đủ ĐK Quyết toán Thường xuyên (VNĐ)",
        "Giá trị Đại tu Tách Tờ trình Riêng (VNĐ)", "Giá trị Tạm giữ Chờ Bổ sung Hồ sơ (VNĐ)",
        "Tỷ lệ % so Hạn mức Tháng", "Thẩm quyền Phê duyệt theo Quy chế", "Checking Dòng"
    ]
    for c, h in enumerate(headers, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 15, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 32

    # 10 dòng nghiệp vụ thực tế tại Dự án NMĐG tại Lào (PXHT)
    # Lưu ý: Ngưỡng 150tr áp dụng cho 01 lần hư hỏng / 01 hạng mục hư hỏng của đầu máy (nếu mua vật tư tiêu hao theo lô cho N đầu máy thì tính bình quân/máy)
    sample_payments = [
        ("HS-001", "HM_KHOAN_PXHT", "Mua mũi khoan đá vôi & khớp nối cần máy Furukawa (01 máy)", "FKW-DV-01", 1850, 48000000, 1, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-002", "HM_KHOAN_PXHT", "Mua cần khoan, chuôi búa & lọc thủy lực máy Zega (04 máy đá vôi)", "ZGA-DV-01..04", 2100, 92000000, 4, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-003", "HM_KHOAN_PXHT", "Mua mũi khoan hợp kim đặc chủng mỏ đá granite (02 máy Furukawa)", "FKW-GR-01..02", 2450, 142000000, 2, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-004", "HM_KHOAN_PXHT", "Sửa chữa thường xuyên búa khoan & thay tuy-ô máy Zega (03 máy granite)", "ZGA-GR-01..03", 2300, 118000000, 3, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-005", "HM_KHOAN_PXHT", "Thay bộ phớt & van điều khiển máy khoan Zega (01 máy - chưa nộp van cũ)", "ZGA-GR-02", 1950, 35000000, 1, "Đủ 3 chữ ký", "Chưa thu hồi"),
        ("HS-006", "HM_HTKT_PXHT", "Mua răng gầu, lưỡi cắt, lọc dầu & mỡ bôi trơn đội Máy đào 300-490 (20 máy)", "MD300-NHOM1", 2650, 620000000, 20, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-007", "HM_HTKT_PXHT", "Mua săm lốp, nhíp, má phanh & ắc quy đội Xe Howo 3-4 chân (35 xe)", "HOWO-DOI1", 2800, 740000000, 35, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-008", "HM_HTKT_PXHT", "Sửa chữa thường xuyên & trung tu hệ thống thủy lực Máy ủi + Máy lu (15 máy)", "UILU-DOI2", 2950, 450000000, 15, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-009", "HM_HTKT_PXHT", "Thay thế phụ tùng tiêu hao Xe bơm bê tông, Xe bồn & Cọc nhồi (10 máy)", "BTONG-CN01", 2400, 290000000, 10, "Đủ 3 chữ ký", "Đã thu hồi"),
        ("HS-010", "HM_HTKT_PXHT", "ĐẠI TU động cơ & bơm tổng Máy đào 450 (01 máy - chạy 4.250h, 185tr/lần)", "MD450-SO08", 4250, 185000000, 1, "Đủ 3 chữ ký", "Đã thu hồi"),
    ]

    for r, (code, hm, desc, tb, hrs, amt, n_machines, sig3, recov) in enumerate(sample_payments, start=6):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, hm).alignment = ALIGN_C
        ws.cell(r, 3, desc).alignment = ALIGN_L
        ws.cell(r, 4, tb).alignment = ALIGN_C
        ws.cell(r, 5, hrs).number_format = FMT_QTY
        ws.cell(r, 6, amt).number_format = FMT_MONEY
        # Col 7 (G): Phân loại Thường xuyên vs Đại tu (chạm 4.000h hoặc Giá trị/1 đầu máy >= 150tr)
        ws.cell(r, 7, f"=IF(OR(E{r}>='00_THAM_SO_QUY_CHE'!$C$14, (F{r}/{n_machines})>='00_THAM_SO_QUY_CHE'!$C$15), \"ĐẠI TU (TRÌNH BLĐ RIÊNG)\", \"THƯỜNG XUYÊN & TRUNG TU\")").alignment = ALIGN_C
        ws.cell(r, 8, sig3).alignment = ALIGN_C
        ws.cell(r, 9, recov).alignment = ALIGN_C
        # Col 10 (J): Đủ ĐK Quyết toán Thường xuyên
        ws.cell(r, 10, f"=IF(AND(G{r}=\"THƯỜNG XUYÊN & TRUNG TU\", H{r}=\"Đủ 3 chữ ký\", I{r}=\"Đã thu hồi\"), F{r}, 0)").number_format = FMT_MONEY
        # Col 11 (K): Đại tu tách tờ trình riêng
        ws.cell(r, 11, f"=IF(G{r}=\"ĐẠI TU (TRÌNH BLĐ RIÊNG)\", F{r}, 0)").number_format = FMT_MONEY
        # Col 12 (L): Tạm giữ chờ bổ sung hồ sơ
        ws.cell(r, 12, f"=F{r}-J{r}-K{r}").number_format = FMT_MONEY
        # Col 13 (M): Tỷ lệ % lũy kế của Hạng mục so với Hạn mức tháng
        ws.cell(r, 13, f"=SUMIFS($J$6:$J{r}, $B$6:$B{r}, B{r})/SUMIF('02_KE_HOACH_TAM_UNG'!$B$6:$B$11, B{r}, '02_KE_HOACH_TAM_UNG'!$G$6:$G$11)").number_format = FMT_PCT
        # Col 14 (N): Thẩm quyền phê duyệt
        ws.cell(r, 14, f"=IF(G{r}=\"ĐẠI TU (TRÌNH BLĐ RIÊNG)\", \"TRÌNH BLĐ CÔNG TY (ĐẠI TU)\", IF(L{r}>0, \"CHỜ BỔ SUNG HỒ SƠ KHO\", IF(M{r}<='00_THAM_SO_QUY_CHE'!$C$10, \"BAN ĐH TỔNG THẦU DUYỆT (<=75%)\", \"TRÌNH BLĐ CÔNG TY DUYỆT (>75%)\")))").alignment = ALIGN_C
        # Col 15 (O): Checking ngang
        ws.cell(r, 15, f"=F{r}-(J{r}+K{r}+L{r})").number_format = FMT_MONEY

        style_range(ws, 1, r, 15, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in (5, 6, 10, 11, 12, 13, 15):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 22

    # Row 16: Tổng cộng
    ws.cell(16, 1, "TONG_HS").alignment = ALIGN_C
    ws.cell(16, 2, "ALL").alignment = ALIGN_C
    ws.cell(16, 3, "TỔNG CỘNG HỒ SƠ ĐỀ NGHỊ THANH TOÁN TRONG KỲ").alignment = ALIGN_L
    for c_idx in (6, 10, 11, 12, 15):
        col_let = get_column_letter(c_idx)
        cell = ws.cell(16, c_idx, f"=SUM({col_let}6:{col_let}15)")
        cell.alignment = ALIGN_R
        cell.number_format = FMT_MONEY
    style_range(ws, 1, 16, 15, 16, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.row_dimensions[16].height = 25

    ws.freeze_panes = "D6"
    set_col_widths(ws, [12, 17, 42, 15, 15, 18, 24, 16, 16, 18, 18, 18, 15, 28, 15])


def build_sheet_05_thu_hoi_vat_tu(wb):
    ws = wb.create_sheet("05_THU_HOI_THANH_LY_VT")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "05. SỔ THEO DÕI THU HỒI VẬT TƯ, PHỤ TÙNG CŨ SAU THAY THẾ & THANH LÝ PHẾ LIỆU (TK 152.THUHOI)",
        "Thực hiện Bước 7, 8, 11 Phụ lục 01 & 02 Quy định PXHT: Bắt buộc thu hồi vật tư cũ khi xuất kho thay thế, kiểm kê hàng tháng & thanh lý",
        11,
    )

    ws["A4"] = "BẢNG TỔNG HỢP NHẬP - XUẤT - TỒN KHO VẬT TƯ / PHỤ TÙNG CŨ THU HỒI CHỜ THANH LÝ"
    ws["A4"].font = FONT_SEC

    headers = [
        "Mã VT Cũ", "Mã Hạng mục", "Tên Vật tư / Phụ tùng Cũ Thu hồi sau Sửa chữa", "Đơn vị tính",
        "Tồn Đầu kỳ (SL)", "SL Xuất Mới Thay thế", "SL Cũ Đã Thu hồi Nhập kho",
        "SL Đã Thanh lý (BLĐ duyệt)", "Tồn Kho Thu hồi Cuối kỳ (SL)",
        "Giá trị Phế liệu Ước tính (VNĐ)", "Checking Cân đối Kho Thu hồi"
    ]
    for c, h in enumerate(headers, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 11, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 28

    recov_items = [
        ("TH-01", "HM_KHOAN_PXHT", "Mũi khoan đá hợp kim các loại đã mòn hết khấu hao", "Cái", 12, 45, 45, 30, 8500000),
        ("TH-02", "HM_KHOAN_PXHT", "Cần khoan & khớp nối cần gãy/mòn ren (Furukawa, Zega)", "Cây", 4, 10, 10, 8, 12000000),
        ("TH-03", "HM_HTKT_PXHT", "Lốp xe tải nặng Howo 3-4 chân & máy công trình đã mòn/nổ", "Quả", 18, 36, 36, 24, 27000000),
        ("TH-04", "HM_HTKT_PXHT", "Ắc quy 12V-150Ah/200Ah hỏng thu hồi đổi mới", "Bình", 6, 14, 14, 12, 9600000),
        ("TH-05", "HM_HTKT_PXHT", "Răng gầu máy đào, lưỡi ben máy ủi, nhíp gãy & sắt thép phế liệu", "Kg", 850, 1420, 1420, 1500, 19250000),
    ]

    for r, (code, hm, name, unit, ton_dk, xuat_moi, thu_hoi, thanh_ly, val_est) in enumerate(recov_items, start=6):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, hm).alignment = ALIGN_C
        ws.cell(r, 3, name).alignment = ALIGN_L
        ws.cell(r, 4, unit).alignment = ALIGN_C
        ws.cell(r, 5, ton_dk).number_format = FMT_QTY
        ws.cell(r, 6, xuat_moi).number_format = FMT_QTY
        ws.cell(r, 7, thu_hoi).number_format = FMT_QTY
        ws.cell(r, 8, thanh_ly).number_format = FMT_QTY
        ws.cell(r, 9, f"=E{r}+G{r}-H{r}").number_format = FMT_QTY
        ws.cell(r, 10, val_est).number_format = FMT_MONEY
        ws.cell(r, 11, f"=I{r}-(E{r}+G{r}-H{r})").number_format = FMT_QTY

        style_range(ws, 1, r, 11, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in range(5, 12):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 22

    # Row 11: Tổng cộng
    ws.cell(11, 1, "TONG_TH").alignment = ALIGN_C
    ws.cell(11, 2, "ALL").alignment = ALIGN_C
    ws.cell(11, 3, "TỔNG CỘNG VẬT TƯ / PHỤ TÙNG CŨ THU HỒI").alignment = ALIGN_L
    ws.cell(11, 4, "-").alignment = ALIGN_C
    for c_idx in range(5, 12):
        col_let = get_column_letter(c_idx)
        cell = ws.cell(11, c_idx, f"=SUM({col_let}6:{col_let}10)")
        cell.alignment = ALIGN_R
        cell.number_format = FMT_MONEY if c_idx == 10 else FMT_QTY
    style_range(ws, 1, 11, 11, 11, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.row_dimensions[11].height = 25

    ws.freeze_panes = "D6"
    set_col_widths(ws, [12, 18, 44, 12, 15, 16, 16, 16, 16, 18, 16])


def build_sheet_06_quyet_toan_tap_doan(wb):
    ws = wb.create_sheet("06_QUYET_TOAN_TAP_DOAN")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "06. BẢNG TỔNG HỢP QUYẾT TOÁN KINH PHÍ ĐỊNH KỲ TRÌNH BAN LÃNH ĐẠO CÔNG TY (TẬP ĐOÀN)",
        "Căn cứ Điều 3.3 & Bước 10 Phụ lục 01-02: Phòng Kế toán chủ trì tổng hợp quyết toán trình BLĐ Công ty phê duyệt làm cơ sở phân bổ kỳ tiếp theo",
        13,
    )

    ws["A4"] = "BẢNG TỔNG HỢP ĐỐI CHIẾU HẠN MỨC - TẠM ỨNG - QUYẾT TOÁN KINH PHÍ VẬT TƯ TIÊU HAO, SCTX & TRUNG TU (PXHT)"
    ws["A4"].font = FONT_SEC

    headers = [
        "Mã QT", "Mã Hạng mục", "Tên Hạng mục Quyết toán",
        "Hạn mức Phân bổ Tháng (100%)", "Trần Ban ĐH Duyệt (75%)",
        "Đã Nhận Tạm ứng Đầu kỳ (50%)", "Tổng Phát sinh Đề nghị (VNĐ)",
        "Giá trị Đủ ĐK Quyết toán Thường xuyên", "Giá trị Đại tu Tách Tờ trình Riêng",
        "Giá trị Tạm giữ Chờ Bổ sung Hồ sơ", "Kinh phí Đề nghị Công ty Giải ngân Tiếp",
        "Tỷ lệ Thực hiện / Hạn mức", "Đánh giá Thẩm quyền & Trạng thái Quyết toán"
    ]
    for c, h in enumerate(headers, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 13, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 32

    qt_rows = [
        ("QT-01", "HM_KHOAN_PXHT", "Thiết bị thi công công tác Khoan đá nổ mìn - Dự án NMĐG tại Lào (PXHT)"),
        ("QT-02", "HM_HTKT_PXHT", "Thiết bị thi công hạng mục Hạ tầng kỹ thuật (HTKT) - Dự án NMĐG tại Lào (PXHT)"),
    ]

    for r, (code, hm, name) in enumerate(qt_rows, start=6):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, hm).alignment = ALIGN_C
        ws.cell(r, 3, name).alignment = ALIGN_L
        # D: Hạn mức phân bổ tháng 100%
        ws.cell(r, 4, f"=SUMIF('02_KE_HOACH_TAM_UNG'!$B$6:$B$11, B{r}, '02_KE_HOACH_TAM_UNG'!$G$6:$G$11)").number_format = FMT_MONEY
        # E: Trần Ban ĐH duyệt 75%
        ws.cell(r, 5, f"=SUMIF('02_KE_HOACH_TAM_UNG'!$B$6:$B$11, B{r}, '02_KE_HOACH_TAM_UNG'!$J$6:$J$11)").number_format = FMT_MONEY
        # F: Đã nhận tạm ứng 50%
        ws.cell(r, 6, f"=SUMIF('03_SO_THEO_DOI_TAM_UNG'!$B$6:$B$7, B{r}, '03_SO_THEO_DOI_TAM_UNG'!$H$6:$H$7)").number_format = FMT_MONEY
        # G: Tổng phát sinh đề nghị
        ws.cell(r, 7, f"=SUMIF('04_KIEM_SOAT_THANH_TOAN'!$B$6:$B$15, B{r}, '04_KIEM_SOAT_THANH_TOAN'!$F$6:$F$15)").number_format = FMT_MONEY
        # H: Giá trị đủ ĐK quyết toán thường xuyên
        ws.cell(r, 8, f"=SUMIF('04_KIEM_SOAT_THANH_TOAN'!$B$6:$B$15, B{r}, '04_KIEM_SOAT_THANH_TOAN'!$J$6:$J$15)").number_format = FMT_MONEY
        # I: Giá trị Đại tu tách tờ trình riêng
        ws.cell(r, 9, f"=SUMIF('04_KIEM_SOAT_THANH_TOAN'!$B$6:$B$15, B{r}, '04_KIEM_SOAT_THANH_TOAN'!$K$6:$F$15)").number_format = FMT_MONEY
        # Fix exact range for Col I -> $K$6:$K$15
        ws.cell(r, 9, f"=SUMIF('04_KIEM_SOAT_THANH_TOAN'!$B$6:$B$15, B{r}, '04_KIEM_SOAT_THANH_TOAN'!$K$6:$K$15)").number_format = FMT_MONEY
        # J: Giá trị tạm giữ chờ bổ sung hồ sơ
        ws.cell(r, 10, f"=SUMIF('04_KIEM_SOAT_THANH_TOAN'!$B$6:$B$15, B{r}, '04_KIEM_SOAT_THANH_TOAN'!$L$6:$L$15)").number_format = FMT_MONEY
        # K: Kinh phí đề nghị Công ty giải ngân tiếp (= H - F)
        ws.cell(r, 11, f"=H{r}-F{r}").number_format = FMT_MONEY
        # L: Tỷ lệ thực hiện / Hạn mức tháng (= H / D)
        ws.cell(r, 12, f"=H{r}/D{r}").number_format = FMT_PCT
        # M: Đánh giá thẩm quyền
        ws.cell(r, 13, f"=IF(H{r}<=E{r}, \"TRONG THẨM QUYỀN 75% BAN ĐH - ĐỦ ĐK QUYẾT TOÁN\", \"VƯỢT 75% - PHẢI CÓ PHÊ DUYỆT BLĐ CÔNG TY\")").alignment = ALIGN_C

        style_range(ws, 1, r, 13, r, font=FONT_DATA, border=BORDER_DATA)
        for c_idx in range(4, 13):
            ws.cell(r, c_idx).alignment = ALIGN_R
        ws.row_dimensions[r].height = 24

    # Row 8: TỔNG CỘNG QUYẾT TOÁN
    ws.cell(8, 1, "TONG_QT").alignment = ALIGN_C
    ws.cell(8, 2, "ALL").alignment = ALIGN_C
    ws.cell(8, 3, "TỔNG CỘNG QUYẾT TOÁN TOÀN ĐƠN VỊ PXHT TRONG KỲ").alignment = ALIGN_L
    for c_idx in range(4, 12):
        col_let = get_column_letter(c_idx)
        cell = ws.cell(8, c_idx, f"=SUM({col_let}6:{col_let}7)")
        cell.alignment = ALIGN_R
        cell.number_format = FMT_MONEY
    ws.cell(8, 12, "=H8/D8").number_format = FMT_PCT
    ws.cell(8, 12).alignment = ALIGN_R
    ws.cell(8, 13, "=IF(H8<=E8, \"ĐẠT CHUẨN QUY CHẾ - TRÌNH BLĐ PHÊ DUYỆT\", \"CẦN RÀ SOÁT\")").alignment = ALIGN_C
    style_range(ws, 1, 8, 13, 8, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.row_dimensions[8].height = 26

    ws.freeze_panes = "D6"
    set_col_widths(ws, [12, 18, 44, 18, 18, 18, 18, 18, 18, 18, 18, 15, 34])


def build_sheet_99_kiem_tra(wb):
    ws = wb.create_sheet("99_KIEM_TRA")
    ws.views.sheetView[0].showGridLines = True
    add_sheet_banner(
        ws,
        "99. BẢNG KIỂM SOÁT & ĐỐI CHIẾU CHÉO TỰ ĐỘNG (COMPLETION GATE DASHBOARD)",
        "Tất cả các chỉ tiêu đối chiếu giữa Tham số - Định mức - Kế hoạch Tạm ứng - Thanh toán - Quyết toán phải có Chênh lệch = 0",
        6,
    )

    ws["A4"] = "BẢNG KIỂM ĐỊNH CHẤT LƯỢNG & CÂN ĐỐI KẾ TOÁN TỰ ĐỘNG (8 CHỐT KIỂM SOÁT)"
    ws["A4"].font = FONT_SEC

    headers = ["Mã Chốt", "Nội dung Kiểm soát & Đối chiếu Chéo", "Giá trị Vế Trái (Nguồn 1)", "Giá trị Vế Phải (Nguồn 2)", "Chênh lệch", "Trạng thái Gate"]
    for c, h in enumerate(headers, 1):
        ws.cell(5, c, h)
    style_range(ws, 1, 5, 6, 5, font=FONT_TH, fill=FILL_NAVY, border=BORDER_TH, alignment=ALIGN_C)
    ws.row_dimensions[5].height = 28

    checks = [
        (
            "CHK-01",
            "Khớp Hạn mức Năm Thiết bị Khoan đá nổ mìn PXHT (01_DINH_MUC vs 00_THAM_SO = 7.045.500.000 đ)",
            "='01_DINH_MUC_THIET_BI'!I10",
            "='00_THAM_SO_QUY_CHE'!C21",
        ),
        (
            "CHK-02",
            "Khớp Hạn mức Năm Thiết bị HTKT PXHT (01_DINH_MUC vs 00_THAM_SO = 34.287.360.000 đ)",
            "='01_DINH_MUC_THIET_BI'!H34",
            "='00_THAM_SO_QUY_CHE'!C22",
        ),
        (
            "CHK-03",
            "Khớp Tổng Hạn mức Năm trên Kế hoạch Tạm ứng vs Bảng Định mức (41.332.860.000 đ)",
            "='02_KE_HOACH_TAM_UNG'!E12",
            "='01_DINH_MUC_THIET_BI'!H35",
        ),
        (
            "CHK-04",
            "Khớp Cân đối Phân bổ Tháng 100% = Tạm ứng 50% + Bổ sung 25% + Dự phòng 25% trên 02_KE_HOACH",
            "='02_KE_HOACH_TAM_UNG'!G12",
            "='02_KE_HOACH_TAM_UNG'!H12+'02_KE_HOACH_TAM_UNG'!I12+'02_KE_HOACH_TAM_UNG'!K12",
        ),
        (
            "CHK-05",
            "Khớp Cân đối Công nợ Tạm ứng Nội bộ trên 03_SO_THEO_DOI_TAM_UNG (Đầu kỳ + Nhận - Quyết toán = Cuối kỳ)",
            "='03_SO_THEO_DOI_TAM_UNG'!E8+'03_SO_THEO_DOI_TAM_UNG'!H8-'03_SO_THEO_DOI_TAM_UNG'!I8",
            "='03_SO_THEO_DOI_TAM_UNG'!J8",
        ),
        (
            "CHK-06",
            "Khớp Tổng Chi phí Đề nghị Thanh toán = Đủ ĐK Quyết toán + Đại tu Tách riêng + Tạm giữ Chờ bổ sung",
            "='04_KIEM_SOAT_THANH_TOAN'!F16",
            "='04_KIEM_SOAT_THANH_TOAN'!J16+'04_KIEM_SOAT_THANH_TOAN'!K16+'04_KIEM_SOAT_THANH_TOAN'!L16",
        ),
        (
            "CHK-07",
            "Khớp Liên kết SUMIFS từ 04_KIEM_SOAT_THANH_TOAN sang 06_QUYET_TOAN_TAP_DOAN (Không rớt mã HM)",
            "='06_QUYET_TOAN_TAP_DOAN'!H8",
            "='04_KIEM_SOAT_THANH_TOAN'!J16",
        ),
        (
            "CHK-08",
            "Khớp Cân đối Nhập - Xuất - Tồn Kho Vật tư Cũ Thu hồi trên 05_THU_HOI_THANH_LY_VT",
            "='05_THU_HOI_THANH_LY_VT'!E11+'05_THU_HOI_THANH_LY_VT'!G11-'05_THU_HOI_THANH_LY_VT'!H11",
            "='05_THU_HOI_THANH_LY_VT'!I11",
        ),
    ]

    for r, (code, desc, f_left, f_right) in enumerate(checks, start=6):
        ws.cell(r, 1, code).alignment = ALIGN_C
        ws.cell(r, 2, desc).alignment = ALIGN_L
        ws.cell(r, 3, f_left).number_format = FMT_MONEY
        ws.cell(r, 4, f_right).number_format = FMT_MONEY
        ws.cell(r, 5, f"=C{r}-D{r}").number_format = FMT_MONEY
        ws.cell(r, 6, f"=IF(ABS(E{r})<1, \"PASS - KHỚP 100%\", \"FAIL - LỆCH SỐ LIỆU\")").alignment = ALIGN_C

        style_range(ws, 1, r, 6, r, font=FONT_DATA, border=BORDER_DATA)
        ws.cell(r, 3).alignment = ALIGN_R
        ws.cell(r, 4).alignment = ALIGN_R
        ws.cell(r, 5).alignment = ALIGN_R
        ws.cell(r, 6).font = FONT_OK
        ws.cell(r, 6).fill = FILL_OK
        ws.row_dimensions[r].height = 23

    # Row 14: Tổng hợp Chênh lệch tuyệt đối
    ws.cell(14, 1, "GATE_SUM").alignment = ALIGN_C
    ws.cell(14, 2, "TỔNG CHÊNH LỆCH TOÀN HỆ THỐNG (BẮT BUỘC = 0)").alignment = ALIGN_L
    ws.cell(14, 3, "=SUM(C6:C13)").number_format = FMT_MONEY
    ws.cell(14, 4, "=SUM(D6:D13)").number_format = FMT_MONEY
    ws.cell(14, 5, "=SUM(E6:E13)").number_format = FMT_MONEY
    ws.cell(14, 6, "=IF(ABS(E14)<1, \"PASS - ĐỦ ĐIỀU KIỆN HOÀN THÀNH\", \"FAIL\")").alignment = ALIGN_C
    style_range(ws, 1, 14, 6, 14, font=FONT_TOTAL, fill=FILL_NAVY, border=BORDER_TOTAL)
    ws.cell(14, 3).alignment = ALIGN_R
    ws.cell(14, 4).alignment = ALIGN_R
    ws.cell(14, 5).alignment = ALIGN_R
    ws.row_dimensions[14].height = 25

    ws.freeze_panes = "A6"
    set_col_widths(ws, [14, 64, 22, 22, 18, 26])


def build_workbook(out_path):
    wb = openpyxl.Workbook()
    build_sheet_00_tham_so(wb)
    build_sheet_01_dinh_muc(wb)
    build_sheet_02_ke_hoach_tam_ung(wb)
    build_sheet_03_so_tam_ung(wb)
    build_sheet_04_kiem_soat_thanh_toan(wb)
    build_sheet_05_thu_hoi_vat_tu(wb)
    build_sheet_06_quyet_toan_tap_doan(wb)
    build_sheet_99_kiem_tra(wb)

    abs_out = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(abs_out), exist_ok=True)
    wb.save(abs_out)
    print(f"[OK] Đã khởi tạo thành công hệ thống file Excel tại: {abs_out}")


def main():
    parser = argparse.ArgumentParser(description="Khởi tạo Master File Excel Kiểm soát Tài chính - Tạm ứng - Quyết toán Tập đoàn.")
    parser.add_argument(
        "--out",
        default="PXHT_HE_THONG_KIEM_SOAT_TAI_CHINH_TAM_UNG_QUYET_TOAN_TAP_DOAN.xlsx",
        help="Đường dẫn file Excel đầu ra",
    )
    args = parser.parse_args()
    build_workbook(args.out)


if __name__ == "__main__":
    main()
