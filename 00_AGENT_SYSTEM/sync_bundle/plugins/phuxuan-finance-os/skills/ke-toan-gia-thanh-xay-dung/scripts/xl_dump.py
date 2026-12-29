#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xl_dump.py - Đọc nhanh cấu trúc file Excel hoặc vùng ô (kèm công thức + giá trị đã tính).
Cách dùng:
  python xl_dump.py "duong_dan_file.xlsx"
  python xl_dump.py "duong_dan_file.xlsx" --sheet "Giá thành 79 Villa" --range A1:P32
"""
import argparse
import os
import sys
import openpyxl
from openpyxl.utils import range_boundaries

sys.stdout.reconfigure(encoding="utf-8")


def fmt_val(v):
    if v is None:
        return ""
    if isinstance(v, float):
        if abs(v) >= 1000 and abs(v - round(v)) < 1e-4:
            return f"{v:,.0f}"
        return f"{v:,.2f}"
    if isinstance(v, int):
        return f"{v:,}"
    return str(v).replace("\n", " ⏎ ")


def dump_overview(path):
    wb_f = openpyxl.load_workbook(path, data_only=False)
    wb_v = openpyxl.load_workbook(path, data_only=True)
    print(f"=== FILE: {os.path.basename(path)} ===")
    print(f"Đường dẫn : {os.path.abspath(path)}")
    print(f"Số Sheet  : {len(wb_f.worksheets)}")
    print(f"Defined Names: {len(wb_f.defined_names)} | External Links: {len(getattr(wb_f, '_external_links', []))}")
    print("-" * 80)
    for idx, ws in enumerate(wb_f.worksheets, 1):
        wsv = wb_v[ws.title]
        print(f"[{idx}] Sheet: '{ws.title}' | Vùng: {ws.dimensions} | Dòng: {ws.max_row} | Cột: {ws.max_column} | Trạng thái: {ws.sheet_state}")
        shown = 0
        for r in range(1, min(ws.max_row + 1, 15)):
            row_items = []
            for c in range(1, min(ws.max_column + 1, 20)):
                fv = ws.cell(r, c).value
                vv = wsv.cell(r, c).value
                if fv is not None:
                    coord = ws.cell(r, c).coordinate
                    if isinstance(fv, str) and fv.startswith("="):
                        row_items.append(f"{coord}: {fv} => [{fmt_val(vv)}]")
                    else:
                        row_items.append(f"{coord}: {fmt_val(fv)}")
            if row_items:
                print("    " + " | ".join(row_items[:8]))
                shown += 1
                if shown >= 6:
                    break
    wb_f.close()
    wb_v.close()


def dump_sheet_range(path, sheet_name, cell_range=None, max_rows=100):
    wb_f = openpyxl.load_workbook(path, data_only=False)
    wb_v = openpyxl.load_workbook(path, data_only=True)
    if sheet_name not in wb_f.sheetnames:
        print(f"[LỖI] Không tìm thấy sheet '{sheet_name}'. Các sheet hiện có: {wb_f.sheetnames}")
        sys.exit(1)
    ws_f = wb_f[sheet_name]
    ws_v = wb_v[sheet_name]

    if cell_range:
        min_col, min_row, max_col, max_row = range_boundaries(cell_range)
    else:
        min_col, min_row = 1, 1
        max_col = min(ws_f.max_column, 30)
        max_row = min(ws_f.max_row, max_rows)

    print(f"=== SHEET: '{sheet_name}' | Vùng đọc: Cột {min_col}..{max_col}, Dòng {min_row}..{max_row} ===")
    for r in range(min_row, max_row + 1):
        items = []
        for c in range(min_col, max_col + 1):
            fv = ws_f.cell(r, c).value
            vv = ws_v.cell(r, c).value
            if fv is not None or vv is not None:
                coord = ws_f.cell(r, c).coordinate
                if isinstance(fv, str) and fv.startswith("="):
                    items.append(f"{coord}={fv} [{fmt_val(vv)}]")
                else:
                    items.append(f"{coord}: {fmt_val(fv)}")
        if items:
            print(f"Row {r:03d}: " + " ; ".join(items))
    wb_f.close()
    wb_v.close()


def main():
    parser = argparse.ArgumentParser(description="Đọc cấu trúc, công thức và giá trị file Excel giá thành.")
    parser.add_argument("file", help="Đường dẫn tới file .xlsx")
    parser.add_argument("--sheet", help="Tên sheet cần xem chi tiết")
    parser.add_argument("--range", dest="cell_range", help="Vùng ô cần xem, ví dụ A1:P32")
    parser.add_argument("--max-rows", type=int, default=120, help="Số dòng tối đa khi không chỉ định --range")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"[LỖI] File không tồn tại: {args.file}")
        sys.exit(1)

    if args.sheet:
        dump_sheet_range(args.file, args.sheet, args.cell_range, args.max_rows)
    else:
        dump_overview(args.file)


if __name__ == "__main__":
    main()
