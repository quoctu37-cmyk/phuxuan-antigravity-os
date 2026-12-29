# 01. Nghiệp vụ Giá thành Chủ đầu tư Bất động sản (Dự án Đô thị / Nghỉ dưỡng)

Tài liệu chuẩn hóa phương pháp tính giá thành, trích trước chi phí và phân bổ giá vốn theo quỹ căn cho Chủ đầu tư BĐS (áp dụng cho biệt thự, liền kề, shophouse, căn hộ, khách sạn).

---

## 1. Mô hình "3 Lớp Chi phí" trong Bảng Tổng hợp Giá thành

Khi dự án BĐS đủ điều kiện bàn giao một phần hoặc toàn bộ để ghi nhận doanh thu nhưng chưa quyết toán toàn bộ dự án, giá thành đầy đủ (Full Costing) được xác định qua **3 lớp số liệu**:

| Lớp số liệu | Cột trên Bảng Giá thành | Ý nghĩa & Nguồn dữ liệu |
|---|---|---|
| **Lớp 1: Dự toán / TMĐT** | - Đã ký HĐ (`D`)<br>- Chưa ký HĐ (`E`)<br>- Tổng dự toán (`F = D + E`) | Căn cứ từ Tổng mức đầu tư (TMĐT) được phê duyệt (hoặc FS Ngân hàng, Dự toán A-B do ban KTKĐ/Kế hoạch cập nhật). Tách rõ phần đã ký hợp đồng và phần chưa ký hợp đồng. |
| **Lớp 2: Thực tế phát sinh lũy kế** | Giá trị 241/154 lũy kế đến ngày khóa sổ (`I`) | Chi phí thực tế đã tập hợp trên sổ kế toán (TK 2412 / TK 154) và bảng tổng hợp nghiệm thu A-B thực tế lũy kế (trước VAT). |
| **Lớp 3: Trích trước chi phí (TK 335)** | - Trích trước theo HĐ (`L`)<br>- Trích trước theo TMĐT (`M`)<br>- Tổng trích trước (`N = L + M`) | Phần chi phí chắc chắn sẽ còn phát sinh để hoàn thiện hạng mục/dự án theo thiết kế được duyệt nhưng chưa có hồ sơ nghiệm thu tại ngày khóa sổ. |

### Công thức cốt lõi cho từng khoản mục (dòng $r$)

1. **Dự toán Đã ký hợp đồng** ($D_r$):
   $$\text{D}_r = \text{SUMIFS}(\text{Bảng HĐ\_NT}[\text{Giá trị HĐ của Phân khu}], \text{Bảng HĐ\_NT}[\text{Mã KM}], \text{Mã KM}_r)$$
2. **Dự toán Chưa ký hợp đồng** ($E_r$):
   - Cách 1 (Từ bảng bóc tách TMĐT đã gắn trạng thái "Chưa ký hợp đồng"):
     $$\text{E}_r = \text{SUMIFS}(\text{TMĐT}[\text{Giá trị trước thuế}], \text{TMĐT}[\text{Mã KM}], \text{Mã KM}_r, \text{TMĐT}[\text{Nhóm}], \text{"Chưa ký hợp đồng"})$$
   - Cách 2 (Nếu chỉ có Tổng TMĐT $F_r$):
     $$\text{E}_r = \max(F_r - D_r, 0)$$
3. **Thực tế lũy kế 241/154** ($I_r$):
   $$\text{I}_r = \text{SUMIFS}(\text{Bảng HĐ\_NT}[\text{Giá trị NT của Phân khu}], \text{Bảng HĐ\_NT}[\text{Mã KM}], \text{Mã KM}_r)$$
4. **Trích trước theo Hợp đồng đã ký** ($L_r$):
   $$\text{L}_r = \max(D_r - I_r, 0)$$
   *(Nếu $I_r > D_r$ tức thực tế đã vượt hợp đồng gốc do phát sinh chưa ký phụ lục, phần trích trước theo HĐ bằng 0 và cần cảnh báo rà soát phụ lục HĐ).*
5. **Trích trước theo TMĐT (phần chưa ký HĐ)** ($M_r$):
   - Với khoản mục xây lắp/tư vấn có theo dõi tách HĐ: $M_r = E_r$
   - Với khoản mục không qua hợp đồng mua ngoài (tiền đất, lương ban QLDA, lãi vay ước tính): $M_r = \max(F_r - I_r, 0)$ hoặc liên kết từ bảng tính chi tiết ước tính.
6. **Tổng trích trước** ($N_r$):
   $$\text{N}_r = L_r + M_r$$
7. **Tổng giá thành toàn phân khu** ($P_r$):
   $$\text{P}_r = I_r + N_r$$

> **Lưu ý kiểm soát:** Nếu mọi khoản mục đều có $I_r \le D_r$ và $F_r = D_r + E_r$, thì $P_r = I_r + (D_r - I_r) + E_r = F_r$. Nếu có khoản mục $I_r > D_r$, lúc đó $P_r = I_r + E_r > F_r$ (vượt dự toán). Do đó luôn phải có cột kiểm tra `Chênh lệch Giá thành vs Dự toán = P - F`.

---

## 2. Danh mục 7 Nhóm Khoản mục Chi phí Chuẩn (A – G)

Khi thiết kế bảng tính, luôn gắn **Mã khoản mục (`MA_KM`)** cố định để làm khóa `SUMIFS` (tránh dùng tên tiếng Việt dễ lệch dấu cách, hoa/thường):

| Mã KM | Khoản mục chi phí | Tiêu thức phân bổ từ Dự án → Phân khu | Tiêu thức phân bổ từ Phân khu → Từng Căn/Lô |
|---|---|---|---|
| **A** | **CHI PHÍ ĐỀN BÙ, GPMB** | Diện tích đất thương phẩm / đất giao từng phân khu | Diện tích ô đất từng căn ($m^2$ đất) |
| **B** | **CHI PHÍ SỬ DỤNG ĐẤT / THUÊ ĐẤT** | Quyết định tính tiền SDĐ riêng từng phân khu hoặc theo diện tích đất thương phẩm | Diện tích ô đất từng căn ($m^2$ đất) |
| **C** | **CHI PHÍ TƯ VẤN ĐẦU TƯ XÂY DỰNG** | Đích danh theo HĐ; nếu HĐ chung toàn dự án thì phân bổ theo DT đất thương phẩm hoặc tổng GFA | Tổng diện tích sàn xây dựng GFA ($m^2$ sàn) |
| C.01 | Tư vấn khảo sát, lập hồ sơ | Theo HĐ_NT / TMĐT | GFA ($m^2$ sàn) |
| C.02 | Tư vấn thiết kế kiến trúc | Theo HĐ_NT / TMĐT | GFA ($m^2$ sàn) |
| C.03 | Tư vấn kỹ thuật | Theo HĐ_NT / TMĐT | GFA ($m^2$ sàn) |
| C.04 | Tư vấn giám sát | Theo HĐ_NT / TMĐT | GFA ($m^2$ sàn) |
| **D** | **CHI PHÍ XÂY DỰNG HẠ TẦNG** | Đích danh nội khu; nếu hạ tầng trục chính dùng chung thì phân bổ theo DT đất thương phẩm | Diện tích ô đất từng căn ($m^2$ đất) |
| D.01 | Hạng mục san lấp | Theo HĐ_NT / TMĐT | Diện tích ô đất ($m^2$ đất) |
| D.02 | HM Hạ tầng kỹ thuật, cảnh quan | Theo HĐ_NT / TMĐT | Diện tích ô đất ($m^2$ đất) |
| D.03 | Hạng mục Kè | Theo HĐ_NT / TMĐT | Diện tích ô đất ($m^2$ đất) |
| D.04 | HM hạ tầng M&E | Theo HĐ_NT / TMĐT | Diện tích ô đất ($m^2$ đất) |
| D.05 | Hạng mục phụ trợ | Theo HĐ_NT / TMĐT | Diện tích ô đất ($m^2$ đất) |
| **E** | **CHI PHÍ XÂY DỰNG NHÀ** | Đích danh từng phân khu | Đích danh (căn mẫu/đặc thù) + GFA ($m^2$ sàn) |
| E.01 | XD phần thô, hoàn thiện mặt ngoài | Đích danh phân khu | GFA ($m^2$ sàn) hoặc Đích danh theo mẫu căn |
| E.02 | Thiết bị, hoàn thiện nội thất (liền & rời) | Đích danh phân khu | Căn mẫu gán **đích danh** theo dự toán/quyết toán căn mẫu; các căn còn lại phân bổ phần chi phí còn lại theo GFA |
| **F** | **CHI PHÍ QUẢN LÝ, CHI PHÍ CHUNG** | Phân bổ theo tỷ lệ Tổng chi phí xây dựng trực tiếp hoặc GFA | GFA ($m^2$ sàn) |
| F.01 | Chi phí lương Ban QLDA | Theo quy chế phân bổ / FS | GFA ($m^2$ sàn) |
| F.02 | Chi phí quản lý, chung khác | Theo HĐ_NT / FS | GFA ($m^2$ sàn) |
| **G** | **CHI PHÍ LÃI VAY VỐN HÓA** | Đích danh khoản vay tài trợ phân khu + phân bổ khoản vay chung | GFA ($m^2$ sàn) |

---

## 3. Kỹ thuật Phân bổ Giá vốn theo Quỹ căn (Đích danh kết hợp Hệ số/GFA)

Trong một phân khu (ví dụ 79 căn biệt thự BT1), thường có:
- **Các căn mẫu / căn đặc biệt** (ví dụ `B12-2`, `B13-18`, `B14-9` có đầu tư full nội thất rời + liền tường hoặc thiết kế riêng).
- **Các căn đại trà** (bàn giao thô hoặc tiêu chuẩn cơ bản).

### Quy tắc tách & phân bổ không lệch tổng:
1. Gọi $P_{\text{E}}$ là Tổng giá thành Xây dựng nhà (gồm Thô + Nội thất) của cả phân khu ($N$ căn).
2. Tách phần chi phí **Đích danh nội thất/hoàn thiện** của các căn mẫu $k \in \text{Mẫu}$ là $C_{\text{đích danh}, k}$, và phần nội thất của các căn đại trà (nếu có) theo bảng bóc tách dự toán.
3. Phần chi phí Xây dựng & Hoàn thiện chung còn lại phân bổ cho tất cả $N$ căn theo diện tích sàn $GFA_i$:
   $$\text{Đơn giá XD chung/m}^2\text{ GFA} = \frac{P_{\text{E}} - \sum_{i=1}^{N} C_{\text{nội thất}, i}}{\sum_{i=1}^{N} GFA_i}$$
4. Với nhóm căn đại trà (không phải căn mẫu), nếu có một gói nội thất chung $M_{\text{còn lại}}$ dành riêng cho các căn đại trà:
   $$\text{Chi phí nội thất căn đại trà } i = \frac{M_{\text{còn lại}}}{\sum_{j \notin \text{Mẫu}} GFA_j} \times GFA_i$$
5. **Chốt kiểm soát bắt buộc trên Sheet Quỹ căn:**
   - Ô kiểm tra Tổng giá vốn 79 căn so với Tổng giá thành phân khu:
     `Check = SUM(Tổng giá vốn từng căn) - Tổng giá thành phân khu (P9)` → **Phải bằng 0**.

---

## 4. Ước tính và Vốn hóa Chi phí Lãi vay (VAS 16)

1. **Điều kiện vốn hóa:** Khoản vay phục vụ trực tiếp việc đầu tư xây dựng tài sản dở dang (dự án BĐS cần thời gian đủ dài > 12 tháng để hoàn thành đưa vào sử dụng/bán).
2. **Thời điểm tạm ngừng / chấm dứt vốn hóa:**
   - **Tạm ngừng:** Khi dự án ngừng thi công hoàn toàn trong một giai đoạn dài và không thực hiện các công tác kỹ thuật/hành chính trọng yếu.
   - **Chấm dứt:** Khi công trình/phân khu đã hoàn thành phần lớn các hạng mục thiết yếu để sẵn sàng bàn giao (dù vẫn còn các công việc chỉnh sửa nhỏ hoặc thủ tục hành chính). Lãi vay phát sinh sau thời điểm hoàn thành phải hạch toán vào **TK 635** (không được đưa vào 2412/154 hay trích trước vào giá thành).
3. **Cách tính lãi vay ước tính theo dòng tiền giải ngân – trả nợ:**
   - Dư nợ cuối kỳ $t$: $\text{Dư nợ}_t = \text{Dư nợ}_{t-1} + \text{Giải ngân}_t - \text{Trả nợ gốc}_t$
   - Số ngày tính lãi kỳ $t$:
     - Kỳ đầu tiên (từ ngày bắt đầu $T_{\text{đầu}}$ đến ngày chốt lãi $T_1$): `= T_1 - T_đầu + 1` (hoặc `T_1 - T_đầu` tùy quy ước ngân hàng).
     - Các kỳ tiếp theo nối tiếp từ $T_{t-1}$ đến $T_t$: **BẮT BUỘC** dùng `= T_t - T_{t-1}` (**KHÔNG cộng +1** nếu $T_{t-1}$ đã được tính ở kỳ trước, tránh đếm trùng 1 ngày mỗi quý/tháng).
   - Tiền lãi kỳ $t$: `= Dư_nợ_t * Số_ngày_t * Lãi_suất_năm / 365`
4. **Kiểm soát thuế TNDN (Nghị định 132/2020/NĐ-CP):** Nếu doanh nghiệp có giao dịch liên kết, kiểm tra trần chi phí lãi vay thuần $\le 30\% \text{ EBITDA}$ (lưu ý phần lãi vay đã vốn hóa vào giá trị dự án đầu tư trong kỳ).
