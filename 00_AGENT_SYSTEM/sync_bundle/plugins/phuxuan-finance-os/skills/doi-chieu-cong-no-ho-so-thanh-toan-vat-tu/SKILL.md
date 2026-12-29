---
name: doi-chieu-cong-no-ho-so-thanh-toan-vat-tu
description: >-
  Chuyên gia Tự động Đối chiếu Công nợ Vật tư - Bảo dưỡng Sửa chữa & Hoàn thiện Bộ Hồ sơ Thanh toán
  (Thực tế vs. Thuế) chuẩn biểu mẫu trình ký của Công ty TNHH Xây dựng và Thương mại Phú Xuân.
  Kích hoạt skill này khi người dùng yêu cầu: đối chiếu biên bản bàn giao vật tư / sửa chữa từng ngày (PDF/Ảnh)
  với bảng tổng hợp giao nhận (Excel); đối chiếu bảng tổng hợp giao hàng với báo giá của từng dự án (TS2, TBA Nam Cấm,
  Cảng Nghi Thiết, Động Trìm...); lập Phiếu yêu cầu vật tư (PYCVT mẫu 0008B) và Phiếu đề nghị sửa chữa kiêm PYCVT (mẫu 0009B)
  cho từng dự án bằng Excel; lập Biên bản đối chiếu khối lượng vật tư & bảo dưỡng sửa chữa (.xlsx & .docx); đối chiếu
  Giá trị Thực tế (chưa thuế) với Giá trị Thuế (Đơn đặt hàng thuế, Hóa đơn GTGT 8%/10%); hoặc lập Giấy đề nghị thanh toán /
  Phiếu yêu cầu chuyển tiền (Mẫu 04a/KT) bằng Excel để in trình ký.
---

# Hệ thống Tự động Đối chiếu Công nợ Vật tư – Bảo dưỡng Sửa chữa & Hoàn thiện Hồ sơ Thanh toán (Phú Xuân Standard)

## 1. Nguyên tắc Cốt lõi & Kỷ luật "3 Chốt chặn Dừng Bắt buộc" (Hard-Stop Gates)

> [!CAUTION]
> **KỶ LUẬT BẤT KHẢ XÂM PHẠM KHI PHÁT HIỆN CHÊNH LỆCH:**
> Trong toàn bộ quá trình thực hiện, nếu phát hiện **bất kỳ sự chênh lệch nào** (lệch số lượng, đơn giá, thành tiền, sai tên vật tư/hạng mục sửa chữa, thiếu/thừa biên bản ngày, hoặc lệch giữa Giá trị Thực tế và Giá trị Thuế) tại bất kỳ bước nào:
> 1. **BẮT BUỘC DỪNG NGAY LẬP TỨC (HARD STOP)** tại bước đó.
> 2. **Xuất bảng kê chi tiết các mục chênh lệch và BÁO CÁO TRƯỚC CHO ANH.**
> 3. **TUYỆT ĐỐI KHÔNG ĐƯỢC TỰ Ý THỰC HIỆN BƯỚC TIẾP THEO** khi chưa có chỉ đạo hoặc phê duyệt phương án xử lý của anh.

- **Phong cách giao tiếp:** Tiếng Việt, xưng **"em"**, gọi người dùng là **"anh"**. Chính xác tuyệt đối đến từng đồng (`Chênh lệch = 0`), trình bày bảng biểu rõ ràng, mọi file Excel xuất ra đều căn chuẩn trang in A4 để anh bấm `Ctrl + P` in trình ký ngay.

---

## 2. Sơ đồ Quy trình 5 Giai đoạn & 3 Chốt chặn Kiểm soát

Xem chi tiết sơ đồ Mermaid và luồng nghiệp vụ tại: [01-so-do-quy-trinh-5-buoc-3-chot-chan.md](references/01-so-do-quy-trinh-5-buoc-3-chot-chan.md).

### Tóm tắt 5 Giai đoạn Thực thi Tuần tự:

1. **Giai đoạn 1 – Tiếp nhận & Phân loại Dữ liệu Đầu vào (`Input Ingestion`):**
   - **Nhánh Cung cấp Vật tư:** Các thư mục PDF/Ảnh Biên bản giao nhận (BBGN) từng ngày theo từng dự án/thủ kho (`BBGN Anh Biên` – TS2 Điện gió; `BBGN Anh Hùng TBA` – TBA Nam Đàn / Trạm cắt Nam Cấm; `BBGN Anh Thắng` – Cảng Nghi Thiết / Động Trìm...) + `Khối lượng vật tư giao nhận đợt [X].xlsx` + `Báo giá vật tư đợt [X].xlsx`.
   - **Nhánh Bảo dưỡng Sửa chữa:** Thư mục PDF/Ảnh `BBGN Anh Cường` (Cán bộ Quản lý TB-XM) từng ngày + `Khối lượng sửa chữa vật tư đợt [X].xlsx` + `Báo giá sửa chữa vật tư đợt [X].xlsx`.
   - **Nhánh Hồ sơ Thuế (`Hồ sơ thuế đợt [X]`):** Các thư mục con theo từng dự án (`TS2`, `TBA`...) chứa `ĐƠN ĐẶT HÀNG 02.xlsx`, `Biên bản bàn giao vật tư 2.xlsx`, `ĐỀ NGHỊ THANH TOÁN 2.doc` và các file PDF/XML **Hóa đơn GTGT điện tử** (`8%`, `10%`).

2. **Giai đoạn 2 – Đối chiếu Tầng 1: BBGN Từng Ngày (PDF) ↔ Bảng Tổng hợp Giao nhận (Excel):**
   - Thực hiện đồng thời cho cả **Vật tư** (theo từng dự án) và **Bảo dưỡng sửa chữa** (theo từng ngày & mã đầu máy `A218`, `A294`, `B32`, `C99`...).
   - Tách riêng dòng **Chi phí vận chuyển phát sinh** (cước xe ngoài giao hàng đi công trường).
   - Xuất file Excel đối chiếu từng ngày:
     - `Đối chiếu Biên bản giao nhận và Tổng hợp đợt [X] - [Từng Dự án].xlsx`
     - `Đối chiếu Biên bản giao nhận và Tổng hợp sửa chữa đợt [X].xlsx`
   - ⛔ **CHỐT CHẶN 1 (GATE 1):** Kiểm tra `SL PDF Thực tế - SL Excel Tổng hợp == 0` cho mọi mặt hàng, mọi ngày và mọi dự án.
     - Nếu `Lệch != 0` hoặc thiếu/thừa file PDF ngày → **DỪNG NGAY & BÁO CÁO ANH**. Không chạy Giai đoạn 3.

3. **Giai đoạn 3 – Đối chiếu Tầng 2: Bảng Tổng hợp Giao hàng ↔ Báo giá của các Dự án:**
   - **Đối với Vật tư:** Cộng dồn khối lượng thực nhận của tất cả các dự án (`∑ SL Nhận các dự án`) so sánh với `SL Báo giá vật tư`; kiểm tra Đơn giá và Thành tiền (`Tiền hàng vật tư + Cước vận chuyển`).
   - **Đối với Bảo dưỡng Sửa chữa:** Cộng dồn khối lượng sửa chữa thực tế theo từng Mã thiết bị so sánh với `Báo giá sửa chữa vật tư`.
   - ⛔ **CHỐT CHẶN 2 (GATE 2):** Kiểm tra `Tổng SL Thực nhận - SL Báo giá == 0` và `Đơn giá Giao nhận - Đơn giá Báo giá == 0`.
     - Nếu `Lệch != 0` hoặc có mặt hàng ngoài Báo giá → **DỪNG NGAY & BÁO CÁO ANH**. Không tự ý xuất Biên bản chốt ký đóng dấu hay lập Phiếu yêu cầu (`PYCVT`).
   - Khi đạt `Khớp 100%` (hoặc anh đã duyệt phương án xử lý): Xuất bộ **Biên bản đối chiếu khối lượng & giá trị** (`.xlsx` & `.docx`) cho Toàn đợt, Từng dự án vật tư và Hạng mục sửa chữa.

4. **Giai đoạn 4 – Tự động Lập Phiếu Yêu Cầu Vật Tư (`PYCVT`) & Phiếu Đề Nghị Sửa Chữa Từng Dự Án (`.xlsx`):**
   - Xuất bản Excel chuẩn in ấn A4 Ngang (`Landscape`, `FitToPagesWide = 1`) theo đúng biểu mẫu quy định của Công ty Phú Xuân (xem chi tiết tại [02-quy-chuan-bieu-mau-excel-trinh-ky.md](references/02-quy-chuan-bieu-mau-excel-trinh-ky.md)):
     1. **Phiếu đề nghị cung cấp vật tư / thiết bị (`Mẫu PYCVT 0008B` – `.xlsx`):** Tự động phân cấp **2 tầng chặt chẽ**:
        - **Tầng 1 (Theo Dự án / Công trường `A, B, C, D...` theo đúng thứ tự sheet):** `A. Dự án Điện gió tại BĐH Thanh Thủy`, `B. Dự án Trạm cắt Nam Cấm`, `C. Dự án Động Trìm`, `D. Dự án Cảng Nghi Thiết`...
        - **Tầng 2 (Trong từng Dự án, gom nhóm `I, II, III...` theo Mục đích sử dụng / Chủng loại thiết bị chuẩn thứ tự):** *Máy xúc Hyundai 470 → Máy xúc Komatsu PC450 → Máy xúc Komatsu PC350 → Máy xúc các loại khác (PC200, Volvo, Develon, Hitachi, Xúc lật) → Máy ủi → Máy lu → Máy khoan/rải/san → Xe ô tô (Howo/Đầu kéo/Cẩu → Shacman/Chenglong/Xe chuyên dùng → Xe tải/Bán tải/Làm lốp) → Vật tư sửa chữa Trạm (Trạm nghiền → Trạm trộn & Gạch không nung → Trạm biến áp & Máy phát điện) → Khí Oxy-Gas & Vật tư hàn cắt → CCDC & Tổ sửa chữa → Vật tư thi công công trường → Vật tư phụ trợ & Vật tư khác*.
        - Điền tự động `ĐVT`, `Khối lượng đề nghị đợt này`, `Lũy kế mua hàng` (`=G+H`), `Địa điểm giao hàng`, `Mục đích sử dụng` và khung 05 chữ ký phê duyệt.
     2. **Phiếu đề nghị sửa chữa kiêm phiếu yêu cầu vật tư (`Mẫu PYCVT 0009B` – `.xlsx`):** Tự động phân cấp **2 tầng**: **Tầng 1 theo Dự án (`A, B...`)**, **Tầng 2 theo Chủng loại thiết bị & Mã đầu máy** (`1, 2, 3...` → `1.1, 1.2...`), công thức sống cột `(8)=(6)+(7)` và khung 05 chữ ký phê duyệt.

5. **Giai đoạn 5 – Đối chiếu Giá trị Thực tế vs. Giá trị Thuế & Lập Phiếu Yêu Cầu Chuyển Tiền (`Mẫu 04a/KT` – `.xlsx`):**
   - Đối chiếu theo **từng Dự án**:
     $$\text{Giá trị Thực tế Chưa thuế (Dự án } i\text{)} = \text{Tiền Vật tư (Dự án } i\text{)} + \text{Cước VC (Dự án } i\text{)} + \text{Tiền Sửa chữa (Dự án } i\text{)}$$
     So sánh với **Tổng tiền hàng chưa VAT** trên `ĐƠN ĐẶT HÀNG 02.xlsx` (Hồ sơ thuế dự án $i$) và các **Hóa đơn GTGT điện tử** (`8%` và `10%`).
   - Xuất file `Bảng đối chiếu Giá trị Thực tế và Giá trị Thuế đợt [X].xlsx`.
   - ⛔ **CHỐT CHẶN 3 (GATE 3):** Kiểm tra `Giá trị Thực tế Chưa thuế (Dự án i) - Tiền hàng Hóa đơn Thuế (Dự án i) == 0` và kiểm tra tiền thuế GTGT (`8%` / `10%`).
     - Nếu `Lệch != 0` → **DỪNG NGAY & BÁO CÁO ANH**. Tuyệt đối không lập Phiếu yêu cầu chuyển tiền khi chưa khớp hoặc chưa có chỉ đạo của anh.
   - Khi đạt `Khớp 100%`: Tự động xuất file Excel **Giấy đề nghị thanh toán / Phiếu yêu cầu chuyển tiền (`Mẫu 04a/KT`)** (`ĐNTT_Phieu_Yeu_Cau_Chuyen_Tien_Dot_[X].xlsx`), tách riêng từng Sheet cho từng Dự án (khổ A4 Dọc, khóa vùng in `A1:J34`, giữ nguyên Logo Phú Xuân, công thức sống `=+G22`, tự động đọc số tiền bằng chữ, đủ 4 chữ ký trình ký).

---

## 3. Công cụ Tự động hóa (`scripts/`) & Nghiệm thu Chốt chặn (`Completion Gate`)

### 3.1. Script Tự động Thực thi 5 Giai đoạn & 3 Chốt chặn
Script chính: [reconcile_supply_and_repair_batch.py](scripts/reconcile_supply_and_repair_batch.py)

Hỗ trợ chạy theo từng bước (để kiểm tra từng Chốt chặn `Gate 1 -> Gate 2 -> Gate 3`) hoặc chạy toàn trình (tự động dừng ngay khi gặp bất kỳ chênh lệch nào):

```powershell
$env:PYTHONIOENCODING="utf-8"
$SKILL_DIR="$env:USERPROFILE\.gemini\config\plugins\phuxuan-finance-os\skills\doi-chieu-cong-no-ho-so-thanh-toan-vat-tu\scripts"

# Bước 1 & Chốt chặn 1: Đối chiếu BBGN từng ngày (PDF) vs. Bảng tổng hợp (Excel) cho cả Vật tư & Sửa chữa
python "$SKILL_DIR\reconcile_supply_and_repair_batch.py" --batch-dir "<duong_dan_thu_muc_dot>" --dot 37 --up-to-gate 1

# Bước 2 & Chốt chặn 2: Đối chiếu Bảng tổng hợp giao hàng vs. Báo giá từng dự án (chỉ chạy sau khi Gate 1 = PASS)
python "$SKILL_DIR\reconcile_supply_and_repair_batch.py" --batch-dir "<duong_dan_thu_muc_dot>" --dot 37 --up-to-gate 2

# Bước 3: Xuất Phiếu yêu cầu vật tư (PYCVT 0008B) & Phiếu đề nghị sửa chữa (PYCVT 0009B) bản Excel trình ký
python "$SKILL_DIR\reconcile_supply_and_repair_batch.py" --batch-dir "<duong_dan_thu_muc_dot>" --dot 37 --up-to-gate 3

# Bước 4 & Chốt chặn 3: Đối chiếu Giá trị Thực tế vs. Giá trị Thuế & Xuất Phiếu yêu cầu chuyển tiền (Mẫu 04a/KT)
python "$SKILL_DIR\reconcile_supply_and_repair_batch.py" --batch-dir "<duong_dan_thu_muc_dot>" --dot 37 --up-to-gate 4
```

- **Mã thoát (Exit Codes) của Script để Agent nhận diện Chốt chặn:**
  - `Exit Code 0`: Hoàn thành bước hiện tại với `Chênh lệch = 0` (`PASS`).
  - `Exit Code 2`: **DỪNG TẠI CHỐT CHẶN 1** (Phát hiện chênh lệch giữa BBGN PDF từng ngày và Bảng tổng hợp Excel).
  - `Exit Code 3`: **DỪNG TẠI CHỐT CHẶN 2** (Phát hiện chênh lệch giữa Bảng tổng hợp giao nhận và Báo giá đợt).
  - `Exit Code 4`: **DỪNG TẠI CHỐT CHẶN 3** (Phát hiện chênh lệch giữa Giá trị Thực tế và Giá trị Hồ sơ Thuế / Hóa đơn GTGT).

### 3.2. Nghiệm thu Bắt buộc bằng Excel COM Thật (`verify_completion_gate.py`)
Sau khi tạo xong bất kỳ file Excel nào trong bộ hồ sơ (Đối chiếu từng ngày, Biên bản đối chiếu Báo giá, Phiếu yêu cầu `PYCVT`, Bảng đối chiếu Thực tế - Thuế, Giấy đề nghị thanh toán `Mẫu 04a/KT`), **BẮT BUỘC** chạy script nghiệm thu:

```powershell
python "$env:USERPROFILE\.gemini\config\skills\kiem-tra-hoan-thien-ket-qua\scripts\verify_completion_gate.py" "<duong_dan_file.xlsx>" --save-recalc
```

Đảm bảo `0 ô lỗi công thức`, `Chênh lệch = 0` và đạt trạng thái `[PASS - ĐỦ ĐIỀU KIỆN HOÀN THÀNH CÔNG TÁC]` trước khi gửi báo cáo bàn giao cho anh.
