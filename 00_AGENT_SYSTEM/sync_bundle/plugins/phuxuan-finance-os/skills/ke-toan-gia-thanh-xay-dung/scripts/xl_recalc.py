#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xl_recalc.py - Mở file bằng Microsoft Excel thật (COM), tính toán lại toàn bộ công thức,
kiểm tra lỗi sau tính toán, tùy chọn dọn Defined Names rác và lưu ra file mới.
Cách dùng:
  python xl_recalc.py "file.xlsx"
  python xl_recalc.py "file.xlsx" --save-as "file_da_tinh.xlsx" --clean-names
"""
import argparse
import os
import sys
import pythoncom
import win32com.client

sys.stdout.reconfigure(encoding="utf-8")

# Mã lỗi CVErr trong Excel COM
XL_ERR_MAP = {
    -2146826281: "#DIV/0!",
    -2146826246: "#N/A",
    -2146826259: "#NAME?",
    -2146826288: "#NULL!",
    -2146826252: "#NUM!",
    -2146826265: "#REF!",
    -2146826273: "#VALUE!",
}


def recalc_and_verify(path, save_as=None, clean_names=False):
    abs_path = os.path.abspath(path)
    if not os.path.exists(abs_path):
        print(f"[LỖI] Không tìm thấy file: {abs_path}")
        sys.exit(1)

    pythoncom.CoInitialize()
    excel = win32com.client.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    excel.AskToUpdateLinks = False

    try:
        # UpdateLinks=0 để không làm hỏng giá trị cache của các liên kết ngoài không có mặt trên máy
        wb = excel.Workbooks.Open(abs_path, UpdateLinks=0, ReadOnly=(save_as is None))

        if clean_names:
            removed = 0
            total_names = wb.Names.Count
            for i in range(total_names, 0, -1):
                try:
                    nm = wb.Names.Item(i)
                    n_str = str(nm.Name)
                    r_str = str(nm.RefersTo)
                    if "?" in n_str or "#REF!" in r_str or n_str.startswith("_"):
                        nm.Delete()
                        removed += 1
                except Exception:
                    pass
            print(f"[CLEAN] Đã xóa {removed}/{total_names} Defined Names rác/lỗi.")

        excel.CalculateFull()

        err_cells = []
        for ws in wb.Worksheets:
            used = ws.UsedRange
            vals = used.Value
            r_start = used.Row
            c_start = used.Column
            if vals is None:
                continue
            if not isinstance(vals, tuple):
                vals = ((vals,),)
            for r_idx, row in enumerate(vals):
                if not isinstance(row, tuple):
                    row = (row,)
                for c_idx, val in enumerate(row):
                    if isinstance(val, int) and val in XL_ERR_MAP:
                        cell_obj = ws.Cells(r_start + r_idx, c_start + c_idx)
                        err_cells.append((ws.Name, cell_obj.Address.replace("$", ""), XL_ERR_MAP[val], cell_obj.Formula))
                    elif isinstance(val, str) and val in XL_ERR_MAP.values():
                        cell_obj = ws.Cells(r_start + r_idx, c_start + c_idx)
                        err_cells.append((ws.Name, cell_obj.Address.replace("$", ""), val, cell_obj.Formula))

        print(f"=== KẾT QUẢ TÍNH TOÁN EXCEL COM: {os.path.basename(abs_path)} ===")
        print(f"Tổng số Sheet : {wb.Worksheets.Count}")
        print(f"Tổng số Ô lỗi : {len(err_cells)}")
        for sh, addr, err_str, fml in err_cells[:50]:
            print(f"  [LỖI] '{sh}'!{addr} -> {err_str} | Công thức: {fml}")

        if save_as:
            out_path = os.path.abspath(save_as)
            wb.SaveAs(out_path, FileFormat=51)  # 51 = xlOpenXMLWorkbook (.xlsx)
            print(f"[SAVED] Đã lưu bản tính lại tại: {out_path}")

        wb.Close(SaveChanges=False)
        return len(err_cells)
    finally:
        excel.Quit()
        pythoncom.CoUninitialize()


def main():
    parser = argparse.ArgumentParser(description="Tính lại công thức bằng Excel COM và kiểm tra lỗi.")
    parser.add_argument("file", help="Đường dẫn file .xlsx")
    parser.add_argument("--save-as", help="Lưu sang file mới sau khi tính lại")
    parser.add_argument("--clean-names", action="store_true", help="Xóa các Defined Names rác (_?, #REF!)")
    args = parser.parse_args()
    recalc_and_verify(args.file, args.save_as, args.clean_names)


if __name__ == "__main__":
    main()
