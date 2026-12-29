import os
import json
import glob
import shutil
import tempfile
import subprocess

SPREADSHEET_ID = "1zHRzUrwouFL1L4IaWlrK257bgXhpLFSUR7VsJkgn5Os"


def get_gsheets_exe():
    exe = shutil.which("gsheets")
    if exe:
        return exe
    temp_dir = os.environ.get("TEMP") or tempfile.gettempdir()
    matches = sorted(
        glob.glob(os.path.join(temp_dir, "agy-plugin-cli-*", "gsheets.CMD")),
        key=os.path.getmtime,
        reverse=True,
    )
    if matches:
        return matches[0]
    return "gsheets"


def run_gsheets(args, expect_json=False):
    exe = get_gsheets_exe()
    cmd = [exe] + args
    if expect_json and "--json" not in cmd:
        cmd.append("--json")
    res = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({cmd}): {res.stderr or res.stdout}")
    out = (res.stdout or "").strip()
    if expect_json and out:
        for i, ch in enumerate(out):
            if ch in ("{", "["):
                return json.loads(out[i:])
    return out


def execute_batch(spreadsheet_id, ops):
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tf:
        json.dump(ops, tf, ensure_ascii=False, indent=2)
        path = tf.name
    try:
        run_gsheets(["mutate", "batch", spreadsheet_id, "-f", path])
    finally:
        if os.path.exists(path):
            os.remove(path)


def execute_raw_batch(spreadsheet_id, requests_list):
    payload = {"requests": requests_list}
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tf:
        json.dump(payload, tf, ensure_ascii=False, indent=2)
        path = tf.name
    try:
        run_gsheets(["mutate", "raw-batch", spreadsheet_id, "-f", path])
    finally:
        if os.path.exists(path):
            os.remove(path)


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return {
        "red": int(h[0:2], 16) / 255.0,
        "green": int(h[2:4], 16) / 255.0,
        "blue": int(h[4:6], 16) / 255.0,
    }


def rng(sid, r0, r1, c0, c1):
    return {
        "sheetId": sid,
        "startRowIndex": r0,
        "endRowIndex": r1,
        "startColumnIndex": c0,
        "endColumnIndex": c1,
    }


def req_merge(sid, r0, r1, c0, c1):
    return {"mergeCells": {"range": rng(sid, r0, r1, c0, c1), "mergeType": "MERGE_ALL"}}


def req_unmerge(sid, r0, r1, c0, c1):
    return {"unmergeCells": {"range": rng(sid, r0, r1, c0, c1)}}


def req_col_width(sid, c0, c1, px):
    return {
        "updateDimensionProperties": {
            "range": {"sheetId": sid, "dimension": "COLUMNS", "startIndex": c0, "endIndex": c1},
            "properties": {"pixelSize": px},
            "fields": "pixelSize",
        }
    }


def req_row_height(sid, r0, r1, px):
    return {
        "updateDimensionProperties": {
            "range": {"sheetId": sid, "dimension": "ROWS", "startIndex": r0, "endIndex": r1},
            "properties": {"pixelSize": px},
            "fields": "pixelSize",
        }
    }


def req_style(
    sid,
    r0,
    r1,
    c0,
    c1,
    bg=None,
    fg=None,
    bold=None,
    italic=None,
    font_size=10,
    h_align="CENTER",
    v_align="MIDDLE",
    wrap="WRAP",
    num_fmt=None,
):
    cell_format = {
        "horizontalAlignment": h_align,
        "verticalAlignment": v_align,
        "wrapStrategy": wrap,
        "textFormat": {"fontFamily": "Arial", "fontSize": font_size},
    }
    fields = [
        "userEnteredFormat.horizontalAlignment",
        "userEnteredFormat.verticalAlignment",
        "userEnteredFormat.wrapStrategy",
        "userEnteredFormat.textFormat.fontFamily",
        "userEnteredFormat.textFormat.fontSize",
    ]
    if bg:
        cell_format["backgroundColor"] = hex_to_rgb(bg)
        fields.append("userEnteredFormat.backgroundColor")
    if fg:
        cell_format["textFormat"]["foregroundColor"] = hex_to_rgb(fg)
        fields.append("userEnteredFormat.textFormat.foregroundColor")
    if bold is not None:
        cell_format["textFormat"]["bold"] = bold
        fields.append("userEnteredFormat.textFormat.bold")
    if italic is not None:
        cell_format["textFormat"]["italic"] = italic
        fields.append("userEnteredFormat.textFormat.italic")
    if num_fmt:
        cell_format["numberFormat"] = num_fmt
        fields.append("userEnteredFormat.numberFormat")

    return {
        "repeatCell": {
            "range": rng(sid, r0, r1, c0, c1),
            "cell": {"userEnteredFormat": cell_format},
            "fields": ",".join(fields),
        }
    }


def req_borders(sid, r0, r1, c0, c1, color="#CBD5E1", outer_style="SOLID_MEDIUM", inner_style="SOLID", double_bottom=False):
    b_outer = {"style": outer_style, "color": hex_to_rgb(color)}
    b_inner = {"style": inner_style, "color": hex_to_rgb(color)}
    b_bottom = {"style": "DOUBLE" if double_bottom else outer_style, "color": hex_to_rgb(color)}
    return {
        "updateBorders": {
            "range": rng(sid, r0, r1, c0, c1),
            "top": b_outer,
            "bottom": b_bottom,
            "left": b_outer,
            "right": b_outer,
            "innerHorizontal": b_inner,
            "innerVertical": b_inner,
        }
    }


def req_tab_color(sid, hex_color):
    return {
        "updateSheetProperties": {
            "properties": {"sheetId": sid, "tabColor": hex_to_rgb(hex_color)},
            "fields": "tabColor",
        }
    }


def req_dropdown_range(sid, r0, r1, c0, c1, range_formula, strict=False):
    return {
        "setDataValidation": {
            "range": rng(sid, r0, r1, c0, c1),
            "rule": {
                "condition": {
                    "type": "ONE_OF_RANGE",
                    "values": [{"userEnteredValue": f"={range_formula}"}],
                },
                "showCustomUi": True,
                "strict": strict,
            },
        }
    }


def optimize_warehouse_file():
    print("1. Fetching sheet IDs...")
    info = run_gsheets(["readonly", "info", SPREADSHEET_ID], expect_json=True)
    sheet_ids = {}
    for s in info.get("sheets", []):
        props = s.get("properties", {})
        sheet_ids[props["title"]] = props.get("sheetId", 0)
    print("   Sheet IDs:", sheet_ids)

    # Update refined layout rows for 01_MENU_DASHBOARD, 02_DANH_MUC_CHUNG, 05_PHIEU_NHAP_KHO, 06_PHIEU_XUAT_KHO
    hang_muc = [
        ("HM001", "Điện Gió Trường Sơn 2"),
        ("HM002", "Vật tư sửa chữa"),
        ("HM003", "Vật tư điện"),
        ("HM004", "Vật tư nước"),
        ("HM005", "Máy móc phục vụ thi công"),
        ("HM006", "Vật tư tiêu hao"),
        ("HM007", "Sắt thép"),
        ("HM008", "Vật tư xây dựng"),
        ("HM009", "Vật tư phục hồi"),
        ("HM010", "VT phục vụ văn phòng"),
        ("HM011", "VT phục vụ sửa chữa"),
        ("HM012", "Dầu mỡ phụ"),
    ]

    # Refined 01_MENU_DASHBOARD so KPI cards align cleanly with 10 columns A..J
    menu_rows = [
        ["PHẦN MỀM QUẢN LÝ KHO VẬT TƯ - HỆ THỐNG TỰ ĐỘNG HÓA GOOGLE SHEETS", "", "", "", "", "", "", "", "", ""],
        ["CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN  ◆  KHO BAN ĐIỀU HÀNH (BĐH) - DỰ ÁN ĐIỆN GIÓ TRƯỜNG SƠN 2", "", "", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", "", "", ""],
        ["I. CHỈ SỐ QUY MÔ KHO", "", "Giá trị", "", "II. VẬN HÀNH & CẢNH BÁO", "", "Giá trị", "", "III. ĐỐI CHIẾU KIỂM SOÁT TỰ ĐỘNG", "Trạng thái"],
        ["1. Tổng số Mã Vật Tư quản lý:", "", "=COUNTA('03_DANH_MUC_VT'!B5:B100)", "", "4. Tổng Lượng Nhập Kho:", "", "=SUM('03_DANH_MUC_VT'!H5:H100)", "", "7. Cân đối Tồn kho (Đầu + Nhập - Xuất):", "=IF(SUM('03_DANH_MUC_VT'!G5:G100)+SUM('03_DANH_MUC_VT'!H5:H100)-SUM('03_DANH_MUC_VT'!I5:I100)=SUM('03_DANH_MUC_VT'!J5:J100),\"✅ CÂN ĐỐI 100% (Lệch = 0)\",\"❌ LỆCH\")"],
        ["2. Tổng số Dòng Nhật ký Nhập/Xuất:", "", "=COUNTA('04_NHAT_KY_NHAP_XUAT'!B4:B200)", "", "5. Tổng Lượng Xuất Kho:", "", "=SUM('03_DANH_MUC_VT'!I5:I100)", "", "8. Đối chiếu Tổng Hạng mục & Danh mục:", "=IF(H23='03_DANH_MUC_VT'!J3,\"✅ KHỚP 100% (Lệch = 0)\",\"❌ LỆCH\")"],
        ["3. Tổng Giá trị Phát sinh (VNĐ):", "", "=SUM('04_NHAT_KY_NHAP_XUAT'!Q4:Q200)", "", "6. Số Mã Cần Mua Gấp / Hết Hàng:", "", "=COUNTIF('03_DANH_MUC_VT'!N5:N100,\"MUA GẤP\")+COUNTIF('03_DANH_MUC_VT'!N5:N100,\"HẾT HÀNG\")", "", "9. Đối chiếu Báo cáo NXT Động:", "=IF('07_BAO_CAO_NXT_DONG'!H6='03_DANH_MUC_VT'!J3,\"✅ KHỚP 100% (Lệch = 0)\",\"❌ LỆCH\")"],
        ["", "", "", "", "", "", "", "", "", ""],
        ["BẢNG TỔNG HỢP NHẬP - XUẤT - TỒN THEO 12 HẠNG MỤC VẬT TƯ (TỰ ĐỘNG CẬP NHẬT THỜI GIAN THỰC)", "", "", "", "", "", "", "", "", ""],
        ["STT", "Mã Hạng mục", "Tên Hạng mục", "Số Mã VT", "Tồn Đầu Kỳ", "Tổng Nhập", "Tổng Xuất", "Tồn Hiện Tại", "Số Mã Mua Gấp / Hết", "Đánh giá An toàn Kho"],
    ]
    for idx, (ma_hm, ten_hm) in enumerate(hang_muc, start=1):
        r = idx + 10
        menu_rows.append([
            idx,
            ma_hm,
            ten_hm,
            f"=COUNTIF('03_DANH_MUC_VT'!$E$5:$E$100,B{r})",
            f"=SUMIFS('03_DANH_MUC_VT'!$G$5:$G$100,'03_DANH_MUC_VT'!$E$5:$E$100,B{r})",
            f"=SUMIFS('03_DANH_MUC_VT'!$H$5:$H$100,'03_DANH_MUC_VT'!$E$5:$E$100,B{r})",
            f"=SUMIFS('03_DANH_MUC_VT'!$I$5:$I$100,'03_DANH_MUC_VT'!$E$5:$E$100,B{r})",
            f"=E{r}+F{r}-G{r}",
            f"=COUNTIFS('03_DANH_MUC_VT'!$E$5:$E$100,B{r},'03_DANH_MUC_VT'!$N$5:$N$100,\"MUA GẤP\")+COUNTIFS('03_DANH_MUC_VT'!$E$5:$E$100,B{r},'03_DANH_MUC_VT'!$N$5:$N$100,\"HẾT HÀNG\")",
            f"=IF(I{r}>0,\"⚠ Có \"&I{r}&\" mã cần bổ sung\",\"✅ Đảm bảo tồn kho\")",
        ])
    menu_rows.append([
        "TỔNG CỘNG TOÀN KHO BĐH TRƯỜNG SƠN 2",
        "",
        "",
        "=SUM(D11:D22)",
        "=SUM(E11:E22)",
        "=SUM(F11:F22)",
        "=SUM(G11:G22)",
        "=SUM(H11:H22)",
        "=SUM(I11:I22)",
        "=IF(H23=E23+F23-G23,\"✅ CÂN ĐỐI CHÉO KHỚP 100%\",\"❌ LỆCH\")",
    ])

    # Refined 05_PHIEU_NHAP_KHO (Clean aligned 9-col layout A..I)
    phieu_nhap_rows = [
        ["CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN", "", "", "", "", "", "Mẫu số: 01-VT", "", ""],
        ["Số 83A, phố Lý Thường Kiệt, P. Trần Hưng Đạo, Q. Hoàn Kiếm, TP. Hà Nội", "", "", "", "", "", "(Ban hành theo TT 200/2014/TT-BTC)", "", ""],
        ["", "", "", "", "", "", "", "", ""],
        ["PHIẾU NHẬP KHO", "", "", "", "", "", "Số phiếu:", "N02012601", ""],
        ["(TỰ ĐỘNG TRA CỨU MÃ VẠCH & CẬP NHẬT TỒN KHO)", "", "", "", "", "", "Ngày lập:", "2026-01-02", ""],
        ["Họ và tên người giao:", "", "Lê Hiền Lương", "", "", "Mã kho nhập:", "", "BDH", ""],
        ["Theo hóa đơn / Đề nghị:", "", "Nhập vật tư tiêu hao & phụ tùng cơ giới đợt 1", "", "", "Mã hạng mục:", "", "HM002", ""],
        ["Nhà cung cấp / Đơn vị:", "", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "", "", "Tên hạng mục:", "", "=IFERROR(VLOOKUP(H7,'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\")", ""],
        ["Nhập tại kho:", "", "KHO BAN ĐIỀU HÀNH (BĐH) - TRƯỜNG SƠN 2", "", "", "Hướng dẫn:", "", "Chọn/Quét mã tại cột B (B11:B18)", ""],
        ["STT", "Mã vật tư\n(Quét Barcode)", "Tên hàng hóa, quy cách\n(Tự động VLOOKUP)", "ĐVT\n(Tự động)", "SL theo\nchứng từ", "SL thực\nnhập", "Đơn giá\n(VNĐ)", "Thành tiền\n(VNĐ)", "Tồn kho\nhiện tại"],
    ]
    sample_pn_items = [
        ("binhoxi", 10, 10, 220000),
        ("vanoxi", 3, 3, 380000),
        ("ketnuoc450", 1, 1, 18500000),
        ("caosuchanmayh", 6, 6, 420000),
        ("moxo", 50, 50, 680000),
        ("l12r20", 30, 30, 6200000),
        ("", "", "", ""),
        ("", "", "", ""),
    ]
    for idx, (ma, sl_ct, sl_thuc, dg) in enumerate(sample_pn_items, start=1):
        r = idx + 10
        phieu_nhap_rows.append([
            idx,
            ma,
            f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$C$100,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))",
            f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$D$100,3,FALSE),\"\"))",
            sl_ct,
            sl_thuc,
            dg,
            f"=IF(F{r}=\"\",0,F{r}*G{r})",
            f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0))",
        ])
    phieu_nhap_rows.extend([
        ["TỔNG CỘNG PHIẾU NHẬP", "", "=COUNTA(B11:B18)&\" mặt hàng\"", "", "=SUM(E11:E18)", "=SUM(F11:F18)", "", "=SUM(H11:H18)", ""],
        ["", "", "", "", "", "", "", "", ""],
        ["Người lập phiếu", "", "Người giao hàng", "", "Thủ kho BĐH", "", "Kế toán trưởng", "", "Giám đốc BĐH"],
        ["(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)"],
    ])

    # Refined 06_PHIEU_XUAT_KHO (Clean aligned 9-col layout A..I)
    phieu_xuat_rows = [
        ["CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN", "", "", "", "", "", "Mẫu số: 02-VT", "", ""],
        ["Số 83A, phố Lý Thường Kiệt, P. Trần Hưng Đạo, Q. Hoàn Kiếm, TP. Hà Nội", "", "", "", "", "", "(Ban hành theo TT 200/2014/TT-BTC)", "", ""],
        ["", "", "", "", "", "", "", "", ""],
        ["PHIẾU XUẤT KHO", "", "", "", "", "", "Số phiếu:", "X01012602", ""],
        ["(TỰ ĐỘNG KIỂM SOÁT TỒN KHO KHI QUÉT BARCODE)", "", "", "", "", "", "Ngày lập:", "2026-01-01", ""],
        ["Họ và tên người nhận:", "", "Nguyễn Ngọc Thảo", "", "", "Mã đối tượng/Máy:", "", "TK01", ""],
        ["Đơn vị / Tổ đội nhận:", "", "Thủ kho dầu Zone4 - Phila", "", "", "Mã hạng mục:", "", "HM002", ""],
        ["Lý do xuất kho:", "", "Xuất vật tư bảo dưỡng máy phát điện & lán trại", "", "", "Tên hạng mục:", "", "=IFERROR(VLOOKUP(H7,'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\")", ""],
        ["Xuất tại kho:", "", "KHO BAN ĐIỀU HÀNH (BĐH) - TRƯỜNG SƠN 2", "", "", "Kiểm soát tồn:", "", "=IF(COUNTIF(I11:I18,\"*VƯỢT TỒN*\")>0,\"❌ CẢNH BÁO VƯỢT TỒN!\",\"✅ ĐỦ TỒN XUẤT\")", ""],
        ["STT", "Mã vật tư\n(Quét Barcode)", "Tên hàng hóa, quy cách\n(Tự động VLOOKUP)", "ĐVT\n(Tự động)", "SL theo\nyêu cầu", "SL thực\nxuất", "Đơn giá\n(VNĐ)", "Thành tiền\n(VNĐ)", "Kiểm tra Tồn kho\nHiện tại"],
    ]
    sample_px_items = [
        ("4t", 3, 3, 115000),
        ("loc1714", 2, 2, 280000),
        ("loc2006", 2, 2, 310000),
        ("ocam32", 3, 3, 85000),
        ("phichcam", 3, 3, 35000),
        ("daydien2x25", 100, 100, 18500),
        ("bomquaytay", 1, 1, 450000),
        ("", "", "", ""),
    ]
    for idx, (ma, sl_yc, sl_xuat, dg) in enumerate(sample_px_items, start=1):
        r = idx + 10
        phieu_xuat_rows.append([
            idx,
            ma,
            f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$C$100,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))",
            f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$D$100,3,FALSE),\"\"))",
            sl_yc,
            sl_xuat,
            dg,
            f"=IF(F{r}=\"\",0,F{r}*G{r})",
            f"=IF(B{r}=\"\",\"\",IF(F{r}>IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0),\"❌ VƯỢT TỒN (Tồn: \"&IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0)&\")\",\"✅ Tồn: \"&IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0)))",
        ])
    phieu_xuat_rows.extend([
        ["TỔNG CỘNG PHIẾU XUẤT", "", "=COUNTA(B11:B18)&\" mặt hàng\"", "", "=SUM(E11:E18)", "=SUM(F11:F18)", "", "=SUM(H11:H18)", ""],
        ["", "", "", "", "", "", "", "", ""],
        ["Người lập phiếu", "", "Người nhận hàng", "", "Thủ kho BĐH", "", "Kế toán trưởng", "", "Giám đốc BĐH"],
        ["(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)"],
    ])

    print("2. Updating cell data for aligned merges...")
    execute_batch(SPREADSHEET_ID, [
        {"op": "write", "range": "'01_MENU_DASHBOARD'!A1", "data": menu_rows},
        {"op": "write", "range": "'02_DANH_MUC_CHUNG'!A3:J3", "data": [["I. DANH MỤC 12 HẠNG MỤC", "", "", "II. DANH MỤC NHÀ CUNG CẤP & TỔ ĐỘI", "", "", "", "III. DANH MỤC CÁN BỘ & MÁY THI CÔNG", "", ""]]},
        {"op": "write", "range": "'05_PHIEU_NHAP_KHO'!A1", "data": phieu_nhap_rows},
        {"op": "write", "range": "'06_PHIEU_XUAT_KHO'!A1", "data": phieu_xuat_rows},
    ])

    print("3. Building comprehensive raw-batch formatting & layout request...")
    reqs = []

    # Unmerge top areas first so re-running is idempotent
    for s_name, sid in sheet_ids.items():
        reqs.append(req_unmerge(sid, 0, 26, 0, 18))

    num_int = {"type": "NUMBER", "pattern": "#,##0"}
    num_dec = {"type": "NUMBER", "pattern": "#,##0.0"}

    # ==========================================================================
    # 1. FORMAT 01_MENU_DASHBOARD
    # ==========================================================================
    s_menu = sheet_ids["01_MENU_DASHBOARD"]
    reqs.append(req_tab_color(s_menu, "#1E3A8A"))
    menu_widths = [55, 120, 215, 90, 115, 115, 115, 115, 200, 215]
    for c_idx, w in enumerate(menu_widths):
        reqs.append(req_col_width(s_menu, c_idx, c_idx + 1, w))
    reqs.extend([
        req_row_height(s_menu, 0, 1, 40),
        req_row_height(s_menu, 1, 2, 26),
        req_row_height(s_menu, 3, 4, 32),
        req_row_height(s_menu, 4, 7, 28),
        req_row_height(s_menu, 8, 9, 34),
        req_row_height(s_menu, 9, 10, 34),
        req_row_height(s_menu, 10, 22, 26),
        req_row_height(s_menu, 22, 23, 32),
        # Merges
        req_merge(s_menu, 0, 1, 0, 10),
        req_merge(s_menu, 1, 2, 0, 10),
        req_merge(s_menu, 3, 4, 0, 2),
        req_merge(s_menu, 4, 5, 0, 2),
        req_merge(s_menu, 5, 6, 0, 2),
        req_merge(s_menu, 6, 7, 0, 2),
        req_merge(s_menu, 3, 4, 4, 6),
        req_merge(s_menu, 4, 5, 4, 6),
        req_merge(s_menu, 5, 6, 4, 6),
        req_merge(s_menu, 6, 7, 4, 6),
        req_merge(s_menu, 8, 9, 0, 10),
        req_merge(s_menu, 22, 23, 0, 3),
        # Styles
        req_style(s_menu, 0, 1, 0, 10, bg="#0F172A", fg="#38BDF8", bold=True, font_size=14, h_align="CENTER"),
        req_style(s_menu, 1, 2, 0, 10, bg="#1E293B", fg="#E2E8F0", bold=True, font_size=10, h_align="CENTER"),
        # KPI Cards Headers
        req_style(s_menu, 3, 4, 0, 3, bg="#1E3A8A", fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_menu, 3, 4, 4, 7, bg="#0F766E", fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_menu, 3, 4, 8, 10, bg="#312E81", fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
        # KPI Cards Bodies
        req_style(s_menu, 4, 7, 0, 2, bg="#F8FAFC", fg="#0F172A", bold=True, h_align="LEFT"),
        req_style(s_menu, 4, 7, 2, 3, bg="#EFF6FF", fg="#1D4ED8", bold=True, font_size=11, h_align="RIGHT", num_fmt=num_int),
        req_style(s_menu, 4, 7, 4, 6, bg="#F8FAFC", fg="#0F172A", bold=True, h_align="LEFT"),
        req_style(s_menu, 4, 7, 6, 7, bg="#F0FDFA", fg="#0F766E", bold=True, font_size=11, h_align="RIGHT", num_fmt=num_int),
        req_style(s_menu, 4, 7, 8, 9, bg="#F8FAFC", fg="#0F172A", bold=True, h_align="LEFT"),
        req_style(s_menu, 4, 7, 9, 10, bg="#DCFCE7", fg="#166534", bold=True, font_size=10, h_align="CENTER"),
        req_borders(s_menu, 3, 7, 0, 3, "#1E3A8A"),
        req_borders(s_menu, 3, 7, 4, 7, "#0F766E"),
        req_borders(s_menu, 3, 7, 8, 10, "#312E81"),
        # Section Banner & Table Header
        req_style(s_menu, 8, 9, 0, 10, bg="#0F172A", fg="#F8FAFC", bold=True, font_size=11, h_align="CENTER"),
        req_style(s_menu, 9, 10, 0, 10, bg="#1E3A8A", fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
        # Table Body
        req_style(s_menu, 10, 22, 0, 2, bg="#FFFFFF", fg="#0F172A", h_align="CENTER"),
        req_style(s_menu, 10, 22, 2, 3, bg="#FFFFFF", fg="#0F172A", bold=True, h_align="LEFT"),
        req_style(s_menu, 10, 22, 3, 9, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_int),
        req_style(s_menu, 10, 22, 7, 8, bg="#EFF6FF", fg="#1E40AF", bold=True, h_align="RIGHT", num_fmt=num_int),
        req_style(s_menu, 10, 22, 9, 10, bg="#FFFFFF", fg="#0F172A", bold=True, h_align="CENTER"),
        # Total Row
        req_style(s_menu, 22, 23, 0, 3, bg="#FEF3C7", fg="#111827", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_menu, 22, 23, 3, 9, bg="#FEF3C7", fg="#B45309", bold=True, font_size=11, h_align="RIGHT", num_fmt=num_int),
        req_style(s_menu, 22, 23, 9, 10, bg="#DCFCE7", fg="#166534", bold=True, font_size=10, h_align="CENTER"),
        req_borders(s_menu, 9, 23, 0, 10, "#94A3B8", double_bottom=True),
    ])

    # ==========================================================================
    # 2. FORMAT 02_DANH_MUC_CHUNG
    # ==========================================================================
    s_dmc = sheet_ids["02_DANH_MUC_CHUNG"]
    reqs.append(req_tab_color(s_dmc, "#475569"))
    dmc_widths = [110, 210, 25, 110, 310, 190, 25, 105, 175, 175]
    for c_idx, w in enumerate(dmc_widths):
        reqs.append(req_col_width(s_dmc, c_idx, c_idx + 1, w))
    reqs.extend([
        req_row_height(s_dmc, 0, 1, 38),
        req_row_height(s_dmc, 1, 2, 26),
        req_row_height(s_dmc, 2, 4, 30),
        req_row_height(s_dmc, 4, 16, 26),
        req_merge(s_dmc, 0, 1, 0, 10),
        req_merge(s_dmc, 1, 2, 0, 10),
        req_merge(s_dmc, 2, 3, 0, 2),
        req_merge(s_dmc, 2, 3, 3, 6),
        req_merge(s_dmc, 2, 3, 7, 10),
        req_style(s_dmc, 0, 1, 0, 10, bg="#0F172A", fg="#38BDF8", bold=True, font_size=13, h_align="CENTER"),
        req_style(s_dmc, 1, 2, 0, 10, bg="#1E293B", fg="#E2E8F0", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_dmc, 2, 3, 0, 2, bg="#1E3A8A", fg="#FFFFFF", bold=True, h_align="CENTER"),
        req_style(s_menu if False else s_dmc, 2, 3, 3, 6, bg="#0F766E", fg="#FFFFFF", bold=True, h_align="CENTER"),
        req_style(s_dmc, 2, 3, 7, 10, bg="#312E81", fg="#FFFFFF", bold=True, h_align="CENTER"),
        req_style(s_dmc, 3, 4, 0, 2, bg="#DBEAFE", fg="#1E3A8A", bold=True, h_align="CENTER"),
        req_style(s_dmc, 3, 4, 3, 6, bg="#CCFBF1", fg="#0F766E", bold=True, h_align="CENTER"),
        req_style(s_dmc, 3, 4, 7, 10, bg="#E0E7FF", fg="#312E81", bold=True, h_align="CENTER"),
        req_style(s_dmc, 4, 16, 0, 1, bg="#FFFFFF", fg="#1E3A8A", bold=True, h_align="CENTER"),
        req_style(s_dmc, 4, 16, 1, 2, bg="#FFFFFF", fg="#0F172A", h_align="LEFT"),
        req_style(s_dmc, 4, 16, 3, 4, bg="#FFFFFF", fg="#0F766E", bold=True, h_align="CENTER"),
        req_style(s_dmc, 4, 16, 4, 6, bg="#FFFFFF", fg="#0F172A", h_align="LEFT"),
        req_style(s_dmc, 4, 16, 7, 8, bg="#FFFFFF", fg="#312E81", bold=True, h_align="CENTER"),
        req_style(s_dmc, 4, 16, 8, 10, bg="#FFFFFF", fg="#0F172A", h_align="LEFT"),
        req_borders(s_dmc, 2, 16, 0, 2, "#94A3B8"),
        req_borders(s_dmc, 2, 16, 3, 6, "#94A3B8"),
        req_borders(s_dmc, 2, 16, 7, 10, "#94A3B8"),
    ])

    # ==========================================================================
    # 3. FORMAT 03_DANH_MUC_VT
    # ==========================================================================
    s_dmvt = sheet_ids["03_DANH_MUC_VT"]
    reqs.append(req_tab_color(s_dmvt, "#059669"))
    dmvt_widths = [55, 145, 310, 75, 105, 180, 100, 105, 105, 115, 105, 115, 120, 130, 175]
    for c_idx, w in enumerate(dmvt_widths):
        reqs.append(req_col_width(s_dmvt, c_idx, c_idx + 1, w))
    reqs.extend([
        req_row_height(s_dmvt, 0, 1, 38),
        req_row_height(s_dmvt, 1, 2, 34),
        req_row_height(s_dmvt, 2, 3, 30),
        req_row_height(s_dmvt, 3, 4, 36),
        req_row_height(s_dmvt, 4, 35, 26),
        req_merge(s_dmvt, 0, 1, 0, 15),
        req_merge(s_dmvt, 1, 2, 0, 2),
        req_style(s_dmvt, 0, 1, 0, 15, bg="#0F172A", fg="#38BDF8", bold=True, font_size=13, h_align="CENTER"),
        req_style(s_dmvt, 1, 2, 0, 15, bg="#FEF08A", fg="#111827", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_dmvt, 1, 2, 2, 3, bg="#FFFFFF", fg="#B45309", bold=True, font_size=12, h_align="CENTER"),
        req_style(s_dmvt, 2, 3, 0, 6, bg="#DCFCE7", fg="#065F46", bold=True, h_align="CENTER"),
        req_style(s_dmvt, 2, 3, 6, 11, bg="#DCFCE7", fg="#065F46", bold=True, h_align="RIGHT", num_fmt=num_int),
        req_style(s_dmvt, 2, 3, 11, 15, bg="#DCFCE7", fg="#B91C1C", bold=True, h_align="CENTER"),
        req_style(s_dmvt, 3, 4, 0, 15, bg="#1E3A8A", fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
        # Columns alignment & number formatting
        req_style(s_dmvt, 4, 35, 0, 1, bg="#FFFFFF", fg="#475569", h_align="CENTER"),
        req_style(s_dmvt, 4, 35, 1, 2, bg="#F8FAFC", fg="#0F172A", bold=True, h_align="CENTER"),
        req_style(s_dmvt, 4, 35, 2, 3, bg="#FFFFFF", fg="#0F172A", h_align="LEFT"),
        req_style(s_dmvt, 4, 35, 3, 5, bg="#FFFFFF", fg="#0F172A", h_align="CENTER"),
        req_style(s_dmvt, 4, 35, 5, 6, bg="#FFFFFF", fg="#334155", h_align="LEFT"),
        req_style(s_dmvt, 4, 35, 6, 9, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_int),
        req_style(s_dmvt, 4, 35, 9, 10, bg="#EFF6FF", fg="#1D4ED8", bold=True, h_align="RIGHT", num_fmt=num_int),
        req_style(s_dmvt, 4, 35, 10, 11, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_int),
        req_style(s_dmvt, 4, 35, 11, 13, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_dec),
        req_style(s_dmvt, 4, 35, 13, 14, bg="#FFFFFF", fg="#0F172A", bold=True, h_align="CENTER"),
        req_style(s_dmvt, 4, 35, 14, 15, bg="#FFFFFF", fg="#475569", h_align="LEFT"),
        req_borders(s_dmvt, 1, 34, 0, 15, "#94A3B8"),
        req_dropdown_range(s_dmvt, 4, 100, 4, 5, "'02_DANH_MUC_CHUNG'!$A$5:$A$16", strict=False),
    ])

    # ==========================================================================
    # 4. FORMAT 04_NHAT_KY_NHAP_XUAT
    # ==========================================================================
    s_nk = sheet_ids["04_NHAT_KY_NHAP_XUAT"]
    reqs.append(req_tab_color(s_nk, "#0F766E"))
    nk_widths = [55, 115, 100, 105, 75, 150, 95, 250, 230, 105, 175, 140, 290, 75, 95, 115, 135, 115]
    for c_idx, w in enumerate(nk_widths):
        reqs.append(req_col_width(s_nk, c_idx, c_idx + 1, w))
    reqs.extend([
        req_row_height(s_nk, 0, 1, 38),
        req_row_height(s_nk, 1, 2, 30),
        req_row_height(s_nk, 2, 3, 36),
        req_row_height(s_nk, 3, 35, 26),
        req_merge(s_nk, 0, 1, 0, 18),
        req_merge(s_nk, 1, 2, 0, 14),
        req_style(s_nk, 0, 1, 0, 18, bg="#0F172A", fg="#38BDF8", bold=True, font_size=13, h_align="CENTER"),
        req_style(s_nk, 1, 2, 0, 14, bg="#FEF08A", fg="#111827", bold=True, h_align="LEFT"),
        req_style(s_nk, 1, 2, 14, 18, bg="#DCFCE7", fg="#065F46", bold=True, h_align="RIGHT", num_fmt=num_int),
        req_style(s_nk, 2, 3, 0, 18, bg="#0F766E", fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_nk, 3, 35, 0, 5, bg="#FFFFFF", fg="#0F172A", h_align="CENTER"),
        req_style(s_nk, 3, 35, 5, 6, bg="#FFFFFF", fg="#0F172A", h_align="LEFT"),
        req_style(s_nk, 3, 35, 6, 7, bg="#FFFFFF", fg="#0F172A", h_align="CENTER"),
        req_style(s_nk, 3, 35, 7, 9, bg="#FFFFFF", fg="#0F172A", h_align="LEFT"),
        req_style(s_nk, 3, 35, 9, 10, bg="#F8FAFC", fg="#0F172A", h_align="CENTER"),
        req_style(s_nk, 3, 35, 10, 11, bg="#F8FAFC", fg="#0F172A", h_align="LEFT"),
        req_style(s_nk, 3, 35, 11, 12, bg="#FEF9C3", fg="#B45309", bold=True, h_align="CENTER"),
        req_style(s_nk, 3, 35, 12, 13, bg="#F8FAFC", fg="#0F172A", h_align="LEFT"),
        req_style(s_nk, 3, 35, 13, 14, bg="#F8FAFC", fg="#0F172A", h_align="CENTER"),
        req_style(s_nk, 3, 35, 14, 18, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_int),
        req_borders(s_nk, 2, 33, 0, 18, "#94A3B8"),
        req_dropdown_range(s_nk, 3, 100, 11, 12, "'03_DANH_MUC_VT'!$B$5:$B$100", strict=False),
    ])

    # ==========================================================================
    # 5 & 6. FORMAT 05_PHIEU_NHAP_KHO & 06_PHIEU_XUAT_KHO (CHUẨN BIỂU MẪU 01-VT & 02-VT)
    # ==========================================================================
    voucher_configs = [
        ("05_PHIEU_NHAP_KHO", "#15803D", "#065F46", "#ECFDF5"),
        ("06_PHIEU_XUAT_KHO", "#C2410C", "#9A3412", "#FFF7ED"),
    ]
    v_widths = [55, 140, 310, 75, 95, 95, 120, 135, 165]

    for v_name, tab_col, head_col, accent_bg in voucher_configs:
        sid = sheet_ids[v_name]
        reqs.append(req_tab_color(sid, tab_col))
        for c_idx, w in enumerate(v_widths):
            reqs.append(req_col_width(sid, c_idx, c_idx + 1, w))
        reqs.extend([
            req_row_height(sid, 0, 2, 24),
            req_row_height(sid, 2, 3, 14),
            req_row_height(sid, 3, 4, 34),
            req_row_height(sid, 4, 5, 24),
            req_row_height(sid, 5, 9, 26),
            req_row_height(sid, 9, 10, 38),
            req_row_height(sid, 10, 18, 28),
            req_row_height(sid, 18, 19, 32),
            req_row_height(sid, 20, 22, 24),
            # Form Merges
            req_merge(sid, 0, 1, 0, 6),
            req_merge(sid, 0, 1, 6, 9),
            req_merge(sid, 1, 2, 0, 6),
            req_merge(sid, 1, 2, 6, 9),
            req_merge(sid, 3, 4, 0, 6),
            req_merge(sid, 4, 5, 0, 6),
            req_merge(sid, 3, 4, 7, 9),
            req_merge(sid, 4, 5, 7, 9),
            # Info block merges (Rows 6..9 -> index 5..9)
            req_merge(sid, 5, 6, 0, 2), req_merge(sid, 5, 6, 2, 5), req_merge(sid, 5, 6, 5, 7), req_merge(sid, 5, 6, 7, 9),
            req_merge(sid, 6, 7, 0, 2), req_merge(sid, 6, 7, 2, 5), req_merge(sid, 6, 7, 5, 7), req_merge(sid, 6, 7, 7, 9),
            req_merge(sid, 7, 8, 0, 2), req_merge(sid, 7, 8, 2, 5), req_merge(sid, 7, 8, 5, 7), req_merge(sid, 7, 8, 7, 9),
            req_merge(sid, 8, 9, 0, 2), req_merge(sid, 8, 9, 2, 5), req_merge(sid, 8, 9, 5, 7), req_merge(sid, 8, 9, 7, 9),
            # Total row merges
            req_merge(sid, 18, 19, 0, 2),
            req_merge(sid, 18, 19, 2, 4),
            # Signature merges
            req_merge(sid, 20, 21, 0, 2), req_merge(sid, 20, 21, 2, 4), req_merge(sid, 20, 21, 4, 6), req_merge(sid, 20, 21, 6, 8),
            req_merge(sid, 21, 22, 0, 2), req_merge(sid, 21, 22, 2, 4), req_merge(sid, 21, 22, 4, 6), req_merge(sid, 21, 22, 6, 8),
            # Form Top Header Styles
            req_style(sid, 0, 1, 0, 6, bg="#FFFFFF", fg="#0F172A", bold=True, font_size=11, h_align="LEFT"),
            req_style(sid, 0, 1, 6, 9, bg="#FFFFFF", fg="#0F172A", bold=True, font_size=10, h_align="CENTER"),
            req_style(sid, 1, 2, 0, 6, bg="#FFFFFF", fg="#475569", italic=True, font_size=9, h_align="LEFT"),
            req_style(sid, 1, 2, 6, 9, bg="#FFFFFF", fg="#475569", italic=True, font_size=9, h_align="CENTER"),
            # Main Title Banner
            req_style(sid, 3, 4, 0, 6, bg=head_col, fg="#FFFFFF", bold=True, font_size=15, h_align="CENTER"),
            req_style(sid, 4, 5, 0, 6, bg=head_col, fg="#E2E8F0", bold=True, font_size=9, h_align="CENTER"),
            req_style(sid, 3, 5, 6, 7, bg="#F8FAFC", fg="#0F172A", bold=True, h_align="RIGHT"),
            req_style(sid, 3, 5, 7, 9, bg="#FEF9C3", fg="#B45309", bold=True, font_size=11, h_align="CENTER"),
            req_borders(sid, 3, 5, 0, 9, head_col),
            # Info block styles
            req_style(sid, 5, 9, 0, 2, bg="#F8FAFC", fg="#334155", bold=True, h_align="LEFT"),
            req_style(sid, 5, 9, 2, 5, bg="#FFFFFF", fg="#0F172A", bold=True, h_align="LEFT"),
            req_style(sid, 5, 9, 5, 7, bg="#F8FAFC", fg="#334155", bold=True, h_align="LEFT"),
            req_style(sid, 5, 9, 7, 9, bg=accent_bg, fg="#0F172A", bold=True, h_align="CENTER"),
            req_borders(sid, 5, 9, 0, 9, "#CBD5E1"),
            # Table Header Row 10
            req_style(sid, 9, 10, 0, 9, bg=head_col, fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
            # Table Line Items (Rows 11..18)
            req_style(sid, 10, 18, 0, 1, bg="#FFFFFF", fg="#475569", h_align="CENTER"),
            req_style(sid, 10, 18, 1, 2, bg="#FEF9C3", fg="#B45309", bold=True, h_align="CENTER"),
            req_style(sid, 10, 18, 2, 3, bg="#F8FAFC", fg="#0F172A", h_align="LEFT"),
            req_style(sid, 10, 18, 3, 4, bg="#F8FAFC", fg="#0F172A", h_align="CENTER"),
            req_style(sid, 10, 18, 4, 8, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_int),
            req_style(sid, 10, 18, 5, 6, bg=accent_bg, fg="#0F172A", bold=True, h_align="RIGHT", num_fmt=num_int),
            req_style(sid, 10, 18, 8, 9, bg="#F8FAFC", fg="#0F172A", bold=True, h_align="CENTER"),
            # Total Row 19
            req_style(sid, 18, 19, 0, 4, bg="#FEF3C7", fg="#111827", bold=True, h_align="CENTER"),
            req_style(sid, 18, 19, 4, 8, bg="#FEF3C7", fg="#B45309", bold=True, font_size=11, h_align="RIGHT", num_fmt=num_int),
            req_style(sid, 18, 19, 8, 9, bg="#FEF3C7", fg="#111827", bold=True, h_align="CENTER"),
            req_borders(sid, 9, 19, 0, 9, "#64748B", double_bottom=True),
            # Signatures
            req_style(sid, 20, 21, 0, 9, bg="#FFFFFF", fg="#0F172A", bold=True, h_align="CENTER"),
            req_style(sid, 21, 22, 0, 9, bg="#FFFFFF", fg="#64748B", italic=True, font_size=9, h_align="CENTER"),
            # Dropdown on Barcode column B11:B18 & Category H7
            req_dropdown_range(sid, 10, 18, 1, 2, "'03_DANH_MUC_VT'!$B$5:$B$100", strict=False),
            req_dropdown_range(sid, 6, 7, 7, 9, "'02_DANH_MUC_CHUNG'!$A$5:$A$16", strict=False),
        ])

    # ==========================================================================
    # 7. FORMAT 07_BAO_CAO_NXT_DONG
    # ==========================================================================
    s_nxt = sheet_ids["07_BAO_CAO_NXT_DONG"]
    reqs.append(req_tab_color(s_nxt, "#2563EB"))
    nxt_widths = [55, 140, 310, 75, 105, 110, 110, 115, 115, 120, 125, 180, 170]
    for c_idx, w in enumerate(nxt_widths):
        reqs.append(req_col_width(s_nxt, c_idx, c_idx + 1, w))
    reqs.extend([
        req_row_height(s_nxt, 0, 1, 38),
        req_row_height(s_nxt, 1, 2, 26),
        req_row_height(s_nxt, 3, 4, 32),
        req_row_height(s_nxt, 5, 6, 30),
        req_row_height(s_nxt, 6, 7, 36),
        req_row_height(s_nxt, 7, 37, 26),
        req_merge(s_nxt, 0, 1, 0, 13),
        req_merge(s_nxt, 1, 2, 0, 13),
        req_merge(s_nxt, 3, 4, 5, 7),
        req_merge(s_nxt, 3, 4, 8, 10),
        req_style(s_nxt, 0, 1, 0, 13, bg="#0F172A", fg="#38BDF8", bold=True, font_size=13, h_align="CENTER"),
        req_style(s_nxt, 1, 2, 0, 13, bg="#1E293B", fg="#E2E8F0", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_nxt, 3, 4, 0, 10, bg="#FEF08A", fg="#111827", bold=True, h_align="CENTER"),
        req_style(s_nxt, 3, 4, 1, 2, bg="#FFFFFF", fg="#B45309", bold=True, h_align="CENTER"),
        req_style(s_nxt, 3, 4, 3, 4, bg="#FFFFFF", fg="#B45309", bold=True, h_align="CENTER"),
        req_borders(s_nxt, 3, 4, 0, 10, "#CA8A04"),
        req_style(s_nxt, 5, 6, 0, 4, bg="#DCFCE7", fg="#065F46", bold=True, h_align="CENTER"),
        req_style(s_nxt, 5, 6, 4, 8, bg="#DCFCE7", fg="#065F46", bold=True, h_align="RIGHT", num_fmt=num_int),
        req_style(s_nxt, 5, 6, 8, 13, bg="#DCFCE7", fg="#B91C1C", bold=True, h_align="CENTER"),
        req_style(s_nxt, 6, 7, 0, 13, bg="#1E3A8A", fg="#FFFFFF", bold=True, font_size=10, h_align="CENTER"),
        req_style(s_nxt, 7, 37, 0, 1, bg="#FFFFFF", fg="#475569", h_align="CENTER"),
        req_style(s_nxt, 7, 37, 1, 2, bg="#F8FAFC", fg="#0F172A", bold=True, h_align="CENTER"),
        req_style(s_nxt, 7, 37, 2, 3, bg="#FFFFFF", fg="#0F172A", h_align="LEFT"),
        req_style(s_nxt, 7, 37, 3, 4, bg="#FFFFFF", fg="#0F172A", h_align="CENTER"),
        req_style(s_nxt, 7, 37, 4, 7, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_int),
        req_style(s_nxt, 7, 37, 7, 8, bg="#EFF6FF", fg="#1D4ED8", bold=True, h_align="RIGHT", num_fmt=num_int),
        req_style(s_nxt, 7, 37, 8, 10, bg="#FFFFFF", fg="#0F172A", h_align="RIGHT", num_fmt=num_dec),
        req_style(s_nxt, 7, 37, 10, 11, bg="#FFFFFF", fg="#0F172A", bold=True, h_align="CENTER"),
        req_style(s_nxt, 7, 37, 11, 13, bg="#FFFFFF", fg="#334155", h_align="LEFT"),
        req_borders(s_nxt, 5, 37, 0, 13, "#94A3B8"),
    ])

    print(f"4. Executing {len(reqs)} raw-batch layout & formatting requests...")
    execute_raw_batch(SPREADSHEET_ID, reqs)
    print("SUCCESS! All 7 sheets professionally aligned and formatted.")


if __name__ == "__main__":
    optimize_warehouse_file()
