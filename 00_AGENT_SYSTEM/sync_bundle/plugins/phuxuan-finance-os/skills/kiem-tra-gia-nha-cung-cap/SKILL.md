---
name: kiem-tra-gia-nha-cung-cap
description: >-
  Chuyên gia Kiểm tra & Kiểm soát Giá Nhà cung cấp (vật tư, thiết bị, vật liệu xây dựng, phụ tùng,
  gia công cơ khí, bảo dưỡng sửa chữa, nhiên liệu, vận chuyển) so với giá thị trường và lịch sử mua hàng.
  Kích hoạt skill này khi người dùng yêu cầu: kiểm tra đơn giá báo giá/hóa đơn NCC có cao hay thấp bất thường,
  phát hiện rủi ro đội giá hoặc hàng giả/kém chất lượng giá rẻ, tổng hợp thư viện giá lịch sử qua các đợt,
  đối chiếu giá thị trường từ nhiều nguồn (CBG, báo giá cạnh tranh, hãng, hợp đồng cũ, web), xếp hạng NCC
  hoặc lập báo cáo kiểm tra giá tại thư mục 12. KIỂM TRA GIÁ.
---

# Kiểm tra & Kiểm soát Giá Nhà cung cấp so với Giá Thị trường (Phú Xuân Standard)

## 1. Nguyên tắc Vận hành & Chốt chặn Dừng (Hard-Stop)

1. **Không bao giờ kết luận suông hoặc bịa giá thị trường:** Mọi đơn giá tham chiếu đưa vào `03_GIA_THI_TRUONG` bắt buộc có **Loại nguồn**, **Ngày giá** và **Link/Số văn bản/File bằng chứng** thực tế. Nếu chưa có nguồn giá thị trường cho mặt hàng nào, giữ nguyên trạng thái **`XÁM - THIẾU GIÁ THAM CHIẾU`** và liệt kê cho anh biết cần lấy thêm báo giá nào — tuyệt đối không tự ước đoán giá để ép ra `XANH`.
2. **Kiểm soát rủi ro hai chiều (Giá cao & Giá thấp bất thường):**
   - **Giá cao (`ĐỎ - GIÁ CAO` / `VÀNG - GIÁ CAO`):** Nguy cơ đội giá, thất thoát, bị Tập đoàn xuất toán. Tính `Giá trần chấp nhận = Giá chuẩn × (1 + Ngưỡng Vàng cao)` và `Tiền đề nghị giảm trừ`.
   - **Giá thấp (`ĐỎ - GIÁ THẤP BẤT THƯỜNG` / `VÀNG - GIÁ THẤP`):** Nguy cơ hàng giả, sai quy cách, vật tư tái chế, hoặc thiếu khối lượng ngầm $\rightarrow$ yêu cầu kiểm tra CO/CQ, tem hãng, nghiệm thu thực tế trước khi thanh toán.
3. **Liên kết Kỷ luật Tài chính Phú Xuân:**
   - Khoản mục trọng yếu ($\ge 20$ triệu đ/dòng) bắt buộc có $\ge 3$ nguồn giá thị trường độc lập (không tính `LS`).
   - Dòng sửa chữa/gia công (`SC`/`GC`) có thành tiền $\ge 150.000.000$ đ/lần $\rightarrow$ gắn cờ **`CHẠM NGƯỠNG ĐẠI TU`** để tách luồng Tờ trình Đại tu.
   - Khi `kiem_tra_gia.py report` trả `Exit Code 3` (còn dòng `ĐỎ` hoặc `LỖI MÃ NHÓM`), **DỪNG** không chuyển sang bước lập hồ sơ thanh toán (`doi-chieu-cong-no-ho-so-thanh-toan-vat-tu`), báo cáo ngay cho anh danh sách ngoại lệ.
4. **Chốt chặn Kiểm toán Excel COM:** Mọi file `.xlsx` sinh ra phải chạy `verify_completion_gate.py "<file.xlsx>" --save-recalc` đạt **`[GATE: PASS]`** (0 ô lỗi, 100% dòng `CHK-` = `KHỚP`).

---

## 2. Cấu trúc Dữ liệu tại `12. KIỂM TRA GIÁ`

Thư mục dự án: `C:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO\12. KIỂM TRA GIÁ`

- `00_QUY_TRINH\QUY_TRINH_KIEM_TRA_KIEM_SOAT_GIA_NCC.md` — Quy trình 5 bước, bảng ngưỡng 10 nhóm hàng, ma trận xếp hạng NCC.
- `01_DU_LIEU_DAU_VAO\<Đợt>\` — File báo giá NCC và file nhập liệu trung gian (`YYYYMMDD_NhapLieu_KiemTraGia_<Dot>.xlsx`).
- `02_GIA_THAM_CHIEU_THI_TRUONG\` — Lưu PDF báo giá cạnh tranh, công bố giá Sở XD, bảng giá hãng, ảnh chụp web.
- `03_KET_QUA_KIEM_TRA\<Đợt>\` — File kết quả đối chiếu 9 sheet (`YYYYMMDD_KiemTraGia_<Dot>.xlsx`).
- `04_THU_VIEN_GIA\THU_VIEN_GIA_LICH_SU.xlsx` — Thư viện tổng hợp giá các đợt báo giá lịch sử & cảnh báo biến động giá (`>10%` hoặc biên độ `>20%`).
- `05_MAU_BIEU\Mau_nhap_lieu_kiem_tra_gia.xlsx` — Mẫu nhập liệu trống.

---

## 3. Công cụ Tự động hóa (`scripts/kiem_tra_gia.py`)

Đường dẫn script: `C:\Users\QUOC TU\.gemini\config\plugins\phuxuan-finance-os\skills\kiem-tra-gia-nha-cung-cap\scripts\kiem_tra_gia.py`

### 3.1. Cập nhật Thư viện Giá Lịch sử (quét tất cả `Báo giá*.xlsx`)
```powershell
$env:PYTHONIOENCODING="utf-8"
$S="$env:USERPROFILE\.gemini\config\plugins\phuxuan-finance-os\skills\kiem-tra-gia-nha-cung-cap\scripts\kiem_tra_gia.py"
$BASE="C:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO\12. KIỂM TRA GIÁ"

python $S history `
  --root "C:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO\2. ĐỐI CHIẾU CÔNG NỢ\1. Dữ liệu đầu vào" `
  --out "$BASE\04_THU_VIEN_GIA\THU_VIEN_GIA_LICH_SU.xlsx"
```

### 3.2. Import Báo giá NCC sang File Nhập liệu (tự gán nhóm & kéo giá `LS`)
```powershell
python $S import `
  --quote "<Báo giá vật tư đợt X.xlsx>" `
  --quote "<Báo giá sửa chữa vật tư đợt X.xlsx>" `
  --dot <X> `
  --history "$BASE\04_THU_VIEN_GIA\THU_VIEN_GIA_LICH_SU.xlsx" `
  --out "$BASE\01_DU_LIEU_DAU_VAO\Dot_<X>\YYYYMMDD_NhapLieu_KiemTraGia_Dot<X>.xlsx"
```
*(Nếu tạo nhập liệu thủ công từ đầu: dùng `python $S template --out "<file.xlsx>"`.)*

### 3.3. Bổ sung Giá Tham chiếu Thị trường vào Sheet `GIA_THAM_CHIEU`
Trước khi `build`, rà soát file nhập liệu:
- Kiểm tra cột `Mã nhóm` (`VL`, `VT`, `DM`, `PT`, `TB`, `GC`, `SC`, `NL`, `VC`, `KH`) trên sheet `GIA_NCC`.
- Bổ sung các nguồn giá thị trường (`CBG`, `BGC`, `HANG`, `HD`, `WEB`) vào `GIA_THAM_CHIEU` với đầy đủ `Hệ số quy đổi`, `Loại nguồn`, `Tên nguồn`, `Link/Số văn bản`, `Ngày giá`, `Đơn giá nguồn`, `Đã gồm VAT (C/K)`, `Thuế suất VAT`.
- Với các dòng thiếu nguồn, có thể hỗ trợ anh tra cứu giá tham khảo công khai từ web (`search_web`, ghi rõ nguồn `WEB` + URL + ngày tra cứu, trọng số `0.6`) hoặc nhắc anh thu thập báo giá cạnh tranh `BGC` / công bố giá `CBG`.

### 3.4. Dựng File Excel Đối chiếu & Nghiệm thu Excel COM
```powershell
$OUT="$BASE\03_KET_QUA_KIEM_TRA\Dot_<X>\YYYYMMDD_KiemTraGia_Dot<X>.xlsx"
python $S build --input "$BASE\01_DU_LIEU_DAU_VAO\Dot_<X>\YYYYMMDD_NhapLieu_KiemTraGia_Dot<X>.xlsx" --out $OUT --dot "Đợt <X>" --ngay-kiem-tra YYYY-MM-DD

# Bắt buộc chạy Gate kiểm toán Excel COM thật:
python "$env:USERPROFILE\.gemini\config\skills\kiem-tra-hoan-thien-ket-qua\scripts\verify_completion_gate.py" $OUT --save-recalc

# Xuất báo cáo tóm tắt rủi ro (Exit 0 = không có dòng ĐỎ; Exit 3 = có dòng ĐỎ -> DỪNG báo cáo anh):
python $S report $OUT --top 30
```

---

## 4. Ngưỡng Kiểm soát Chuẩn (Chi tiết xem `references/01-quy-trinh-va-nguong-kiem-soat-gia.md`)

| Chỉ số tham số (`01_THAM_SO`) | Giá trị mặc định | Ý nghĩa |
| :--- | :---: | :--- |
| `TuoiMax` | `180` ngày | Giá tham chiếu quá 180 ngày tự động bị loại (`Hợp lệ = 0`) |
| `MinNguon` | `3` nguồn | Số nguồn độc lập (`≠ LS`) tối thiểu để đạt `ĐỦ NGUỒN` |
| `NguongTrongYeu` | `20.000.000` đ | Dòng $\ge 20$ tr thiếu nguồn sẽ gắn cờ `TRỌNG YẾU - BỔ SUNG BÁO GIÁ` |
| `NguongDaiTu` | `150.000.000` đ | Dòng `SC`/`GC` $\ge 150$ tr gắn cờ `CHẠM NGƯỠNG ĐẠI TU` |
| `XH_A / XH_B / XH_C` | `2% / 5% / 10%` | Ngưỡng xếp hạng NCC (tỷ lệ tiền đề nghị giảm trừ / tổng giá trị) |
