# Quy chuẩn Biểu mẫu Excel Trình ký & In ấn (Phú Xuân Standard)

Mọi hồ sơ xuất ra đều được khởi tạo bằng **bản Excel (`.xlsx`) chuẩn quy định của Công ty TNHH Xây dựng và Thương mại Phú Xuân**, clone nguyên bản từ **Bộ hồ sơ hoàn chỉnh mẫu Đợt 37** tại:
`c:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO\2. ĐỐI CHIẾU CÔNG NỢ\1. Dữ liệu đầu vào\bộ hồ sơ hoàn chỉnh mẫu 37`

---

## 1. Phiếu Đề nghị Cung cấp Vật tư / Thiết bị (`Mẫu PYCVT 0008B` – `.xlsx`)

- **File mẫu gốc:** `0008B.26 PYCVT bổ sung sửa chữa thiết bị, công cụ dụng cụ, phụ trợ đột xuất TS2.xlsx` (Sheet `008B ky`).
- **Thiết lập trang in (`Page Setup`):**
  - Khổ giấy: **A4 Ngang (`Landscape`)**, `PaperSize = 9`.
  - Co trang: `FitToPagesWide = 1`, `FitToPagesTall = False` (`Zoom = False`).
  - Lề trang (`Margins`): `Left = 0.2"`, `Right = 0.2"`, `Top = 0.24"`, `Bottom = 0.2"`.
  - Font chữ chuẩn: `Times New Roman`.
- **Cấu trúc Header & Tiêu đề:**
  - Góc trái (`A1:B2`, `A4:B4`): `CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN`.
  - Góc phải (`C1:M1`, `C2:M2`): Quốc hiệu & Tiêu ngữ `CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM / Độc lập - Tự Do - Hạnh Phúc`.
  - Dòng 4–7 (`C4:M7`):
    - `PHIẾU ĐỀ NGHỊ CUNG CẤP VẬT TƯ/THIẾT BỊ`
    - `DỰ ÁN: NHÀ MÁY ĐIỆN GIÓ TRƯỜNG SƠN` (hoặc tên dự án tương ứng)
    - `Số: 0008B/2026/PYCVT - NMĐG`
    - `Vv: Bổ sung sửa chữa vật tư thiết bị công cụ dụng cụ và sản xuất đột xuất phục vụ dự án`
  - Dòng 8–9: `Hạng mục`, `Ngày đề nghị mua`, `Người đề nghị` (*Nguyễn Anh Tiền / Quang Đức Tài* – Đội sửa chữa).
- **Cấu trúc Bảng dữ liệu (Dòng 11–13 là Header bảng):**
  - Cột `A`: `STT` (Độ rộng `5.6`)
  - Cột `B`: `Diễn giải (Tên vật tư/ quy cách/ model)` – `(1)` (Độ rộng `42.6`)
  - Cột `C`: `Mã hiệu/ Quy cách` – `(2)` (Độ rộng `6.9`)
  - Cột `D`: `Chủng loại` – `(3)` (Độ rộng `5.8`)
  - Cột `E`: `Nhãn Hiệu/Xuất xứ` – `(4)` (Độ rộng `8.7`)
  - Cột `F`: `ĐVT` – `(5)` (Độ rộng `5.0`)
  - Cột `G`: `Theo bóc tách` – `(6)` (Độ rộng `10.2`)
  - Cột `H`: `Đề nghị đợt này` – `(7)` (Độ rộng `9.8`)
  - Cột `I`: `Lũy kế mua hàng` – `(8)` (Độ rộng `9.2`)
  - Cột `J`: `Địa điểm giao hàng` – `(9)` (Độ rộng `11.0`)
  - Cột `K`: `Mục đích sử dụng` – `(11)` (Độ rộng `14.0`)
- **Phân nhóm tự động theo Dự án:**
  - Dòng phân nhóm `A`: `Công trường Điện gió tại Lào` → `I. Vật tư, phụ tùng, công cụ dụng cụ Phục vụ sửa chữa` (*Địa điểm giao hàng: Kho BĐH huyện Xaychamphone*).
  - Dòng phân nhóm `B`: `Công trường trạm cắt Nam Cấm` (*Địa điểm giao hàng: Kho Trạm Cắt Nam cấm*).
  - Dòng phân nhóm `C` (nếu có): `Công trường Cảng Nghi Thiết / Động Trìm`...
- **Khung chữ ký trình duyệt (Cuối bảng):**
  - `Ban lãnh đạo duyệt` | `Phòng KTXD` | `Ban ĐHCT PXC` (*Nguyễn Như Tạ Kiếm*) | `Kế toán BĐH` (*Nguyễn Quốc Tú*) | `Phòng QL Máy - TB` (*Nguyễn Văn Cường*).

---

## 2. Phiếu Đề nghị Sửa chữa kiêm Phiếu Yêu cầu Vật tư (`Mẫu PYCVT 0009B` – `.xlsx`)

- **File mẫu gốc:** `0009B.26 Phiếu đề nghị sửa kiêm phiếu yêu cầu vật tư.xlsx` (Sheet `009B.26`).
- **Thiết lập trang in (`Page Setup`):**
  - Khổ giấy: **A4 Ngang (`Landscape`)**, `PaperSize = 9`, `FitToPagesWide = 1`, `FitToPagesTall = False`.
- **Cấu trúc Bảng dữ liệu đặc thù:**
  - Phân nhóm theo từng **Đầu máy / Mã thiết bị** (`A218`, `A294`, `B32`, `B214`, `B310`, `C99`, `CT01`...):
    - Dòng cha (in đậm): `STT = 1`, `Diễn giải = "Sửa chữa, bảo dưỡng máy xúc PC350-10 mã TB A218"`.
    - Các dòng con: `STT = 1.1, 1.2...`, liệt kê từng nội dung công việc gia công/phục hồi/sửa chữa của đầu máy đó.
  - Cột `G`: `Tồn kho công trình (6)` | Cột `H`: `Đề nghị đợt này (7)` | Cột `I`: `Lũy kế mua hàng (8)=(6)+(7)` (dùng công thức sống `=G...+H...`).
  - Cột `J`: `Địa điểm giao hàng` (*Xưởng SC BĐH huyện Xaychamphone*).
  - Cột `K/L`: `Mục đích sử dụng` (nêu rõ nội dung sửa chữa từng cụm chi tiết của đầu máy).
- **Khung chữ ký trình duyệt:**
  - `Ban lãnh đạo duyệt` | `Phòng KTXD` | `Ban ĐHCT PXC` (*Nguyễn Như Tạ Kiếm*) | `Kế toán BĐH` (*Nguyễn Quốc Tú*) | `Phòng QL Máy - TB` (*Nguyễn Văn Cường*).

---

## 3. Giấy Đề nghị Thanh toán / Phiếu Yêu cầu Chuyển tiền (`Mẫu 04a/KT` – `.xlsx`)

- **File mẫu gốc:** `ĐNTT CHO NCC1.xlsx` (Sheet `Thăng long 30,9` cho Dự án Điện gió & Sheet `Thăng long 30,9 (2)` cho Dự án Trạm cắt Nam Cấm).
- **Thiết lập trang in (`Page Setup`):**
  - Khổ giấy: **A4 Dọc (`Portrait`)**, `PaperSize = 9`.
  - Vùng in (`PrintArea`): Khóa chặt tại **`A1:J34`** (xóa sạch các cột thừa ngoài vùng `A:N` để file nhẹ và khi in nằm gọn trong đúng 1 trang A4).
  - Co trang: `FitToPagesWide = 1`, `FitToPagesTall = 1`.
- **Cấu trúc Nội dung Chuẩn Mẫu `04a/KT`:**
  - **Dòng 2–3:** `CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN` / `Số 83A, P.Lý Thường Kiệt, P.Trần Hưng Đạo Hoàn Kiếm, HN` (kèm Logo Công ty Phú Xuân ở góc trái `A1:B4`).
  - **Dòng 4–6 (Góc phải `I4:J6`):** `Mã dự án: ………………` / `Khoản mục: …………………` / `Mẫu: 04a/KT`.
  - **Dòng 7:** Tiêu đề lớn `GIẤY ĐỀ NGHỊ THANH TOÁN`.
  - **Dòng 11 & 13:**
    - `Hình thức thanh toán:` `Tiền mặt [ ]` | `Chuyển khoản [x]`
    - `Loại tiền:` `VNĐ [x]` | `USD [ ]`
  - **Dòng 15–18 (2 cột thông tin Song song):**
    - Bên trái (`A15:D18`):
      - `Người đề nghị: Nguyễn Như Tạ Kiếm`
      - `Bộ phận: Ban điều hành PXC2`
      - `Ngày đề nghị: dd/mm/yyyy`
      - `Ngày thanh toán: =C17`
    - Bên phải (`E15:J18`):
      - `Người/ ĐV thụ hưởng: Công ty TNHH Thiết bị Cơ giới Thăng Long Nghệ An`
      - `Số TK: 111 603 464 686`
      - `Tên NH: Ngân Hàng TMCP Công thương Việt Nam - CN Nghệ An`
      - `Địa chỉ NH: Nghệ An`
  - **Dòng 19:** `Nội dung: Thanh toán tiền mua vật tư theo đơn đặt hàng ngày [dd/mm/yyyy] cho Công ty TNHH Thiết bị Cơ giới Thăng Long Nghệ An phục vụ dự án [điện gió / trạm cắt Nam Cấm...].`
  - **Dòng 21–23 (Bảng số tiền đề nghị chuyển khoản):**
    - Header Dòng 21: `STT` (`A21`) | `Diễn giải` (`B21:F21`) | `Số tiền` (`G21:H21`) | `Ghi chú` (`I21:J21`).
    - Dòng 22: `STT = 1` | `Diễn giải` | `Số tiền = [Tổng giá trị thanh toán sau thuế của Dự án]` (Định dạng `#,##0`).
    - Dòng 23: `Tổng cộng` (`A23:F23`) | Công thức sống **`=+G22`** (`G23:H23`).
  - **Dòng 24 (`A24:J24`):** Số tiền viết bằng chữ tự động (VD: *"Một trăm tám mươi lăm triệu chín trăm mười sáu nghìn không trăm sáu mươi đồng chẵn."*).
  - **Dòng 25 (`G25:J25`):** `Lào, ngày ... tháng ... năm 2026`.
  - **Dòng 27–33 (Khung 4 chữ ký chuẩn):**
    - `Ban lãnh đạo công ty` (`A27:B27`) | `Phụ trách kế toán` (`C27:E27`) | `Phụ trách bộ phận` (`F27:I27`) | `Người đề nghị` (`J27`, ký tên: **`Nguyễn Như Tạ Kiếm`** ở `J33`).
