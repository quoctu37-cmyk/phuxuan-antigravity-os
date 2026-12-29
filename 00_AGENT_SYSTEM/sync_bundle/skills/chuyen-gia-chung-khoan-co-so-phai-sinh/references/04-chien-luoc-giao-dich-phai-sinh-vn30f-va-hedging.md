# 04. CHIẾN LƯỢC GIAO DỊCH CHỨNG KHOÁN PHÁI SINH (VN30F1M) & PHÒNG VỆ DANH MỤC CƠ SỞ (HEDGING)

## I. THÔNG SỐ KỸ THUẬT & BẢN CHẤT HỢP ĐỒNG TƯƠNG LAI CHỈ SỐ VN30 (`VN30F1M`)

Giao dịch phái sinh chỉ số `VN30F1M` (hợp đồng đáo hạn tháng gần nhất) là công cụ 2 chiều (`Long` khi kỳ vọng tăng, `Short` khi kỳ vọng giảm, đóng mở vị thế `T+0` ngay trong phiên) với đòn bẩy tài chính cao. Để chiến thắng bền vững, anh phải nắm chắc cấu trúc định lượng sau:

### 1. Quy cách Hợp đồng & Cách tính Lãi/Lỗ (`PnL`), Ký quỹ (`Margin`)
- **Tài sản cơ sở:** Chỉ số `VN30-Index` (rổ 30 cổ phiếu vốn hóa và thanh khoản lớn nhất sàn HOSE).
- **Hệ số nhân hợp đồng (`Contract Multiplier`):** **`100.000 VNĐ / 1 điểm chỉ số`**.
  - Ví dụ: Khi `VN30F1M = 1.350,0 điểm`, giá trị danh nghĩa 01 hợp đồng = `1.350 × 100.000 = 135.000.000 VNĐ`.
  - Chỉ số biến động `1,0 điểm` → Lãi/Lỗ **`100.000 VNĐ / hợp đồng`**. Biến động `10,0 điểm` → Lãi/Lỗ **`1.000.000 VNĐ / hợp đồng`**.
- **Tỷ lệ Ký quỹ Ban đầu (`Initial Margin - IM` tại VSD/VSDC):** Thông thường **`17%`** (cộng thêm tỷ lệ đệm an toàn tại CTCK để mở được 01 hợp đồng thường cần khoảng **`24 – 28 triệu đồng / hợp đồng`**; tuy nhiên để quản trị rủi ro chuẩn chuyên gia, nên phân bổ **`35 – 40 triệu đồng vốn thực / 01 hợp đồng mở`**).
- **Ngày Đáo hạn Cuối cùng:** **Thứ Năm thứ ba của tháng đáo hạn** (nếu trùng ngày nghỉ lễ thì lùi về ngày giao dịch liền trước). Giá thanh toán cuối cùng (`Final Settlement Price`) là trung bình số học giản đơn của chỉ số `VN30` trong `30 phút cuối phiên` (gồm 15 phút khớp lệnh liên tục và 15 phút khớp lệnh định kỳ đóng cửa `ATC`), sau khi loại bỏ 3 giá trị cao nhất và 3 giá trị thấp nhất.

---

## II. 3 CHỈ SỐ ĐỊNH LƯỢNG BẮT BUỘC PHẢI ĐỌC TRƯỚC MỖI PHIÊN PHÁI SINH

### 1. Độ lệch `Basis` và Định giá Hợp lý (`Fair Value`)
$$\text{Basis thực tế} = \text{Giá VN30F1M} - \text{Điểm VN30 Cơ sở}$$
$$\text{Giá Hợp Lý Lý Thuyết (Fair Value)} = \text{VN30} \times \left[1 + (r - d) \times \frac{\text{Số ngày còn lại đến đáo hạn}}{365}\right]$$
*(Trong đó $r$ là lãi suất phi rủi ro ~4.5%/năm, $d$ là tỷ suất cổ tức rổ VN30 ~1.5%/năm).*

**Cách đọc `Basis` thực chiến:**
- **`Basis` trong biên hợp lý (`-3.0 đến +4.0 điểm`):** Thị trường cân bằng, giao dịch thuần theo xu hướng kỹ thuật.
- **`Basis` dương quá rộng (`> +7.0 đến +12.0 điểm`):** Tâm lý đám đông đang quá hưng phấn (`Over-optimistic`). **Cấm đuổi lệnh `Long` giá cao** vì chỉ cần cơ sở chững lại là phái sinh sẽ bị đạp thu hẹp `Basis` rất nhanh.
- **`Basis` âm sâu (`< -6.0 đến -12.0 điểm`):** Tâm lý bi quan tột độ hoặc dòng tiền lớn đang mở vị thế `Short Hedging`. Tuy nhiên nếu cơ sở ngừng rơi tại hỗ trợ cứng mà `Basis` âm sâu → Rất dễ xảy ra hiện tượng **`Short Squeeze` (Kéo thốc ép phe Short đóng lệnh cắt lỗ)**.

### 2. Khối lượng Mở Qua Đêm (`Open Interest - OI`) & Vị thế Khối Ngoại / Tự Doanh
- **`OI tăng mạnh (> 45.000 – 55.000 HĐ)` đi kèm Giá tăng/giảm có xu hướng:** Dòng tiền lớn đang nạp thêm tiền giữ vị thế theo xu hướng lớn (`Big Trend`). Khi nhóm dẫn dắt xả vị thế, biến động sẽ cực mạnh (`20 – 35 điểm/phiên`).
- **`OI giảm mạnh` khi Giá đang tăng:** Đa phần là nhịp hồi kỹ thuật do phe `Short` mua đóng vị thế (`Short Covering`), chưa phải dòng tiền `Long` mới bền vững.

### 3. Bảng Tính `Pivot Points` Tự Động Cho Giao Dịch Trong Phiên (`Intraday Levels`)
Từ dữ liệu phiên liền trước (`High` $H$, `Low` $L$, `Close` $C$), bộ Tool tự động tính 7 mốc giá quan trọng nhất cho phiên hôm nay:
- **Trục Xoay Trung Tâm (`Pivot Point - P`):**
  $$P = \frac{H + L + C}{3}$$
- **3 Mốc Kháng Cự (`R1, R2, R3`):**
  $$R_1 = 2P - L, \qquad R_2 = P + (H - L), \qquad R_3 = H + 2(P - L)$$
- **3 Mốc Hỗ Trợ (`S1, S2, S3`):**
  $$S_1 = 2P - H, \qquad S_2 = P - (H - L), \qquad S_3 = L - 2(H - P)$$
- **Quy tắc giao dịch theo `Pivot`:**
  - Nếu giá mở cửa và giữ vững **trên trục `P`**, đồng thời nằm trên `EMA20 (khung M15)` → **Ưu tiên canh `Long`** khi test lại `P` hoặc `EMA20`, mục tiêu chốt lời tại `R1` và `R2`.
  - Nếu giá gãy xuống **dưới trục `P`** và nằm dưới `EMA20 (khung M15)` → **Ưu tiên canh `Short`** khi hồi test lại `P` hoặc `EMA20`, mục tiêu chốt lời tại `S1` và `S2`.

---

## III. 4 SETUP VÀO LỆNH `LONG / SHORT` XÁC SUẤT THẮNG CAO NHẤT (`HIGH-WINRATE SETUPS`)

### Setup 1: `Trend Pullback EMA20 + Trục Pivot P` (Đánh thuận xu hướng khung M15/M5)
- **Điều kiện Mở `LONG`:**
  1. Khung `H1` và `M15`: Giá nằm trên `EMA20` và trên trục `Pivot (P)`, đường `EMA20` dốc lên, `MACD > Signal`.
  2. Nhịp điều chỉnh trong phiên đưa giá lùi về chạm vùng hội tụ `EMA20 (M15)` / `Pivot P` với **khối lượng bán nhỏ dần (cạn cung)**.
  3. Xuất hiện nến rút chân tăng (`Pinbar / Bullish Engulfing`) trên khung `M5` kèm `RSI(14)` bật lên từ vùng `45–50`.
  4. **Vào lệnh `LONG`:** Ngay khi đóng nến xác nhận. **Cắt lỗ (`SL`):** Dưới đáy nhịp chỉnh hoặc `-3.5 đến -4.5 điểm` (`1.5 × ATR`). **Chốt lời (`TP`):** `TP1` tại `R1` (`+6 đến +8 điểm`), `TP2` tại `R2` (`+12 đến +15 điểm`).

- **Điều kiện Mở `SHORT` (Ngược lại hoàn toàn):**
  1. Khung `H1` và `M15`: Giá nằm dưới `EMA20` và dưới trục `Pivot (P)`, đường `EMA20` dốc xuống, `MACD < Signal`.
  2. Nhịp hồi kỹ thuật yếu ớt chạm lại `EMA20 (M15)` / `Pivot P` với Volume thấp, xuất hiện nến cụt đầu (`Shooting Star / Bearish Engulfing`).
  3. **Vào lệnh `SHORT`:** Ngay khi gãy đáy nến tín hiệu `M5`. **Cắt lỗ (`SL`):** Trên đỉnh nhịp hồi (`3.5 – 4.5 điểm`). **Chốt lời (`TP`):** `TP1` tại `S1`, `TP2` tại `S2`.

### Setup 2: `Breakout Nền Tích Lũy Hẹp Đầu Phiên (Box Breakout + BB Squeeze)`
- **Bối cảnh:** Trong suốt phiên sáng (`9h00 – 11h15` hoặc đến `13h15`), `VN30F1M` đi ngang trong một biên hộp hẹp chỉ `3 – 5 điểm`, dải `Bollinger Bands` khung `M5/M15` thắt cổ chai cực chặt, `ADX` bắt đầu ngóc lên từ đáy.
- **Tín hiệu Hành động:**
  - Nếu cây nến `M5/M15` đóng cửa **vượt hẳn cạnh trên của hộp** kèm **Volume gấp `≥ 2 lần` trung bình 20 nến** và nhóm cổ phiếu trụ `VN30` (`FPT, TCB, MBB, ACB, HPG, VCB...`) đồng loạt khớp lệnh mua chủ động → **Vào `LONG` theo đà Breakout** (hoặc chờ nhịp `Retest` cạnh trên hộp).
  - Nếu cây nến đóng cửa **thủng cạnh dưới của hộp** kèm Volume bán đột biến → **Vào `SHORT` theo đà Breakdown**.

### Setup 3: `Đảo Chiều Phân Kỳ Tại Cực Trị Kháng Cự / Hỗ Trợ Cứng (R2 / S2 Reversal)`
- **Điều kiện Mở `SHORT` Đảo Chiều tại `R2 / Đỉnh Cũ`:**
  - Giá kéo căng lên vùng kháng cự mạnh `R2` (cách xa `EMA20` khung M15 trên `10–12 điểm`), `RSI (M15) > 75`.
  - Giá tạo **Đỉnh 2 cao hơn Đỉnh 1** tại vùng `R2`, nhưng **`RSI` và `MACD Histogram` tạo Đỉnh 2 thấp hơn Đỉnh 1 (Phân kỳ Âm)**, xuất hiện nến `Upthrust` Volume cực đại nhưng không vượt được tiếp.
  - **Vào `SHORT`:** Khi giá thủng đáy cây nến xác nhận phân kỳ. **SL:** Đặt trên đỉnh cao nhất `3.0 điểm`. **TP:** Chốt tại `EMA20 (M15)` hoặc `R1 / P`.
- **Điều kiện Mở `LONG` Đảo Chiều tại `S2 / Đáy Cũ`:**
  - Tương tự nhưng ngược lại: Giá rơi về `S2`, tạo **Phân kỳ Dương 2 đáy trên `RSI/MACD (M15)`** kèm nến `Stopping Volume / Spring` rút chân mạnh.

### Setup 4: `Chiến Thuật Phòng Vệ Danh Mục Cơ Sở Bằng Phái Sinh (Portfolio Beta Hedging)`
Đây là vũ khí lợi hại nhất của các Quỹ đầu tư và Nhà đầu tư chuyên nghiệp:
- **Tình huống áp dụng:** Anh đang nắm giữ danh mục cổ phiếu cơ sở trị giá ví dụ **`2.000.000.000 VNĐ`** (hàng chưa về `T+2.5` hoặc là cổ phiếu chiến lược có giá vốn rất tốt không muốn bán mất hàng), nhưng thị trường chung (`VN-Index / VN30`) bất ngờ xuất hiện tín hiệu rủi ro điều chỉnh ngắn hạn `-5% đến -10%`.
- **Công thức tính Số Hợp đồng `SHORT VN30F1M` cần mở để Phòng vệ (`Beta-Adjusted Hedge Ratio`):**
  $$N_{\text{HĐ Short Hedge}} = \text{ROUND}\left(\frac{\text{Giá trị Thị trường Danh mục Cơ sở} \times \beta_{\text{Danh mục}} \times \text{Tỷ lệ muốn phòng vệ (\%)}}{\text{Điểm VN30F1M} \times 100.000}\right)$$
- **Ví dụ minh họa trực관:**
  - Giá trị danh mục cổ phiếu cơ sở đang nắm giữ = `1.500.000.000 VNĐ`.
  - Hệ số biến động `Beta` bình quân của danh mục so với VN30 = `1.15`.
  - Điểm `VN30F1M` hiện tại = `1.350 điểm` (`1 HĐ = 135.000.000 VNĐ`).
  - Muốn phòng vệ `100%` rủi ro thị trường trong nhịp chỉnh:
    $$N_{\text{HĐ Short Hedge}} = \frac{1.500.000.000 \times 1.15 \times 100\%}{1.350 \times 100.000} = \frac{1.725.000.000}{135.000.000} \approx \mathbf{13 \text{ Hợp đồng Short}}$$
  - **Kết quả:** Nếu thị trường giảm `50 điểm`, khoản lãi từ `13 HĐ Short` (`13 × 50 × 100.000 = +65.000.000 VNĐ`) sẽ bù đắp đúng phần sụt giảm tạm thời của danh mục cơ sở! Khi thị trường tạo đáy xong, anh chốt lời `13 HĐ Short` và lấy chính khoản tiền lãi đó mua gom thêm cổ phiếu cơ sở ở vùng giá đáy!
