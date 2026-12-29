# 02. Nghiệp vụ Giá thành Nhà thầu Xây lắp (TK 621, 622, 623, 627, 154)

Tài liệu chuẩn hóa quy trình tập hợp chi phí, phân bổ chi phí chung, đánh giá dở dang cuối kỳ và tính giá thành công trình/hạng mục đối với doanh nghiệp thi công xây lắp.

---

## 1. Đối tượng Tập hợp Chi phí và Đối tượng Tính Giá thành

- **Đối tượng tập hợp chi phí:** Từng công trình, hạng mục công trình, gói thầu/hợp đồng xây dựng, hoặc giai đoạn/điểm dừng kỹ thuật có giá trị dự toán riêng.
- **Mã hóa chuẩn trên Excel & phần mềm kế toán:**
  - `MA_CT`: Mã công trình / Dự án
  - `MA_HM`: Mã hạng mục / Gói thầu
  - `MA_KM`: Mã khoản mục chi phí (`621`, `622`, `623`, `627`)

---

## 2. Tập hợp & Kiểm soát 4 Khoản mục Chi phí Sản xuất Xây lắp

### 2.1. Chi phí Nguyên vật liệu trực tiếp (TK 621)
- **Nguồn dữ liệu:** Phiếu xuất kho vật tư cho công trình (từ TK 152) + Hóa đơn mua vật tư chuyển thẳng đến chân công trình không qua kho (từ TK 331/111/112) − Vật tư thừa nhập lại kho cuối kỳ hoặc điều chuyển sang công trình khác.
- **Kiểm soát định mức (Rất quan trọng):**
  - Luôn đối chiếu **Lượng xuất thực tế** so với **Định mức vật tư theo Dự toán / BOQ nghiệm thu**:
    $$\text{Chênh lệch lượng} = \text{Lượng thực xuất} - (\text{Khối lượng nghiệm thu} \times \text{Định mức BOQ})$$
  - Phần vật liệu hao hụt **vượt định mức cho phép**: Không được tính vào giá thành công trình (TK 154) mà phải kết chuyển thẳng vào **TK 632** (và loại trừ khi quyết toán thuế TNDN nếu không có biên bản giải trình nguyên nhân bất khả kháng hợp lệ).

### 2.2. Chi phí Nhân công trực tiếp (TK 622)
- **Bao gồm:** Lương, phụ cấp công nhân trực tiếp xây lắp (biên chế hoặc thời vụ), chi phí nhân công thuê ngoài/giao khoán tổ đội (không bao gồm BHXH, BHYT, BHTN, KPCĐ của công nhân trực tiếp nếu doanh nghiệp hạch toán phần trích theo lương vào TK 627 theo chế độ kế toán).
- **Hồ sơ bắt buộc đi kèm bảng tính:** Hợp đồng giao khoán / HĐLĐ thời vụ, Bảng chấm công công trường, Bảng nghiệm thu khối lượng giao khoán nhân công, Bảng thanh toán lương có chữ ký, hồ sơ CCCD/MST và cam kết/khấu trừ thuế TNCN.

### 2.3. Chi phí Sử dụng Máy thi công (TK 623)
- **Các tiểu khoản quản trị (theo TT 99/2025 doanh nghiệp tự chủ mở chi tiết):**
  - `6231`: Chi phí nhân công điều khiển máy, phục vụ máy
  - `6232`: Chi phí vật liệu, nhiên liệu (xăng, dầu, mỡ, điện) chạy máy
  - `6233`: Chi phí dụng cụ sản xuất liên quan máy thi công
  - `6234`: Chi phí khấu hao máy móc thi công
  - `6237`: Chi phí dịch vụ mua ngoài (thuê máy theo ca/tháng, sửa chữa nhỏ, bảo hiểm máy)
  - `6238`: Chi phí bằng tiền khác
- **Phân bổ TK 623 cho các công trình:**
  - Nếu máy phục vụ **1 công trình duy nhất**: Tập hợp trực tiếp theo mã công trình.
  - Nếu máy phục vụ **nhiều công trình trong kỳ**: Phân bổ theo **Số ca máy / giờ máy thực tế hoạt động** (căn cứ Nhật trình máy thi công) hoặc theo **Khối lượng công việc máy thực hiện**:
    $$\text{Chi phí máy phân bổ cho CT } i = \frac{\text{Tổng chi phí máy } M}{\sum_{k} \text{Số ca máy CT } k} \times \text{Số ca máy CT } i$$

### 2.4. Chi phí Sản xuất chung (TK 627)
- **Bao gồm:** Lương + các khoản trích theo lương của nhân viên quản lý đội/Ban chỉ huy công trường; BHXH/BHYT/BHTN/KPCĐ của công nhân trực tiếp xây lắp; vật liệu dùng chung công trường; công cụ dụng cụ (giàn giáo, cốp pha, đồ bảo hộ phân bổ từ TK 242); khấu hao TSCĐ dùng chung; chi phí lán trại tạm; dịch vụ mua ngoài (điện, nước, bảo vệ công trường, thí nghiệm vật liệu...).
- **Tiêu thức phân bổ TK 627 dùng chung cho nhiều công trình/hạng mục:**
  - **Cách 1 (Phổ biến nhất):** Phân bổ theo **Tổng chi phí trực tiếp** ($621 + 622 + 623$):
    $$\text{627 phân bổ cho CT } i = \frac{\text{Tổng 627 chung}}{\sum_{k} (621_k + 622_k + 623_k)} \times (621_i + 622_i + 623_i)$$
  - **Cách 2:** Phân bổ theo **Chi phí nhân công trực tiếp (622)** (khi các công trình có tỷ trọng cơ giới hóa tương đồng).
  - **Cách 3:** Phân bổ theo **Doanh thu / Giá trị khối lượng hoàn thành trong kỳ** (chỉ dùng cho kỳ các công trình đều có nghiệm thu, cẩn trọng với công trình đang thi công dở dang chưa nghiệm thu).

---

## 3. Đánh giá Sản phẩm Dở dang Cuối kỳ (TK 154) & Tính Giá thành

### Công thức cân đối tổng quát (cho từng Công trình / Hạng mục $i$):
$$\text{Giá thành hoàn thành trong kỳ } (Z_i) = D_{\text{đầu kỳ}, i} + C_{\text{phát sinh}, i} - G_{\text{giảm khác}, i} - D_{\text{cuối kỳ}, i}$$
Trong đó:
- $D_{\text{đầu kỳ}, i}$: Chi phí SXKD dở dang đầu kỳ (Dư Nợ đầu kỳ TK 154 của công trình $i$).
- $C_{\text{phát sinh}, i} = 621_i + 622_i + 623_i + 627_i$: Tổng chi phí phát sinh trong kỳ kết chuyển sang TK 154.
- $G_{\text{giảm khác}, i}$: Vật tư thu hồi, phế liệu, bồi thường, chi phí vượt định mức loại trừ.
- $D_{\text{cuối kỳ}, i}$: Chi phí SXKD dở dang cuối kỳ.

### 3 Phương pháp xác định $D_{\text{cuối kỳ}, i}$ trong xây lắp:
1. **Thanh toán khi hoàn thành toàn bộ hợp đồng / hạng mục:**
   - Nếu công trình **chưa nghiệm thu bàn giao**: Toàn bộ chi phí lũy kế là dở dang cuối kỳ ($D_{\text{cuối kỳ}} = D_{\text{đầu kỳ}} + C_{\text{phát sinh}} - G$, $Z = 0$).
   - Nếu công trình **đã nghiệm thu bàn giao hoàn thành**: $D_{\text{cuối kỳ}} = 0$, toàn bộ kết chuyển sang giá vốn ($Z = D_{\text{đầu kỳ}} + C_{\text{phát sinh}} - G$).
2. **Nghiệm thu theo điểm dừng kỹ thuật / giai đoạn:**
   - Các hạng mục/giai đoạn đã có Biên bản nghiệm thu A-B và xuất hóa đơn: Kết chuyển toàn bộ chi phí của hạng mục đó sang TK 632.
   - Các hạng mục đang thi công dở dang chưa đến điểm dừng: Kiểm kê khối lượng dở dang thực tế cuối kỳ.
3. **Phương pháp tỷ lệ hoàn thành / chi phí dự toán (khi một hạng mục vừa có phần nghiệm thu vừa có phần dở dang):**
   $$D_{\text{cuối kỳ}} = \frac{D_{\text{đầu kỳ}} + C_{\text{phát sinh}}}{Q_{\text{hoàn thành quy đổi}} + Q_{\text{dở dang quy đổi}}} \times Q_{\text{dở dang quy đổi}}$$
   *(Trong đó $Q$ tính theo giá trị dự toán trước thuế của phần khối lượng đã nghiệm thu và phần khối lượng dở dang kiểm kê cuối kỳ).*
