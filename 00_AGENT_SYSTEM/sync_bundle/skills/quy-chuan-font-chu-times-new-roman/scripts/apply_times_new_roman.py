# -*- coding: utf-8 -*-
"""
Chuyển đổi và kiểm tra quy chuẩn phông chữ Times New Roman cho file Excel (.xlsx) và Word (.docx).
Đảm bảo xóa thuộc tính theme `scheme='minor'/'major'` và cập nhật `Normal` style của openpyxl
để Microsoft Excel hiển thị 100% Times New Roman (không bị fallback về Arial/Calibri).

Cách dùng:
  1. Chuyển đổi (xuất file mới hoặc ghi đè nếu output == input):
     python apply_times_new_roman.py "<input_path>" ["<output_path>"]
  2. Kiểm tra (quét openpyxl + xóa scheme + xác minh Excel COM nếu dùng --com):
     python apply_times_new_roman.py --check [--com] "<file_path>"
"""
import sys
import pathlib
from copy import copy

sys.stdout.reconfigure(encoding="utf-8")
TARGET_FONT = "Times New Roman"


def _make_tnr_font(old_font):
    from openpyxl.styles import Font
    if old_font is None:
        return Font(name=TARGET_FONT, size=11, scheme=None)
    new_font = copy(old_font)
    new_font.name = TARGET_FONT
    new_font.scheme = None
    if not new_font.size:
        new_font.size = 11
    return new_font


def convert_xlsx(src: pathlib.Path, dst: pathlib.Path) -> tuple[int, int]:
    import openpyxl

    wb = openpyxl.load_workbook(str(src))

    # 1. Cập nhật tất cả Named Styles (đặc biệt là 'Normal') và xóa scheme theme
    for ns in wb._named_styles:
        if getattr(ns, "font", None) is not None:
            ns.font = _make_tnr_font(ns.font)

    # 2. Cập nhật 100% ô trên tất cả các sheet, bắt buộc scheme=None
    total_cells = 0
    changed_cells = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                if cell.value is None and not cell.has_style:
                    continue
                total_cells += 1
                old_font = cell.font
                if old_font is None or old_font.name != TARGET_FONT or old_font.scheme is not None:
                    cell.font = _make_tnr_font(old_font)
                    changed_cells += 1

    wb.save(str(dst))
    wb.close()
    return total_cells, changed_cells


def check_xlsx(path: pathlib.Path, use_com: bool = False) -> tuple[int, list[str]]:
    import openpyxl

    wb = openpyxl.load_workbook(str(path), data_only=False)
    bad = []
    total = 0

    for ns in wb._named_styles:
        if ns.name == "Normal":
            nf = ns.font
            if not nf or nf.name != TARGET_FONT or nf.scheme is not None:
                bad.append(f"Normal style: name={nf.name if nf else None}, scheme={nf.scheme if nf else None}")

    for ws in wb.worksheets:
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                if cell.value is None:
                    continue
                total += 1
                f = cell.font
                if not f or f.name != TARGET_FONT or f.scheme is not None:
                    if len(bad) < 20:
                        bad.append(f"{ws.title}!{cell.coordinate}: name={f.name if f else None}, scheme={f.scheme if f else None}")
    wb.close()

    if use_com and not bad:
        import win32com.client as win32
        xl = win32.DispatchEx("Excel.Application")
        xl.Visible = False
        xl.DisplayAlerts = False
        try:
            ewb = xl.Workbooks.Open(str(path.resolve()), ReadOnly=True)
            for ews in ewb.Worksheets:
                ur = ews.UsedRange
                # Kiểm tra nhanh toàn UsedRange: nếu Font.Name trả về None nghĩa là có hỗn hợp font
                ur_font = ur.Font.Name
                if ur_font != TARGET_FONT:
                    # Quét chi tiết tìm đúng ô lệch font trên Excel thật
                    rows_cnt = min(ur.Rows.Count, 200)
                    cols_cnt = ur.Columns.Count
                    r0 = ur.Row
                    c0 = ur.Column
                    for r in range(r0, r0 + rows_cnt):
                        row_font = ews.Range(ews.Cells(r, c0), ews.Cells(r, c0 + cols_cnt - 1)).Font.Name
                        if row_font != TARGET_FONT:
                            for c in range(c0, c0 + cols_cnt):
                                cell = ews.Cells(r, c)
                                if cell.Value is not None and cell.Font.Name != TARGET_FONT:
                                    bad.append(f"COM {ews.Name}!R{r}C{c}: {cell.Font.Name!r}")
                                    if len(bad) >= 20:
                                        break
                        if len(bad) >= 20:
                            break
            ewb.Close(False)
        finally:
            xl.Quit()

    return total, bad


def convert_docx(src: pathlib.Path, dst: pathlib.Path) -> tuple[int, int]:
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    doc = Document(str(src))

    def set_rfonts(rPr):
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rFonts.set(qn(attr), TARGET_FONT)
        for theme_attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if qn(theme_attr) in rFonts.attrib:
                del rFonts.attrib[qn(theme_attr)]

    for style in doc.styles:
        if hasattr(style, "font") and style.font is not None:
            style.font.name = TARGET_FONT
            set_rfonts(style.element.get_or_add_rPr())

    total = changed = 0

    def process_paragraphs(paragraphs):
        nonlocal total, changed
        for p in paragraphs:
            for run in p.runs:
                total += 1
                if run.font.name != TARGET_FONT:
                    changed += 1
                run.font.name = TARGET_FONT
                set_rfonts(run._element.get_or_add_rPr())

    process_paragraphs(doc.paragraphs)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                process_paragraphs(cell.paragraphs)
    for sec in doc.sections:
        process_paragraphs(sec.header.paragraphs)
        process_paragraphs(sec.footer.paragraphs)

    doc.save(str(dst))
    return total, changed


def check_docx(path: pathlib.Path) -> tuple[int, list[str]]:
    from docx import Document

    doc = Document(str(path))
    total = 0
    bad = []

    def inspect_paragraphs(paragraphs, scope):
        nonlocal total
        for idx, p in enumerate(paragraphs, 1):
            for run in p.runs:
                if not run.text:
                    continue
                total += 1
                fname = run.font.name or (p.style.font.name if p.style and p.style.font else None)
                if fname and fname != TARGET_FONT:
                    if len(bad) < 20:
                        bad.append(f"{scope}#{idx}: {fname}")

    inspect_paragraphs(doc.paragraphs, "body")
    for t_i, tbl in enumerate(doc.tables, 1):
        for row in tbl.rows:
            for cell in row.cells:
                inspect_paragraphs(cell.paragraphs, f"table{t_i}")
    return total, bad


def main():
    args = sys.argv[1:]
    if not args:
        print("Usage: apply_times_new_roman.py [--check [--com]] <input> [output]")
        sys.exit(1)

    if args[0] == "--check":
        use_com = "--com" in args
        file_arg = [a for a in args[1:] if a != "--com"][0]
        p = pathlib.Path(file_arg)
        ext = p.suffix.lower()
        if ext == ".xlsx":
            total, bad = check_xlsx(p, use_com=use_com)
        elif ext == ".docx":
            total, bad = check_docx(p)
        else:
            print(f"Unsupported extension: {ext}")
            sys.exit(1)
        if not bad:
            mode = "openpyxl + Excel COM" if use_com else "openpyxl"
            print(f"[PASS] {p.name}: {total} elements checked ({mode}), 100% '{TARGET_FONT}' (scheme=None).")
            sys.exit(0)
        else:
            print(f"[FAIL] {p.name}: found non-{TARGET_FONT} elements: {bad[:10]}")
            sys.exit(2)

    src = pathlib.Path(args[0])
    dst = pathlib.Path(args[1]) if len(args) >= 2 else src
    ext = src.suffix.lower()
    if ext == ".xlsx":
        total, changed = convert_xlsx(src, dst)
    elif ext == ".docx":
        total, changed = convert_docx(src, dst)
    else:
        print(f"Unsupported extension: {ext}")
        sys.exit(1)
    print(f"[OK] Saved {dst} | Checked: {total} | Updated to '{TARGET_FONT}' (scheme=None): {changed}")


if __name__ == "__main__":
    main()
