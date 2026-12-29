import os
import re
import json
import glob
import shutil
import tempfile
import subprocess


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
        timeout=90,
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


def build_warehouse_spreadsheet(existing_id="1zHRzUrwouFL1L4IaWlrK257bgXhpLFSUR7VsJkgn5Os"):
    title = "PHẦN MỀM QUẢN LÝ KHO VẬT TƯ - BĐH TRƯỜNG SƠN 2 (TỰ ĐỘNG HÓA)"
    spreadsheet_id = existing_id
    if not spreadsheet_id:
        print(f"1. Creating spreadsheet: {title}")
        create_out = run_gsheets(["mutate", "create", "--title", title], expect_json=True)
        if isinstance(create_out, dict):
            spreadsheet_id = create_out.get("spreadsheetId") or create_out.get("id")
        if not spreadsheet_id:
            lst = run_gsheets(["readonly", "list", title], expect_json=True)
            spreadsheet_id = lst[0]["id"]

    print(f"   -> Using Spreadsheet ID: {spreadsheet_id}")
    run_gsheets(["mutate", "change-settings", spreadsheet_id, "--locale", "en_US", "--timezone", "Asia/Saigon"])

    # Define 7 tabs
    tab_names = [
        "01_MENU_DASHBOARD",
        "02_DANH_MUC_CHUNG",
        "03_DANH_MUC_VT",
        "04_NHAT_KY_NHAP_XUAT",
        "05_PHIEU_NHAP_KHO",
        "06_PHIEU_XUAT_KHO",
        "07_BAO_CAO_NXT_DONG",
    ]

    info = run_gsheets(["readonly", "info", spreadsheet_id], expect_json=True)
    existing_titles = {s.get("properties", {}).get("title"): s.get("properties", {}).get("sheetId", 0) for s in info.get("sheets", [])}

    if tab_names[0] not in existing_titles and 0 in existing_titles.values():
        run_gsheets(
            ["mutate", "rename-sheet", spreadsheet_id, "--sheet-id", "0", "--title", tab_names[0]]
        )
    for t in tab_names[1:]:
        if t not in existing_titles:
            run_gsheets(["mutate", "add-sheet", spreadsheet_id, "--title", t])

    # Get sheet IDs map
    info = run_gsheets(["readonly", "info", spreadsheet_id], expect_json=True)
    sheet_ids = {}
    for s in info.get("sheets", []):
        props = s.get("properties", {})
        sheet_ids[props["title"]] = props.get("sheetId", 0)
    print("   -> Sheet IDs:", sheet_ids)

    # ==========================================================================
    # SHEET 2: 02_DANH_MUC_CHUNG
    # ==========================================================================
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

    ncc_todoi = [
        ("NCC001", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "Nhà cung cấp vật tư cơ giới"),
        ("NCC002", "Phòng Vật tư - Công ty Phú Xuân", "Cấp điều chuyển nội bộ"),
        ("NCC003", "Thủ kho dầu Zone4 - Phila", "Tổ đội nhận vật tư"),
        ("NCC004", "Thủ kho dầu Zone1 - Phila", "Tổ đội nhận vật tư"),
        ("NCC005", "Đường dây 500KV", "Mũi thi công điện"),
        ("NCC006", "Đội mương, cống (Mũi Động Trìm)", "Đội thi công hạ tầng"),
        ("NCC007", "Tổ sửa chữa cơ giới BĐH", "Tổ bảo dưỡng - sửa chữa"),
        ("NCC008", "Lái xe C538", "Vận tải công trường"),
        ("NCC009", "Lái máy ủi D26", "Tổ máy thi công nền"),
        ("NCC010", "Lái xe Howo C94", "Vận tải tự đổ 380HP"),
        ("NCC011", "CN Trạm biến áp 500KVA", "Vận hành trạm điện"),
        ("NCC012", "Mỏ đá & Trạm nghiền 350T", "Sản xuất vật liệu"),
    ]

    nv_may = [
        ("C538", "Lê Quang Lực", "Lái xe C538"),
        ("D26", "Trần Văn Trọng", "Lái máy ủi D65/D26"),
        ("C94", "Mạc Thanh Tú", "Lái xe Howo C94"),
        ("C501", "Dương Hữu Tài", "Lái xe C501"),
        ("C228", "Nguyễn Thanh Thế", "Lái xe C228"),
        ("C205", "Lê Văn Kỳ", "Lái xe C205"),
        ("A233", "Nguyễn Văn Hải", "Vận hành máy đào"),
        ("C240", "Lê Khắc Điệp", "Lái xe C240"),
        ("A241", "Trần Anh Nam", "Tổ cơ giới"),
        ("B207", "Nguyễn Văn Giáp", "Tổ cơ giới"),
        ("TK01", "Lê Hiền Lương", "Thủ kho BĐH"),
        ("VT01", "Phan Nhật Lệ", "Cán bộ Vật tư"),
    ]

    dm_chung_rows = [
        ["DANH MỤC CHUNG HỆ THỐNG - HẠNG MỤC / NHÀ CUNG CẤP & TỔ ĐỘI / NHÂN VIÊN & MÁY THI CÔNG", "", "", "", "", "", "", "", "", ""],
        ["CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN ◆ KHO BAN ĐIỀU HÀNH (BĐH) - TRƯỜNG SƠN 2", "", "", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", "", "", ""],
        ["Mã Hạng mục", "Tên Hạng mục", "", "Mã NCC/Đội", "Tên Nhà cung cấp / Tổ đội", "Ghi chú", "", "Mã NV/Máy", "Họ tên / Tên máy", "Bộ phận"],
    ]
    for i in range(12):
        hm = hang_muc[i]
        nc = ncc_todoi[i]
        nv = nv_may[i]
        dm_chung_rows.append([hm[0], hm[1], "", nc[0], nc[1], nc[2], "", nv[0], nv[1], nv[2]])

    # ==========================================================================
    # SHEET 3: 03_DANH_MUC_VT (30 MÃ VẬT TƯ THỰC TẾ KHO BĐH TRƯỜNG SƠN 2)
    # ==========================================================================
    # (ma_vt, ten_vt, dvt, ma_hm, ton_dau, ton_min, tb_ngay, phan_loai)
    vt_items = [
        ("ac100x900", "Ắc 100x900 / Ắc gàu máy đào 100x900", "Cái", "HM002", 4, 2, 0.2, "Vật tư lớn"),
        ("ac90x840", "Ắc 90x840 / Ắc gàu 90x840", "Cái", "HM002", 6, 2, 0.2, "Vật tư lớn"),
        ("tuyo1/4", "Ty ô thủy lực 1/4 chịu áp cao", "Mét", "HM002", 15, 30, 2.5, "Tiêu hao nhanh"),
        ("2knc13x13l", "Khớp nối (KN14) / Co 13x13 lõm = sim", "Bộ", "HM002", 4, 10, 1.0, "Phụ tùng thủy lực"),
        ("2knc14kmsx14to", "Khớp nối (KN14) / Co 14 KMS x14 = S to", "Bộ", "HM002", 5, 10, 1.0, "Phụ tùng thủy lực"),
        ("bai", "Bai xây công trình", "Cái", "HM001", 20, 5, 0.5, "CCDC xây dựng"),
        ("buadinh1", "Búa đinh 1kg cán thép", "Cái", "HM002", 10, 3, 0.2, "Dụng cụ cầm tay"),
        ("4t", "Dầu nhớt 4T cho xe máy công trường", "Lọ", "HM012", 25, 10, 1.2, "Dầu mỡ phụ"),
        ("loc1714", "Lọc dầu SO-1714 (thay thế JX-0810) lắp máy phát điện", "Cái", "HM002", 12, 5, 0.5, "Vật tư bảo dưỡng"),
        ("loc2006", "Lọc dầu Diesel FC-2006 lắp động cơ ZL50 / Máy phát", "Cái", "HM002", 10, 5, 0.5, "Vật tư bảo dưỡng"),
        ("ocam32", "Ổ cắm điện chịu tải 32A công nghiệp", "Cái", "HM003", 15, 5, 0.4, "Vật tư điện"),
        ("phichcam", "Phích cắm điện 10A Vinakip", "Cái", "HM003", 20, 5, 0.4, "Vật tư điện"),
        ("daydien2x25", "Dây điện đôi 2Cx2.5 (Cuộn 100m)", "Mét", "HM001", 300, 100, 10.0, "Vật tư điện dự án"),
        ("bomquaytay", "Bơm dầu nhờn quay tay thùng phuy", "Bộ", "HM005", 5, 2, 0.1, "Thiết bị kho dầu"),
        ("kimhan", "Kìm hàn điện 500A chịu nhiệt", "Cái", "HM002", 8, 3, 0.3, "Vật tư hàn"),
        ("thuoc10", "Thước kéo thép 10 mét", "Cái", "HM011", 10, 3, 0.2, "Dụng cụ đo"),
        ("butxoa", "Bút xóa văn phòng (Hộp 10 cái)", "Cái", "HM010", 30, 10, 0.8, "Văn phòng phẩm"),
        ("maycatco", "Máy cắt cỏ đeo vai công trường", "Bộ", "HM001", 4, 2, 0.1, "Máy thi công nhỏ"),
        ("sonxit", "Sơn xịt đánh dấu các màu (Thùng 12 lọ)", "Lọ", "HM002", 24, 12, 1.5, "Vật tư phụ"),
        ("banhsao65", "Bánh sao máy ủi Komatsu D65 (Bộ 9 chiếc)", "Bộ", "HM002", 2, 2, 0.1, "Phụ tùng gầm máy ủi"),
        ("bulongm20x57", "Bu lông xích máy ủi M20x57 cường độ cao", "Bộ", "HM002", 20, 16, 1.0, "Phụ tùng gầm máy ủi"),
        ("goinhiph", "Gối nhíp xe Howo (Cao su gối nhíp)", "Cái", "HM002", 6, 4, 0.3, "Phụ tùng xe Howo"),
        ("noinhanhf8", "Nối nhanh khí nén thẳng Phi 8 xe Howo 380HP", "Cái", "HM002", 10, 6, 0.5, "Phụ tùng xe Howo"),
        ("noinhanhf10", "Nối nhanh khí nén thẳng Phi 10 xe Howo 380HP", "Cái", "HM002", 10, 6, 0.5, "Phụ tùng xe Howo"),
        ("binhoxi", "Bình khí Oxy công nghiệp 40L", "Bình", "HM006", 5, 8, 1.5, "Vật tư tiêu hao hàn cắt"),
        ("vanoxi", "Cụm đồng hồ van giảm áp Oxy thay mới", "Cụm", "HM002", 2, 3, 0.3, "Phụ kiện hàn hơi"),
        ("ketnuoc450", "Bộ két nước động cơ SA6D125-6E máy đào PC450-10", "Bộ", "HM002", 0, 1, 0.05, "Phụ tùng trọng yếu"),
        ("caosuchanmayh", "Cao su chân máy / Giá đỡ động cơ xe Howo 380HP", "Cái", "HM002", 2, 4, 0.4, "Phụ tùng xe Howo"),
        ("moxo", "Mỡ bò bôi trơn xô (14.5kg - 18kg/xô)", "Xô", "HM012", 10, 15, 2.0, "Dầu mỡ bôi trơn"),
        ("l12r20", "Lốp bố thép 12.00R20 xe tải nặng Howo", "Chiếc", "HM002", 12, 20, 2.5, "Lốp xe công trường"),
    ]

    dm_vt_rows = [
        [
            "DANH MỤC VẬT TƯ & THEO DÕI TỒN KHO TỰ ĐỘNG - KHO BAN ĐIỀU HÀNH (BĐH) TRƯỜNG SƠN 2",
            "", "", "", "", "", "", "", "", "", "", "", "", "", ""
        ],
        [
            "🔍 QUÉT BARCODE / TRA CỨU:",
            "",
            "loc1714",
            "Tên VT:",
            "=IF($C$2=\"\",\"Nhập mã vào C2\",IFERROR(VLOOKUP($C$2,$B$5:$O$34,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM!\"))",
            "ĐVT:",
            "=IF($C$2=\"\",\"\",IFERROR(VLOOKUP($C$2,$B$5:$O$34,3,FALSE),\"\"))",
            "Tồn hiện tại:",
            "=IF($C$2=\"\",\"\",IFERROR(VLOOKUP($C$2,$B$5:$O$34,9,FALSE),0))",
            "Tồn tối thiểu:",
            "=IF($C$2=\"\",\"\",IFERROR(VLOOKUP($C$2,$B$5:$O$34,10,FALSE),0))",
            "Trạng thái:",
            "=IF($C$2=\"\",\"\",IFERROR(VLOOKUP($C$2,$B$5:$O$34,13,FALSE),\"MÃ MỚI\"))",
            "",
            ""
        ],
        [
            "TỔNG HỢP TOÀN DANH MỤC",
            "=COUNTA(B5:B34)&\" mã VT\"",
            "",
            "",
            "",
            "Tổng cộng:",
            "=SUM(G5:G34)",
            "=SUM(H5:H34)",
            "=SUM(I5:I34)",
            "=SUM(J5:J34)",
            "=SUM(K5:K34)",
            "",
            "",
            "=COUNTIF(N5:N34,\"MUA GẤP\")+COUNTIF(N5:N34,\"HẾT HÀNG\")&\" mã cần mua\"",
            ""
        ],
        [
            "STT",
            "Mã vật tư (Barcode)",
            "Tên vật tư, quy cách",
            "ĐVT",
            "Mã Hạng mục",
            "Tên Hạng mục (Tự động)",
            "Tồn đầu kỳ",
            "Tổng Nhập (Tự động)",
            "Tổng Xuất (Tự động)",
            "Tồn hiện tại (Tự động)",
            "Tồn tối thiểu",
            "TB tiêu hao/ngày",
            "Dự kiến còn (ngày)",
            "Cảnh báo Tồn kho",
            "Phân loại / Ghi chú",
        ],
    ]

    for idx, item in enumerate(vt_items, start=1):
        r = idx + 4  # starts at row 5
        ma, ten, dvt, ma_hm, ton_dau, ton_min, tb_ngay, ghi_chu = item
        dm_vt_rows.append(
            [
                idx,
                ma,
                ten,
                dvt,
                ma_hm,
                f"=IF(E{r}=\"\",\"\",IFERROR(VLOOKUP(E{r},'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\"))",
                ton_dau,
                f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$200,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$200,B{r},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$200,\"Nhập kho\")",
                f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$200,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$200,B{r},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$200,\"Xuất kho\")",
                f"=G{r}+H{r}-I{r}",
                ton_min,
                tb_ngay,
                f"=IF(L{r}>0,ROUND(J{r}/L{r},1),\"\")",
                f"=IF(B{r}=\"\",\"\",IF(J{r}<=0,\"HẾT HÀNG\",IF(J{r}<=K{r},\"MUA GẤP\",\"AN TOÀN\")))",
                ghi_chu,
            ]
        )

    # ==========================================================================
    # SHEET 4: 04_NHAT_KY_NHAP_XUAT (SỔ NHẬT KÝ PHÁT SINH TỰ ĐỘNG TRA CỨU)
    # ==========================================================================
    # (so_ct, loai_gd, ngay, nguoi, ma_dt, ncc_doi, dien_giai, ma_vt, so_luong, don_gia)
    nhat_ky_data = [
        ("X01012601", "Xuất kho", "2026-01-01", "Lê Quang Lực", "C538", "Lái xe C538", "Nhận hộ vật tư về lán Lê Văn Minh", "bai", 5, 45000),
        ("X01012601", "Xuất kho", "2026-01-01", "Lê Quang Lực", "C538", "Lái xe C538", "Nhận hộ vật tư về lán Lê Văn Minh", "buadinh1", 1, 95000),
        ("X01012602", "Xuất kho", "2026-01-01", "Nguyễn Ngọc Thảo", "TK01", "Thủ kho dầu Zone4 - Phila", "Xuất kho vật tư phục vụ công trường", "4t", 3, 115000),
        ("X01012602", "Xuất kho", "2026-01-01", "Nguyễn Ngọc Thảo", "TK01", "Thủ kho dầu Zone4 - Phila", "Xuất lọc bảo dưỡng máy phát điện", "loc1714", 2, 280000),
        ("X01012602", "Xuất kho", "2026-01-01", "Nguyễn Ngọc Thảo", "TK01", "Thủ kho dầu Zone4 - Phila", "Xuất lọc dầu Diesel máy ZL50", "loc2006", 2, 310000),
        ("X01012602", "Xuất kho", "2026-01-01", "Nguyễn Ngọc Thảo", "TK01", "Thủ kho dầu Zone4 - Phila", "Xuất vật tư điện lán trại", "ocam32", 3, 85000),
        ("X01012602", "Xuất kho", "2026-01-01", "Nguyễn Ngọc Thảo", "TK01", "Thủ kho dầu Zone4 - Phila", "Xuất vật tư điện lán trại", "phichcam", 3, 35000),
        ("X01012602", "Xuất kho", "2026-01-01", "Nguyễn Ngọc Thảo", "TK01", "Thủ kho dầu Zone4 - Phila", "Kéo đường điện chiếu sáng", "daydien2x25", 100, 18500),
        ("X01012602", "Xuất kho", "2026-01-01", "Nguyễn Ngọc Thảo", "TK01", "Thủ kho dầu Zone4 - Phila", "Cấp bơm dầu thùng phuy", "bomquaytay", 1, 450000),
        ("N02012601", "Nhập kho", "2026-01-02", "Lê Hiền Lương", "TK01", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "Nhập vật tư tiêu hao & phụ tùng đợt 1", "binhoxi", 10, 220000),
        ("N02012601", "Nhập kho", "2026-01-02", "Lê Hiền Lương", "TK01", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "Nhập cụm van Oxy mới", "vanoxi", 3, 380000),
        ("N02012601", "Nhập kho", "2026-01-02", "Lê Hiền Lương", "TK01", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "Nhập két nước máy đào PC450-10", "ketnuoc450", 1, 18500000),
        ("N02012601", "Nhập kho", "2026-01-02", "Lê Hiền Lương", "TK01", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "Nhập cao su chân máy Howo 380HP", "caosuchanmayh", 6, 420000),
        ("N02012601", "Nhập kho", "2026-01-02", "Lê Hiền Lương", "TK01", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "Nhập mỡ bò bôi trơn máy cơ giới", "moxo", 50, 680000),
        ("N02012602", "Nhập kho", "2026-01-02", "Phan Nhật Lệ", "VT01", "Phòng Vật tư - Công ty Phú Xuân", "Nhập lốp bố thép 12.00R20 cấp cho đội xe", "l12r20", 30, 6200000),
        ("X03012603", "Xuất kho", "2026-01-03", "Lê Huỳnh Đức", "C205", "Đường dây 500KV", "Xuất dụng cụ hàn thi công", "kimhan", 2, 165000),
        ("X03012603", "Xuất kho", "2026-01-03", "Lê Huỳnh Đức", "C205", "Đường dây 500KV", "Xuất thước đo kiểm tra móng", "thuoc10", 2, 120000),
        ("X03012603", "Xuất kho", "2026-01-03", "Lê Huỳnh Đức", "C205", "Đường dây 500KV", "Xuất văn phòng phẩm ban chỉ huy", "butxoa", 10, 15000),
        ("X04012604", "Xuất kho", "2026-01-04", "Phan Anh Biên", "C501", "Đội mương, cống (Mũi Động Trìm)", "Xuất cho mũi Động Trìm phát quang", "maycatco", 1, 3200000),
        ("X04012604", "Xuất kho", "2026-01-04", "Phan Anh Biên", "C501", "Đội mương, cống (Mũi Động Trìm)", "Xuất sơn xịt đánh dấu cọc mốc", "sonxit", 6, 45000),
        ("X05012605", "Xuất kho", "2026-01-05", "Trần Văn Trọng", "D26", "Lái máy ủi D26", "Xuất thay mới bánh sao & bu lông xích D65", "banhsao65", 1, 14500000),
        ("X05012605", "Xuất kho", "2026-01-05", "Trần Văn Trọng", "D26", "Lái máy ủi D26", "Xuất bu lông bắt xích máy ủi D65", "bulongm20x57", 8, 85000),
        ("X06012606", "Xuất kho", "2026-01-06", "Mạc Thanh Tú", "C94", "Lái xe Howo C94", "Xuất sửa chữa hệ thống nhíp & hơi xe C94", "goinhiph", 2, 350000),
        ("X06012606", "Xuất kho", "2026-01-06", "Mạc Thanh Tú", "C94", "Lái xe Howo C94", "Xuất nối nhanh phi 8 sửa xe Howo", "noinhanhf8", 4, 45000),
        ("X06012606", "Xuất kho", "2026-01-06", "Mạc Thanh Tú", "C94", "Lái xe Howo C94", "Xuất nối nhanh phi 10 sửa xe Howo", "noinhanhf10", 4, 55000),
        ("X07012607", "Xuất kho", "2026-01-07", "Nguyễn Văn Hải", "A233", "Tổ sửa chữa cơ giới BĐH", "Xuất lắp két nước máy đào PC450-10", "ketnuoc450", 1, 18500000),
        ("X07012607", "Xuất kho", "2026-01-07", "Nguyễn Văn Hải", "A233", "Tổ sửa chữa cơ giới BĐH", "Xuất thay ống ty ô thủy lực & khớp nối", "tuyo1/4", 12, 145000),
        ("X07012607", "Xuất kho", "2026-01-07", "Nguyễn Văn Hải", "A233", "Tổ sửa chữa cơ giới BĐH", "Xuất khớp nối thủy lực máy đào", "2knc13x13l", 3, 210000),
        ("X08012608", "Xuất kho", "2026-01-08", "Lê Khắc Điệp", "C240", "Tổ sửa chữa cơ giới BĐH", "Xuất bình oxy hàn cắt phục hồi gàu", "binhoxi", 9, 220000),
        ("X08012608", "Xuất kho", "2026-01-08", "Lê Khắc Điệp", "C240", "Lái xe Howo C94", "Xuất thay lốp xe tải nặng Howo", "l12r20", 26, 6200000),
    ]

    nhat_ky_rows = [
        [
            "SỔ NHẬT KÝ PHÁT SINH NHẬP - XUẤT VẬT TƯ TỰ ĐỘNG - KHO BAN ĐIỀU HÀNH (BĐH) TRƯỜNG SƠN 2",
            "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""
        ],
        [
            "Hướng dẫn: Chỉ cần nhập/quét Mã hàng hóa vào cột L -> Hệ thống tự động điền Mã HM (J), Tên HM (K), Tên hàng hóa (M), ĐVT (N), Thành tiền (Q) và Tồn kho hiện tại (R)!",
            "", "", "", "", "", "", "", "", "", "", "", "", "", "=SUM(O4:O33)", "", "=SUM(Q4:Q33)", ""
        ],
        [
            "STT",
            "Số chứng từ",
            "Loại GD",
            "Ngày CT",
            "Mã kho",
            "Người giao/nhận",
            "Mã ĐT/Máy",
            "Tên NCC / Tổ đội",
            "Diễn giải",
            "Mã Hạng mục (Tự động)",
            "Tên Hạng mục (Tự động)",
            "Mã hàng hóa (Quét Barcode)",
            "Tên hàng hóa, quy cách (Tự động)",
            "ĐVT (Tự động)",
            "Số lượng",
            "Đơn giá (VNĐ)",
            "Thành tiền (VNĐ)",
            "Tồn hiện tại của Mã VT",
        ],
    ]

    for idx, log in enumerate(nhat_ky_data, start=1):
        r = idx + 3  # starts at row 4
        so_ct, loai_gd, ngay, nguoi, ma_dt, ncc, dien_giai, ma_vt, sl, don_gia = log
        nhat_ky_rows.append(
            [
                idx,
                so_ct,
                loai_gd,
                ngay,
                "BDH",
                nguoi,
                ma_dt,
                ncc,
                dien_giai,
                f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$E$100,4,FALSE),\"HM002\"))",
                f"=IF(J{r}=\"\",\"\",IFERROR(VLOOKUP(J{r},'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\"))",
                ma_vt,
                f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$C$100,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))",
                f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$D$100,3,FALSE),\"\"))",
                sl,
                don_gia,
                f"=IF(O{r}=\"\",0,O{r}*P{r})",
                f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0))",
            ]
        )

    # ==========================================================================
    # SHEET 5: 05_PHIEU_NHAP_KHO (BIỂU MẪU 01-VT TỰ ĐỘNG TRA CỨU BARCODE)
    # ==========================================================================
    phieu_nhap_rows = [
        ["CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN", "", "", "", "", "", "Mẫu số: 01-VT", "", ""],
        ["Số 83A, phố Lý Thường Kiệt, P. Trần Hưng Đạo, Q. Hoàn Kiếm, TP. Hà Nội", "", "", "", "", "", "(Ban hành theo TT 200/2014/TT-BTC)", "", ""],
        ["", "", "", "", "", "", "", "", ""],
        ["PHIẾU NHẬP KHO (TỰ ĐỘNG HÓA QUÉT MÃ VẠCH)", "", "", "", "", "", "Số phiếu:", "N02012601", ""],
        ["", "", "", "", "", "", "Ngày lập:", "2026-01-02", ""],
        ["Họ và tên người giao:", "", "Lê Hiền Lương", "", "", "Mã đối tượng/Kho:", "BDH", "", ""],
        ["Theo hóa đơn / Đề nghị:", "", "Nhập vật tư tiêu hao & phụ tùng cơ giới đợt 1", "", "", "Mã hạng mục:", "HM002", "", ""],
        ["Nhà cung cấp:", "", "CÔNG TY TNHH THIẾT BỊ CƠ GIỚI THĂNG LONG NGHỆ AN", "", "", "Tên hạng mục:", "=IFERROR(VLOOKUP(G7,'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\")", "", ""],
        ["Nhập tại kho:", "", "KHO BAN ĐIỀU HÀNH (BĐH) - TRƯỜNG SƠN 2", "", "", "Trạng thái:", "Quét mã vạch vào cột B (B11:B18) để tự động điền!", "", ""],
        [
            "STT",
            "Mã vật tư (Quét Barcode)",
            "Tên hàng hóa, quy cách (Tự động VLOOKUP)",
            "ĐVT (Tự động)",
            "SL theo CT",
            "SL thực nhập",
            "Đơn giá (VNĐ)",
            "Thành tiền (VNĐ)",
            "Tồn kho hiện tại",
        ],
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
        r = idx + 10  # row 11..18
        phieu_nhap_rows.append(
            [
                idx,
                ma,
                f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$C$100,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))",
                f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$D$100,3,FALSE),\"\"))",
                sl_ct,
                sl_thuc,
                dg,
                f"=IF(F{r}=\"\",0,F{r}*G{r})",
                f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0))",
            ]
        )
    phieu_nhap_rows.extend(
        [
            ["CỘNG PHIẾU NHẬP", "=COUNTA(B11:B18)&\" mặt hàng\"", "", "", "=SUM(E11:E18)", "=SUM(F11:F18)", "", "=SUM(H11:H18)", ""],
            ["", "", "", "", "", "", "", "", ""],
            ["Người lập phiếu", "", "Người giao hàng", "", "Thủ kho BĐH", "", "Kế toán trưởng", "", "Giám đốc BĐH"],
            ["(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)"],
        ]
    )

    # ==========================================================================
    # SHEET 6: 06_PHIEU_XUAT_KHO (BIỂU MẪU 02-VT TỰ ĐỘNG KIỂM TRA TỒN KHO)
    # ==========================================================================
    phieu_xuat_rows = [
        ["CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN", "", "", "", "", "", "Mẫu số: 02-VT", "", ""],
        ["Số 83A, phố Lý Thường Kiệt, P. Trần Hưng Đạo, Q. Hoàn Kiếm, TP. Hà Nội", "", "", "", "", "", "(Ban hành theo TT 200/2014/TT-BTC)", "", ""],
        ["", "", "", "", "", "", "", "", ""],
        ["PHIẾU XUẤT KHO (TỰ ĐỘNG KIỂM TRA TỒN KHO KHI QUÉT MÃ)", "", "", "", "", "", "Số phiếu:", "X01012602", ""],
        ["", "", "", "", "", "", "Ngày lập:", "2026-01-01", ""],
        ["Họ và tên người nhận:", "", "Nguyễn Ngọc Thảo", "", "", "Mã đối tượng/Máy:", "TK01", "", ""],
        ["Đơn vị / Tổ đội nhận:", "", "Thủ kho dầu Zone4 - Phila", "", "", "Mã hạng mục:", "HM002", "", ""],
        ["Lý do xuất kho:", "", "Xuất vật tư bảo dưỡng máy phát điện & lán trại", "", "", "Tên hạng mục:", "=IFERROR(VLOOKUP(G7,'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\")", "", ""],
        ["Xuất tại kho:", "", "KHO BAN ĐIỀU HÀNH (BĐH) - TRƯỜNG SƠN 2", "", "", "Kiểm soát tồn:", "=IF(COUNTIF(I11:I18,\"*VƯỢT TỒN*\")>0,\"❌ CẢNH BÁO: CÓ MẶT HÀNG VƯỢT TỒN KHO!\",\"✅ ĐỦ TỒN KHO ĐỂ XUẤT\")", "", ""],
        [
            "STT",
            "Mã vật tư (Quét Barcode)",
            "Tên hàng hóa, quy cách (Tự động VLOOKUP)",
            "ĐVT (Tự động)",
            "SL yêu cầu",
            "SL thực xuất",
            "Đơn giá (VNĐ)",
            "Thành tiền (VNĐ)",
            "Kiểm tra Tồn kho Hiện tại",
        ],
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
        r = idx + 10  # row 11..18
        phieu_xuat_rows.append(
            [
                idx,
                ma,
                f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$C$100,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))",
                f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$D$100,3,FALSE),\"\"))",
                sl_yc,
                sl_xuat,
                dg,
                f"=IF(F{r}=\"\",0,F{r}*G{r})",
                f"=IF(B{r}=\"\",\"\",IF(F{r}>IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0),\"❌ VƯỢT TỒN (Tồn: \"&IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0)&\")\",\"✅ Tồn: \"&IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$100,9,FALSE),0)))",
            ]
        )
    phieu_xuat_rows.extend(
        [
            ["CỘNG PHIẾU XUẤT", "=COUNTA(B11:B18)&\" mặt hàng\"", "", "", "=SUM(E11:E18)", "=SUM(F11:F18)", "", "=SUM(H11:H18)", ""],
            ["", "", "", "", "", "", "", "", ""],
            ["Người lập phiếu", "", "Người nhận hàng", "", "Thủ kho BĐH", "", "Kế toán trưởng", "", "Giám đốc BĐH"],
            ["(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)", "", "(Ký, họ tên)"],
        ]
    )

    # ==========================================================================
    # SHEET 7: 07_BAO_CAO_NXT_DONG (BÁO CÁO NHẬP XUẤT TỒN ĐỘNG THEO KỲ)
    # ==========================================================================
    nxt_rows = [
        [
            "BẢNG TỔNG HỢP NHẬP - XUẤT - TỒN VẬT TƯ ĐỘNG THEO KỲ - KHO BAN ĐIỀU HÀNH (BĐH) TRƯỜNG SƠN 2",
            "", "", "", "", "", "", "", "", "", "", "", ""
        ],
        [
            "CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN ◆ Tự động tính toán lại ngay khi đổi Từ ngày (B4) và Đến ngày (D4)",
            "", "", "", "", "", "", "", "", "", "", "", ""
        ],
        ["", "", "", "", "", "", "", "", "", "", "", "", ""],
        [
            "Từ ngày:",
            "2026-01-01",
            "Đến ngày:",
            "2026-12-31",
            "Trạng thái kỳ BC:",
            "=\"Kỳ báo cáo: \"&B4&\" đến \"&D4",
            "",
            "Đối chiếu Tồn cuối:",
            "=IF(H6='03_DANH_MUC_VT'!J3,\"✅ KHỚP 100%\",\"Lệch theo kỳ lọc\")",
            "",
            "",
            "",
            ""
        ],
        ["", "", "", "", "", "", "", "", "", "", "", "", ""],
        [
            "TỔNG CỘNG KỲ BÁO CÁO",
            "=COUNTA(B8:B37)&\" mã VT\"",
            "",
            "",
            "=SUM(E8:E37)",
            "=SUM(F8:F37)",
            "=SUM(G8:G37)",
            "=SUM(H8:H37)",
            "",
            "",
            "=COUNTIF(K8:K37,\"MUA GẤP\")+COUNTIF(K8:K37,\"HẾT HÀNG\")&\" mã cần mua\"",
            "",
            ""
        ],
        [
            "STT",
            "Mã vật tư",
            "Tên vật tư, quy cách",
            "ĐVT",
            "Tồn đầu kỳ",
            "Nhập trong kỳ",
            "Xuất trong kỳ",
            "Tồn cuối kỳ",
            "TB tiêu hao/ngày",
            "Dự kiến còn (ngày)",
            "Cảnh báo",
            "Tên Hạng mục",
            "Phân loại / Ghi chú",
        ],
    ]

    for idx in range(1, len(vt_items) + 1):
        dm_r = idx + 4  # row in 03_DANH_MUC_VT (5..34)
        nxt_r = idx + 7  # row in 07_BAO_CAO_NXT_DONG (8..37)
        nxt_rows.append(
            [
                idx,
                f"='03_DANH_MUC_VT'!B{dm_r}",
                f"='03_DANH_MUC_VT'!C{dm_r}",
                f"='03_DANH_MUC_VT'!D{dm_r}",
                # Tồn đầu kỳ động = Tồn đầu gốc + Nhập trước Từ ngày - Xuất trước Từ ngày
                f"='03_DANH_MUC_VT'!G{dm_r}+SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$200,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$200,B{nxt_r},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$200,\"Nhập kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$200,\"<\"&$B$4)-SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$200,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$200,B{nxt_r},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$200,\"Xuất kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$200,\"<\"&$B$4)",
                # Nhập trong kỳ [B4..D4]
                f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$200,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$200,B{nxt_r},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$200,\"Nhập kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$200,\">=\"&$B$4,'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$200,\"<=\"&$D$4)",
                # Xuất trong kỳ [B4..D4]
                f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$200,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$200,B{nxt_r},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$200,\"Xuất kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$200,\">=\"&$B$4,'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$200,\"<=\"&$D$4)",
                # Tồn cuối kỳ
                f"=E{nxt_r}+F{nxt_r}-G{nxt_r}",
                f"='03_DANH_MUC_VT'!L{dm_r}",
                f"=IF(I{nxt_r}>0,ROUND(H{nxt_r}/I{nxt_r},1),\"\")",
                f"=IF(H{nxt_r}<=0,\"HẾT HÀNG\",IF(H{nxt_r}<='03_DANH_MUC_VT'!K{dm_r},\"MUA GẤP\",\"AN TOÀN\"))",
                f"='03_DANH_MUC_VT'!F{dm_r}",
                f"='03_DANH_MUC_VT'!O{dm_r}",
            ]
        )

    # ==========================================================================
    # SHEET 1: 01_MENU_DASHBOARD (BẢNG ĐIỀU KHIỂN TRUNG TÂM & TỔNG HỢP HẠNG MỤC)
    # ==========================================================================
    menu_rows = [
        ["PHẦN MỀM QUẢN LÝ KHO VẬT TƯ - HỆ THỐNG TỰ ĐỘNG HÓA GOOGLE SHEETS", "", "", "", "", "", "", "", "", ""],
        ["CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN ◆ KHO BAN ĐIỀU HÀNH (BĐH) - DỰ ÁN ĐIỆN GIÓ TRƯỜNG SƠN 2", "", "", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", "", "", ""],
        ["CHỈ SỐ KPI KHO THỜI GIAN THỰC", "Giá trị", "", "CHỈ SỐ VẬN HÀNH & CẢNH BÁO", "Giá trị", "", "ĐỐI CHIẾU KIỂM SOÁT HỆ THỐNG", "Trạng thái", "", ""],
        ["1. Tổng số Mã Vật Tư quản lý:", "=COUNTA('03_DANH_MUC_VT'!B5:B34)", "", "4. Tổng Lượng Nhập Kho:", "=SUM('03_DANH_MUC_VT'!H5:H34)", "", "7. Kiểm tra Cân đối Tồn kho (Đầu+Nhập-Xuất):", "=IF(SUM('03_DANH_MUC_VT'!G5:G34)+SUM('03_DANH_MUC_VT'!H5:H34)-SUM('03_DANH_MUC_VT'!I5:I34)=SUM('03_DANH_MUC_VT'!J5:J34),\"✅ CÂN ĐỐI 100% (Lệch = 0)\",\"❌ LỆCH\")", "", ""],
        ["2. Tổng số Dòng Nhật ký Nhập/Xuất:", "=COUNTA('04_NHAT_KY_NHAP_XUAT'!B4:B33)", "", "5. Tổng Lượng Xuất Kho:", "=SUM('03_DANH_MUC_VT'!I5:I34)", "", "8. Kiểm tra Khớp Tổng Hạng mục & Danh mục:", "=IF(H23='03_DANH_MUC_VT'!J3,\"✅ KHỚP 100% (Lệch = 0)\",\"❌ LỆCH\")", "", ""],
        ["3. Tổng Giá trị Phát sinh (VNĐ):", "=SUM('04_NHAT_KY_NHAP_XUAT'!Q4:Q33)", "", "6. Số Mã Cần Mua Gấp / Hết Hàng:", "=COUNTIF('03_DANH_MUC_VT'!N5:N34,\"MUA GẤP\")+COUNTIF('03_DANH_MUC_VT'!N5:N34,\"HẾT HÀNG\")", "", "9. Kiểm tra Khớp Báo cáo NXT:", "=IF('07_BAO_CAO_NXT_DONG'!H6='03_DANH_MUC_VT'!J3,\"✅ KHỚP 100% (Lệch = 0)\",\"❌ LỆCH\")", "", ""],
        ["", "", "", "", "", "", "", "", "", ""],
        ["BẢNG TỔNG HỢP NHẬP - XUẤT - TỒN THEO 12 HẠNG MỤC VẬT TƯ (TỰ ĐỘNG CẬP NHẬT)", "", "", "", "", "", "", "", "", ""],
        [
            "STT",
            "Mã Hạng mục",
            "Tên Hạng mục",
            "Số Mã VT",
            "Tồn Đầu Kỳ",
            "Tổng Nhập",
            "Tổng Xuất",
            "Tồn Hiện Tại",
            "Số Mã Mua Gấp / Hết",
            "Đánh giá An toàn Kho",
        ],
    ]

    for idx, (ma_hm, ten_hm) in enumerate(hang_muc, start=1):
        r = idx + 10  # rows 11..22
        menu_rows.append(
            [
                idx,
                ma_hm,
                ten_hm,
                f"=COUNTIF('03_DANH_MUC_VT'!$E$5:$E$34,B{r})",
                f"=SUMIFS('03_DANH_MUC_VT'!$G$5:$G$34,'03_DANH_MUC_VT'!$E$5:$E$34,B{r})",
                f"=SUMIFS('03_DANH_MUC_VT'!$H$5:$H$34,'03_DANH_MUC_VT'!$E$5:$E$34,B{r})",
                f"=SUMIFS('03_DANH_MUC_VT'!$I$5:$I$34,'03_DANH_MUC_VT'!$E$5:$E$34,B{r})",
                f"=E{r}+F{r}-G{r}",
                f"=COUNTIFS('03_DANH_MUC_VT'!$E$5:$E$34,B{r},'03_DANH_MUC_VT'!$N$5:$N$34,\"MUA GẤP\")+COUNTIFS('03_DANH_MUC_VT'!$E$5:$E$34,B{r},'03_DANH_MUC_VT'!$N$5:$N$34,\"HẾT HÀNG\")",
                f"=IF(I{r}>0,\"⚠ Có \"&I{r}&\" mã cần bổ sung\",\"✅ Đảm bảo tồn kho\")",
            ]
        )

    menu_rows.append(
        [
            "TỔNG CỘNG",
            "",
            "TOÀN KHO BĐH TRƯỜNG SƠN 2",
            "=SUM(D11:D22)",
            "=SUM(E11:E22)",
            "=SUM(F11:F22)",
            "=SUM(G11:G22)",
            "=SUM(H11:H22)",
            "=SUM(I11:I22)",
            "=IF(H23=E23+F23-G23,\"✅ CÂN ĐỐI CHÉO KHỚP 100%\",\"❌ LỆCH\")",
        ]
    )

    # ==========================================================================
    # WRITE ALL 7 SHEETS IN ONE BATCH
    # ==========================================================================
    print("2. Writing all 7 sheets data & formulas via batch operation...")
    ops = [
        {"op": "write", "range": "'01_MENU_DASHBOARD'!A1", "data": menu_rows},
        {"op": "write", "range": "'02_DANH_MUC_CHUNG'!A1", "data": dm_chung_rows},
        {"op": "write", "range": "'03_DANH_MUC_VT'!A1", "data": dm_vt_rows},
        {"op": "write", "range": "'04_NHAT_KY_NHAP_XUAT'!A1", "data": nhat_ky_rows},
        {"op": "write", "range": "'05_PHIEU_NHAP_KHO'!A1", "data": phieu_nhap_rows},
        {"op": "write", "range": "'06_PHIEU_XUAT_KHO'!A1", "data": phieu_xuat_rows},
        {"op": "write", "range": "'07_BAO_CAO_NXT_DONG'!A1", "data": nxt_rows},
    ]
    execute_batch(spreadsheet_id, ops)

    # ==========================================================================
    # FORMAT ALL 7 SHEETS (COLORS, BOLD, FREEZE, AUTOSIZE, CONDITIONAL FORMAT)
    # ==========================================================================
    print("3. Applying enterprise styling, freeze panes, conditional formatting...")

    def fmt(sheet_name, start_r, end_r, start_c, end_c, bg, fg="#FFFFFF", bold=True, align="CENTER"):
        sid = str(sheet_ids[sheet_name])
        cmd = [
            "mutate", "format", spreadsheet_id,
            "--sheet-id", sid,
            "--start-row", str(start_r),
            "--end-row", str(end_r),
            "--start-col", str(start_c),
            "--end-col", str(end_c),
            "--bg-color", bg,
            "--fg-color", fg,
            "--align", align,
            "--wrap",
        ]
        if bold:
            cmd.append("--bold")
        run_gsheets(cmd)

    # 01_MENU_DASHBOARD styling
    fmt("01_MENU_DASHBOARD", 0, 1, 0, 10, "#0F172A", "#38BDF8", True, "LEFT")
    fmt("01_MENU_DASHBOARD", 3, 4, 0, 8, "#1E3A8A", "#FFFFFF", True, "CENTER")
    fmt("01_MENU_DASHBOARD", 9, 10, 0, 10, "#1E3A8A", "#FFFFFF", True, "CENTER")
    fmt("01_MENU_DASHBOARD", 22, 23, 0, 10, "#FEF3C7", "#111827", True, "CENTER")

    # 02_DANH_MUC_CHUNG styling
    fmt("02_DANH_MUC_CHUNG", 0, 1, 0, 10, "#0F172A", "#38BDF8", True, "LEFT")
    fmt("02_DANH_MUC_CHUNG", 3, 4, 0, 10, "#1E3A8A", "#FFFFFF", True, "CENTER")

    # 03_DANH_MUC_VT styling
    fmt("03_DANH_MUC_VT", 0, 1, 0, 15, "#0F172A", "#38BDF8", True, "LEFT")
    fmt("03_DANH_MUC_VT", 1, 2, 0, 13, "#FEF08A", "#111827", True, "CENTER")  # Barcode scanner row!
    fmt("03_DANH_MUC_VT", 2, 3, 0, 15, "#DCFCE7", "#065F46", True, "CENTER")  # Total summary row
    fmt("03_DANH_MUC_VT", 3, 4, 0, 15, "#1E3A8A", "#FFFFFF", True, "CENTER")  # Table header

    # 04_NHAT_KY_NHAP_XUAT styling
    fmt("04_NHAT_KY_NHAP_XUAT", 0, 1, 0, 18, "#0F172A", "#38BDF8", True, "LEFT")
    fmt("04_NHAT_KY_NHAP_XUAT", 2, 3, 0, 18, "#0F766E", "#FFFFFF", True, "CENTER")

    # 05_PHIEU_NHAP_KHO styling
    fmt("05_PHIEU_NHAP_KHO", 3, 4, 0, 9, "#065F46", "#FFFFFF", True, "CENTER")
    fmt("05_PHIEU_NHAP_KHO", 9, 10, 0, 9, "#047857", "#FFFFFF", True, "CENTER")
    fmt("05_PHIEU_NHAP_KHO", 18, 19, 0, 9, "#FEF3C7", "#111827", True, "CENTER")

    # 06_PHIEU_XUAT_KHO styling
    fmt("06_PHIEU_XUAT_KHO", 3, 4, 0, 9, "#9A3412", "#FFFFFF", True, "CENTER")
    fmt("06_PHIEU_XUAT_KHO", 9, 10, 0, 9, "#C2410C", "#FFFFFF", True, "CENTER")
    fmt("06_PHIEU_XUAT_KHO", 18, 19, 0, 9, "#FEF3C7", "#111827", True, "CENTER")

    # 07_BAO_CAO_NXT_DONG styling
    fmt("07_BAO_CAO_NXT_DONG", 0, 1, 0, 13, "#0F172A", "#38BDF8", True, "LEFT")
    fmt("07_BAO_CAO_NXT_DONG", 3, 4, 0, 10, "#FEF08A", "#111827", True, "CENTER")
    fmt("07_BAO_CAO_NXT_DONG", 5, 6, 0, 13, "#DCFCE7", "#065F46", True, "CENTER")
    fmt("07_BAO_CAO_NXT_DONG", 6, 7, 0, 13, "#1E3A8A", "#FFFFFF", True, "CENTER")

    # Freeze rows & autosize on all sheets
    freeze_map = {
        "01_MENU_DASHBOARD": 10,
        "02_DANH_MUC_CHUNG": 4,
        "03_DANH_MUC_VT": 4,
        "04_NHAT_KY_NHAP_XUAT": 3,
        "05_PHIEU_NHAP_KHO": 10,
        "06_PHIEU_XUAT_KHO": 10,
        "07_BAO_CAO_NXT_DONG": 7,
    }
    for s_name, f_rows in freeze_map.items():
        sid = str(sheet_ids[s_name])
        run_gsheets(["mutate", "freeze", spreadsheet_id, "--sheet-id", sid, "--rows", str(f_rows), "--cols", "0"])
        run_gsheets(["mutate", "autosize", spreadsheet_id, "--sheet-id", sid, "--start-col", "0", "--end-col", "18"])

    # Add Data Validation for Loai GD on 04_NHAT_KY_NHAP_XUAT
    run_gsheets([
        "mutate", "data-validation", spreadsheet_id,
        "--range", "'04_NHAT_KY_NHAP_XUAT'!C4:C100",
        "--values", "Nhập kho,Xuất kho"
    ])
    # Add Conditional Formatting for Warning column on 03_DANH_MUC_VT (Col N = col 13)
    sid_dmvt = str(sheet_ids["03_DANH_MUC_VT"])
    run_gsheets([
        "mutate", "conditional-format", spreadsheet_id,
        "--sheet-id", sid_dmvt,
        "--start-row", "4", "--end-row", "100",
        "--start-col", "13", "--end-col", "14",
        "--condition", "TEXT_CONTAINS", "--value", "MUA GẤP",
        "--color", "#FDE68A"
    ])
    run_gsheets([
        "mutate", "conditional-format", spreadsheet_id,
        "--sheet-id", sid_dmvt,
        "--start-row", "4", "--end-row", "100",
        "--start-col", "13", "--end-col", "14",
        "--condition", "TEXT_CONTAINS", "--value", "HẾT HÀNG",
        "--color", "#FECACA"
    ])

    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit"
    print(f"SUCCESS! Spreadsheet URL: {url}")
    return spreadsheet_id, url


if __name__ == "__main__":
    build_warehouse_spreadsheet()
