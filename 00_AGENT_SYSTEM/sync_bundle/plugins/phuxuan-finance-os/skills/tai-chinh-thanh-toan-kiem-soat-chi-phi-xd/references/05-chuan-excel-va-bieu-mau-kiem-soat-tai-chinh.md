# 05. Chuẩn Thiết kế File Excel Quản trị Tài chính – Tạm ứng – Thanh toán – Quyết toán Nội bộ Tập đoàn

Tài liệu quy định kiến trúc chuẩn của bộ **Master File Excel Kiểm soát Tài chính – Tạm ứng – Thanh toán – Quyết toán** dành cho Đơn vị phụ thuộc (Ban Điều hành Tổng thầu), đảm bảo công thức sống 100%, tự động phân loại thẩm quyền `50% - 75% - 100%`, tự động phát hiện Đại tu (`≥ 150tr` hoặc `≥ 4.000h`) và vượt qua `verify_completion_gate.py` (`PASS`).

---

## 1. Kiến trúc 8 Sheet Liên hoàn của Hệ thống Excel Tài chính Đơn vị Phụ thuộc

| Thứ tự | Tên Sheet Chuẩn | Vai trò & Chức năng Quản trị |
|---:|---|---|
| **1** | `00_THAM_SO_QUY_CHE` | **Tham số Hệ thống & Quy chế Phân cấp:** Thông tin dự án (Dự án NMĐG tại Lào), đơn vị (`PXHT`), các ngưỡng quy chế (`50%` tạm ứng đầu tháng, `75%` trần Ban ĐH duyệt, `25%` trình BLĐ Công ty; ngưỡng Đại tu `4.000 giờ` hoặc `150.000.000 đ/lần`), danh mục Hạng mục (`KHOAN`, `HTKT`, `PXC`). |
| **2** | `01_DINH_MUC_THIET_BI` | **Ngân hàng Định mức & Hạn mức Năm/Quý/Tháng (Phụ lục 03):**<br>• Bảng A: Thiết bị Khoan đá nổ mìn (`7.045.500.000 đ/năm` cho PXHT 10 máy; `13.408.500.000 đ/năm` cho PXC 16 máy).<br>• Bảng B: Thiết bị Thi công HTKT (`34.287.360.000 đ/năm` cho PXHT 398 máy/xe).<br>• Bảng C: Cơ cấu chi phí sản xuất đá (`đồng/100m3` cho mỏ đá vôi & mỏ đá granite). |
| **3** | `02_KE_HOACH_TAM_UNG` | **Lập Kế hoạch Kinh phí Quý & Đề nghị Tạm ứng Tháng:** Tự động lấy Hạn mức tháng từ `01_DINH_MUC_THIET_BI`, tính Kinh phí Công ty phân bổ 50% đầu tháng, Hạn mức 75% Ban ĐH duyệt, Hạn mức 25% dự phòng trình BLĐ. |
| **4** | `03_SO_THEO_DOI_TAM_UNG` | **Sổ Theo dõi Tạm ứng & Công nợ Nội bộ với Tập đoàn (`TK 3368` & `TK 141`):** Theo dõi số dư đầu kỳ, số tiền Tập đoàn cấp tạm ứng 50%, số giải ngân bổ sung, số đã quyết toán được duyệt, số dư tạm ứng chưa hoàn và cảnh báo hạn quyết toán Quý. |
| **5** | `04_KIEM_SOAT_THANH_TOAN` | **Sổ Gác cổng Mua sắm & Thanh toán (Payment Gatekeeper):** Ghi nhận từng hồ sơ đề nghị thanh toán, tự động kiểm tra bằng công thức Excel:<br>• Cột `Phân loại Sửa chữa`: Tự động báo `"ĐẠI TU - TRÌNH BLĐ RIÊNG"` nếu `Giờ máy >= 4.000` hoặc `Giá trị >= 150.000.000`.<br>• Cột `Kiểm tra Hồ sơ Kho`: Kiểm tra đủ chữ ký 3 bộ phận (`Kế toán - Vật tư - Thủ kho`) và `Thu hồi vật tư cũ`.<br>• Cột `Thẩm quyền Phê duyệt`: Tự động xác định `"BAN ĐH TỔNG THẦU DUYỆT (<=75%)"` hay `"TRÌNH BLĐ CÔNG TY DUYỆT (>75%)"`. |
| **6** | `05_THU_HOI_THANH_LY_VT` | **Sổ Kiểm soát Thu hồi Vật tư Cũ & Thanh lý Phế liệu (Bước 7, 8, 11):** Đối chiếu `Số lượng vật tư mới xuất thay thế` vs `Số lượng vật tư cũ thu hồi nhập kho` vs `Đã thanh lý` vs `Tồn kho phế liệu cuối kỳ`. |
| **7** | `06_QUYET_TOAN_TAP_DOAN` | **Bảng Tổng hợp Quyết toán Kinh phí Quý trình Ban Lãnh đạo Tập đoàn:** Tổng hợp tự động bằng `SUMIFS` từ các sheet nguồn theo từng Hạng mục/Nhóm thiết bị: `Hạn mức phân bổ` \| `Đã nhận tạm ứng (50%)` \| `Thực tế đủ ĐK quyết toán (<=75% + >75% đã duyệt)` \| `Chờ bổ sung hồ sơ` \| `Chênh lệch đề nghị Tập đoàn thanh toán tiếp`. |
| **8** | `99_KIEM_TRA` | **Bảng Kiểm soát & Đối chiếu Chéo Tự động (Completion Gate Dashboard):** Chứa 8 chỉ tiêu `CHK-01` đến `CHK-08` kiểm tra toàn bộ cân đối ngang – dọc – liên sheet. Tất cả phải đạt `Chênh lệch = 0` (`OK`). |

---

## 2. Danh mục 8 Chốt Kiểm soát Tự động trên Sheet `99_KIEM_TRA`

Để đảm bảo tương thích 100% với script nghiệm thu `verify_completion_gate.py`, sheet `99_KIEM_TRA` được thiết kế với cấu trúc cột:
- **Cột A:** Mã chốt (`CHK-01` .. `CHK-08`)
- **Cột B:** Nội dung chỉ tiêu đối chiếu
- **Cột C:** Giá trị Vế Trái (Nguồn 1)
- **Cột D:** Giá trị Vế Phải (Nguồn 2)
- **Cột E:** Chênh lệch (`=C_r - D_r`, bắt buộc `= 0`)
- **Cột F:** Trạng thái (`=IF(ABS(E_r)<1, "OK - KHỚP 100%", "LỆCH - KIỂM TRA NGAY")`)

Chi tiết 8 chỉ tiêu:
1. **`CHK-01` (Khớp Hạn mức Năm Khoan đá nổ mìn PXHT):** Tổng thành tiền năm của 4 dòng máy khoan PXHT trên `01_DINH_MUC_THIET_BI` khớp đúng `7.045.500.000 đồng` theo Phụ lục 03 Quyết định Công ty.
2. **`CHK-02` (Khớp Hạn mức Năm Thiết bị HTKT PXHT):** Tổng thành tiền năm của 17 nhóm thiết bị HTKT trên `01_DINH_MUC_THIET_BI` khớp đúng `34.287.360.000 đồng` theo Phụ lục 03 Quyết định Công ty.
3. **`CHK-03` (Khớp Cơ cấu Phân bổ Hạn mức Tháng 50% + 25% + 25% = 100%):** Trên `02_KE_HOACH_TAM_UNG`, `Kinh phí tạm ứng 50% + Hạn mức bổ sung trong trần 75% (25%) + Dự phòng trình BLĐ (25%) = Tổng hạn mức phân bổ kỳ`.
4. **`CHK-04` (Khớp Cân đối Công nợ Tạm ứng Nội bộ trên `03_SO_THEO_DOI_TAM_UNG`):** `Dư tạm ứng đầu kỳ + Tạm ứng nhận trong kỳ - Đã quyết toán được Tập đoàn duyệt = Dư tạm ứng cuối kỳ chuyển kỳ sau`.
5. **`CHK-05` (Khớp Tổng Chi phí Đề nghị Thanh toán trên `04_KIEM_SOAT_THANH_TOAN`):** `Tổng chi phí phát sinh = Chi phí đủ điều kiện quyết toán + Chi phí Đại tu tách tờ trình riêng + Chi phí tạm giữ chờ bổ sung hồ sơ`.
6. **`CHK-06` (Khớp Liên kết `SUMIFS` từ `04_KIEM_SOAT_THANH_TOAN` sang `06_QUYET_TOAN_TAP_DOAN`):** Tổng chi phí thực tế hợp lệ đưa lên Bảng Tổng hợp Quyết toán Tập đoàn bằng đúng Tổng các khoản đủ điều kiện trên Sổ Kiểm soát Thanh toán (không rớt mã hạng mục).
7. **`CHK-07` (Khớp Cân đối Vật tư Cũ Thu hồi trên `05_THU_HOI_THANH_LY_VT`):** `Tồn đầu kỳ + Thu hồi trong kỳ - Đã thanh lý trong kỳ = Tồn kho vật tư thu hồi cuối kỳ`.
8. **`CHK-08` (Khớp Cân đối Thanh toán Tiếp / Hoàn ứng trên `06_QUYET_TOAN_TAP_DOAN`):** `Tổng giá trị đủ điều kiện quyết toán - Tổng kinh phí đã nhận tạm ứng/giải ngân = Số tiền đề nghị Tập đoàn thanh toán bổ sung (hoặc bù trừ kỳ sau)`.

---

## 3. Công thức Excel Mẫu Cho Các Chốt Kiểm soát Nghiệp vụ

1. **Công thức Tự động Phát hiện Sửa chữa Lớn / Đại tu (trên `04_KIEM_SOAT_THANH_TOAN`):**
   ```excel
   =IF(OR(H10>='00_THAM_SO_QUY_CHE'!$C$11, K10>='00_THAM_SO_QUY_CHE'!$C$12), "ĐẠI TU (TRÌNH BLĐ RIÊNG)", "THƯỜNG XUYÊN & TRUNG TU")
   ```
   *(Trong đó `H10` là Số giờ máy đã hoạt động, `K10` là Giá trị 1 lần sửa chữa, `$C$11 = 4.000 giờ`, `$C$12 = 150.000.000 đ`).*

2. **Công thức Kiểm tra Đủ Điều kiện Hồ sơ Gốc (Chữ ký 3 bộ phận + Thu hồi vật tư cũ):**
   ```excel
   =IF(AND(M10="Đủ 3 chữ ký", OR(N10="Đã thu hồi", N10="Không phát sinh"), O10="Hợp lệ"), "ĐỦ ĐK QUYẾT TOÁN", "CHỜ BỔ SUNG HỒ SƠ")
   ```
   *(Trong đó `M10` là Trạng thái Phiếu Nhập/Xuất kho 3 chữ ký Kế toán-Vật tư-Thủ kho; `N10` là Trạng thái Thu hồi vật tư cũ; `O10` là Hóa đơn/CO-CQ).*

3. **Công thức Xác định Thẩm quyền Phê duyệt theo Ngưỡng Lũy kế 75%:**
   ```excel
   =IF(L10="ĐẠI TU (TRÌNH BLĐ RIÊNG)", "TRÌNH BLĐ CÔNG TY (ĐẠI TU >=150TR/4000H)", IF(P10<='00_THAM_SO_QUY_CHE'!$C$9, "BAN ĐH TỔNG THẦU DUYỆT (<=75%)", "TRÌNH BLĐ CÔNG TY DUYỆT (>75%)"))
   ```
   *(Trong đó `P10` là Tỷ lệ % chi phí lũy kế trong tháng so với hạn mức phân bổ tháng, `$C$9 = 75%`).*
