import os
import re
import csv
import glob
import json
import shutil
import tempfile
import subprocess
from io import StringIO
from flask import Flask, render_template, request, jsonify, send_file

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32MB upload limit


def get_gsheets_executable():
    """Find the registered gsheets CLI executable."""
    exe = shutil.which("gsheets")
    if exe:
        return exe
    # Search temp agy-plugin-cli directories
    temp_dir = os.environ.get("TEMP") or tempfile.gettempdir()
    matches = sorted(
        glob.glob(os.path.join(temp_dir, "agy-plugin-cli-*", "gsheets.CMD")),
        key=os.path.getmtime,
        reverse=True,
    )
    if matches:
        return matches[0]
    fallback = os.path.expanduser(
        r"~\.gemini\config\plugins\gsheets\skills\gsheets\scripts\gsheets.cmd"
    )
    if os.path.exists(fallback):
        return fallback
    return "gsheets"


def run_gsheets(args, expect_json=True):
    """Execute a gsheets CLI command and return parsed output or error."""
    exe = get_gsheets_executable()
    cmd = [exe] + args
    if expect_json and "--json" not in cmd:
        cmd.append("--json")

    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except Exception as e:
        return {"ok": False, "error": f"Lỗi thực thi gsheets CLI: {str(e)}"}

    stdout = (res.stdout or "").strip()
    stderr = (res.stderr or "").strip()

    if res.returncode != 0:
        err_msg = stderr or stdout or f"Command exited with code {res.returncode}"
        return {"ok": False, "error": err_msg, "stdout": stdout, "stderr": stderr}

    if expect_json:
        if not stdout:
            return {"ok": True, "data": None}
        try:
            return {"ok": True, "data": json.loads(stdout)}
        except json.JSONDecodeError:
            # Find first '[' or '{' in case of banner text
            for idx, ch in enumerate(stdout):
                if ch in ("{", "["):
                    try:
                        return {"ok": True, "data": json.loads(stdout[idx:])}
                    except Exception:
                        pass
            return {"ok": True, "data": stdout}

    return {"ok": True, "data": stdout}


def extract_spreadsheet_id(raw_input):
    """Extract Spreadsheet ID from a full Google Sheets URL or bare ID."""
    text = (raw_input or "").strip()
    m = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", text)
    if m:
        return m.group(1)
    return text


def format_sheet_range(sheet_title, cell_range="A1:Z100"):
    """Format A1 notation safely with single quotes around sheet title if needed."""
    if not sheet_title:
        return cell_range
    escaped = sheet_title.replace("'", "''")
    return f"'{escaped}'!{cell_range}"


def execute_batch(spreadsheet_id, operations):
    """Run gsheets mutate batch with a temporary JSON file."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tf:
        json.dump(operations, tf, ensure_ascii=False, indent=2)
        temp_path = tf.name

    try:
        return run_gsheets(["mutate", "batch", spreadsheet_id, "-f", temp_path], expect_json=False)
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


# ==============================================================================
# BUILT-IN SMART TEMPLATES (KẾ TOÁN, TÀI CHÍNH XD, THIẾT BỊ PX-EMS, CHỨNG KHOÁN)
# ==============================================================================
TEMPLATES = {
    "px_ems": {
        "name": "Quản lý Thiết bị & Máy thi công (PX-EMS)",
        "sheet_title": "QuanLyThietBi",
        "header_bg": "#1E3A8A",
        "header_fg": "#FFFFFF",
        "rows": [
            [
                "Mã TB",
                "Tên Máy / Thiết bị",
                "Đơn vị",
                "Số lượng",
                "Công trình / Vị trí",
                "Giờ máy hoạt động",
                "Định mức dầu (L/h)",
                "Tổng dầu tiêu hao (L)",
                "Tình trạng",
                "Ghi chú",
            ],
            [
                "TB-001",
                "Máy xúc đào Komatsu PC200-8",
                "Chiếc",
                "1",
                "Công trường Phú Xuân - Gói 01",
                "185",
                "14.5",
                "=F2*G2",
                "Đang hoạt động",
                "Bảo dưỡng định kỳ 250h",
            ],
            [
                "TB-002",
                "Máy ủi Caterpillar D6R",
                "Chiếc",
                "1",
                "Công trường Phú Xuân - Gói 01",
                "140",
                "16.0",
                "=F3*G3",
                "Đang hoạt động",
                "Kiểm tra xích",
            ],
            [
                "TB-003",
                "Xe lu rung Hamm 3410",
                "Chiếc",
                "2",
                "Công trường Phú Xuân - Gói 02",
                "210",
                "11.0",
                "=F4*G4",
                "Đang hoạt động",
                "Đo dầu tồn ngày 25",
            ],
            [
                "TB-004",
                "Máy phát điện Cummins 250kVA",
                "Tổ",
                "1",
                "Trạm trộn Bê tông",
                "310",
                "22.0",
                "=F5*G5",
                "Cần bảo dưỡng",
                "Sắp tới ngưỡng trung tu",
            ],
            [
                "TỔNG CỘNG",
                "",
                "",
                "=SUM(D2:D5)",
                "",
                "=SUM(F2:F5)",
                "=AVERAGE(G2:G5)",
                "=SUM(H2:H5)",
                "",
                "",
            ],
        ],
    },
    "finance_xd": {
        "name": "Kiểm soát Tài chính - Tạm ứng & Thanh toán Xây dựng",
        "sheet_title": "KiemSoatThanhToan",
        "header_bg": "#0F766E",
        "header_fg": "#FFFFFF",
        "rows": [
            [
                "Ngày",
                "Mã Phiếu",
                "Nội dung Thanh toán / Tạm ứng",
                "TK Hạch toán",
                "Giá trị Hợp đồng / Dự toán",
                "Lũy kế Đã thanh toán",
                "Đề nghị Kỳ này",
                "Tỷ lệ Giải ngân (%)",
                "Cấp Phê duyệt",
                "Trạng thái Hồ sơ",
            ],
            [
                "2026-11-01",
                "TU-001",
                "Tạm ứng nhiên liệu Diesel đợt 1 tháng 11",
                "141 / 623",
                "250000000",
                "100000000",
                "75000000",
                "=(F2+G2)/E2*100",
                "=IF(H2>75, \"Tập đoàn phê duyệt (>75%)\", IF(H2>50, \"Ban Điều hành duyệt (50-75%)\", \"Giám đốc BĐH duyệt (<=50%)\"))",
                "Đủ hóa đơn & BB nghiệm thu",
            ],
            [
                "2026-11-05",
                "TT-002",
                "Thanh toán vật tư thép xây dựng Hòa Phát",
                "331 / 621",
                "800000000",
                "320000000",
                "200000000",
                "=(F3+G3)/E3*100",
                "=IF(H3>75, \"Tập đoàn phê duyệt (>75%)\", IF(H3>50, \"Ban Điều hành duyệt (50-75%)\", \"Giám đốc BĐH duyệt (<=50%)\"))",
                "Đủ PXK + Phiếu cân + HĐĐT",
            ],
            [
                "2026-11-12",
                "TT-003",
                "Chi phí đại tu động cơ máy xúc (>4.000 giờ)",
                "336 / 623",
                "180000000",
                "90000000",
                "65000000",
                "=(F4+G4)/E4*100",
                "=IF(H4>75, \"Tập đoàn phê duyệt (>75%)\", IF(H4>50, \"Ban Điều hành duyệt (50-75%)\", \"Giám đốc BĐH duyệt (<=50%)\"))",
                "Trình Tập đoàn (>150 triệu)",
            ],
            [
                "2026-11-20",
                "TT-004",
                "Thanh toán nhân công tổ đội thi công móng",
                "334 / 622",
                "350000000",
                "120000000",
                "45000000",
                "=(F5+G5)/E5*100",
                "=IF(H5>75, \"Tập đoàn phê duyệt (>75%)\", IF(H5>50, \"Ban Điều hành duyệt (50-75%)\", \"Giám đốc BĐH duyệt (<=50%)\"))",
                "Đã đối chiếu bảng chấm công",
            ],
            [
                "TỔNG CỘNG",
                "",
                "",
                "",
                "=SUM(E2:E5)",
                "=SUM(F2:F5)",
                "=SUM(G2:G5)",
                "=(F6+G6)/E6*100",
                "",
                "",
            ],
        ],
    },
    "costing_xd": {
        "name": "Kế toán Giá thành Công trình Xây dựng (TK 154)",
        "sheet_title": "GiaThanh154",
        "header_bg": "#1E40AF",
        "header_fg": "#FFFFFF",
        "rows": [
            [
                "Mã HM",
                "Tên Hạng mục / Công trình",
                "Dở dang Đầu kỳ (154)",
                "CP NVL Trực tiếp (621)",
                "CP Nhân công (622)",
                "CP Máy thi công (623)",
                "CP Sản xuất chung (627)",
                "Tổng CP Phát sinh",
                "Giá thành Nghiệm thu (632)",
                "Dở dang Cuối kỳ (154)",
            ],
            [
                "HM-01",
                "Hạng mục Nền móng & Hạ tầng kỹ thuật",
                "120000000",
                "450000000",
                "180000000",
                "140000000",
                "65000000",
                "=SUM(D2:G2)",
                "820000000",
                "=C2+H2-I2",
            ],
            [
                "HM-02",
                "Hạng mục Kết cấu Thân & Sàn Bê tông",
                "85000000",
                "680000000",
                "240000000",
                "160000000",
                "82000000",
                "=SUM(D3:G3)",
                "950000000",
                "=C3+H3-I3",
            ],
            [
                "HM-03",
                "Hạng mục Hoàn thiện & Cơ điện (MEP)",
                "0",
                "310000000",
                "135000000",
                "55000000",
                "48000000",
                "=SUM(D4:G4)",
                "380000000",
                "=C4+H4-I4",
            ],
            [
                "TỔNG CỘNG",
                "",
                "=SUM(C2:C4)",
                "=SUM(D2:D4)",
                "=SUM(E2:E4)",
                "=SUM(F2:F4)",
                "=SUM(G2:G4)",
                "=SUM(H2:H4)",
                "=SUM(I2:I4)",
                "=SUM(J2:J4)",
            ],
        ],
    },
    "stock_vn30": {
        "name": "Quản lý Danh mục Cổ phiếu & Phái sinh VN30 (CANSLIM / VSA)",
        "sheet_title": "DanhMucDauTu",
        "header_bg": "#4338CA",
        "header_fg": "#FFFFFF",
        "rows": [
            [
                "Mã CP",
                "Nhóm Ngành",
                "Khối lượng",
                "Giá Mua",
                "Giá Hiện tại",
                "Giá trị Vốn",
                "Giá trị Thị trường",
                "Lãi / Lỗ (VNĐ)",
                "Lãi / Lỗ (%)",
                "Điểm Cắt lỗ (-7%)",
                "Điểm Chốt lời (+20%)",
                "Tín hiệu VSA / CANSLIM",
            ],
            [
                "FPT",
                "Công nghệ",
                "2000",
                "132000",
                "141500",
                "=C2*D2",
                "=C2*E2",
                "=G2-F2",
                "=(E2-D2)/D2*100",
                "=D2*0.93",
                "=D2*1.20",
                "Breakout nền phẳng - Nắm giữ",
            ],
            [
                "HPG",
                "Thép & VLXD",
                "5000",
                "26500",
                "27800",
                "=C3*D3",
                "=C3*E3",
                "=G3-F3",
                "=(E3-D3)/D3*100",
                "=D3*0.93",
                "=D3*1.20",
                "Tích lũy cạn cung (No Supply)",
            ],
            [
                "ACB",
                "Ngân hàng",
                "4000",
                "25200",
                "26100",
                "=C4*D4",
                "=C4*E4",
                "=G4-F4",
                "=(E4-D4)/D4*100",
                "=D4*0.93",
                "=D4*1.20",
                "Dòng tiền lớn vào (Pocket Pivot)",
            ],
            [
                "TỔNG DANH MỤC",
                "",
                "=SUM(C2:C4)",
                "",
                "",
                "=SUM(F2:F4)",
                "=SUM(G2:G4)",
                "=SUM(H2:H4)",
                "=H5/F5*100",
                "",
                "",
                "",
            ],
        ],
    },
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    exe = get_gsheets_executable()
    res = run_gsheets(["--version"], expect_json=False)
    return jsonify(
        {
            "ok": res["ok"],
            "account": "quoctu37@gmail.com",
            "displayName": "Tú Nguyễn Quốc",
            "version": res.get("data", ""),
            "executable": exe,
            "templates": [
                {"id": k, "name": v["name"], "sheet_title": v["sheet_title"]}
                for k, v in TEMPLATES.items()
            ],
        }
    )


@app.route("/api/spreadsheets")
def api_list_spreadsheets():
    query = request.args.get("q", "").strip()
    res = run_gsheets(["readonly", "list", query])
    if not res["ok"]:
        return jsonify(res), 400
    items = res["data"] if isinstance(res["data"], list) else []
    return jsonify({"ok": True, "spreadsheets": items})


@app.route("/api/spreadsheet/<raw_id>/info")
def api_spreadsheet_info(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    res = run_gsheets(["readonly", "info", spreadsheet_id])
    if not res["ok"]:
        return jsonify(res), 400
    info = res["data"] or {}
    sheets = []
    for s in info.get("sheets", []):
        props = s.get("properties", {})
        grid = props.get("gridProperties", {})
        sheets.append(
            {
                "sheetId": props.get("sheetId", 0),
                "title": props.get("title", "Sheet1"),
                "rowCount": grid.get("rowCount", 1000),
                "columnCount": grid.get("columnCount", 26),
                "frozenRowCount": grid.get("frozenRowCount", 0),
            }
        )
    return jsonify(
        {
            "ok": True,
            "spreadsheetId": info.get("spreadsheetId", spreadsheet_id),
            "title": info.get("properties", {}).get("title", ""),
            "locale": info.get("properties", {}).get("locale", ""),
            "timeZone": info.get("properties", {}).get("timeZone", ""),
            "spreadsheetUrl": info.get(
                "spreadsheetUrl",
                f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit",
            ),
            "sheets": sheets,
        }
    )


@app.route("/api/spreadsheet/<raw_id>/read")
def api_spreadsheet_read(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    sheet_title = request.args.get("sheet", "").strip()
    cell_range = request.args.get("range", "A1:Z150").strip() or "A1:Z150"
    mode = request.args.get("mode", "value").strip()

    full_range = format_sheet_range(sheet_title, cell_range) if sheet_title else cell_range
    args = ["readonly", "read", spreadsheet_id, full_range]
    if mode == "formula":
        args.extend(["--value-render-option", "FORMULA"])

    res = run_gsheets(args)
    if not res["ok"]:
        return jsonify(res), 400

    rows = res["data"] if isinstance(res["data"], list) else []
    return jsonify(
        {
            "ok": True,
            "spreadsheetId": spreadsheet_id,
            "sheet": sheet_title,
            "range": full_range,
            "mode": mode,
            "rows": rows,
        }
    )


@app.route("/api/spreadsheet/<raw_id>/write", methods=["POST"])
def api_spreadsheet_write(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    body = request.get_json(force=True) or {}
    sheet_title = body.get("sheet", "").strip()
    updates = body.get("updates", [])  # list of {"range": "A1", "data": [[...]]}
    full_grid = body.get("grid")  # optional full 2D grid starting at A1
    start_cell = body.get("startCell", "A1").strip() or "A1"

    ops = []
    if full_grid is not None:
        target_range = format_sheet_range(sheet_title, start_cell)
        ops.append({"op": "write", "range": target_range, "data": full_grid})
    for u in updates:
        r = u.get("range", "A1")
        if "!" not in r and sheet_title:
            r = format_sheet_range(sheet_title, r)
        ops.append({"op": "write", "range": r, "data": u.get("data", [[""]])})

    if not ops:
        return jsonify({"ok": False, "error": "Không có dữ liệu cần ghi."}), 400

    res = execute_batch(spreadsheet_id, ops)
    if not res["ok"]:
        return jsonify(res), 400
    return jsonify({"ok": True, "message": f"Đã cập nhật {len(ops)} vùng dữ liệu lên Google Sheets."})


@app.route("/api/spreadsheet/<raw_id>/append", methods=["POST"])
def api_spreadsheet_append(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    body = request.get_json(force=True) or {}
    sheet_title = body.get("sheet", "").strip()
    rows = body.get("rows", [])
    if not rows:
        return jsonify({"ok": False, "error": "Chưa có dòng dữ liệu để thêm."}), 400

    target_range = format_sheet_range(sheet_title, "A1")
    ops = [{"op": "append", "range": target_range, "data": rows}]
    res = execute_batch(spreadsheet_id, ops)
    if not res["ok"]:
        return jsonify(res), 400
    return jsonify({"ok": True, "message": f"Đã thêm {len(rows)} dòng mới vào '{sheet_title}'."})


@app.route("/api/spreadsheet/<raw_id>/clear", methods=["POST"])
def api_spreadsheet_clear(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    body = request.get_json(force=True) or {}
    sheet_title = body.get("sheet", "").strip()
    cell_range = body.get("range", "").strip()
    if not cell_range:
        return jsonify({"ok": False, "error": "Vui lòng chỉ định vùng ô cần xóa."}), 400

    full_range = format_sheet_range(sheet_title, cell_range) if "!" not in cell_range else cell_range
    ops = [{"op": "clear", "range": full_range}]
    res = execute_batch(spreadsheet_id, ops)
    if not res["ok"]:
        return jsonify(res), 400
    return jsonify({"ok": True, "message": f"Đã xóa nội dung vùng {full_range}."})


@app.route("/api/spreadsheet/<raw_id>/add-sheet", methods=["POST"])
def api_add_sheet(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    body = request.get_json(force=True) or {}
    title = (body.get("title") or "").strip()
    if not title:
        return jsonify({"ok": False, "error": "Tên Sheet không được để trống."}), 400

    res = run_gsheets(["mutate", "add-sheet", spreadsheet_id, "--title", title])
    if not res["ok"]:
        return jsonify(res), 400
    return jsonify({"ok": True, "data": res["data"], "message": f"Đã tạo tab '{title}'."})


@app.route("/api/spreadsheet/<raw_id>/rename-sheet", methods=["POST"])
def api_rename_sheet(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    body = request.get_json(force=True) or {}
    sheet_id = str(body.get("sheetId", 0))
    title = (body.get("title") or "").strip()
    if not title:
        return jsonify({"ok": False, "error": "Tên Sheet mới không được để trống."}), 400

    res = run_gsheets(
        ["mutate", "rename-sheet", spreadsheet_id, "--sheet-id", sheet_id, "--title", title]
    )
    if not res["ok"]:
        return jsonify(res), 400
    return jsonify({"ok": True, "message": f"Đã đổi tên tab thành '{title}'."})


@app.route("/api/spreadsheet/<raw_id>/format-header", methods=["POST"])
def api_format_header(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    body = request.get_json(force=True) or {}
    sheet_id = str(body.get("sheetId", 0))
    col_count = int(body.get("colCount", 12))
    bg_color = body.get("bgColor", "#1E3A8A")
    fg_color = body.get("fgColor", "#FFFFFF")

    # 1. Style header row (row 0)
    run_gsheets(
        [
            "mutate",
            "format",
            spreadsheet_id,
            "--sheet-id",
            sheet_id,
            "--start-row",
            "0",
            "--end-row",
            "1",
            "--start-col",
            "0",
            "--end-col",
            str(col_count),
            "--bold",
            "--align",
            "CENTER",
            "--bg-color",
            bg_color,
            "--fg-color",
            fg_color,
            "--wrap",
        ],
        expect_json=False,
    )
    # 2. Freeze top row
    run_gsheets(
        ["mutate", "freeze", spreadsheet_id, "--sheet-id", sheet_id, "--rows", "1", "--cols", "0"],
        expect_json=False,
    )
    # 3. Autosize columns
    run_gsheets(
        [
            "mutate",
            "autosize",
            spreadsheet_id,
            "--sheet-id",
            sheet_id,
            "--start-col",
            "0",
            "--end-col",
            str(col_count),
        ],
        expect_json=False,
    )
    return jsonify({"ok": True, "message": "Đã định dạng tiêu đề, cố định dòng 1 và căn chỉnh độ rộng cột."})


@app.route("/api/spreadsheet/<raw_id>/find-replace", methods=["POST"])
def api_find_replace(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    body = request.get_json(force=True) or {}
    find_str = body.get("find", "")
    replace_str = body.get("replace", "")
    if not find_str:
        return jsonify({"ok": False, "error": "Vui lòng nhập từ khóa cần tìm."}), 400

    res = run_gsheets(
        ["mutate", "find-replace", spreadsheet_id, "--find", find_str, "--replace", replace_str],
        expect_json=False,
    )
    if not res["ok"]:
        return jsonify(res), 400
    return jsonify({"ok": True, "message": f"Đã thay thế '{find_str}' bằng '{replace_str}'."})


@app.route("/api/create", methods=["POST"])
def api_create_spreadsheet():
    body = request.get_json(force=True) or {}
    template_key = body.get("template", "blank").strip()
    custom_title = (body.get("title") or "").strip()

    tpl = TEMPLATES.get(template_key)
    title = custom_title or (tpl["name"] if tpl else "Bảng tính Antigravity Mới")

    res = run_gsheets(["mutate", "create", "--title", title])
    if not res["ok"]:
        return jsonify(res), 400

    data = res["data"]
    spreadsheet_id = None
    if isinstance(data, dict):
        spreadsheet_id = data.get("spreadsheetId") or data.get("id")
    elif isinstance(data, str):
        m = re.search(r"([a-zA-Z0-9-_]{25,})", data)
        if m:
            spreadsheet_id = m.group(1)

    if not spreadsheet_id:
        # Search most recent file with this title
        search_res = run_gsheets(["readonly", "list", title])
        if search_res["ok"] and isinstance(search_res["data"], list) and search_res["data"]:
            spreadsheet_id = search_res["data"][0].get("id")

    if not spreadsheet_id:
        return jsonify({"ok": False, "error": "Không lấy được ID bảng tính vừa tạo."}), 500

    run_gsheets(
        ["mutate", "change-settings", spreadsheet_id, "--locale", "en_US", "--timezone", "Asia/Saigon"],
        expect_json=False,
    )

    if tpl:
        sheet_title = tpl["sheet_title"]
        # Rename default sheet 0
        run_gsheets(
            [
                "mutate",
                "rename-sheet",
                spreadsheet_id,
                "--sheet-id",
                "0",
                "--title",
                sheet_title,
            ],
            expect_json=False,
        )
        # Populate template rows
        ops = [
            {
                "op": "write",
                "range": format_sheet_range(sheet_title, "A1"),
                "data": tpl["rows"],
            }
        ]
        execute_batch(spreadsheet_id, ops)

        col_count = len(tpl["rows"][0])
        total_row_idx = len(tpl["rows"]) - 1
        # Format header
        run_gsheets(
            [
                "mutate",
                "format",
                spreadsheet_id,
                "--sheet-id",
                "0",
                "--start-row",
                "0",
                "--end-row",
                "1",
                "--start-col",
                "0",
                "--end-col",
                str(col_count),
                "--bold",
                "--align",
                "CENTER",
                "--bg-color",
                tpl["header_bg"],
                "--fg-color",
                tpl["header_fg"],
                "--wrap",
            ],
            expect_json=False,
        )
        # Format total row
        run_gsheets(
            [
                "mutate",
                "format",
                spreadsheet_id,
                "--sheet-id",
                "0",
                "--start-row",
                str(total_row_idx),
                "--end-row",
                str(total_row_idx + 1),
                "--start-col",
                "0",
                "--end-col",
                str(col_count),
                "--bold",
                "--bg-color",
                "#FEF3C7",
                "--fg-color",
                "#111827",
            ],
            expect_json=False,
        )
        # Freeze row 1 and autosize
        run_gsheets(
            ["mutate", "freeze", spreadsheet_id, "--sheet-id", "0", "--rows", "1", "--cols", "0"],
            expect_json=False,
        )
        run_gsheets(
            [
                "mutate",
                "autosize",
                spreadsheet_id,
                "--sheet-id",
                "0",
                "--start-col",
                "0",
                "--end-col",
                str(col_count),
            ],
            expect_json=False,
        )

    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit"
    return jsonify(
        {
            "ok": True,
            "spreadsheetId": spreadsheet_id,
            "title": title,
            "spreadsheetUrl": url,
            "message": f"Đã tạo bảng tính '{title}' thành công!",
        }
    )


@app.route("/api/spreadsheet/<raw_id>/export")
def api_export_spreadsheet(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    fmt = request.args.get("format", "xlsx").lower()
    if fmt not in ("xlsx", "csv", "pdf", "ods", "tsv"):
        fmt = "xlsx"
    sheet_name = request.args.get("sheet", "").strip()

    temp_dir = tempfile.mkdtemp()
    out_file = os.path.join(temp_dir, f"google_sheet_{spreadsheet_id[:8]}.{fmt}")

    args = ["readonly", "export", spreadsheet_id, out_file, "--format", fmt]
    if sheet_name and fmt in ("csv", "tsv"):
        args.extend(["--sheet", sheet_name])

    res = run_gsheets(args, expect_json=False)
    if not res["ok"] or not os.path.exists(out_file):
        return jsonify({"ok": False, "error": res.get("error", "Xuất file thất bại.")}), 400

    return send_file(
        out_file,
        as_attachment=True,
        download_name=f"Antigravity_Sheet_{spreadsheet_id[:8]}.{fmt}",
    )


@app.route("/api/spreadsheet/<raw_id>/import", methods=["POST"])
def api_import_file(raw_id):
    spreadsheet_id = extract_spreadsheet_id(raw_id)
    sheet_title = request.form.get("sheet", "").strip()
    mode = request.form.get("mode", "write").strip()  # 'write' or 'append'

    if "file" not in request.files:
        return jsonify({"ok": False, "error": "Chưa chọn file để tải lên."}), 400

    f = request.files["file"]
    filename = (f.filename or "").lower()

    rows = []
    try:
        if filename.endswith(".csv"):
            content = f.read().decode("utf-8-sig", errors="replace")
            reader = csv.reader(StringIO(content))
            rows = [[str(cell) for cell in row] for row in reader]
        elif filename.endswith(".xlsx"):
            import openpyxl

            wb = openpyxl.load_workbook(f, data_only=False)
            ws = wb.active
            for r in ws.iter_rows(values_only=True):
                rows.append(["" if cell is None else str(cell) for cell in r])
        else:
            return jsonify({"ok": False, "error": "Chỉ hỗ trợ file .xlsx hoặc .csv"}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Lỗi đọc file: {str(e)}"}), 400

    if not rows:
        return jsonify({"ok": False, "error": "File không có dữ liệu."}), 400

    op_type = "append" if mode == "append" else "write"
    target_range = format_sheet_range(sheet_title, "A1")
    res = execute_batch(spreadsheet_id, [{"op": op_type, "range": target_range, "data": rows}])
    if not res["ok"]:
        return jsonify(res), 400

    return jsonify(
        {
            "ok": True,
            "rowsImported": len(rows),
            "message": f"Đã đồng bộ {len(rows)} dòng từ '{f.filename}' lên Google Sheets!",
        }
    )


# ==============================================================================
# PHÂN HỆ CHUYÊN DỤNG: PHẦN MỀM QUẢN LÝ KHO VẬT TƯ BĐH TRƯỜNG SƠN 2 (BARCODE ERP)
# ==============================================================================
WAREHOUSE_SPREADSHEET_ID = "1zHRzUrwouFL1L4IaWlrK257bgXhpLFSUR7VsJkgn5Os"


@app.route("/api/warehouse/info")
def api_warehouse_info():
    sid = request.args.get("spreadsheetId", WAREHOUSE_SPREADSHEET_ID).strip() or WAREHOUSE_SPREADSHEET_ID
    dm_res = run_gsheets(["readonly", "read", sid, "'03_DANH_MUC_VT'!A5:O150"])
    nk_res = run_gsheets(["readonly", "read", sid, "'04_NHAT_KY_NHAP_XUAT'!A4:R250"])
    dmc_res = run_gsheets(["readonly", "read", sid, "'02_DANH_MUC_CHUNG'!A5:J20"])

    if not dm_res["ok"]:
        return jsonify(dm_res), 400

    items = []
    for row in dm_res.get("data") or []:
        if len(row) >= 2 and str(row[1]).strip():
            def _val(idx, default=""):
                return row[idx] if idx < len(row) and row[idx] is not None else default
            items.append({
                "stt": _val(0),
                "code": str(_val(1)).strip(),
                "name": str(_val(2)).strip(),
                "unit": str(_val(3, "Cái")).strip(),
                "catCode": str(_val(4, "HM002")).strip(),
                "catName": str(_val(5)).strip(),
                "openQty": float(_val(6, 0) or 0),
                "inQty": float(_val(7, 0) or 0),
                "outQty": float(_val(8, 0) or 0),
                "stockQty": float(_val(9, 0) or 0),
                "minQty": float(_val(10, 0) or 0),
                "avgDaily": float(_val(11, 0) or 0),
                "daysLeft": _val(12, ""),
                "warning": str(_val(13, "AN TOÀN")).strip(),
                "note": str(_val(14, "")).strip(),
            })

    logs = []
    for row in nk_res.get("data") or []:
        if len(row) >= 12 and str(row[1]).strip():
            def _lval(idx, default=""):
                return row[idx] if idx < len(row) and row[idx] is not None else default
            logs.append({
                "stt": _lval(0),
                "voucherNo": str(_lval(1)).strip(),
                "type": str(_lval(2)).strip(),
                "date": str(_lval(3)).strip(),
                "warehouse": str(_lval(4, "BDH")).strip(),
                "person": str(_lval(5)).strip(),
                "machineCode": str(_lval(6)).strip(),
                "partner": str(_lval(7)).strip(),
                "desc": str(_lval(8)).strip(),
                "catCode": str(_lval(9)).strip(),
                "catName": str(_lval(10)).strip(),
                "itemCode": str(_lval(11)).strip(),
                "itemName": str(_lval(12)).strip(),
                "unit": str(_lval(13)).strip(),
                "qty": float(_lval(14, 0) or 0),
                "price": float(_lval(15, 0) or 0),
                "amount": float(_lval(16, 0) or 0),
                "currentStock": _lval(17, 0),
            })

    categories = []
    partners = []
    machines = []
    for row in dmc_res.get("data") or []:
        if len(row) >= 2 and str(row[0]).strip():
            categories.append({"code": str(row[0]).strip(), "name": str(row[1]).strip()})
        if len(row) >= 5 and str(row[3]).strip():
            partners.append({"code": str(row[3]).strip(), "name": str(row[4]).strip()})
        if len(row) >= 9 and str(row[7]).strip():
            machines.append({
                "code": str(row[7]).strip(),
                "name": str(row[8]).strip(),
                "dept": str(row[9]).strip() if len(row) >= 10 else "",
            })

    return jsonify({
        "ok": True,
        "spreadsheetId": sid,
        "spreadsheetUrl": f"https://docs.google.com/spreadsheets/d/{sid}/edit",
        "items": items,
        "logs": logs,
        "categories": categories,
        "partners": partners,
        "machines": machines,
    })


@app.route("/api/warehouse/add-item", methods=["POST"])
def api_warehouse_add_item():
    body = request.get_json(force=True) or {}
    sid = body.get("spreadsheetId", WAREHOUSE_SPREADSHEET_ID).strip() or WAREHOUSE_SPREADSHEET_ID
    code = str(body.get("code", "")).strip()
    name = str(body.get("name", "")).strip()
    unit = str(body.get("unit", "Cái")).strip() or "Cái"
    cat_code = str(body.get("catCode", "HM002")).strip() or "HM002"
    open_qty = float(body.get("openQty", 0) or 0)
    min_qty = float(body.get("minQty", 2) or 2)
    avg_daily = float(body.get("avgDaily", 0.2) or 0.2)
    note = str(body.get("note", "Thêm từ máy quét Barcode")).strip()

    if not code or not name:
        return jsonify({"ok": False, "error": "Mã vật tư và Tên vật tư không được để trống."}), 400

    # Read existing items to check duplicate and find next row index
    dm_res = run_gsheets(["readonly", "read", sid, "'03_DANH_MUC_VT'!A5:B200"])
    existing_rows = dm_res.get("data") or []
    for r in existing_rows:
        if len(r) >= 2 and str(r[1]).strip().lower() == code.lower():
            return jsonify({"ok": False, "error": f"Mã vật tư '{code}' đã tồn tại trong Danh mục!"}), 400

    next_stt = len(existing_rows) + 1
    dm_row_num = next_stt + 4  # starts at row 5
    nxt_row_num = next_stt + 7  # starts at row 8 in 07_BAO_CAO_NXT_DONG

    new_dm_row = [
        next_stt,
        code,
        name,
        unit,
        cat_code,
        f"=IF(E{dm_row_num}=\"\",\"\",IFERROR(VLOOKUP(E{dm_row_num},'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\"))",
        open_qty,
        f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B{dm_row_num},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Nhập kho\")",
        f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B{dm_row_num},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Xuất kho\")",
        f"=G{dm_row_num}+H{dm_row_num}-I{dm_row_num}",
        min_qty,
        avg_daily,
        f"=IF(L{dm_row_num}>0,ROUND(J{dm_row_num}/L{dm_row_num},1),\"\")",
        f"=IF(B{dm_row_num}=\"\",\"\",IF(J{dm_row_num}<=0,\"HẾT HÀNG\",IF(J{dm_row_num}<=K{dm_row_num},\"MUA GẤP\",\"AN TOÀN\")))",
        note,
    ]

    new_nxt_row = [
        next_stt,
        f"='03_DANH_MUC_VT'!B{dm_row_num}",
        f"='03_DANH_MUC_VT'!C{dm_row_num}",
        f"='03_DANH_MUC_VT'!D{dm_row_num}",
        f"='03_DANH_MUC_VT'!G{dm_row_num}+SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B{nxt_row_num},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Nhập kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<\"&$B$4)-SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B{nxt_row_num},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Xuất kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<\"&$B$4)",
        f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B{nxt_row_num},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Nhập kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\">=\"&$B$4,'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<=\"&$D$4)",
        f"=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B{nxt_row_num},'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Xuất kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\">=\"&$B$4,'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<=\"&$D$4)",
        f"=E{nxt_row_num}+F{nxt_row_num}-G{nxt_row_num}",
        f"='03_DANH_MUC_VT'!L{dm_row_num}",
        f"=IF(I{nxt_row_num}>0,ROUND(H{nxt_row_num}/I{nxt_row_num},1),\"\")",
        f"=IF(H{nxt_row_num}<=0,\"HẾT HÀNG\",IF(H{nxt_row_num}<='03_DANH_MUC_VT'!K{dm_row_num},\"MUA GẤP\",\"AN TOÀN\"))",
        f"='03_DANH_MUC_VT'!F{dm_row_num}",
        f"='03_DANH_MUC_VT'!O{dm_row_num}",
    ]

    ops = [
        {"op": "write", "range": f"'03_DANH_MUC_VT'!A{dm_row_num}", "data": [new_dm_row]},
        {"op": "write", "range": f"'07_BAO_CAO_NXT_DONG'!A{nxt_row_num}", "data": [new_nxt_row]},
    ]
    res = execute_batch(sid, ops)
    if not res["ok"]:
        return jsonify(res), 400

    return jsonify({
        "ok": True,
        "message": f"Đã thêm mới mã vật tư '{code} - {name}' vào Danh mục & Báo cáo NXT tự động!",
        "item": {
            "stt": next_stt,
            "code": code,
            "name": name,
            "unit": unit,
            "catCode": cat_code,
            "stockQty": open_qty,
        }
    })


@app.route("/api/warehouse/save-voucher", methods=["POST"])
def api_warehouse_save_voucher():
    body = request.get_json(force=True) or {}
    sid = body.get("spreadsheetId", WAREHOUSE_SPREADSHEET_ID).strip() or WAREHOUSE_SPREADSHEET_ID
    v_type = body.get("type", "Nhập kho").strip()  # "Nhập kho" or "Xuất kho"
    voucher_no = body.get("voucherNo", "").strip()
    date_str = body.get("date", "2026-11-21").strip()
    person = body.get("person", "").strip()
    machine_code = body.get("machineCode", "BDH").strip()
    partner = body.get("partner", "").strip()
    desc = body.get("desc", "").strip()
    cat_code = body.get("catCode", "HM002").strip()
    lines = body.get("lines", [])  # list of {code, qty, price}

    if not voucher_no or not lines:
        return jsonify({"ok": False, "error": "Vui lòng nhập Số phiếu và ít nhất 1 dòng vật tư."}), 400

    nk_res = run_gsheets(["readonly", "read", sid, "'04_NHAT_KY_NHAP_XUAT'!A4:B300"])
    existing_logs = nk_res.get("data") or []
    next_stt = len(existing_logs) + 1
    start_row = next_stt + 3  # starts at row 4

    new_log_rows = []
    for idx, line in enumerate(lines):
        r = start_row + idx
        stt = next_stt + idx
        code = str(line.get("code", "")).strip()
        qty = float(line.get("qty", 0) or 0)
        price = float(line.get("price", 0) or 0)
        if not code or qty <= 0:
            continue
        new_log_rows.append([
            stt,
            voucher_no,
            v_type,
            date_str,
            "BDH",
            person,
            machine_code,
            partner,
            desc,
            f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$E$150,4,FALSE),\"{cat_code}\"))",
            f"=IF(J{r}=\"\",\"\",IFERROR(VLOOKUP(J{r},'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\"))",
            code,
            f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$C$150,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))",
            f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$D$150,3,FALSE),\"\"))",
            qty,
            price,
            f"=IF(O{r}=\"\",0,O{r}*P{r})",
            f"=IF(L{r}=\"\",\"\",IFERROR(VLOOKUP(L{r},'03_DANH_MUC_VT'!$B$5:$J$150,9,FALSE),0))",
        ])

    if not new_log_rows:
        return jsonify({"ok": False, "error": "Không có dòng vật tư hợp lệ để lưu."}), 400

    target_sheet = "05_PHIEU_NHAP_KHO" if v_type == "Nhập kho" else "06_PHIEU_XUAT_KHO"
    voucher_lines_grid = []
    for i in range(8):
        r = 11 + i
        if i < len(lines):
            c_code = str(lines[i].get("code", "")).strip()
            c_qty = float(lines[i].get("qty", 0) or 0)
            c_price = float(lines[i].get("price", 0) or 0)
        else:
            c_code, c_qty, c_price = "", "", ""

        if v_type == "Nhập kho":
            stock_formula = f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$150,9,FALSE),0))"
        else:
            stock_formula = f"=IF(B{r}=\"\",\"\",IF(F{r}>IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$150,9,FALSE),0),\"❌ VƯỢT TỒN (Tồn: \"&IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$150,9,FALSE),0)&\")\",\"✅ Tồn: \"&IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$J$150,9,FALSE),0)))"

        voucher_lines_grid.append([
            i + 1,
            c_code,
            f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$C$150,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))",
            f"=IF(B{r}=\"\",\"\",IFERROR(VLOOKUP(B{r},'03_DANH_MUC_VT'!$B$5:$D$150,3,FALSE),\"\"))",
            c_qty,
            c_qty,
            c_price,
            f"=IF(F{r}=\"\",0,F{r}*G{r})",
            stock_formula,
        ])

    ops = [
        {"op": "write", "range": f"'04_NHAT_KY_NHAP_XUAT'!A{start_row}", "data": new_log_rows},
        {"op": "write", "range": f"'{target_sheet}'!H4:H5", "data": [[voucher_no], [date_str]]},
        {"op": "write", "range": f"'{target_sheet}'!C6:C8", "data": [[person], [desc if v_type == "Nhập kho" else partner], [partner if v_type == "Nhập kho" else desc]]},
        {"op": "write", "range": f"'{target_sheet}'!G6:G7", "data": [[machine_code], [cat_code]]},
        {"op": "write", "range": f"'{target_sheet}'!A11:I18", "data": voucher_lines_grid},
    ]

    res = execute_batch(sid, ops)
    if not res["ok"]:
        return jsonify(res), 400

    return jsonify({
        "ok": True,
        "targetSheet": target_sheet,
        "message": f"Đã lưu phiếu {voucher_no} ({len(new_log_rows)} mặt hàng) vào Sổ Nhật Ký & cập nhật biểu mẫu {target_sheet} trên Google Sheets!",
    })


if __name__ == "__main__":
    print("Starting Antigravity Google Sheets Studio on http://127.0.0.1:5050 ...")
    app.run(host="127.0.0.1", port=5050, debug=False)
