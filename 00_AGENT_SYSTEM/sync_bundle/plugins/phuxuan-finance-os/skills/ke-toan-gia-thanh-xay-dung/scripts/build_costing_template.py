#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_costing_template.py - Khởi tạo nhanh bộ khung File Excel Tính Giá thành chuẩn
(đầy đủ công thức sống, định dạng kế toán chuẩn, sheet Kiểm soát tự động).
Hỗ trợ 2 chế độ:
  --loai cdt      : Chủ đầu tư Bất động sản (Quỹ căn, TMĐT, HĐ_NT, Lãi vay, Tổng hợp Giá thành A-G, Kiểm tra)
  --loai nhathau  : Nhà thầu Xây lắp (Danh mục Hạng mục, Tập hợp 621/622/623/627, Phân bổ 627, Bảng giá thành 154, Kiểm tra)

Cách dùng:
  python build_costing_template.py --loai cdt --ten-du-an "KHU BIỆT THỰ BT1 - 79 VILLA" --out "Mau_Gia_Thanh_CDT.xlsx"
  python build_costing_template.py --loai nhathau --ten-du-an "GÓI THẦU THI CÔNG HẠ TẦNG & KẾT CẤU" --out "Mau_Gia_Thanh_NhaThau.xlsx"
"""
import argparse
import os
import sys
import xlsxwriter

sys.stdout.reconfigure(encoding="utf-8")


def create_formats(wb):
    font = "Times New Roman"
    return {
        "title": wb.add_format({"font_name": font, "font_size": 14, "bold": True, "font_color": "#1F4E78"}),
        "subtitle": wb.add_format({"font_name": font, "font_size": 11, "italic": True, "font_color": "#333333"}),
        "th": wb.add_format({
            "font_name": font, "font_size": 10, "bold": True, "bg_color": "#1F4E78", "font_color": "#FFFFFF",
            "border": 1, "align": "center", "valign": "vcenter", "text_wrap": True
        }),
        "total_row": wb.add_format({
            "font_name": font, "font_size": 10, "bold": True, "bg_color": "#D9E1F2",
            "border": 1, "num_format": '#,##0;(#,##0);"-"'
        }),
        "total_lbl": wb.add_format({
            "font_name": font, "font_size": 10, "bold": True, "bg_color": "#D9E1F2",
            "border": 1, "align": "left", "valign": "vcenter"
        }),
        "grp_lbl": wb.add_format({
            "font_name": font, "font_size": 10, "bold": True, "bg_color": "#EDEDED",
            "border": 1, "align": "left", "valign": "vcenter"
        }),
        "grp_num": wb.add_format({
            "font_name": font, "font_size": 10, "bold": True, "bg_color": "#EDEDED",
            "border": 1, "num_format": '#,##0;(#,##0);"-"'
        }),
        "cell_txt": wb.add_format({"font_name": font, "font_size": 10, "border": 1, "valign": "vcenter"}),
        "cell_ctr": wb.add_format({"font_name": font, "font_size": 10, "border": 1, "align": "center", "valign": "vcenter"}),
        "cell_num": wb.add_format({"font_name": font, "font_size": 10, "border": 1, "num_format": '#,##0;(#,##0);"-"'}),
        "cell_area": wb.add_format({"font_name": font, "font_size": 10, "border": 1, "num_format": '#,##0.00;(#,##0.00);"-"'}),
        "cell_pct": wb.add_format({"font_name": font, "font_size": 10, "border": 1, "num_format": "0.00%"}),
        "inp_num": wb.add_format({
            "font_name": font, "font_size": 10, "border": 1, "font_color": "#0000CC",
            "bg_color": "#FFF2CC", "num_format": '#,##0;(#,##0);"-"'
        }),
        "inp_area": wb.add_format({
            "font_name": font, "font_size": 10, "border": 1, "font_color": "#0000CC",
            "bg_color": "#FFF2CC", "num_format": '#,##0.00;(#,##0.00);"-"'
        }),
        "inp_txt": wb.add_format({
            "font_name": font, "font_size": 10, "border": 1, "font_color": "#0000CC", "bg_color": "#FFF2CC"
        }),
        "ok_status": wb.add_format({
            "font_name": font, "font_size": 10, "bold": True, "border": 1, "align": "center",
            "bg_color": "#E2EFDA", "font_color": "#375623"
        }),
    }


def build_cdt_template(out_path, project_name):
    wb = xlsxwriter.Workbook(out_path)
    f = create_formats(wb)

    ws_gt = wb.add_worksheet("01_GIA_THANH")
    ws_hd = wb.add_worksheet("02_HD_NT")
    ws_tmdt = wb.add_worksheet("03_TMDT")
    ws_qc = wb.add_worksheet("04_QUY_CAN")
    ws_lv = wb.add_worksheet("05_LAI_VAY")
    ws_chk = wb.add_worksheet("99_KIEM_TRA")

    # --- SHEET 01_GIA_THANH ---
    ws_gt.freeze_panes(9, 3)
    ws_gt.set_column("A:A", 8)
    ws_gt.set_column("B:B", 10)
    ws_gt.set_column("C:C", 38)
    ws_gt.set_column("D:F", 18)
    ws_gt.set_column("G:G", 28)
    ws_gt.set_column("H:H", 18)
    ws_gt.set_column("I:I", 26)
    ws_gt.set_column("J:L", 18)
    ws_gt.set_column("M:N", 20)

    ws_gt.write("A1", f"BẢNG TÍNH GIÁ THÀNH DỰ ÁN: {project_name.upper()}", f["title"])
    ws_gt.write("A2", "Đơn vị tính: VNĐ (Trước thuế GTGT)", f["subtitle"])

    ws_gt.write("C3", "Tổng diện tích đất thương phẩm (m2)", f["cell_txt"])
    ws_gt.write_formula("D3", "='04_QUY_CAN'!E5", f["cell_area"])
    ws_gt.write("E3", "Đơn giá vốn / m2 đất", f["cell_txt"])
    ws_gt.write_formula("F3", "=IF(D3>0, M9/D3, 0)", f["cell_num"])

    ws_gt.write("C4", "Số lượng căn / sản phẩm", f["cell_txt"])
    ws_gt.write_formula("D4", "='04_QUY_CAN'!A5", f["cell_num"])

    ws_gt.write("C5", "Tổng diện tích sàn xây dựng GFA (m2)", f["cell_txt"])
    ws_gt.write_formula("D5", "='04_QUY_CAN'!F5", f["cell_area"])
    ws_gt.write("E5", "Đơn giá vốn / m2 GFA", f["cell_txt"])
    ws_gt.write_formula("F5", "=IF(D5>0, M9/D5, 0)", f["cell_num"])

    ws_gt.merge_range("A7:A8", "STT", f["th"])
    ws_gt.merge_range("B7:B8", "Mã KM", f["th"])
    ws_gt.merge_range("C7:C8", "Khoản mục chi phí", f["th"])
    ws_gt.merge_range("D7:G7", "GIÁ TRỊ DỰ TOÁN / TMĐT (TRƯỚC VAT)", f["th"])
    ws_gt.write("D8", "Đã ký HĐ", f["th"])
    ws_gt.write("E8", "Chưa ký HĐ", f["th"])
    ws_gt.write("F8", "Tổng dự toán", f["th"])
    ws_gt.write("G8", "Căn cứ dự toán", f["th"])
    ws_gt.merge_range("H7:I7", "THỰC TẾ PHÁT SINH (241/154)", f["th"])
    ws_gt.write("H8", "Lũy kế 241/154", f["th"])
    ws_gt.write("I8", "Căn cứ thực tế", f["th"])
    ws_gt.merge_range("J7:L7", "TRÍCH TRƯỚC CHI PHÍ (TK 335)", f["th"])
    ws_gt.write("J8", "Trích trước theo HĐ", f["th"])
    ws_gt.write("K8", "Trích trước theo TMĐT", f["th"])
    ws_gt.write("L8", "Tổng trích trước", f["th"])
    ws_gt.merge_range("M7:M8", "TỔNG GIÁ THÀNH\n(Thực tế + Trích trước)", f["th"])
    ws_gt.merge_range("N7:N8", "Chênh lệch\nGiá thành vs Dự toán", f["th"])

    # Row 9: Tổng cộng
    ws_gt.write("A9", "", f["total_lbl"])
    ws_gt.write("B9", "TONG", f["total_lbl"])
    ws_gt.write("C9", "TỔNG CỘNG GIÁ THÀNH", f["total_lbl"])
    for col_let in ["D", "E", "F", "H", "J", "K", "L", "M", "N"]:
        ws_gt.write_formula(
            f"{col_let}9",
            f"=SUM({col_let}10,{col_let}11,{col_let}12,{col_let}17,{col_let}23,{col_let}26,{col_let}29)",
            f["total_row"]
        )
    ws_gt.write("G9", "", f["total_lbl"])
    ws_gt.write("I9", "", f["total_lbl"])

    items = [
        (10, "A", "A", "CHI PHÍ ĐỀN BÙ, GPMB", "leaf_land"),
        (11, "B", "B", "CHI PHÍ SỬ DỤNG ĐẤT / THUÊ ĐẤT", "leaf_land"),
        (12, "C", "C", "CHI PHÍ TƯ VẤN ĐẦU TƯ XÂY DỰNG", "group:13:16"),
        (13, "1", "C.01", "Tư vấn khảo sát, lập hồ sơ", "leaf"),
        (14, "2", "C.02", "Tư vấn thiết kế kiến trúc", "leaf"),
        (15, "3", "C.03", "Tư vấn kỹ thuật", "leaf"),
        (16, "4", "C.04", "Tư vấn giám sát", "leaf"),
        (17, "D", "D", "CHI PHÍ XÂY DỰNG HẠ TẦNG", "group:18:22"),
        (18, "1", "D.01", "HM san lấp", "leaf"),
        (19, "2", "D.02", "HM Hạ tầng kỹ thuật, cảnh quan", "leaf"),
        (20, "3", "D.03", "HM Kè", "leaf"),
        (21, "4", "D.04", "HM hạ tầng M&E", "leaf"),
        (22, "5", "D.05", "HM phụ trợ", "leaf"),
        (23, "E", "E", "CHI PHÍ XÂY DỰNG NHÀ", "group:24:25"),
        (24, "1", "E.01", "Chi phí xây dựng phần thô, hoàn thiện mặt ngoài", "leaf"),
        (25, "2", "E.02", "Chi phí thiết bị, hoàn thiện nội thất", "leaf"),
        (26, "F", "F", "CHI PHÍ QUẢN LÝ, CHI PHÍ CHUNG", "group:27:28"),
        (27, "1", "F.01", "Chi phí lương Ban QLDA", "leaf"),
        (28, "2", "F.02", "Chi phí quản lý, chung khác", "leaf"),
        (29, "G", "G", "CHI PHÍ LÃI VAY VỐN HÓA", "leaf_interest"),
    ]

    for r, stt, code, name, kind in items:
        if kind.startswith("group:"):
            _, r1, r2 = kind.split(":")
            ws_gt.write(f"A{r}", stt, f["grp_lbl"])
            ws_gt.write(f"B{r}", code, f["grp_lbl"])
            ws_gt.write(f"C{r}", name, f["grp_lbl"])
            for c_let in ["D", "E", "F", "H", "J", "K", "L", "M", "N"]:
                ws_gt.write_formula(f"{c_let}{r}", f"=SUBTOTAL(9,{c_let}{r1}:{c_let}{r2})", f["grp_num"])
            ws_gt.write(f"G{r}", "", f["grp_lbl"])
            ws_gt.write(f"I{r}", "", f["grp_lbl"])
        else:
            is_top = stt in ("A", "B", "G")
            lbl_fmt = f["grp_lbl"] if is_top else f["cell_txt"]
            num_fmt = f["grp_num"] if is_top else f["cell_num"]
            ws_gt.write(f"A{r}", stt, f["cell_ctr"])
            ws_gt.write(f"B{r}", code, f["cell_ctr"])
            ws_gt.write(f"C{r}", name, lbl_fmt)
            ws_gt.write_formula(f"D{r}", f"=SUMIFS('02_HD_NT'!$E$6:$E$200,'02_HD_NT'!$B$6:$B$200,$B{r})", num_fmt)
            ws_gt.write_formula(f"E{r}", f"=SUMIFS('03_TMDT'!$E$6:$E$200,'03_TMDT'!$B$6:$B$200,$B{r},'03_TMDT'!$F$6:$F$200,\"Chưa ký HĐ\")", num_fmt)
            ws_gt.write_formula(f"F{r}", f"=D{r}+E{r}", num_fmt)
            ws_gt.write(f"G{r}", "Theo bảng HĐ_NT & TMĐT", f["cell_txt"])
            ws_gt.write_formula(f"H{r}", f"=SUMIFS('02_HD_NT'!$F$6:$F$200,'02_HD_NT'!$B$6:$B$200,$B{r})", num_fmt)
            ws_gt.write(f"I{r}", "Theo sổ 241/154 & nghiệm thu", f["cell_txt"])
            ws_gt.write_formula(f"J{r}", f"=MAX(D{r}-H{r},0)", num_fmt)
            if kind == "leaf_interest":
                ws_gt.write_formula(f"K{r}", "='05_LAI_VAY'!G10", num_fmt)
            else:
                ws_gt.write_formula(f"K{r}", f"=E{r}", num_fmt)
            ws_gt.write_formula(f"L{r}", f"=J{r}+K{r}", num_fmt)
            ws_gt.write_formula(f"M{r}", f"=H{r}+L{r}", num_fmt)
            ws_gt.write_formula(f"N{r}", f"=M{r}-F{r}", num_fmt)

    # --- SHEET 02_HD_NT ---
    ws_hd.set_column("A:A", 8)
    ws_hd.set_column("B:B", 10)
    ws_hd.set_column("C:C", 25)
    ws_hd.set_column("D:D", 38)
    ws_hd.set_column("E:G", 20)
    ws_hd.write("A1", "BẢNG TỔNG HỢP HỢP ĐỒNG & NGHIỆM THU THỰC TẾ (TRƯỚC VAT)", f["title"])
    headers_hd = ["STT", "Mã KM", "Số Hợp đồng", "Nội dung / Nhà thầu", "Giá trị HĐ phân bổ", "Giá trị NT lũy kế (241/154)", "Còn phải nghiệm thu"]
    for idx, h in enumerate(headers_hd):
        ws_hd.write(3, idx, h, f["th"])
    ws_hd.write("D5", "TỔNG CỘNG", f["total_lbl"])
    ws_hd.write_formula("E5", "=SUM(E6:E200)", f["total_row"])
    ws_hd.write_formula("F5", "=SUM(F6:F200)", f["total_row"])
    ws_hd.write_formula("G5", "=SUM(G6:G200)", f["total_row"])

    sample_hd = [
        (1, "A", "QĐ-GPMB-01", "Chi phí đền bù GPMB đã chi", 3624581409, 3624581409),
        (2, "B", "TB-TSDĐ-01", "Tiền sử dụng đất nộp NSNN", 157691457600, 157691457600),
        (3, "C.01", "01/2025/HĐTV", "Khảo sát địa hình, địa chất", 664281520, 664281520),
        (4, "C.02", "02/2025/HĐTK", "Tư vấn thiết kế kiến trúc cảnh quan", 19060900371, 15200000000),
        (5, "D.01", "383/2025/HĐXD", "Thi công san nền nội khu", 43517172353, 43517172353),
        (6, "D.02", "384/2025/HĐXD", "Thi công hạ tầng kỹ thuật, cảnh quan", 85000000000, 72000000000),
        (7, "E.01", "501/2025/HĐXD", "Thi công phần thô & hoàn thiện mặt ngoài", 280000000000, 210000000000),
        (8, "E.02", "502/2025/HĐNT", "Thi công nội thất & MEP công trình", 95000000000, 45000000000),
        (9, "F.01", "PB-LUONG", "Chi phí lương Ban QLDA lũy kế", 12500000000, 12500000000),
        (10, "G", "PB-LAIVAY", "Chi phí lãi vay đã vốn hóa lũy kế", 38000000000, 38000000000),
    ]
    for idx, (stt, km, shd, nd, gthd, gtnt) in enumerate(sample_hd, start=6):
        ws_hd.write(f"A{idx}", stt, f["cell_ctr"])
        ws_hd.write(f"B{idx}", km, f["inp_txt"])
        ws_hd.write(f"C{idx}", shd, f["inp_txt"])
        ws_hd.write(f"D{idx}", nd, f["inp_txt"])
        ws_hd.write(f"E{idx}", gthd, f["inp_num"])
        ws_hd.write(f"F{idx}", gtnt, f["inp_num"])
        ws_hd.write_formula(f"G{idx}", f"=E{idx}-F{idx}", f["cell_num"])

    # --- SHEET 03_TMDT ---
    ws_tmdt.set_column("A:B", 10)
    ws_tmdt.set_column("C:C", 40)
    ws_tmdt.set_column("D:E", 20)
    ws_tmdt.set_column("F:F", 18)
    ws_tmdt.write("A1", "BẢNG TỔNG MỨC ĐẦU TƯ / DỰ TOÁN CÁC HẠNG MỤC CHƯA KÝ HỢP ĐỒNG", f["title"])
    for idx, h in enumerate(["STT", "Mã KM", "Hạng mục dự toán", "Chi phí trước thuế", "Giá trị phân bổ PK", "Trạng thái HĐ"]):
        ws_tmdt.write(3, idx, h, f["th"])
    ws_tmdt.write("C5", "TỔNG CỘNG", f["total_lbl"])
    ws_tmdt.write_formula("D5", "=SUM(D6:D200)", f["total_row"])
    ws_tmdt.write_formula("E5", "=SUM(E6:E200)", f["total_row"])

    sample_tmdt = [
        (1, "C.03", "Tư vấn kỹ thuật giai đoạn hoàn thiện", 3500000000, 3500000000, "Chưa ký HĐ"),
        (2, "D.04", "Hạ tầng M&E cảnh quan bổ sung", 18000000000, 18000000000, "Chưa ký HĐ"),
        (3, "E.01", "Hoàn thiện mặt ngoài các lô còn lại", 62000000000, 62000000000, "Chưa ký HĐ"),
        (4, "E.02", "Nội thất rời & thiết bị gói còn lại", 48000000000, 48000000000, "Chưa ký HĐ"),
        (5, "F.01", "Lương Ban QLDA ước tính đến khi bàn giao (22 tháng x 400tr)", 8800000000, 8800000000, "Chưa ký HĐ"),
    ]
    for idx, (stt, km, hm, v1, v2, st) in enumerate(sample_tmdt, start=6):
        ws_tmdt.write(f"A{idx}", stt, f["cell_ctr"])
        ws_tmdt.write(f"B{idx}", km, f["inp_txt"])
        ws_tmdt.write(f"C{idx}", hm, f["inp_txt"])
        ws_tmdt.write(f"D{idx}", v1, f["inp_num"])
        ws_tmdt.write(f"E{idx}", v2, f["inp_num"])
        ws_tmdt.write(f"F{idx}", st, f["inp_txt"])

    # --- SHEET 04_QUY_CAN ---
    ws_qc.set_column("A:D", 12)
    ws_qc.set_column("E:F", 16)
    ws_qc.set_column("G:M", 18)
    ws_qc.write("A1", "BẢNG QUỸ CĂN & PHÂN BỔ GIÁ VỐN TỪNG CĂN", f["title"])
    qc_headers = [
        "STT", "Mã Căn", "Mẫu Căn", "Nhóm Căn", "DT Đất (m2)", "Tổng GFA (m2)",
        "Tiền đất (A+B)", "Hạ tầng (D)", "Xây dựng nhà (E)", "Tư vấn & QLDA (C+F)",
        "Lãi vay (G)", "TỔNG GIÁ VỐN CĂN", "Đơn giá vốn/m2 đất"
    ]
    for idx, h in enumerate(qc_headers):
        ws_qc.write(3, idx, h, f["th"])

    ws_qc.write_formula("A5", "=COUNTA(B6:B100)", f["total_row"])
    ws_qc.write("B5", "TỔNG QUỸ CĂN", f["total_lbl"])
    ws_qc.write("C5", "", f["total_lbl"])
    ws_qc.write("D5", "", f["total_lbl"])
    ws_qc.write_formula("E5", "=SUM(E6:E100)", f["total_row"])
    ws_qc.write_formula("F5", "=SUM(F6:F100)", f["total_row"])
    for c_let in ["G", "H", "I", "J", "K", "L"]:
        ws_qc.write_formula(f"{c_let}5", f"=SUM({c_let}6:{c_let}100)", f["total_row"])
    ws_qc.write_formula("M5", "=IF(E5>0, L5/E5, 0)", f["total_row"])

    sample_units = [
        (1, "B11-01", "R1", "Đại trà", 526.55, 661.96),
        (2, "B11-02", "E2", "Đại trà", 173.80, 192.02),
        (3, "B11-03", "E2", "Căn mẫu", 174.54, 192.02),
        (4, "B11-04", "C2", "Đại trà", 174.17, 181.69),
        (5, "B11-05", "A2", "Đại trà", 154.00, 172.32),
    ]
    for idx, (stt, mc, mau, nhom, dtd, gfa) in enumerate(sample_units, start=6):
        ws_qc.write(f"A{idx}", stt, f["cell_ctr"])
        ws_qc.write(f"B{idx}", mc, f["inp_txt"])
        ws_qc.write(f"C{idx}", mau, f["inp_txt"])
        ws_qc.write(f"D{idx}", nhom, f["inp_txt"])
        ws_qc.write(f"E{idx}", dtd, f["inp_area"])
        ws_qc.write(f"F{idx}", gfa, f["inp_area"])
        ws_qc.write_formula(f"G{idx}", f"=('01_GIA_THANH'!$M$10+'01_GIA_THANH'!$M$11)*E{idx}/$E$5", f["cell_num"])
        ws_qc.write_formula(f"H{idx}", f"='01_GIA_THANH'!$M$17*E{idx}/$E$5", f["cell_num"])
        ws_qc.write_formula(f"I{idx}", f"='01_GIA_THANH'!$M$23*F{idx}/$F$5", f["cell_num"])
        ws_qc.write_formula(f"J{idx}", f"=('01_GIA_THANH'!$M$12+'01_GIA_THANH'!$M$26)*F{idx}/$F$5", f["cell_num"])
        ws_qc.write_formula(f"K{idx}", f"='01_GIA_THANH'!$M$29*F{idx}/$F$5", f["cell_num"])
        ws_qc.write_formula(f"L{idx}", f"=SUM(G{idx}:K{idx})", f["cell_num"])
        ws_qc.write_formula(f"M{idx}", f"=IF(E{idx}>0, L{idx}/E{idx}, 0)", f["cell_num"])

    # --- SHEET 05_LAI_VAY ---
    ws_lv.set_column("A:A", 8)
    ws_lv.set_column("B:C", 14)
    ws_lv.set_column("D:G", 18)
    ws_lv.write("A1", "BẢNG ƯỚC TÍNH CHI PHÍ LÃI VAY VỐN HÓA (TRÍCH TRƯỚC)", f["title"])
    lv_headers = ["Kỳ", "Từ ngày", "Đến ngày", "Số ngày tính lãi", "Dư nợ tính lãi", "Lãi suất/năm", "Tiền lãi ước tính"]
    for idx, h in enumerate(lv_headers):
        ws_lv.write(3, idx, h, f["th"])
    ws_lv.write("A5", 1, f["cell_ctr"])
    ws_lv.write("B5", "2026-10-01", f["inp_txt"])
    ws_lv.write("C5", "2026-12-31", f["inp_txt"])
    ws_lv.write(4, 3, 92, f["inp_num"])
    ws_lv.write(4, 4, 350000000000, f["inp_num"])
    ws_lv.write(4, 5, 0.11, f["cell_pct"])
    ws_lv.write_formula("G5", "=E5*D5*F5/365", f["cell_num"])

    ws_lv.write("E10", "TỔNG LÃI VAY ƯỚC TÍNH TRÍCH TRƯỚC", f["total_lbl"])
    ws_lv.write_formula("G10", "=SUM(G5:G9)", f["total_row"])

    # --- SHEET 99_KIEM_TRA ---
    ws_chk.set_column("A:A", 10)
    ws_chk.set_column("B:B", 48)
    ws_chk.set_column("C:E", 22)
    ws_chk.set_column("F:F", 14)
    ws_chk.write("A1", "BẢNG KIỂM SOÁT & ĐỐI CHIẾU TỰ ĐỘNG (RECONCILIATION CHECKS)", f["title"])
    for idx, h in enumerate(["Mã Check", "Nội dung kiểm soát", "Giá trị Vế A", "Giá trị Vế B", "Chênh lệch (A - B)", "Trạng thái"]):
        ws_chk.write(3, idx, h, f["th"])

    checks = [
        ("CHK-01", "Tổng Giá thành (M9) vs Thực tế (H9) + Tổng trích trước (L9)", "='01_GIA_THANH'!M9", "='01_GIA_THANH'!H9+'01_GIA_THANH'!L9"),
        ("CHK-02", "Tổng HĐ trên Bảng Giá thành (D9) vs Tổng Sheet 02_HD_NT (E5)", "='01_GIA_THANH'!D9", "='02_HD_NT'!E5"),
        ("CHK-03", "Tổng Thực tế 241/154 (H9) vs Tổng Nghiệm thu Sheet 02_HD_NT (F5)", "='01_GIA_THANH'!H9", "='02_HD_NT'!F5"),
        ("CHK-04", "Tổng Dự toán Chưa ký HĐ (E9) vs Tổng Sheet 03_TMDT (E5)", "='01_GIA_THANH'!E9", "='03_TMDT'!E5"),
        ("CHK-05", "Tổng Giá vốn Quỹ căn (04_QUY_CAN!L5) vs Tổng Giá thành (01_GIA_THANH!M9)", "='04_QUY_CAN'!L5", "='01_GIA_THANH'!M9"),
    ]
    for idx, (code, desc, fa, fb) in enumerate(checks, start=5):
        ws_chk.write(f"A{idx}", code, f["cell_ctr"])
        ws_chk.write(f"B{idx}", desc, f["cell_txt"])
        ws_chk.write_formula(f"C{idx}", fa, f["cell_num"])
        ws_chk.write_formula(f"D{idx}", fb, f["cell_num"])
        ws_chk.write_formula(f"E{idx}", f"=C{idx}-D{idx}", f["cell_num"])
        ws_chk.write_formula(f"F{idx}", f'=IF(ABS(E{idx})<1, "OK", "LỆCH - KIỂM TRA!")', f["ok_status"])

    wb.close()


def build_nhathau_template(out_path, project_name):
    wb = xlsxwriter.Workbook(out_path)
    f = create_formats(wb)

    ws_th = wb.add_worksheet("01_TH_GIA_THANH_154")
    ws_ps = wb.add_worksheet("02_PHAT_SINH_621_627")
    ws_chk = wb.add_worksheet("99_KIEM_TRA")

    ws_th.set_column("A:B", 12)
    ws_th.set_column("C:C", 36)
    ws_th.set_column("D:M", 18)
    ws_th.write("A1", f"BẢNG TỔNG HỢP TÍNH GIÁ THÀNH XÂY LẮP (TK 154): {project_name.upper()}", f["title"])
    headers = [
        "STT", "Mã HM", "Tên Công trình / Hạng mục", "Dở dang Đầu kỳ (154)",
        "CP NVL trực tiếp (621)", "CP Nhân công (622)", "CP Máy thi công (623)",
        "CP SX chung (627 PB)", "Tổng CP phát sinh trong kỳ", "Giảm giá thành khác",
        "Dở dang Cuối kỳ (154)", "GIÁ THÀNH HOÀN THÀNH (632)"
    ]
    for idx, h in enumerate(headers):
        ws_th.write(3, idx, h, f["th"])

    ws_th.write("C5", "TỔNG CỘNG TOÀN CÔNG TRÌNH", f["total_lbl"])
    for c_let in ["D", "E", "F", "G", "H", "I", "J", "K", "L"]:
        ws_th.write_formula(f"{c_let}5", f"=SUM({c_let}6:{c_let}50)", f["total_row"])

    hms = [
        (1, "HM01", "Hạng mục San nền & Hạ tầng kỹ thuật", 1200000000, 0),
        (2, "HM02", "Hạng mục Kết cấu móng & thân", 2500000000, 850000000),
        (3, "HM03", "Hạng mục Hoàn thiện & MEP", 0, 420000000),
    ]
    for idx, (stt, mhm, ten, ddk, dck) in enumerate(hms, start=6):
        ws_th.write(f"A{idx}", stt, f["cell_ctr"])
        ws_th.write(f"B{idx}", mhm, f["inp_txt"])
        ws_th.write(f"C{idx}", ten, f["inp_txt"])
        ws_th.write(f"D{idx}", ddk, f["inp_num"])
        ws_th.write_formula(f"E{idx}", f"=SUMIFS('02_PHAT_SINH_621_627'!$F$6:$F$500,'02_PHAT_SINH_621_627'!$B$6:$B$500,$B{idx},'02_PHAT_SINH_621_627'!$C$6:$C$500,\"621\")", f["cell_num"])
        ws_th.write_formula(f"F{idx}", f"=SUMIFS('02_PHAT_SINH_621_627'!$F$6:$F$500,'02_PHAT_SINH_621_627'!$B$6:$B$500,$B{idx},'02_PHAT_SINH_621_627'!$C$6:$C$500,\"622\")", f["cell_num"])
        ws_th.write_formula(f"G{idx}", f"=SUMIFS('02_PHAT_SINH_621_627'!$F$6:$F$500,'02_PHAT_SINH_621_627'!$B$6:$B$500,$B{idx},'02_PHAT_SINH_621_627'!$C$6:$C$500,\"623\")", f["cell_num"])
        # Phân bổ 627 chung theo tổng chi phí trực tiếp (E+F+G)
        ws_th.write_formula(
            f"H{idx}",
            f"=SUMIFS('02_PHAT_SINH_621_627'!$F$6:$F$500,'02_PHAT_SINH_621_627'!$B$6:$B$500,$B{idx},'02_PHAT_SINH_621_627'!$C$6:$C$500,\"627\")"
            f"+IF(($E$5+$F$5+$G$5)>0, SUMIFS('02_PHAT_SINH_621_627'!$F$6:$F$500,'02_PHAT_SINH_621_627'!$B$6:$B$500,\"CHUNG\",'02_PHAT_SINH_621_627'!$C$6:$C$500,\"627\")*(E{idx}+F{idx}+G{idx})/($E$5+$F$5+$G$5), 0)",
            f["cell_num"]
        )
        ws_th.write_formula(f"I{idx}", f"=SUM(E{idx}:H{idx})", f["cell_num"])
        ws_th.write(f"J{idx}", 0, f["inp_num"])
        ws_th.write(f"K{idx}", dck, f["inp_num"])
        ws_th.write_formula(f"L{idx}", f"=D{idx}+I{idx}-J{idx}-K{idx}", f["cell_num"])

    # Sheet 02_PHAT_SINH_621_627
    ws_ps.set_column("A:C", 12)
    ws_ps.set_column("D:E", 30)
    ws_ps.set_column("F:F", 20)
    ws_ps.write("A1", "SỔ TẬP HỢP CHI PHÍ SẢN XUẤT XÂY LẮP TRONG KỲ (621, 622, 623, 627)", f["title"])
    for idx, h in enumerate(["STT", "Mã HM", "Tài khoản", "Số chứng từ / HĐ", "Diễn giải chi phí", "Số tiền (Trước VAT)"]):
        ws_ps.write(3, idx, h, f["th"])
    ws_ps.write("E5", "TỔNG PHÁT SINH TRONG KỲ", f["total_lbl"])
    ws_ps.write_formula("F5", "=SUM(F6:F500)", f["total_row"])

    ps_rows = [
        (1, "HM01", "621", "PXK-001", "Xuất đá dăm, cát san lấp", 3200000000),
        (2, "HM01", "622", "BL-T09", "Nhân công đội thi công hạ tầng", 650000000),
        (3, "HM01", "623", "HĐ-MAY-01", "Thuê máy xúc, máy lu san nền", 480000000),
        (4, "HM02", "621", "PXK-002", "Thép Hòa Phát & Bê tông thương phẩm", 5400000000),
        (5, "HM02", "622", "GK-002", "Giao khoán nhân công cốt thép, cốp pha", 1450000000),
        (6, "HM02", "623", "HĐ-CAU-01", "Chi phí cẩu tháp & bơm bê tông", 390000000),
        (7, "HM03", "621", "PXK-003", "Vật tư điện nước MEP & gạch ốp lát", 1800000000),
        (8, "HM03", "622", "GK-003", "Nhân công lắp đặt MEP", 520000000),
        (9, "CHUNG", "627", "PB-BCH", "Chi phí Ban chỉ huy công trường, điện nước, bảo vệ dùng chung", 680000000),
    ]
    for idx, (stt, mhm, tk, sct, dg, st) in enumerate(ps_rows, start=6):
        ws_ps.write(f"A{idx}", stt, f["cell_ctr"])
        ws_ps.write(f"B{idx}", mhm, f["inp_txt"])
        ws_ps.write(f"C{idx}", tk, f["inp_txt"])
        ws_ps.write(f"D{idx}", sct, f["inp_txt"])
        ws_ps.write(f"E{idx}", dg, f["inp_txt"])
        ws_ps.write(f"F{idx}", st, f["inp_num"])

    # Sheet 99_KIEM_TRA
    ws_chk.set_column("A:A", 10)
    ws_chk.set_column("B:B", 48)
    ws_chk.set_column("C:E", 22)
    ws_chk.set_column("F:F", 14)
    ws_chk.write("A1", "BẢNG KIỂM SOÁT ĐỐI CHIẾU GIÁ THÀNH XÂY LẮP", f["title"])
    for idx, h in enumerate(["Mã Check", "Nội dung kiểm soát", "Giá trị Vế A", "Giá trị Vế B", "Chênh lệch (A - B)", "Trạng thái"]):
        ws_chk.write(3, idx, h, f["th"])

    ws_chk.write("A5", "CHK-01", f["cell_ctr"])
    ws_chk.write("B5", "Tổng CP phát sinh đã phân bổ (I5) vs Tổng Sổ 621..627 (F5)", f["cell_txt"])
    ws_chk.write_formula("C5", "='01_TH_GIA_THANH_154'!I5", f["cell_num"])
    ws_chk.write_formula("D5", "='02_PHAT_SINH_621_627'!F5", f["cell_num"])
    ws_chk.write_formula("E5", "=C5-D5", f["cell_num"])
    ws_chk.write_formula("F5", '=IF(ABS(E5)<1, "OK", "LỆCH - KIỂM TRA!")', f["ok_status"])

    ws_chk.write("A6", "CHK-02", f["cell_ctr"])
    ws_chk.write("B6", "Cân đối TK 154: DĐ đầu kỳ + Phát sinh - Giảm - DĐ cuối kỳ vs Giá thành (L5)", f["cell_txt"])
    ws_chk.write_formula("C6", "='01_TH_GIA_THANH_154'!D5+'01_TH_GIA_THANH_154'!I5-'01_TH_GIA_THANH_154'!J5-'01_TH_GIA_THANH_154'!K5", f["cell_num"])
    ws_chk.write_formula("D6", "='01_TH_GIA_THANH_154'!L5", f["cell_num"])
    ws_chk.write_formula("E6", "=C6-D6", f["cell_num"])
    ws_chk.write_formula("F6", '=IF(ABS(E6)<1, "OK", "LỆCH - KIỂM TRA!")', f["ok_status"])

    wb.close()


def main():
    parser = argparse.ArgumentParser(description="Tạo file Excel mẫu tính giá thành chuẩn.")
    parser.add_argument("--loai", choices=["cdt", "nhathau"], default="cdt", help="cdt: Chủ đầu tư BĐS | nhathau: Nhà thầu xây lắp")
    parser.add_argument("--ten-du-an", default="DỰ ÁN MẪU", help="Tên dự án / công trình")
    parser.add_argument("--out", required=True, help="Đường dẫn file .xlsx xuất ra")
    args = parser.parse_args()

    out_abs = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_abs) or ".", exist_ok=True)
    if args.loai == "cdt":
        build_cdt_template(out_abs, args.ten_du_an)
    else:
        build_nhathau_template(out_abs, args.ten_du_an)
    print(f"[OK] Đã khởi tạo file mẫu ({args.loai}) tại: {out_abs}")


if __name__ == "__main__":
    main()
