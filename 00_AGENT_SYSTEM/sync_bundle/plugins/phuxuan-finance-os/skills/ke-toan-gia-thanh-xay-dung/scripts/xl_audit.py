#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xl_audit.py - Kiểm toán kỹ thuật và nghiệp vụ file Excel giá thành.
Phát hiện:
  1. Ô lỗi (#REF!, #NAME?, #VALUE!, #DIV/0!, #N/A, #NUM!)
  2. Công thức trỏ ra file ngoài (External Links '[...]')
  3. Số cứng (hardcoded numbers >= 10,000) nằm trong công thức
  4. Công thức tính số ngày có '+1' dễ gây trùng ngày giữa các kỳ nối tiếp
  5. Defined Names rác hoặc lỗi
  6. Tham chiếu toàn bộ cột ($X:$X) trong SUMIFS
Cách dùng:
  python xl_audit.py "duong_dan_file.xlsx" --out "audit_report.md"
"""
import argparse
import os
import re
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

ERROR_TOKENS = {"#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!"}
RE_EXTERNAL = re.compile(r"\[[^\]]+\]")
RE_FULLCOL = re.compile(r"\$?[A-Z]{1,3}:\$?[A-Z]{1,3}")
RE_CLEAN_REFS = re.compile(
    r"'[^']+'!"
    r"|\b[A-Za-z0-9_]+!"
    r"|\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?"
    r"|\$?[A-Z]{1,3}:\$?[A-Z]{1,3}"
    r"|\"[^\"]*\""
)
RE_NUMBER = re.compile(r"\b\d+(?:\.\d+)?\b")
RE_DAY_PLUS_ONE = re.compile(r"[A-Z]{1,3}\d+\s*-\s*[A-Z]{1,3}\d+\s*\+\s*1\b")


def audit_workbook(path):
    wb_f = openpyxl.load_workbook(path, data_only=False)
    wb_v = openpyxl.load_workbook(path, data_only=True)

    findings = {
        "errors": [],
        "external_formulas": [],
        "hardcoded_nums": [],
        "day_plus_one": [],
        "full_col_refs": [],
        "bad_names": [],
    }

    for name_key, defn in wb_f.defined_names.items():
        attr_text = str(getattr(defn, "attr_text", ""))
        if "?" in name_key or "#REF!" in attr_text or "[" in attr_text:
            findings["bad_names"].append((name_key, attr_text[:80]))

    for ws in wb_f.worksheets:
        wsv = wb_v[ws.title]
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                fv = cell.value
                vv = wsv[cell.coordinate].value
                loc = f"'{ws.title}'!{cell.coordinate}"

                if isinstance(vv, str) and any(err in vv for err in ERROR_TOKENS):
                    findings["errors"].append((loc, str(fv), vv))
                elif isinstance(fv, str) and any(err in fv for err in ERROR_TOKENS):
                    findings["errors"].append((loc, fv, str(vv)))

                if isinstance(fv, str) and fv.startswith("="):
                    if RE_EXTERNAL.search(fv):
                        findings["external_formulas"].append((loc, fv))
                    if RE_FULLCOL.search(fv):
                        findings["full_col_refs"].append((loc, fv))
                    if RE_DAY_PLUS_ONE.search(fv):
                        findings["day_plus_one"].append((loc, fv))

                    stripped = RE_CLEAN_REFS.sub(" ", fv)
                    nums = [float(n) for n in RE_NUMBER.findall(stripped)]
                    big_nums = [n for n in nums if n >= 1000 or (n not in (0, 1, 2, 9, 10, 12, 30, 100, 360, 365) and n > 5)]
                    if big_nums:
                        findings["hardcoded_nums"].append((loc, fv, big_nums, vv))

    wb_f.close()
    wb_v.close()
    return findings


def render_report(path, findings):
    lines = []
    lines.append(f"# BÁO CÁO RÀ SOÁT KỸ THUẬT FILE EXCEL GIÁ THÀNH")
    lines.append(f"- **File kiểm tra:** `{os.path.basename(path)}`")
    lines.append(f"- **Đường dẫn:** `{os.path.abspath(path)}`")
    lines.append("")
    lines.append("## 1. Tóm tắt Kết quả Quét")
    lines.append(f"- Ô chứa lỗi giá trị/công thức (`#REF!`, `#VALUE!`...): **{len(findings['errors'])}**")
    lines.append(f"- Công thức chứa số cứng (Hardcoded numbers): **{len(findings['hardcoded_nums'])}**")
    lines.append(f"- Công thức đếm ngày có `+1` (`K_t - K_{{t-1}} + 1`): **{len(findings['day_plus_one'])}**")
    lines.append(f"- Công thức liên kết file ngoài (`[External]`): **{len(findings['external_formulas'])}**")
    lines.append(f"- Công thức tham chiếu cả cột (`$X:$X`): **{len(findings['full_col_refs'])}**")
    lines.append(f"- Defined Names rác / lỗi (`_?`, `#REF!`): **{len(findings['bad_names'])}**")
    lines.append("")

    if findings["errors"]:
        lines.append("## 2. Chi tiết Ô Lỗi (Cần xử lý ngay)")
        for loc, fv, vv in findings["errors"][:50]:
            lines.append(f"- {loc}: `{fv}` -> Kết quả: `{vv}`")
        lines.append("")

    if findings["hardcoded_nums"]:
        lines.append("## 3. Công thức chứa Số cứng (Hardcoded Constants)")
        for loc, fv, nums, vv in findings["hardcoded_nums"][:50]:
            lines.append(f"- {loc}: `{fv}` (Hằng số phát hiện: `{nums}`, Giá trị hiện tại: `{vv}`)")
        lines.append("")

    if findings["day_plus_one"]:
        lines.append("## 4. Cảnh báo Công thức Đếm ngày Lãi vay (`+1`)")
        for loc, fv in findings["day_plus_one"][:30]:
            lines.append(f"- {loc}: `{fv}` -> Kiểm tra xem ngày đầu kỳ có trùng với ngày cuối kỳ trước không.")
        lines.append("")

    if findings["external_formulas"]:
        lines.append("## 5. Công thức Trỏ ra File Ngoài (External Links)")
        for loc, fv in findings["external_formulas"][:40]:
            lines.append(f"- {loc}: `{fv}`")
        if len(findings["external_formulas"]) > 40:
            lines.append(f"- ... và {len(findings['external_formulas']) - 40} ô khác.")
        lines.append("")

    if findings["full_col_refs"]:
        lines.append("## 6. Tham chiếu Cả Cột trong Công thức (`$X:$X`)")
        for loc, fv in findings["full_col_refs"][:30]:
            lines.append(f"- {loc}: `{fv}`")
        if len(findings["full_col_refs"]) > 30:
            lines.append(f"- ... và {len(findings['full_col_refs']) - 30} ô khác.")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Kiểm toán kỹ thuật file Excel giá thành.")
    parser.add_argument("file", help="Đường dẫn tới file .xlsx")
    parser.add_argument("--out", help="Đường dẫn file báo cáo Markdown xuất ra (tùy chọn)")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"[LỖI] Không tìm thấy file: {args.file}")
        sys.exit(1)

    findings = audit_workbook(args.file)
    report = render_report(args.file, findings)
    print(report)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\n[OK] Đã lưu báo cáo tại: {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
