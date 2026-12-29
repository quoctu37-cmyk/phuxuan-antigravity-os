"""
Khung Workflow Liên hoàn chuẩn Antigravity (`run_workflow`):
Chuỗi 4 Agent Phú Xuân: A1 (Intake) -> A2 (Đối chiếu) -> A3 (CFO/Giá thành) -> B (QA Kiểm toán Excel COM).

Truyền đầu vào qua `Args` khi gọi `run_workflow`:
{
    "input_dir": "C:\\Users\\QUOC TU\\Documents\\antigravity\\00_INBOX_CHUNG_TU\\01_CONG_NO_VAT_TU",
    "output_dir": "C:\\Users\\QUOC TU\\Documents\\antigravity\\BÁO CÁO\\TỔNG HỢP KHO\\2. ĐỐI CHIẾU CÔNG NỢ\\Output_Batch",
    "period": "11/2026",
    "projects": ["TS2", "TBA Nam Cam"]
}
"""

input_dir = args.get(
    "input_dir",
    r"C:\Users\QUOC TU\Documents\antigravity\00_INBOX_CHUNG_TU\01_CONG_NO_VAT_TU",
)
output_dir = args.get(
    "output_dir",
    r"C:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO\2. ĐỐI CHIẾU CÔNG NỢ",
)
period = args.get("period", "Kỳ hiện tại")
projects = args.get("projects", [])

log(f"Bắt đầu Pipeline Phú Xuân | Kỳ: {period} | Input: {input_dir}")

# ==============================================================================
# PHASE 1: A1 - THỦ KHO SỐ HÓA (INTAKE & OCR)
# ==============================================================================
phase("A1. Thủ kho Số hóa (Intake & Kiểm kê đầu vào)")
intake_schema = {
    "type": "object",
    "properties": {
        "files_found": {"type": "array", "items": {"type": "string"}},
        "detected_projects": {"type": "array", "items": {"type": "string"}},
        "staging_summary": {"type": "string"},
        "issues": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["files_found", "detected_projects", "staging_summary", "issues"],
}
intake = await agent(
    f"""Vai trò: A1 - Thủ kho Số hóa (Intake & OCR Clerk).
Nhiệm vụ:
1. Kiểm kê toàn bộ file đầu vào (Excel, PDF, ảnh) trong `{input_dir}` cho kỳ {period}. Không sửa hay xóa file gốc.
2. Xác định danh sách dự án/công ty con (gợi ý: {projects if projects else 'tự phát hiện từ tên file/nội dung'}).
3. Ghi nhận mọi thiếu sót đầu vào (file lỗi, thiếu hóa đơn, ảnh mờ, lệch kỳ) vào `issues`.
4. Trả kết quả đúng JSON schema.""",
    schema=intake_schema,
    role="A1. Thủ kho Số hóa (Intake)",
    model="flash",
)
log(f"A1 hoàn tất: {len(intake['files_found'])} file | Dự án: {intake['detected_projects']}")

target_projects = projects if projects else (intake["detected_projects"] or ["TONG_HOP"])

# ==============================================================================
# PHASE 2: A2 - ĐỐI CHIẾU CÔNG NỢ & LẬP BIỂU MẪU (CHẠY SONG SONG THEO DỰ ÁN)
# ==============================================================================
phase("A2. Chuyên viên Đối chiếu Công nợ (Song song theo dự án)")
recon_schema = {
    "type": "object",
    "properties": {
        "project": {"type": "string"},
        "output_files": {"type": "array", "items": {"type": "string"}},
        "actual_value_no_vat": {"type": "number"},
        "tax_invoice_value": {"type": "number"},
        "discrepancies": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["project", "output_files", "discrepancies", "summary"],
}

recon_results = await parallel(
    target_projects,
    lambda proj: agent(
        f"""Vai trò: A2 - Chuyên viên Đối chiếu Công nợ & Vật tư.
Đọc và tuân thủ skill `doi-chieu-cong-no-ho-so-thanh-toan-vat-tu`.
Dự án phụ trách: {proj} | Kỳ: {period}
Nguồn đầu vào: `{input_dir}` (tổng hợp từ A1: {intake['staging_summary']})
Thư mục xuất kết quả: `{output_dir}` (tạo file mới gắn ngày YYYYMMDD_, tuyệt đối không ghi đè file gốc).
Yêu cầu:
- Đối chiếu 3 chiều: Biên bản bàn giao <-> Báo giá/Tổng hợp <-> Hóa đơn GTGT (8%/10%).
- Tách rõ Giá trị Thực tế (chưa thuế) và Giá trị Thuế; xuất biểu mẫu trình ký (0008B/0009B/BB đối chiếu/ĐNTT 04a-KT) bằng công thức sống 100%.
- Trả về danh sách đường dẫn tuyệt đối của các file đã xuất và mọi chênh lệch phát hiện.""",
        schema=recon_schema,
        role=f"A2. Đối chiếu - {proj}",
    ),
)
all_excel_files = [
    f for r in recon_results for f in r["output_files"] if f.lower().endswith((".xlsx", ".xlsm"))
]
log(f"A2 hoàn tất {len(recon_results)} dự án | Tổng file Excel xuất ra: {len(all_excel_files)}")

# ==============================================================================
# PHASE 3: A3 - KIỂM SOÁT CFO & GIÁ THÀNH
# ==============================================================================
phase("A3. Kế toán Giá thành & Kiểm soát CFO")
cfo_schema = {
    "type": "object",
    "properties": {
        "approval_tier_alerts": {"type": "array", "items": {"type": "string"}},
        "overhaul_or_norm_alerts": {"type": "array", "items": {"type": "string"}},
        "accounting_notes": {"type": "string"},
        "ready_for_qa": {"type": "boolean"},
    },
    "required": ["approval_tier_alerts", "overhaul_or_norm_alerts", "accounting_notes", "ready_for_qa"],
}
cfo_review = await agent(
    f"""Vai trò: A3 - Kế toán Giá thành & Kiểm soát Chi phí (CFO Controller).
Đọc và áp dụng skill `tai-chinh-thanh-toan-kiem-soat-chi-phi-xd` và `ke-toan-gia-thanh-xay-dung`.
Dữ liệu từ A2: {recon_results}
Kiểm tra:
1. Phân cấp thẩm quyền phê duyệt (ngưỡng 50% - 75% - 100%).
2. Ngưỡng đại tu máy thi công (>= 4.000 giờ hoặc >= 150 triệu đồng) & định mức tiêu hao vật tư/nhiên liệu.
3. Gợi ý hạch toán chuẩn (TK 621/622/623/627/154/335/136/336 theo TT 99/2025/TT-BTC) và rủi ro xuất toán chi phí.""",
    schema=cfo_schema,
    role="A3. CFO & Giá thành",
)
log(f"A3 hoàn tất | Cảnh báo thẩm quyền: {len(cfo_review['approval_tier_alerts'])}")

# ==============================================================================
# PHASE 4: B - KIỂM TOÁN ĐỘC LẬP (QA GATEKEEPER - EXCEL COM THẬT + AUTO-FIX)
# ==============================================================================
phase("B. Kiểm toán Độc lập (QA Gatekeeper - Excel COM)")
qa_schema = {
    "type": "object",
    "properties": {
        "gate_status": {"type": "string", "enum": ["PASS", "FAIL"]},
        "error_cells_count": {"type": "integer"},
        "failed_files": {"type": "array", "items": {"type": "string"}},
        "audit_report": {"type": "string"},
    },
    "required": ["gate_status", "error_cells_count", "failed_files", "audit_report"],
}

qa_agent = agent(
    """Vai trò: B - Kiểm toán Độc lập (QA Gatekeeper).
Đọc và tuân thủ tuyệt đối skill `kiem-tra-hoan-thien-ket-qua`.
Chạy `python "$env:USERPROFILE\\.gemini\\config\\skills\\kiem-tra-hoan-thien-ket-qua\\scripts\\verify_completion_gate.py" "<file>"` trên TỪNG file Excel.
Chỉ trả về `PASS` khi 100% file đạt 0 ô lỗi công thức và chênh lệch đối chiếu chéo = 0.""",
    role="B. Kiểm toán Độc lập (QA)",
)

qa_result = await qa_agent(
    f"Nghiệm thu toàn bộ file Excel sau: {all_excel_files}. Nếu danh sách rỗng thì ghi rõ trong audit_report.",
    schema=qa_schema,
)

# Vòng Auto-Fix nếu FAIL (tối đa 1 lượt tự động sửa rồi tái kiểm toán)
if qa_result["gate_status"] == "FAIL" and qa_result["failed_files"]:
    phase("B-Fix. Vòng lặp Tự sửa & Tái kiểm toán (Auto-Fix Loop)")
    log(f"QA phát hiện lỗi ({qa_result['error_cells_count']} ô) -> Kích hoạt Auto-Fix...")
    await agent(
        f"""Sửa triệt để toàn bộ lỗi công thức / lệch đối chiếu mà QA báo cáo:
Báo cáo lỗi: {qa_result['audit_report']}
File cần sửa: {qa_result['failed_files']}""",
        schema={"type": "string"},
        role="A2-Fix. Sửa lỗi hồ sơ",
    )
    qa_result = await qa_agent(
        f"Tái kiểm toán toàn bộ file sau khi sửa: {qa_result['failed_files']}",
        schema=qa_schema,
    )

del qa_agent

# ==============================================================================
# TỔNG HỢP BÁO CÁO ĐIỀU HÀNH CHO ANH
# ==============================================================================
phase("Tổng hợp Báo cáo Điều hành (Executive Summary)")
print("=== BÁO CÁO PIPELINE PHÚ XUÂN ===")
print(f"Kỳ xử lý           : {period}")
print(f"Dự án đã chạy      : {target_projects}")
print(f"File Excel đầu ra  : {all_excel_files}")
print(f"Cảnh báo CFO       : {cfo_review['approval_tier_alerts'] + cfo_review['overhaul_or_norm_alerts']}")
print(f"Trạng thái QA Gate : {qa_result['gate_status']} (Số ô lỗi: {qa_result['error_cells_count']})")
print(f"Biên bản nghiệm thu: {qa_result['audit_report']}")
