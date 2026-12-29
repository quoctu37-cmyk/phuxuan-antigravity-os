---
name: quy-chuan-font-chu-times-new-roman
description: >-
  Quy chuẩn bắt buộc về phông chữ Times New Roman cho mọi tài liệu Excel (.xlsx),
  Word (.docx), PDF và biểu mẫu trình ký (hành chính, nhân sự, tài chính, kế toán,
  kho, giá thành, công nợ). Luôn kích hoạt skill này khi tạo mới, chỉnh sửa, định dạng
  hoặc chuẩn hóa bất kỳ file Excel, Word hay báo cáo in ấn nào cho người dùng.
---

# Quy chuẩn Phông chữ Times New Roman

Áp dụng thống nhất phông chữ **`Times New Roman`** (chuẩn văn bản hành chính Việt Nam theo Nghị định 30/2020/NĐ-CP và biểu mẫu trình ký Công ty) cho **100% file Excel (`.xlsx`), Word (`.docx`) và PDF** được tạo mới hoặc chỉnh sửa.

## 1. Bảng Cỡ chữ Tiêu chuẩn

### A. Đối với Excel (`.xlsx`)
- **Phông chữ mặc định toàn Workbook (`Normal` style):** `Times New Roman`, cỡ `11` (bắt buộc cập nhật `Normal` style để các ô người dùng nhập thêm sau này vẫn tự động là `Times New Roman`).
- **Tiêu đề chính của sheet (dòng 1):** `Times New Roman`, cỡ `14`, **Đậm** (`bold=True`).
- **Tiêu đề mục / phân khu (I, II, A, B...):** `Times New Roman`, cỡ `11` hoặc `12`, **Đậm**.
- **Tiêu đề cột bảng (Header):** `Times New Roman`, cỡ `10` hoặc `11`, **Đậm**, căn giữa, `wrap_text=True`.
- **Dữ liệu chi tiết & Công thức:** `Times New Roman`, cỡ `11` (hoặc `10` với bảng rất nhiều cột), thường.
- **Dòng Tổng cộng / Cộng nhóm:** `Times New Roman`, cỡ `11`, **Đậm**.
- **Ghi chú / Chú thích / Hạng mục phụ:** `Times New Roman`, cỡ `10` hoặc `11`, *Nghiêng*.

### B. Đối với Word (`.docx`) & Văn bản trình ký
- **Phông chữ toàn văn bản (`Normal` style & mọi Run/Table/Header/Footer):** `Times New Roman` (kể cả thuộc tính `w:ascii`, `w:hAnsi`, `w:cs`, `w:eastAsia`).
- **Quốc hiệu / Tên cơ quan / Tiêu đề văn bản:** `13–14pt`, **Đậm**.
- **Nội dung chính:** `13pt` (hoặc `12–13pt`), giãn dòng `1.15–1.3`, lề chuẩn A4.
- **Bảng biểu & Ghi chú:** `11–12pt`.

## 2. Quy tắc Bắt buộc khi Viết Code Tạo File

1. **Khi dùng `openpyxl`:**
   - Định nghĩa hằng số `FONT_NAME = "Times New Roman"` ngay đầu script và truyền `name=FONT_NAME, scheme=None` vào **mọi** đối tượng `Font(...)`.
   - **LỖI PHỔ BIẾN CẦN TRÁNH:** Trong `openpyxl`, font mặc định có thuộc tính `scheme="minor"` (Theme Font) và `wb._named_styles` là danh sách (không phải dict). Nếu chỉ gán `font.name = "Times New Roman"` mà quên xóa `font.scheme = None` và quên duyệt `for ns in wb._named_styles:`, Microsoft Excel sẽ bỏ qua `Times New Roman` và vẫn hiển thị `Arial`/`Calibri`!
   - Luôn chạy `apply_times_new_roman.py --check --com "<file.xlsx>"` để xác minh trên **Excel COM thật** rằng 100% ô hiển thị đúng `Times New Roman`.
   - Do `Times New Roman` có độ rộng/chiều cao khác `Calibri`, luôn căn lề (`vertical="center"`), đặt chiều cao dòng đủ đệm cho `wrap_text` và cấu hình in ấn A4 (`FitToPagesWide = 1`) sạch đẹp.
2. **Khi dùng `python-docx`:**
   - Thiết lập `doc.styles['Normal'].font.name = 'Times New Roman'` và set thêm `rFonts` (`w:eastAsia`, `w:cs`) trong XML để hiển thị đúng tiếng Việt có dấu trên mọi phiên bản Word.
3. **Khi chuyển đổi file có sẵn:**
   - Chạy script tiện ích đi kèm tại [scripts/apply_times_new_roman.py](./scripts/apply_times_new_roman.py):
     ```powershell
     $env:PYTHONIOENCODING="utf-8"
     python "$env:USERPROFILE\.gemini\config\skills\quy-chuan-font-chu-times-new-roman\scripts\apply_times_new_roman.py" "<input_file>" "<output_file>"
     ```
   - Không ghi đè file gốc đang bị mở hoặc nằm trong thư mục dữ liệu đầu vào (`1. Dữ liệu đầu vào`, `01_RAW`, `00_INBOX_CHUNG_TU`).

## 3. Bước Xác minh Bắt buộc

1. Kiểm tra lại file bằng chế độ `--check` của script:
   ```powershell
   python "$env:USERPROFILE\.gemini\config\skills\quy-chuan-font-chu-times-new-roman\scripts\apply_times_new_roman.py" --check "<duong_dan_file>"
   ```
   Yêu cầu kết quả: **`0` ô / run khác `Times New Roman`**.
2. Đối với mọi file Excel `.xlsx`, sau khi đổi font vẫn **bắt buộc** chạy nghiệm thu `verify_completion_gate.py` bằng Excel COM thật để xác nhận `[PASS]` (0 lỗi công thức, 0 lệch đối chiếu).
