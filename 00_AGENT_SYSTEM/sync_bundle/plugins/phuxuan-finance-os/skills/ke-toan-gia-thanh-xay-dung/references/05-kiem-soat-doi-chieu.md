# 05. Checklist Kiểm soát, Đối chiếu & Các Lỗi Thường gặp trong File Giá thành

Tài liệu dùng để rà soát (audit) bất kỳ file Excel tính giá thành nào trước khi trình ký Kế toán trưởng / Ban lãnh đạo.

---

## 1. 12 Chốt Kiểm soát Bắt buộc (12-Point Costing Audit)

Khi rà soát hoặc xây dựng file giá thành, phải kiểm tra đủ 12 chốt sau:

| Mã chốt | Nội dung kiểm soát | Công thức / Cách kiểm tra |
|---|---|---|
| **CHK-01** | **Khớp Tổng cộng dọc vs Tổng các nhóm (Vertical Sum)** | Trên bảng Tổng hợp Giá thành, dòng `Tổng cộng` (`Row 9`) phải bằng đúng tổng các nhóm `A + B + C + D + E + F + G`. Kiểm tra từng nhóm con (`C`, `D`, `E`, `F`) xem hàm `SUM`/`SUBTOTAL` có bỏ sót dòng đầu hoặc dòng cuối không. |
| **CHK-02** | **Khớp Tổng cộng ngang (Horizontal Balance)** | Với mỗi dòng khoản mục: `Tổng dự toán (F) = Đã ký HĐ (D) + Chưa ký HĐ (E)` (trừ các khoản mục không qua HĐ); `Tổng trích trước (N) = Trích trước HĐ (L) + Trích trước TMĐT (M)`; `Tổng giá thành (P) = Thực tế 241/154 (I) + Tổng trích trước (N)`. |
| **CHK-03** | **Khớp Khóa `SUMIFS` giữa các Sheet (Orphan Keys)** | Mọi giá trị ở cột Phân loại/Khoản mục bên sheet `HĐ_NT`, `TMDT FS`, `TMDT 15.7` phải khớp 100% (kể cả dấu cách, chữ hoa/thường) với tên/mã khoản mục bên sheet `Giá thành`. Nếu `SUM(Giá thành) < SUM(Sheet nguồn)` nghĩa là có dòng bị rớt do lệch tên! |
| **CHK-04** | **Khớp Phân bổ Hợp đồng ngang các Phân khu** | Trên sheet `HĐ_NT`: Tổng giá trị HĐ phân bổ cho tất cả các phân khu (`SUM(D_r:P_r)`) phải bằng `Giá trị HĐ trước VAT (C_r)`. Tương tự, tổng nghiệm thu các phân khu (`SUM(R_r:AD_r)`) phải bằng `Tổng nghiệm thu (Q_r)`. |
| **CHK-05** | **Khớp Tổng Giá vốn Quỹ căn vs Tổng Giá thành Phân khu** | Trên sheet `Quỹ căn`: `SUM(Giá vốn từng căn từ căn 1 đến căn N) - Tổng giá thành phân khu (P9) = 0`. Đồng thời kiểm tra từng cột thành phần (Tiền đất, Hạ tầng, Xây dựng, Nội thất, Tư vấn + QLDA, Lãi vay) của 79 căn cộng lại có khớp từng nhóm tương ứng bên sheet `Giá thành` không. |
| **CHK-06** | **Kiểm tra Trích trước âm hoặc Thực tế vượt Hợp đồng** | Rà các dòng có `Thực tế 241/154 (I) > Giá trị HĐ đã ký (D)`. Khi đó `L = MAX(D - I, 0) = 0`, cần ghi chú rõ: *"Thực tế vượt HĐ gốc – cần bổ sung phụ lục HĐ hoặc kiểm tra nhầm mã khoản mục"*. |
| **CHK-07** | **Kiểm tra Trùng chi phí giữa Trích trước HĐ và Trích trước TMĐT** | Nếu một gói thầu đã ký HĐ (nằm trong cột `D`), nhưng bên sheet `TMDT` vẫn để nhãn `"Chưa ký hợp đồng"` (chui vào cột `E` và `M`), khoản chi phí đó sẽ bị tính **2 lần** vào giá thành! |
| **CHK-08** | **Kiểm tra Đếm ngày Lãi vay (Day-Count Check)** | Kiểm tra cột `Số ngày` trên sheet `Ước tính lãi vay`: tổng số ngày của tất cả các kỳ trong 1 năm không được vượt quá 365 (hoặc 366 năm nhuận). Phát hiện lỗi `=K27-K26+1` làm mỗi kỳ bị dư 1 ngày. |
| **CHK-09** | **Kiểm tra Diện tích Đất & GFA giữa Pháp lý – Thiết kế – Quỹ căn** | Đối chiếu Tổng diện tích đất (`F5`) và Tổng GFA (`P5`) trên sheet `Quỹ căn` với Quyết định giao đất, Quy hoạch 1/500 và Hồ sơ thiết kế cơ sở/bản vẽ thi công. Lưu ý các ô tính diện tích nhân hệ số (ví dụ `=107.87*2` ở căn ghép). |
| **CHK-10** | **Phát hiện Số cứng trong Công thức (Hardcoded Numbers)** | Quét các công thức chứa hằng số lớn (ví dụ `=22*400000000`, `+500000000`) không có tham chiếu ô hoặc giải thích căn cứ. |
| **CHK-11** | **Kiểm tra Liên kết ngoài (External Links) & Defined Names rác** | Kiểm tra các công thức trỏ ra file ngoài dạng `='[70]HẠ TẦNG'!F7` (nếu file ngoài thay đổi hoặc mất đường dẫn sẽ gây rủi ro `#REF!`/`#VALUE!` khi cập nhật) và dọn dẹp các Defined Names lỗi (`_?`, `#REF!`). |
| **CHK-12** | **Đối chiếu Sổ Cái Kế toán (GL Tie-Out)** | Tổng cột `Giá trị phát sinh thực tế 241/154 lũy kế` của toàn bộ các phân khu trên bảng tính giá thành phải khớp đúng với Số dư Nợ TK `2412` + TK `154` trên Bảng cân đối phát sinh đến ngày khóa sổ. |

---

## 2. Các Phát hiện Thực tế trên File Mẫu `MHO_P.Gia thành_Giá thành 79 villa Ver_2.xlsx` (Bài học Kinh nghiệm)

Khi hỗ trợ anh làm việc trên file dự án Mường Hoa (79 Villa) hoặc các dự án tương tự, luôn lưu ý 8 điểm thực tế đã phát hiện sau:

1. **Lệch dòng tham chiếu giữa `Giá thành 79 Villa!F28` và `TMDT FS` (Làm trích trước thừa `8,67 tỷ`):**
   - Tại `Giá thành 79 Villa!F28` (*Chi phí quản lý, chung khác*), công thức đang trỏ `='TMDT FS'!C20` (`13,23 tỷ` — thực chất là dòng *Tư vấn thiết kế* trên `TMDT FS`), trong khi dòng *"Chi phí quản lý, chung khác"* thực sự trên `TMDT FS` nằm ở **dòng 23 (`C23` = 3,72 tỷ)**.
   - Đồng thời ô `L28` (*Trích trước theo HĐ*) đang bỏ trống (lẽ ra `=MAX(D28-I28,0) = 697,44 triệu`).
2. **Copy nhầm số lượng căn `*46` thay vì `*12` tại nhóm G1 trên `TMDT 15.7!C149:C150` (Đội giá thành `10,97 tỷ`):**
   - Tại mục `c. G1: 12 căn (01 căn mẫu B14.9 + 11 căn đại trà)` trên sheet `TMDT 15.7`, dòng `149` (*Cung cấp thảm*) đang là `=165508423*46` (`7,61 tỷ`) và dòng `150` (*Cung cấp Rèm*) đang là `=(150138216+6901880)*46` (`7,22 tỷ`) do copy từ nhóm A2X (46 căn) xuống quên sửa thành `*12`.
3. **Lệch số căn nhóm A2X trên `TMDT 15.7!C110:C115` và `C133:C137` (`*47` thay vì `*46`):**
   - Mục `D.c` (`R107`) đã tính riêng 01 căn mẫu A2X (`B12-2`), dòng `R109` ghi rõ `"A2X: 46 căn"`, nhưng công thức tại `C110:C115` và `C133:C137` lại nhân với `*47` (làm thừa 1 căn A2X = `4,76 tỷ`).
4. **Sót khoản mục `"Tư vấn PB toàn dự án"` từ `HĐ_NT` sang `Giá thành 79 Villa`:**
   - Trên `HĐ_NT` dòng `132` có mục `5. Tư vấn PB toàn dự án` (`J132 = 5.883.905,23 đ`), nhưng bảng `Giá thành 79 Villa` mục `C` chỉ có 4 dòng (`13..16`), làm `D9` lệch với `HĐ_NT!J5` đúng `5.883.905,23 đ`.
5. **Bỏ trống công thức dự toán `E14:F16` cho 3 mục Tư vấn trên `Giá thành 79 Villa`:**
   - Các ô `E14:F16` (*Tư vấn thiết kế kiến trúc, Tư vấn kỹ thuật, Tư vấn giám sát*) đang để trống không lấy `SUMIFS` từ `TMDT FS`.
6. **Số cứng trong công thức trích trước:**
   - Ô `Giá thành 79 Villa!M27` (*Trích trước chi phí lương*) đang viết `=22*400000000` (`8,8 tỷ`) mà chưa tách tham số.
7. **Đếm trùng 1 ngày mỗi quý trong bảng `Ước tính lãi vay` (`L27:L39`):**
   - Từ dòng `27` đến `39` của sheet `Ước tính lãi vay`, cột `L` dùng `=K27-K26+1` khiến ngày `25` cuối mỗi quý bị tính lãi 2 lần (369 ngày/năm), làm lãi vay ước tính (`N41 = 119,61 tỷ`) cao hơn thực tế `1,26 tỷ`.
8. **Cách tách cột `AK` (Nội thất) trên `Quỹ can BT1_Đích danh` & Rác kỹ thuật:**
   - Các dòng hoàn thiện trần/tường/sàn/đá/gỗ/vách kính/artwork của 78 căn đại trà (`R111:R115`, `R118:R122`, `R125:R129` trên `TMDT 15.7`) đang bỏ trống cột `M`, nên bị đẩy sang cột `AJ` và phân bổ ngược lại cho cả 3 căn mẫu.
   - File có **12.069 Defined Names** (6.699 Name lỗi `_?`) và **63 ô External Links** (`'[70]HẠ TẦNG'!`).
