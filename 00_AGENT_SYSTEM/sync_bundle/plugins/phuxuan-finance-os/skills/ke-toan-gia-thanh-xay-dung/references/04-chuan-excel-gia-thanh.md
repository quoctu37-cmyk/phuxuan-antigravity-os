# 04. Chuẩn Thiết kế File Excel Giá thành & Kỹ thuật Tự động hóa

Tài liệu quy định tiêu chuẩn thiết kế kiến trúc Workbook, định dạng, công thức mẫu và nguyên tắc thao tác bằng Python (`openpyxl`, `xlsxwriter`, `pywin32` Excel COM).

---

## 1. Kiến trúc Chuẩn của một Workbook Giá thành

Một file giá thành chuyên nghiệp luôn tổ chức theo luồng **Tham số → Dữ liệu nguồn (Input) → Bảng phân bổ trung gian → Bảng Tổng hợp Giá thành → Giá vốn chi tiết → Kiểm soát (Check)**:

| Thứ tự Sheet | Tên Sheet chuẩn (Gợi ý) | Vai trò |
|---|---|---|
| 1 | `00_THAM_SO` (hoặc `Ke hoach`) | Thông tin dự án, ngày khóa sổ, danh mục Mã khoản mục (`MA_KM`), danh mục Phân khu (`MA_PK`), thông số giả định (lãi suất, đơn giá lương ước tính...). |
| 2 | `01_QUY_CAN` | Danh mục toàn bộ lô/căn của phân khu: Mã căn, Mẫu căn, DT đất, DT chiếm đất, GFA từng tầng, Tổng GFA, Đơn giá phân bổ và Giá vốn từng căn. |
| 3 | `02_TMDT_FS` / `02_TMDT_CT` | Tổng mức đầu tư được duyệt / Dự toán chi tiết A-B; gắn cột `MA_KM` và cột `TRANG_THAI_HD` (`Đã ký hợp đồng` / `Chưa ký hợp đồng`). |
| 4 | `03_HD_NT` | Bảng tổng hợp Hợp đồng & Giá trị nghiệm thu lũy kế (trước VAT) của toàn dự án, phân bổ ngang theo từng Phân khu (`KS01`..`BT01`, `BT02`...). |
| 5 | `04_LAI_VAY` | Bảng theo dõi giải ngân – trả nợ vay và ước tính lãi vay vốn hóa theo từng kỳ. |
| 6 | `05_GIA_THANH` | **Bảng Tổng hợp Giá thành Phân khu** (Dự toán A-B \| Thực tế 241/154 \| Trích trước HĐ & TMĐT \| Tổng giá thành \| Đơn giá/m2 đất & GFA). |
| 7 | `99_KIEM_TRA` | Bảng tổng hợp tất cả các chỉ tiêu đối chiếu chéo (Reconciliation Dashboard) – tất cả phải trả về `OK` (chênh lệch = 0). |

---

## 2. Quy ước Định dạng & Màu sắc Kế toán

1. **Font chữ:** `Times New Roman` hoặc `Arial` (thống nhất 1 font trong toàn bộ file; cỡ chữ 10–11 cho bảng dữ liệu, 13–14 In đậm cho tiêu đề bảng).
2. **Mã màu theo vai trò ô:**
   - **Ô nhập liệu / Tham số (Input):** Chữ xanh đậm (`#0000CC`) hoặc nền vàng kem nhạt (`#FFF2CC`).
   - **Ô công thức tính toán (Formula):** Chữ đen (`#000000`), nền trắng.
   - **Dòng Tổng cộng cấp 1 (Header Group A, B, C...):** In đậm, nền xanh nhạt (`#D9E1F2` hoặc `#DDEBF7`).
   - **Dòng Tổng cộng toàn bảng:** In đậm, nền xanh đậm (`#1F4E78`), chữ trắng (`#FFFFFF`) hoặc viền kép dưới (`Double bottom border`).
   - **Cột Kiểm tra (Check):** Dùng Conditional Formatting: nếu `ABS(Check) > 1` thì tô nền đỏ nhạt (`#FFC7CE`), chữ đỏ đậm (`#9C0006`).
3. **Định dạng số (Number Format):**
   - Tiền VNĐ: `#,##0;(#,##0);"-"` (không để số lẻ thập phân cho tiền đồng).
   - Diện tích ($m^2$): `#,##0.00;(#,##0.00);"-"`
   - Tỷ lệ / Hệ số (%): `0.00%`
   - Ngày tháng: `dd/mm/yyyy`

---

## 3. Quy tắc Viết Công thức Excel Giá thành (Bắt buộc tuân thủ)

1. **Dùng `SUBTOTAL(9, ...)` cho các nhóm phân cấp có dòng con:**
   - Ở các dòng nhóm `C`, `D`, `E`, `F`, dùng `=SUBTOTAL(9, D13:D16)` và ở dòng Tổng cộng toàn bảng có thể dùng `=SUBTOTAL(9, D10:D29)` (nếu tất cả các nhóm đều dùng `SUBTOTAL(9,...)`) hoặc `=SUM(D10, D11, D12, D17, D23, D26, D29)`.
   - **Cấm trộn lẫn** một số nhóm dùng `SUM` và một số nhóm dùng `SUBTOTAL(9,...)` nếu dòng Tổng cộng dùng `SUBTOTAL(9,...)` vì sẽ làm thiếu nhóm dùng `SUM`.
2. **Dùng khóa `MA_KM` thay vì tên khoản mục tiếng Việt khi `SUMIFS`:**
   - Nếu file cũ đang `SUMIFS` theo tên khoản mục (cột `B`), phải kiểm tra `TRIM` và đối chiếu 1-1 tên khoản mục giữa các sheet (`Giá thành`, `HĐ_NT`, `TMDT FS`, `TMDT 15.7`). Khi xây dựng file mới, luôn thêm cột `Mã KM` (`A`, `B`, `C.01`...) để `SUMIFS` tuyệt đối chính xác.
3. **Giới hạn phạm vi dòng trong `SUMIFS` thay vì cả cột `$X:$X` khi bảng lớn:**
   - Ví dụ `=SUMIFS(HĐ_NT!$J$6:$J$500, HĐ_NT!$A$6:$A$500, $A13)` giúp file nhẹ và không cộng nhầm dòng Tổng cộng ở dòng 5 (`HĐ_NT!$J$5`) nếu ai đó vô tình gõ trùng nhãn ở dòng tổng.
4. **Xử lý làm tròn khi phân bổ (plug rounding difference ở dòng cuối):**
   - Với các dòng $1 \dots n-1$: `=ROUND(Tổng_cần_phân_bổ * Tiêu_thức_i / Tổng_tiêu_thức, 0)`
   - Với dòng cuối $n$: `=Tổng_cần_phân_bổ - SUM(Dòng_1:Dòng_n-1)` (hoặc giữ nguyên số thực không `ROUND` ở dòng chi tiết và kiểm soát bằng `ABS(Tổng_phân_bổ - Tổng_gốc) < 1`).
5. **Không bao giờ gán số cứng trong công thức:**
   - Sai: `=22*400000000` (người đọc không biết 22 là 22 tháng hay 22 nhân sự, 400tr là gì).
   - Đúng: Đặt ô `Số tháng ước tính = 22`, `Chi phí lương/tháng = 400,000,000` ở vùng tham số hoặc cột phụ có tiêu đề rõ ràng, rồi nhân hai ô đó.

---

## 4. Nguyên tắc Kỹ thuật khi Xử lý File Excel bằng Python

Trên máy của anh đã có đầy đủ: **Excel 2016+ COM (`pywin32`)**, **`openpyxl`**, **`xlsxwriter`**, **`pandas`**. Hãy chọn đúng công cụ theo tình huống:

| Tình huống | Công cụ bắt buộc | Lý do |
|---|---|---|
| **Đọc nhanh công thức & giá trị** | `scripts/xl_dump.py` (`openpyxl`) | Nhanh, đọc song song `data_only=False` (công thức) và `data_only=True` (giá trị). |
| **Kiểm toán kỹ thuật toàn file** | `scripts/xl_audit.py` (`openpyxl`) | Quét 100% ô công thức tìm lỗi `#REF!`, số cứng, lệch SUM, Defined Names rác, External Links. |
| **Sửa file có sẵn của anh** (như file MHO 79 Villa có 71 External Links & 12.069 Defined Names) | **Excel COM (`pywin32`)** hoặc `scripts/xl_recalc.py` | **Tuyệt đối không dùng `openpyxl.save()` đè lên file phức tạp có External Links** vì `openpyxl` sẽ làm đứt/hỏng External Links và mất một số thuộc tính in ấn. Dùng Excel COM mở file, sửa công thức, `CalculateFullRebuild()`, và `SaveAs` sang file mới. |
| **Tạo mới hoàn toàn một file chuẩn** | `scripts/build_costing_template.py` hoặc script `xlsxwriter` / `openpyxl` + chạy `xl_recalc.py` | Tạo cấu trúc, định dạng đẹp, sau đó mở bằng Excel COM (`xl_recalc.py`) để Excel tính toán và lưu giá trị cache vào từng ô trước khi gửi cho anh. |
