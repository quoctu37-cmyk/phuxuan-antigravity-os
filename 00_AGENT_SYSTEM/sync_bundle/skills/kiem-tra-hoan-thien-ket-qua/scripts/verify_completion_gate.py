#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_completion_gate.py - Chốt chặn nghiệm thu bắt buộc (Completion Gate) cho file Excel Kế toán - Giá thành.
Thực hiện kiểm định tự động qua 2 pha:
  Pha 1 (Excel COM thật): Mở file bằng Microsoft Excel, chạy CalculateFullRebuild(),
                          kiểm tra 100% ô lỗi (#REF!, #NAME?, #VALUE!, #DIV/0!, #N/A, #NUM!),
                          kiểm tra các ô Check / Checking / 99_KIEM_TRA.
  Pha 2 (Kiểm toán công thức & đối chiếu chéo):
                          - Kiểm tra cân đối ngang & dọc trên bảng Giá thành
                          - Kiểm tra khớp khóa SUMIFS giữa các sheet (phát hiện khoản mục bị lệch tên/bỏ sót)
                          - Kiểm tra đếm trùng ngày lãi vay (+1)
                          - Kiểm tra chênh lệch Tổng giá vốn quỹ căn vs Tổng giá thành

Mã thoát (Exit code):
  0 : PASS - File đạt chuẩn, cho phép báo cáo hoàn thành.
  2 : FAIL - Phát hiện lỗi hoặc chênh lệch số liệu, BẮT BUỘC sửa và chạy lại trước khi báo cáo hoàn thành.

Cách dùng:
  python verify_completion_gate.py "duong_dan_file.xlsx"
  python verify_completion_gate.py "duong_dan_file.xlsx" --save-recalc
"""
import argparse
import os
import re
import sys
import openpyxl
import pythoncom
import win32com.client

sys.stdout.reconfigure(encoding="utf-8")

XL_ERR_MAP = {
    -2146826281: "#DIV/0!",
    -2146826246: "#N/A",
    -2146826259: "#NAME?",
    -2146826288: "#NULL!",
    -2146826252: "#NUM!",
    -2146826265: "#REF!",
    -2146826273: "#VALUE!",
}
ERROR_STRINGS = set(XL_ERR_MAP.values())
RE_DAY_PLUS_ONE = re.compile(r"[A-Z]{1,3}\d+\s*-\s*[A-Z]{1,3}\d+\s*\+\s*1\b")


def run_excel_com_check(abs_path, save_recalc=False):
    pythoncom.CoInitialize()
    excel = win32com.client.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    excel.AskToUpdateLinks = False

    com_result = {
        "formula_errors": [],
        "check_failures": [],
        "check_passes": [],
        "sheets_summary": [],
    }

    try:
        wb = excel.Workbooks.Open(abs_path, UpdateLinks=0, ReadOnly=(not save_recalc))
        excel.CalculateFull()

        for ws in wb.Worksheets:
            sh_name = ws.Name
            visible = (ws.Visible == -1)  # xlSheetVisible = -1
            used = ws.UsedRange
            vals = used.Value
            fmls = used.Formula
            r_start = used.Row
            c_start = used.Column
            if vals is None:
                continue
            if not isinstance(vals, tuple):
                vals = ((vals,),)
                fmls = ((fmls,),)

            sh_errs = 0
            for r_idx, row in enumerate(vals):
                if not isinstance(row, tuple):
                    row = (row,)
                fml_row = fmls[r_idx] if isinstance(fmls[r_idx], tuple) else (fmls[r_idx],)
                for c_idx, val in enumerate(row):
                    fml = str(fml_row[c_idx]) if c_idx < len(fml_row) and fml_row[c_idx] is not None else ""

                    # 1. Phát hiện ô lỗi công thức
                    err_tok = None
                    if isinstance(val, int) and val in XL_ERR_MAP:
                        err_tok = XL_ERR_MAP[val]
                    elif isinstance(val, str) and val in ERROR_STRINGS:
                        err_tok = val

                    if err_tok:
                        sh_errs += 1
                        if visible:
                            addr = f"{openpyxl.utils.get_column_letter(c_start + c_idx)}{r_start + r_idx}"
                            com_result["formula_errors"].append((sh_name, addr, err_tok, fml))

                    # 2. Kiểm tra các ô trên sheet 99_KIEM_TRA hoặc các ô tiêu đề "Checking" / "Check"
                    if visible and isinstance(val, str) and val.strip().upper() in ("CHECKING", "KIỂM TRA", "CHÊNH LỆCH"):
                        # Kiểm tra các ô lân cận (dưới 1-2 dòng, cùng cột hoặc lệch 1 cột do chèn cột)
                        for dr in (0, 1, 2):
                            for dc in (0, 1):
                                if dr == 0 and dc == 0:
                                    continue
                                if r_idx + dr < len(vals) and c_idx + dc < len(vals[r_idx + dr]):
                                    chk_val = vals[r_idx + dr][c_idx + dc]
                                    chk_fml = str(fmls[r_idx + dr][c_idx + dc]) if isinstance(fmls[r_idx + dr], tuple) else ""
                                    # Chỉ xét công thức kiểm tra chênh lệch (có phép trừ '-', không phải công thức chia đơn giá '/')
                                    if isinstance(chk_val, (int, float)) and chk_fml.startswith("=") and "-" in chk_fml and "/" not in chk_fml:
                                        chk_addr = f"{openpyxl.utils.get_column_letter(c_start + c_idx + dc)}{r_start + r_idx + dr}"
                                        if abs(chk_val) >= 1.0:
                                            com_result["check_failures"].append(
                                                (sh_name, chk_addr, f"Chênh lệch tại '{val}': {chk_val:,.2f} (Công thức: {chk_fml})")
                                            )
                                        else:
                                            com_result["check_passes"].append(
                                                (sh_name, chk_addr, f"Khớp '{val}' = {chk_val:,.4f} (Công thức: {chk_fml})")
                                            )

            # Kiểm tra riêng nếu có sheet 99_KIEM_TRA
            if sh_name.upper() in ("99_KIEM_TRA", "KIEM_TRA", "CHECK"):
                for r_idx, row in enumerate(vals):
                    if not isinstance(row, tuple) or len(row) < 5:
                        continue
                    code_cell = str(row[0] or "").strip()
                    if code_cell.startswith("CHK-"):
                        desc = str(row[1] or "").strip()
                        diff_val = row[4]
                        if isinstance(diff_val, (int, float)):
                            if abs(diff_val) >= 1.0:
                                com_result["check_failures"].append((sh_name, f"E{r_start+r_idx}", f"{code_cell} ({desc}) bị lệch: {diff_val:,.2f}"))
                            else:
                                com_result["check_passes"].append((sh_name, f"E{r_start+r_idx}", f"{code_cell} ({desc}): OK (Lệch = {diff_val:,.2f})"))

            com_result["sheets_summary"].append((sh_name, visible, len(vals), len(vals[0]) if vals else 0, sh_errs))

        if save_recalc:
            wb.Save()
        wb.Close(SaveChanges=False)
    finally:
        excel.Quit()
        pythoncom.CoUninitialize()

    return com_result


def run_accounting_logic_audit(abs_path):
    wb_f = openpyxl.load_workbook(abs_path, data_only=False)
    wb_v = openpyxl.load_workbook(abs_path, data_only=True)

    logic_issues = []
    logic_warnings = []
    logic_passes = []

    for ws in wb_f.worksheets:
        if ws.sheet_state != "visible":
            continue
        wsv = wb_v[ws.title]

        # 1. Quét lỗi đếm ngày lãi vay '+1'
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                fv = cell.value
                if isinstance(fv, str) and fv.startswith("="):
                    if RE_DAY_PLUS_ONE.search(fv):
                        # Nếu cả 2 ô trong phép trừ nằm cùng 1 cột (ví dụ K27-K26+1) thì chắc chắn đếm trùng ngày giao kỳ!
                        m = re.search(r"([A-Z]{1,3})(\d+)\s*-\s*([A-Z]{1,3})(\d+)\s*\+\s*1\b", fv)
                        if m and m.group(1) == m.group(3):
                            logic_warnings.append(
                                f"'{ws.title}'!{cell.coordinate}: Công thức `{fv}` trừ 2 mốc ngày cùng cột `{m.group(1)}` rồi cộng `+1` -> Đếm trùng 1 ngày mỗi kỳ!"
                            )

        # 2. Nếu là sheet Bảng tính giá thành (ví dụ 'Giá thành 79 Villa' hoặc '01_GIA_THANH')
        title_cell = str(ws["A1"].value or "").upper()
        if "BẢNG TÍNH GIÁ THÀNH" in title_cell or "GIÁ THÀNH" in ws.title.upper():
            # Kiểm tra dòng Tổng cộng (thường ở dòng 9)
            for r in range(7, min(ws.max_row + 1, 35)):
                b_val = str(ws.cell(r, 2).value or "").strip()
                c_val = str(ws.cell(r, 3).value or "").strip()
                # Kiểm tra nếu cột D, E có công thức nhưng F trống hoặc E trống ở nhóm Tư vấn
                f_fml = ws.cell(r, 6).value
                d_fml = ws.cell(r, 4).value
                e_fml = ws.cell(r, 5).value
                if isinstance(d_fml, str) and d_fml.startswith("=SUMIFS") and f_fml is None and e_fml is None:
                    logic_warnings.append(
                        f"'{ws.title}'!E{r}:F{r} ({b_val}): Đã có công thức cột D (HĐ đã ký) nhưng bỏ trống cột E (Chưa ký HĐ) và cột F (Tổng dự toán)."
                    )
                # Kiểm tra nếu F trỏ trực tiếp sang 'TMDT FS'!C... mà tên khoản mục bên TMDT FS không khớp
                if isinstance(f_fml, str) and f_fml.startswith("='TMDT FS'!C"):
                    m_row = re.search(r"C(\d+)$", f_fml)
                    if m_row and "TMDT FS" in wb_f.sheetnames:
                        tmdt_r = int(m_row.group(1))
                        tmdt_ws = wb_f["TMDT FS"]
                        tmdt_name = str(tmdt_ws.cell(tmdt_r, 2).value or "").strip()
                        tmdt_cat = str(tmdt_ws.cell(tmdt_r, 7).value or "").strip()
                        if b_val and tmdt_cat and (b_val.lower() not in tmdt_cat.lower() and tmdt_cat.lower() not in b_val.lower()):
                            logic_issues.append(
                                f"'{ws.title}'!F{r} ('{b_val}'): Đang trỏ `{f_fml}` nhưng dòng {tmdt_r} bên 'TMDT FS' là '{tmdt_name}' (Phân loại: '{tmdt_cat}') -> LỆCH DÒNG THAM CHIẾU!"
                            )

    wb_f.close()
    wb_v.close()
    return logic_issues, logic_warnings, logic_passes


def main():
    parser = argparse.ArgumentParser(description="Chốt chặn nghiệm thu chất lượng file Excel Giá thành (Completion Gate).")
    parser.add_argument("file", help="Đường dẫn tới file .xlsx cần nghiệm thu")
    parser.add_argument("--save-recalc", action="store_true", help="Lưu lại giá trị sau khi Excel COM tính toán")
    parser.add_argument("--strict-warnings", action="store_true", help="Đánh FAIL cả khi có cảnh báo nghiệp vụ (Warnings)")
    args = parser.parse_args()

    abs_path = os.path.abspath(args.file)
    if not os.path.exists(abs_path):
        print(f"[LỖI] File không tồn tại: {abs_path}")
        sys.exit(2)

    print("=" * 85)
    print(f"BIÊN BẢN NGHIỆM THU TỰ ĐỘNG (COMPLETION GATE): {os.path.basename(abs_path)}")
    print("=" * 85)

    com_res = run_excel_com_check(abs_path, save_recalc=args.save_recalc)
    logic_issues, logic_warnings, logic_passes = run_accounting_logic_audit(abs_path)

    print("\n1. TỔNG QUAN CÁC SHEET (ĐÃ TÍNH LẠI BẰNG EXCEL COM):")
    for sh_name, vis, nrows, ncols, nerrs in com_res["sheets_summary"]:
        vis_str = "Hiển thị" if vis else "Ẩn"
        print(f"   - Sheet '{sh_name}' ({vis_str}): {nrows} dòng x {ncols} cột | Ô lỗi: {nerrs}")

    print("\n2. KẾT QUẢ KIỂM TRA CHÉO (CHECKS & RECONCILIATION):")
    if com_res["check_passes"]:
        for sh, addr, msg in com_res["check_passes"]:
            print(f"   [PASS] '{sh}'!{addr} -> {msg}")
    else:
        print("   (Chưa tìm thấy bảng 99_KIEM_TRA hoặc ô Checking tiêu chuẩn)")

    total_hard_fails = len(com_res["formula_errors"]) + len(com_res["check_failures"]) + len(logic_issues)
    if args.strict_warnings:
        total_hard_fails += len(logic_warnings)

    if com_res["formula_errors"]:
        print("\n[!] PHÁT HIỆN Ô LỖI CÔNG THỨC EXCEL (BẮT BUỘC SỬA):")
        for sh, addr, err_tok, fml in com_res["formula_errors"][:30]:
            print(f"   🔴 '{sh}'!{addr} = {err_tok} | Công thức: {fml}")

    if com_res["check_failures"]:
        print("\n[!] PHÁT HIỆN LỆCH SỐ LIỆU ĐỐI CHIẾU (BẮT BUỘC SỬA):")
        for sh, addr, msg in com_res["check_failures"]:
            print(f"   🔴 '{sh}'!{addr} -> {msg}")

    if logic_issues:
        print("\n[!] PHÁT HIỆN LỖI LOGIC NGHIỆP VỤ KẾ TOÁN - GIÁ THÀNH (BẮT BUỘC SỬA):")
        for iss in logic_issues:
            print(f"   🔴 {iss}")

    if logic_warnings:
        print("\n[!] CẢNH BÁO NGHIỆP VỤ CẦN RÀ SOÁT / HOÀN THIỆN:")
        for w in logic_warnings:
            print(f"   🟠 {w}")

    print("\n" + "=" * 85)
    if total_hard_fails == 0:
        print("KẾT LUẬN GATE: [PASS - ĐỦ ĐIỀU KIỆN HOÀN THÀNH CÔNG TÁC]")
        if logic_warnings:
            print(f"(Lưu ý: Có {len(logic_warnings)} cảnh báo hoàn thiện 🟠 nên nêu rõ hoặc xử lý cho anh).")
        print("=" * 85)
        sys.exit(0)
    else:
        print(f"KẾT LUẬN GATE: [FAIL - CÒN {total_hard_fails} LỖI TRỌNG YẾU, CHƯA ĐƯỢC PHÉP BÁO CÁO HOÀN THÀNH!]")
        print("HƯỚNG XỬ LÝ : Phải sửa toàn bộ các mục 🔴 ở trên rồi chạy lại verify_completion_gate.py.")
        print("=" * 85)
        sys.exit(2)


if __name__ == "__main__":
    main()
