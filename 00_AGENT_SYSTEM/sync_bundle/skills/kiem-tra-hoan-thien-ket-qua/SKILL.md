---
name: kiem-tra-hoan-thien-ket-qua
description: >-
  Skill chốt chặn chất lượng bắt buộc (Quality & Completion Gate): tự động kiểm tra đa tầng
  (đối chiếu yêu cầu, kiểm tra công thức Excel bằng Excel COM thật, đối chiếu chéo số liệu kế toán - giá thành,
  kiểm tra định dạng trình bày), tự động sửa lỗi và hoàn thiện cho đến khi đúng 100% (PASS) rồi mới được phép
  báo cáo hoàn thành công tác cho người dùng. Luôn kích hoạt skill này trước khi kết thúc mọi tác vụ tính toán,
  lập báo cáo, sửa hoặc xây dựng file Excel kế toán - giá thành.
---

# Quy trình Kiểm tra – Hoàn thiện – Nghiệm thu Bắt buộc Trước Khi Hoàn thành (Completion Gate)

## 1. Nguyên tắc Tối thượng ("Đúng 100% mới được báo cáo Hoàn thành")

1. **Cấm báo cáo hoàn thành sớm:** Không bao giờ được trả lời *"Em đã làm xong"* ngay sau khi vừa tạo hoặc sửa file mà **chưa chạy kiểm tra thực tế và đối chiếu số liệu**.
2. **Vòng lặp Tự sửa lỗi (Làm → Kiểm tra → Sửa → Kiểm tra lại):**
   - Nếu phát hiện bất kỳ lỗi công thức (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`), lệch số tổng ngang – dọc, lệch giữa các sheet (`SUMIFS` sót mã), trích trước âm, hoặc sai yêu cầu của anh → **phải tự sửa ngay và chạy kiểm tra lại** cho đến khi đạt `PASS`.
3. **Chỉ dừng khi cần quyết định nghiệp vụ từ anh:** Nếu phát hiện dữ liệu đầu vào thiếu hoặc mâu thuẫn về chủ trương (ví dụ: chưa rõ tiêu thức phân bổ hay phiên bản TMĐT), phải báo rõ trạng thái **"ĐANG TẠM DỪNG CHỜ XÁC NHẬN"** kèm số liệu cụ thể, không được tự ý "ép số cho khớp".

---

## 2. Quy trình Nghiệm thu 5 Bước Khép kín

Chi tiết đầy đủ các chỉ tiêu kiểm tra nằm tại [references/quy-trinh-nghiem-thu-4-tang.md](references/quy-trinh-nghiem-thu-4-tang.md). Tóm tắt 5 bước bắt buộc:

```
[Bước 1: Rà yêu cầu] ──► [Bước 2: Chạy verify_completion_gate.py] ──► [Bước 3: Đối chiếu nghiệp vụ]
                                        │                                           │
                                        ▼ (Nếu có lỗi / lệch số)                     ▼
                              [Bước 4: Sửa lỗi & Hoàn thiện file] ◄─────────────────┘
                                        │
                                        ▼ (Khi đạt 100% PASS)
                        [Bước 5: Xuất Biên bản Nghiệm thu & Bàn giao]
```

### Bước 1 – Đối chiếu 100% Yêu cầu của Anh (Requirement Traceability)
- Liệt kê lại từng ý anh đã yêu cầu trong prompt.
- Kiểm tra file/kết quả đã đáp ứng đủ từng ý chưa (đủ sheet, đủ cột, đúng kỳ số liệu, đúng đối tượng dự án/phân khu/hạng mục).

### Bước 2 – Chạy Script Kiểm định Tự động bằng Excel Thật (`verify_completion_gate.py`)
Luôn chạy lệnh sau trên mọi file Excel vừa tạo hoặc vừa chỉnh sửa:

```powershell
$env:PYTHONIOENCODING="utf-8"
python "$env:USERPROFILE\.gemini\config\skills\kiem-tra-hoan-thien-ket-qua\scripts\verify_completion_gate.py" "duong_dan_file.xlsx"
```

Script này sẽ tự động:
1. Mở file bằng **Microsoft Excel COM thật**, chạy `CalculateFullRebuild()` để tính toán lại toàn bộ công thức.
2. Quét 100% các ô trên mọi sheet để tìm lỗi `#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`, `#NUM!`, `#NULL!`.
3. Kiểm tra các dòng `Tổng cộng` / `SUM` / `SUBTOTAL` xem giá trị có bằng0 (do quên tính cache) hoặc lỗi tham chiếu vòng (Circular Reference) không.
4. Kiểm tra tất cả các ô kiểm soát (`Check`, `Checking`, `Chênh lệch`, hoặc sheet `99_KIEM_TRA`): nếu có ô kiểm tra lệch `>= 1 đồng` hoặc báo lỗi, script sẽ báo **`[GATE: FAIL]`** (mã thoát `2`).
5. Quét các khóa `SUMIFS` giữa các sheet để phát hiện khoản mục bị rớt (Orphan Keys) do gõ lệch tên/mã.

### Bước 3 – Kiểm toán Nghiệp vụ Kế toán Trưởng & Giá thành
Ngay cả khi không có lỗi kỹ thuật Excel, bắt buộc kiểm tra 5 câu hỏi nghiệp vụ sau:
1. **Tổng ngang = Tổng dọc?** (Trên bảng Tổng hợp giá thành: `Thực tế + Trích trước = Tổng giá thành` ở cả từng dòng khoản mục lẫn dòng Tổng cộng).
2. **Tổng phân bổ = Tổng nguồn?**
   - Tổng giá trị HĐ và Nghiệm thu lấy sang Bảng Giá thành có khớp với sheet `HĐ_NT` / Sổ `241/154` / Sổ `621..627` không?
   - Tổng giá vốn phân bổ cho toàn bộ Quỹ căn (`SUM` các căn) có bằng đúng Tổng giá thành phân khu (`Chênh lệch = 0`) không?
3. **Có khoản chi phí nào bị tính trùng hoặc bỏ sót không?** (Đặc biệt giữa *Trích trước theo HĐ* và *Trích trước theo TMĐT*, hoặc dòng `SUM` nhóm cha bỏ sót dòng con mới chèn).
4. **Các công thức ước tính (lãi vay, lương, chi phí chung) có hợp lý không?** (Số ngày tính lãi giữa các kỳ liên tiếp không bị `+1` trùng ngày; không chứa số cứng vô căn cứ).
5. **Định dạng trình bày đã chuẩn chưa?** (Số tiền có dấu phân cách hàng nghìn `#,##0`, diện tích `#,##0.00`, cột đủ rộng không bị `###`, có cố định dòng tiêu đề `Freeze Panes`).

### Bước 4 – Tự động Sửa & Hoàn thiện (Auto-Fix Loop)
- Nếu Bước 2 hoặc Bước 3 phát hiện bất kỳ điểm chưa đạt nào:
  1. Xác định chính xác ô/công thức bị sai.
  2. Sửa lại công thức/cấu trúc (sử dụng Excel COM nếu file có External Links/Defined Names, hoặc tạo lại file nếu là file mới).
  3. Chạy lại `verify_completion_gate.py` cho đến khi nhận được kết quả **`[GATE: PASS - ĐỦ ĐIỀU KIỆN HOÀN THÀNH]`**.

### Bước 5 – Xuất Bảng Nghiệm thu khi Báo cáo Hoàn thành
Khi mọi kiểm tra đã đạt `PASS`, trong phản hồi gửi anh luôn đính kèm khung **Kết quả Nghiệm thu Chất lượng**:
- **Trạng thái Gate:** `PASS (0 lỗi công thức, 0 lệch đối chiếu)`
- **Các chỉ tiêu kiểm soát chính:** Nêu rõ Tổng dự toán, Tổng thực tế, Tổng trích trước, Tổng giá thành, Tổng phân bổ quỹ căn và Chênh lệch (`= 0`).
- **Danh sách các điểm đã hoàn thiện/sửa lỗi** (trước vs sau).
- **Link file kết quả** để anh mở kiểm tra ngay.
