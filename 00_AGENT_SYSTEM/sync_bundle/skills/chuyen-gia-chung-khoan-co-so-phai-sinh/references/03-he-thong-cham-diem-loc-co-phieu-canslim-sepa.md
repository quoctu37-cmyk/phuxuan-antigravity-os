# 03. HỆ THỐNG CHẤM ĐIỂM ĐỊNH LƯỢNG 100 ĐIỂM (CANSLIM + SEPA + VSA) & THUẬT TOÁN LỌC CỔ PHIẾU TỰ ĐỘNG

## I. KIẾN TRÚC MA TRẬN CHẤM ĐIỂM 100 ĐIỂM (`QUANTITATIVE SCORING ENGINE`)

Để loại bỏ hoàn toàn cảm tính khi chọn cổ phiếu, hệ thống Tool Excel & Python của anh chấm điểm từng cổ phiếu trên thang **100 điểm**, chia thành **3 trụ cột định lượng**:
$$\text{Tổng Điểm Cổ Phiếu (100đ)} = \text{Điểm Cơ Bản \& Định Giá (45đ)} + \text{Điểm Kỹ Thuật \& Dòng Tiền (35đ)} + \text{Điểm Sức Mạnh Ngành \& RS (20đ)}$$

---

### 1. Trụ cột 1: Điểm Phân Tích Cơ Bản & Định Giá (`FA Score` – Tối đa 45 điểm)

| Mã Tiêu Chí | Chỉ Số Đánh Giá | Trọng Số | Thang Điểm Chi Tiết Trong Công Thức Excel / Python |
|---|---|---:|---|
| **FA-01** | **Hiệu quả Sinh lời (`ROE TTM`)** | **12 điểm** | • `ROE ≥ 20%`: **12 điểm**<br>• `15% ≤ ROE < 20%`: **9 điểm**<br>• `10% ≤ ROE < 15%`: **5 điểm**<br>• `ROE < 10%`: **0 điểm** |
| **FA-02** | **Tăng trưởng EPS & Doanh thu Quý (`EPS YoY Growth`)** | **12 điểm** | • `EPS YoY ≥ 25%`: **12 điểm**<br>• `15% ≤ EPS YoY < 25%`: **9 điểm**<br>• `5% ≤ EPS YoY < 15%`: **5 điểm**<br>• `EPS YoY < 5%`: **0 điểm** |
| **FA-03** | **Sức khỏe Tài chính & Chất lượng Tài sản (`Financial Health`)** | **10 điểm** | • Đạt chuẩn an toàn ngành (`Nợ ròng/VCSH < 0.8x` hoặc `NPL < 1.8%` với Bank) VÀ dòng tiền/dự phòng tốt: **10 điểm**<br>• Mức trung bình ngành: **6 điểm**<br>• Đòn bẩy cao / Dòng tiền yếu: **0 điểm** |
| **FA-04** | **Định giá & Biên An Toàn (`Margin of Safety / Upside`)** | **11 điểm** | • `Upside định giá ≥ +20%` (hoặc `P/E < P/E ngành` và `PEG < 1.0`): **11 điểm**<br>• `+10% ≤ Upside < +20%`: **8 điểm**<br>• `0% ≤ Upside < +10%`: **4 điểm**<br>• `Upside < 0%` (Đã vượt giá hợp lý): **0 điểm** |

---

### 2. Trụ cột 2: Điểm Phân Tích Kỹ Thuật & Hành Vi Giá – Khối Lượng (`TA Score` – Tối đa 35 điểm)

| Mã Tiêu Chí | Chỉ Số Đánh Giá | Trọng Số | Thang Điểm Chi Tiết Trong Công Thức Excel / Python |
|---|---|---:|---|
| **TA-01** | **Cấu trúc Xu hướng Đường Trung bình (`Trend Alignment`)** | **12 điểm** | • `Giá > MA20 > MA50 > MA200` (Stage 2 Uptrend hoàn hảo): **12 điểm**<br>• `Giá > MA20` và `Giá > MA50`: **8 điểm**<br>• `Giá < MA20` nhưng vẫn `> MA50` (Nhịp Pullback): **5 điểm**<br>• `Giá < MA50`: **0 điểm** |
| **TA-02** | **Động lượng & Cường độ Xu hướng (`RSI 14 + MACD + ADX`)** | **11 điểm** | • `50 ≤ RSI ≤ 68` VÀ `MACD > Signal` VÀ `ADX ≥ 20`: **11 điểm**<br>• `RSI ≥ 45` VÀ (`MACD > Signal` hoặc `ADX ≥ 18`): **7 điểm**<br>• `RSI > 72` (Quá mua ngắn hạn): **4 điểm**<br>• `RSI < 45` và `MACD < Signal`: **0 điểm** |
| **TA-03** | **Tín hiệu Dòng tiền & Nền giá VSA (`Volume / MA20 Vol`)** | **12 điểm** | • Điểm nổ `Pocket Pivot / Breakout` (`Giá tăng + Vol ≥ 1.3x MA20`) HOẶC `Test cung cạn Vol tại nền VCP`: **12 điểm**<br>• Dòng tiền tích cực (`Vol Ratio ≥ 1.05x` khi giá trên MA20): **8 điểm**<br>• Thanh khoản trung bình: **4 điểm**<br>• Bán tháo khối lượng lớn dưới MA20: **0 điểm** |

---

### 3. Trụ cột 3: Sức Mạnh Giá Tương Đối & Dòng Tiền Ngành (`RS & Sector Score` – Tối đa 20 điểm)

| Mã Tiêu Chí | Chỉ Số Đánh Giá | Trọng Số | Thang Điểm Chi Tiết Trong Công Thức Excel / Python |
|---|---|---:|---|
| **RS-01** | **Xếp hạng Sức mạnh Giá (`RS Rating 1–99` vs VN-Index)** | **12 điểm** | • `RS Rating ≥ 85` (Top 15% cổ phiếu dẫn dắt thị trường): **12 điểm**<br>• `75 ≤ RS Rating < 85`: **9 điểm**<br>• `60 ≤ RS Rating < 75`: **5 điểm**<br>• `RS Rating < 60`: **0 điểm** |
| **RS-02** | **Sức mạnh Dòng tiền Nhóm Ngành & Xúc tác (`Sector Catalyst`)** | **8 điểm** | • Ngành Dẫn dắt Sóng (`Leading Sector` – điểm ngành `≥ 8/10`): **8 điểm**<br>• Ngành Tích lũy Khả quan (`6 – 7.9/10`): **5 điểm**<br>• Ngành Suy yếu (`< 6/10`): **0 điểm** |

---

## II. BẢNG PHÂN HẠNG CỔ PHIẾU & HÀNH ĐỘNG KHUYẾN NGHỊ TỰ ĐỘNG

Dựa trên **Tổng Điểm (`0 – 100`)** kết hợp trạng thái kỹ thuật và tỷ lệ `R:R`, hệ thống tự động gán **Hạng Cổ Phiếu** và **Hướng Dẫn Hành Động**:

| Xếp Hạng | Tổng Điểm | Điều Kiện Kèm Theo | Khuyến Nghị Hành Động Chuẩn | Tỷ Trọng Tối Đa / NAV |
|---|---|---|---|---|
| **HẠNG S (SIÊU CỔ PHIẾU DẪN DẮT)** | **`≥ 85 điểm`** | `FA ≥ 36đ`, `TA ≥ 28đ`, `R:R ≥ 2.0` | **MUA MẠNH / ƯU TIÊN SỐ 1:** Giải ngân đủ 3 bước (`30% Thăm dò → 50% Pocket Pivot → 20% Breakout`). Giữ theo sóng trung hạn. | **`20% – 25% NAV`** |
| **HẠNG A (CỔ PHIẾU MẠNH KHẢ QUAN)** | **`75 – 84 điểm`** | `Giá > MA50`, `Upside ≥ 10%`, `R:R ≥ 1.8` | **MUA TÍCH LŨY / PULLBACK:** Canh nhịp chỉnh test lại `EMA10 / MA20` với Volume thấp để giải ngân `30% – 50%`, chờ nổ gia tăng. | **`15% – 20% NAV`** |
| **HẠNG B (CỔ PHIẾU THEO DÕI)** | **`65 – 74 điểm`** | Cơ bản tốt nhưng TA đang tích lũy hoặc vừa tăng nóng (`RSI > 72`) | **THEO DÕI / NẮM GIỮ:** Nếu đang có sẵn hàng thì tiếp tục nắm giữ hoặc chốt lời từng phần; nếu mua mới phải đợi chiết khấu về hỗ trợ cứng để đủ `R:R ≥ 2.0`. | **`10% – 15% NAV`** |
| **HẠNG C (ĐỨNG NGOÀI / CƠ CẤU)** | **`< 65 điểm`** | FA yếu hoặc TA gãy `MA50` | **ĐỨNG NGOÀI / BÁN CƠ CẤU:** Không giải ngân mới; nếu có trong danh mục thì canh nhịp hồi kỹ thuật để cơ cấu sang cổ phiếu Hạng S / Hạng A. | **`0% NAV`** |

---

## III. CÔNG THỨC TỰ ĐỘNG TÍNH VÙNG MUA – CẮT LỖ – CHỐT LỜI TRONG BỘ TOOL

Mọi mức giá hướng dẫn giao dịch trong Sheet `03_TONG_HOP_DIEM_VA_KHUYEN_NGHI` đều được tính toán tự động bằng công thức toán học khách quan:

1. **Vùng Mua 1 – Mua Thăm Dò Tại Nền (`30% vị thế`):**
   $$\text{Giá Mua 1 (Pullback)} = \max\left(\text{MA20}, \text{Giá Hỗ Trợ Nền}\right)$$
2. **Vùng Mua 2 – Mua Gia Tăng Tại Điểm Xác Nhận (`50% vị thế`):**
   $$\text{Giá Mua 2 (Standard Entry)} = \text{Giá Hiện Tại (khi nằm trong biên }\le +3\% \text{ từ MA20)}$$
3. **Điểm Mua 3 – Mua Breakout Vượt Kháng Cự Nền (`20% vị thế cuối`):**
   $$\text{Giá Mua 3 (Breakout Pivot)} = \text{Đỉnh Nền Tích Lũy Ngắn Hạn (Kháng cự gần)}$$
4. **Điểm Cắt Lỗ Bắt Buộc (`Stop-Loss Price`):**
   $$\text{Giá Cắt Lỗ (SL)} = \max\left(\text{Giá Hiện Tại} \times 93\%, \text{Hỗ Trợ Nền} - 1.5 \times \text{ATR(14)}\right)$$
   *(Đảm bảo mức lỗ tối đa trên mỗi cổ phiếu không bao giờ vượt quá `-7%` và nằm ngay dưới vùng đệm nhiễu `ATR` của hỗ trợ).*
5. **Mục Tiêu Chốt Lời (`Take-Profit 1 & Take-Profit 2`):**
   - **Mục tiêu ngắn hạn (`TP1` – Chốt 40%–50% vị thế):**
     $$\text{TP1} = \max\left(\text{Giá Hiện Tại} \times 1.12, \text{Giá Hiện Tại} + 2.0 \times (\text{Giá Hiện Tại} - \text{SL})\right)$$
   - **Mục tiêu trung hạn / Định giá (`TP2` – Chốt 30%–50% tiếp theo):**
     $$\text{TP2} = \max\left(\text{Giá Hợp Lý Định Giá (Fair Value)}, \text{TP1} \times 1.08\right)$$
6. **Tỷ lệ Lợi Nhuận / Rủi Ro (`Risk-Reward Ratio - R:R`):**
   $$\text{R:R (theo TP2)} = \frac{\text{TP2} - \text{Giá Hiện Tại}}{\text{Giá Hiện Tại} - \text{Giá Cắt Lỗ (SL)}}$$
