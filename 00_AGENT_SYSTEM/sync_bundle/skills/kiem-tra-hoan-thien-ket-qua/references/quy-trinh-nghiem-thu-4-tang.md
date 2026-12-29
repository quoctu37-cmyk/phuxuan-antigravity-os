# Quy trình Nghiệm thu 4 Tầng Trước Khi Bàn Giao Công Việc Kế Toán – Giá Thành

Tài liệu chi tiết hóa các tiêu chí bắt buộc phải vượt qua (Pass) ở cả 4 tầng trước khi một tác vụ hoặc file Excel được phép báo cáo hoàn thành.

---

## Tầng 1: Nghiệm thu Yêu cầu & Phạm vi (Scope & Requirement Gate)

| Mã | Tiêu chí kiểm tra | Điều kiện đạt (PASS) | Cách xử lý nếu chưa đạt |
|---|---|---|---|
| **R-01** | Đúng đối tượng & phạm vi | Đúng dự án, phân khu (vd: BT1 79 Villa, BT02, KS01...), đúng kỳ khóa sổ kế toán theo yêu cầu của anh. | Rà lại đề bài, bổ sung đúng phân khu/kỳ. |
| **R-02** | Đủ cấu phần đầu ra | Đủ các bảng/sheet, đủ các cột chỉ tiêu và các dòng khoản mục anh yêu cầu. | Bổ sung ngay các cột/sheet còn thiếu. |
| **R-03** | Bảo toàn file gốc | File gốc của anh không bị ghi đè làm mất dữ liệu; bản hoàn thiện được lưu thành phiên bản rõ ràng (ví dụ `_Ver_3.xlsx` hoặc `_HoanThien.xlsx`). | Khôi phục file gốc nếu lỡ chạm vào, xuất sang file mới. |

---

## Tầng 2: Nghiệm thu Kỹ thuật Công thức Excel (Technical Formula Gate)

| Mã | Tiêu chí kiểm tra | Điều kiện đạt (PASS) | Cách xử lý nếu chưa đạt |
|---|---|---|---|
| **T-01** | Tính toán lại bằng Excel thật | Đã mở bằng Excel COM và chạy `CalculateFullRebuild()` để mọi công thức đều có giá trị thực tế mới nhất. | Chạy `verify_completion_gate.py --recalc`. |
| **T-02** | Không có lỗi công thức | Số lượng ô có giá trị `#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`, `#NUM!`, `#NULL!` trên toàn bộ các sheet hiển thị bằng **0**. | Truy vết từng địa chỉ ô lỗi, sửa lại tham chiếu hoặc bọc `IFERROR`/`IF(Mẫu_số>0,...)` hợp lý. |
| **T-03** | Không đứt phạm vi `SUM` / `SUBTOTAL` | Mọi dòng nhóm cha (`C`, `D`, `E`, `F`...) phải bao phủ trọn vẹn từ dòng con đầu tiên đến dòng con cuối cùng; dòng `Tổng cộng` phải cộng đủ 100% các nhóm cha. | Sửa lại vùng `SUM`/`SUBTOTAL(9,...)`. |
| **T-04** | Khớp khóa `SUMIFS` / `XLOOKUP` | Không có khoản mục nào bên sheet dữ liệu nguồn bị bỏ rơi do dư dấu cách (`" "`), lệch chữ hoa/thường hoặc lệch tên với sheet tổng hợp. | Chuẩn hóa tên khoản mục (`TRIM`) hoặc dùng Mã khoản mục (`MA_KM`). |
| **T-05** | Sạch rác Workbook | Không sinh thêm Defined Names lỗi (`_?`, `#REF!`), không làm hỏng liên kết ngoài hiện hữu của file. | Chạy chế độ `--clean-names` qua Excel COM. |

---

## Tầng 3: Nghiệm thu Nghiệp vụ Kế toán & Giá thành (Accounting & Costing Gate)

| Mã | Tiêu chí kiểm tra | Điều kiện đạt (PASS) | Cách xử lý nếu chưa đạt |
|---|---|---|---|
| **A-01** | Cân đối Tổng giá thành | `Tổng giá thành = Thực tế lũy kế (241/154) + Tổng trích trước (335)` tại mọi dòng khoản mục và dòng Tổng cộng (`Chênh lệch = 0`). | Kiểm tra các dòng thiếu công thức cộng ngang. |
| **A-02** | Không trích trước âm & không trùng | `Trích trước theo HĐ = MAX(Giá trị HĐ - Thực tế, 0) >= 0`. Không có gói thầu nào vừa nằm ở *Đã ký HĐ* vừa bị cộng trùng ở *Chưa ký HĐ (TMĐT)*. | Sửa công thức `MAX(...,0)` và rà cột phân nhóm trên sheet TMĐT. |
| **A-03** | Cân đối Phân bổ Quỹ căn / Sản phẩm | `SUM(Tổng giá vốn từng căn) - Tổng giá thành phân khu = 0` (sai số làm tròn `< 1 đồng`). Từng thành phần (Tiền đất, Hạ tầng, XD nhà, Nội thất, Tư vấn & QLDA, Lãi vay) cộng dọc theo quỹ căn phải khớp đúng từng nhóm bên sheet Giá thành. | Kiểm tra mẫu số phân bổ (tổng DT đất, tổng GFA, đặc biệt khi có căn mẫu tính đích danh thì mẫu số của phần còn lại phải trừ đi GFA của căn mẫu nếu phân bổ riêng). |
| **A-04** | Cân đối Nhà thầu Xây lắp (`154`) | `Dở dang đầu kỳ + Tổng phát sinh (621+622+623+627) - Giảm giá thành - Dở dang cuối kỳ = Giá thành hoàn thành (632)`. Tổng `627` đã phân bổ cho các hạng mục = Tổng `627` phát sinh. | Kiểm tra công thức phân bổ `627` và dòng xử lý chênh lệch làm tròn cuối bảng. |
| **A-05** | Chuẩn tính Lãi vay & Tham số | Số ngày tính lãi các kỳ liên tiếp `= Ngày_cuối_kỳ_này - Ngày_cuối_kỳ_trước` (không cộng `+1` gây đếm trùng ngày). Các giả định ước tính (số tháng, đơn giá lương...) được ghi chú căn cứ rõ ràng. | Sửa công thức trừ ngày và bổ sung thuyết minh vào cột *Căn cứ cơ sở*. |

---

## Tầng 4: Nghiệm thu Trình bày & Khả năng Sử dụng (Presentation & Auditability Gate)

1. **Định dạng số:** Số tiền VNĐ hiển thị dạng `#,##0` (không để số thập phân dài lê thê như `8147007624.527848`), diện tích hiển thị `#,##0.00`, tỷ lệ `%` hiển thị `0.00%`.
2. **Độ rộng cột & Dòng:** Cột nội dung có `Wrap Text`, các cột số tiền đủ rộng (`>= 16-18`) để khi in hoặc mở lên không bị `########`.
3. **Dòng / Cột Kiểm tra (`Check`):** Luôn có ô kiểm tra chênh lệch hiển thị tường minh trên bảng để Kế toán trưởng nhìn vào thấy ngay số `0` hoặc chữ `OK`.
