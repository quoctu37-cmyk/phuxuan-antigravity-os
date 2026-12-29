# 02. HỆ THỐNG PHÂN TÍCH KỸ THUẬT ĐA KHUNG, CHỈ BÁO ĐỊNH LƯỢNG & HÀNH VI GIÁ – KHỐI LƯỢNG (VSA / WYCKOFF)

## I. NGUYÊN LÝ CỐT LÕI: "DÒNG TIỀN LỚN KHÔNG THỂ CHE GIẤU DẤU CHÂN TRÊN KHỐI LƯỢNG"

Nếu **Phân tích Tài chính (FA)** giúp anh chọn đúng **"Doanh nghiệp Vàng"**, thì **Phân tích Kỹ thuật (TA) & VSA (Volume Spread Analysis)** giúp anh trả lời chính xác:
1. Cổ phiếu đang nằm ở pha nào trong **4 Pha Chu kỳ của Tổ chức (Tích lũy – Đẩy giá – Phân phối – Đè giá)**?
2. **Điểm Mua có xác suất thắng cao nhất** nằm ở đâu để vừa mua xong cổ phiếu chạy ngay, không bị chôn vốn hàng tháng trời?
3. **Điểm Cắt lỗ & Điểm Chốt lời** đặt ở mức giá nào dựa trên cấu trúc cung – cầu thực tế?

---

## II. BỘ 6 NHÓM CHỈ BÁO KỸ THUẬT THỰC CHIẾN TRONG HỆ THỐNG TOOL

### 1. Hệ thống Đường Trung bình Động (`EMA 10 – MA 20 – MA 50 – MA 200`) & Tiêu chí Xu hướng Stage 2
Áp dụng bộ lọc xu hướng **Trend Template của Mark Minervini (SEPA)** kết hợp đặc thù TTCK Việt Nam:
- **`EMA 10` (Đường dẫn sóng ngắn hạn):** Các siêu cổ phiếu trong nhịp tăng mạnh sẽ bám sát `EMA 10`. Chạm `EMA 10` rút chân là điểm mua gia tăng trong sóng mạnh.
- **`MA 20` (Trục sinh tử ngắn hạn – Bollinger Middle Band):**
  - `Giá > MA 20` và `MA 20` hướng lên: Xu hướng tăng ngắn hạn nguyên vẹn.
  - `Giá thủng MA 20` kèm `Volume > 130% MA20 Vol`: Tín hiệu cảnh báo gãy nhịp tăng ngắn hạn, phải hạ tỷ trọng hoặc chốt lời.
- **`MA 50` (Trục xu hướng trung hạn – Đường phòng thủ của Tổ chức):**
  - Các quỹ đầu tư và dòng tiền lớn thường đỡ giá cổ phiếu dẫn dắt tại quanh `MA 50` trong các nhịp điều chỉnh lớn của thị trường chung.
- **`MA 200` (Ranh giới Uptrend / Downtrend dài hạn):**
  - **Quy tắc Bất khả xâm phạm:** Tuyệt đối **KHÔNG MUA ĐẦU TƯ** đối với cổ phiếu đang nằm dưới `MA 200` và đường `MA 200` đang chúc xuống (Pha 4 – Đè giá).
- **Trạng thái Sắp xếp Hoàn hảo (`Bullish Alignment` – Đạt điểm tối đa về Xu hướng):**
  $$\text{Giá hiện tại} > \text{EMA 10} \ge \text{MA 20} > \text{MA 50} > \text{MA 200}$$

### 2. Chỉ báo Cường độ Xu hướng (`ADX 14` & `+DI / -DI`)
Rất nhiều nhà đầu tư bị thua lỗ vì dùng chỉ báo xu hướng (MA/MACD) trong lúc cổ phiếu đi ngang (`Sideway`). `ADX (14)` giải quyết triệt để vấn đề này:
- **`ADX < 20`:** Cổ phiếu đang đi ngang tích lũy hoặc không có xu hướng rõ ràng → **Không mua đuổi khi giá chạm biên trên**, chỉ mua thăm dò tại hỗ trợ nền.
- **`ADX từ 20 đến 40` và đang dốc lên (kèm `+DI > -DI`):** Cổ phiếu đang trong **Pha Đẩy giá (`Markup`) mạnh mẽ nhất** → Ưu tiên đánh theo xu hướng (`Trend-Following`) và giữ chặt vị thế.
- **`ADX > 45 – 50` và bắt đầu gập đầu xuống:** Xu hướng tăng đã quá nóng, cảnh báo nhịp chững lại hoặc phân phối ngắn hạn → Không mua mới, chuẩn bị chốt lời từng phần.

### 3. Hệ thống Động lượng (`RSI 14` & `MACD 12, 26, 9`)
1. **Chỉ báo Sức mạnh Tương đối `RSI (14)`:**
   - **Vùng Mua Vàng của Cổ phiếu Mạnh (`Sweet Spot`): `RSI từ 52 đến 68`**.
     + Khi `RSI` vượt lên trên `50–55` từ vùng tích lũy: Xác nhận phe Mua (Cầu) đã hoàn toàn áp đảo phe Bán (Cung).
     + Khi `RSI > 72 – 75`: Cổ phiếu vào vùng **Quá mua (`Overbought`) ngắn hạn** → Tuyệt đối không FOMO mua đuổi giá xanh/trần; chờ nhịp chỉnh nhẹ hạ nhiệt RSI hoặc canh chốt lời `TP1`.
     + Khi `RSI < 30`: Vùng **Quá bán (`Oversold`)** → Chỉ xem xét bắt nhịp hồi nếu cổ phiếu về đúng hỗ trợ cứng dài hạn (`MA200` / đáy cũ) và xuất hiện **Phân kỳ Dương RSI 2 đáy**.
2. **Chỉ báo `MACD (12, 26, 9)`:**
   - **Tín hiệu Mua Chuẩn 1 (Giao cắt vàng trên trục 0):** Đường `MACD` cắt lên đường `Signal` khi cả hai đường đều đang nằm **trên trục `0`** (`MACD > Signal > 0`) → Xác suất thành công cao nhất (nhịp tăng thứ 2 sau khi rũ bỏ).
   - **Tín hiệu Mua Chuẩn 2 (Phân kỳ Dương 2 đoạn `Histogram`):** Giá tạo đáy sau thấp hơn hoặc bằng đáy trước tại hỗ trợ, nhưng đỉnh âm của `MACD Histogram` thu hẹp rõ rệt và chuyển sang xanh.
   - **Tín hiệu Bán Cảnh báo Sớm:** Giá tạo đỉnh cao mới nhưng đỉnh `MACD` và `RSI` thấp hơn đỉnh trước (**Phân kỳ Âm 2 đỉnh**) → Bán chốt lời tối thiểu `50% – 70%` danh mục ngay lập tức!

### 4. Dải Băng Biến động (`Bollinger Bands 20, 2`) & Biên Độ Dao Động Thực (`ATR 14`)
- **Mẫu hình Thắt Cổ Chai (`Bollinger BandWidth Squeeze`):**
  - Khi hai biên `Upper Band` và `Lower Band` co hẹp sát vào nhau (biên độ nền giá trong 3–4 tuần chỉ dao động `< 6%–8%`), đi kèm thanh khoản cạn kiệt (`Volume < 60% MA20 Vol`) → Cổ phiếu đang nén lò xo cực đại trước một cơn sóng lớn.
  - Ngay khi xuất hiện cây nến mở rộng biên độ đóng cửa vượt `Upper Band` với `Volume ≥ 150% MA20 Vol` → **Điểm Mua Breakout kinh điển**.
- **Ứng dụng `ATR (14)` (Average True Range) để Đặt Cắt Lỗ Khoa Học:**
  - Thay vì đặt cắt lỗ cảm tính dễ bị "quét Stop-loss oan" trong phiên rồi cổ phiếu kéo tăng lại, đặt điểm cắt lỗ dựa trên biến động tự nhiên `ATR(14)` của từng mã:
    $$\text{Giá Cắt Lỗ Kỹ Thuật} = \text{Giá Hỗ Trợ Nền (hoặc Giá Mua)} - k \times \text{ATR(14)} \quad (k \in [1.5, 2.0])$$
    *(Đồng thời chặn trần rủi ro tối đa không bao giờ vượt quá `-7%` từ giá mua).*

### 5. Sức mạnh Giá Tương đối (`RS Rating` – Relative Strength vs VN-Index)
- Cổ phiếu dẫn dắt (`Leader`) luôn là cổ phiếu:
  1. **Khi `VN-Index` điều chỉnh giảm:** Nó giảm ít hơn thị trường, giữ vững trên `MA20/MA50` hoặc đi ngang siết nền.
  2. **Khi `VN-Index` vừa tạo đáy hồi phục:** Nó là cổ phiếu đầu tiên vượt đỉnh 52 tuần hoặc đỉnh 3 tháng!
- Trong bộ Tool Lọc Cổ phiếu, chỉ số **`RS Rating (Thang điểm 1 – 99)`** ưu tiên lọc các mã có **`RS ≥ 75 – 80`**.

---

## III. PHƯƠNG PHÁP ĐỌC HÀNH VI GIÁ – KHỐI LƯỢNG (VSA / WYCKOFF) & MẪU HÌNH VCP

### 1. Bốn Pha Chu kỳ Cổ phiếu theo Wyckoff
```
                    [PHA 3: PHÂN PHỐI (DISTRIBUTION)]
                    Biến động lỏng lẻo, nến cụt đầu (Upthrust),
                    Vol rất to nhưng giá không tăng thêm được.
                       ┌─────────────────────────┐
                      ╱                           ╲
     [PHA 2: ĐẨY GIÁ]╱                             ╲ [PHA 4: ĐÈ GIÁ]
     (MARKUP - STAGE 2)                             ╲ (MARKDOWN - STAGE 4)
     Giá > MA20 > MA50,                              ╲ Giá < MA50 < MA200,
     Vol tăng khi lên,                                ╲ Tuyệt đối đứng ngoài!
     Vol cạn khi chỉnh.                                ╲
    ╱                                                   ╲_________________
───┘
[PHA 1: TÍCH LŨY (ACCUMULATION)]
Đi ngang biên hẹp nhiều tuần/tháng,
Rũ bỏ (Spring) + Test cung Vol cạn kiệt.
```

### 2. Mẫu hình Thu hẹp Độ Biến động (`VCP – Volatility Contraction Pattern`)
Đây là mẫu hình tìm điểm mua an toàn và hiệu quả nhất trên TTCK Việt Nam:
- **Nhịp rũ 1 (`T1`):** Cổ phiếu điều chỉnh từ đỉnh xuống khoảng `-12% đến -18%`, sau đó hồi phục lên gần đỉnh cũ.
- **Nhịp rũ 2 (`T2`):** Cổ phiếu điều chỉnh nông hơn, chỉ khoảng `-6% đến -10%`, khối lượng bán giảm rõ rệt.
- **Nhịp siết nền cuối (`T3` – Điểm Pivot):** Giá đi ngang rất chặt trong 5–10 phiên ngay sát dưới kháng cự với biên độ chỉ `-2% đến -4%`, xuất hiện các phiên **`No Supply` / `Test Cung`** (nến rút chân nhẹ, khối lượng thấp nhất trong 10–20 phiên, chỉ bằng `40%–65% MA20 Vol`).
- **Hành động Giải ngân:**
  - **Mua 30% (Thăm dò):** Ngay tại phiên `Test cung` thành công ở nhịp `T3` quanh `MA20`.
  - **Mua 50% (Gia tăng):** Khi xuất hiện phiên **`Pocket Pivot`** (giá bật tăng từ nền `MA10/MA20` với `Volume > 120%–130% MA20 Vol`).
  - **Mua 20% (Hoàn tất):** Khi giá chính thức vượt qua **Điểm Pivot (Đỉnh nền VCP)** với `Volume ≥ 150% MA20 Vol` và đóng cửa ở phần trên của cây nến.

### 3. Bảng Nhận Diện 6 Tín Hiệu Nến – Khối Lượng VSA Quan Trọng Nhất

| Tín hiệu VSA | Đặc điểm Nến (Spread & Close) | Đặc điểm Khối lượng (Volume) | Ý nghĩa Cung – Cầu | Hành động Chuẩn |
|---|---|---|---|---|
| **1. Test Cung (`Test for Supply / No Supply`)** | Nến thân hẹp, nhúng xuống dưới tham chiếu trong phiên rồi rút chân đóng cửa xanh hoặc tham chiếu tại nền giá. | **Cạn kiệt** (`< 65% MA20 Vol`). | Lượng hàng trôi nổi nhỏ lẻ muốn bán đã cạn sạch; tạo lập sẵn sàng kéo giá. | **MUA THĂM DÒ 30%–50% tại nền.** |
| **2. Rũ bỏ Cuối (`Spring / Shakeout`)** | Giá nhúng thủng nhẹ đáy nền hỗ trợ hoặc `MA20/MA50` trong phiên để ép cắt lỗ, sau đó kéo ngược mạnh đóng cửa nửa trên thân nến. | Trung bình hoặc hơi cao (do hấp thụ hết lực bán cắt lỗ). | Tạo lập gom sạch lượng hàng hoảng loạn trước khi vào sóng chính. | **MUA khi giá lấy lại nền hỗ trợ.** |
| **3. Điểm Nổ Sớm (`Pocket Pivot`)** | Nến tăng điểm dứt khoát (`+2.5% đến +4.5%`) từ ngay sát `EMA10/MA20` khi vẫn còn nằm trong nền tích lũy. | Lớn hơn khối lượng của bất kỳ phiên giảm nào trong 10 phiên trước đó (`~120%–150% MA20`). | Dòng tiền thông minh chủ động gom mạnh trước khi vượt đỉnh. | **MUA GIA TĂNG 50% vị thế (Lợi thế T+2.5 cực lớn).** |
| **4. Bùng nổ Vượt đỉnh (`SOS / Standard Breakout`)** | Nến thân dài (`Wide Spread`), đóng cửa cao nhất phiên (`> +4% đến kịch trần +7%`), vượt hẳn kháng cự nền. | **Bùng nổ** (`≥ 150% – 250% MA20 Vol`). | Cầu áp đảo hoàn toàn cung, chính thức bước vào nhịp chạy nước rút. | **MUA NỐT 20% đầu phiên nổ hoặc NẮM GIỮ GỒNG LÃI.** |
| **5. Nỗ lực Không Kết quả (`Upthrust / Effort No Result`)** | Giá kéo xanh mạnh đầu phiên vượt đỉnh nhưng cuối phiên bị bán dội ngược tạo râu nến trên dài, đóng cửa đỏ hoặc sát thấp nhất phiên. | **Cực lớn** (`> 200% MA20 Vol`). | Tạo lập lợi dụng sự hưng phấn để xả hàng lớn vào đầu nhà đầu tư FOMO. | **TUYỆT ĐỐI KHÔNG MUA; HẠ 50% TỶ TRỌNG.** |
| **6. Gãy Nền Khối lượng Lớn (`SOW – Sign of Weakness`)** | Nến giảm biên độ lớn (`> -3.5% đến giảm sàn`), đóng cửa xuyên thủng `MA20 / MA50` và đáy nền tích lũy. | **Đột biến cao** (`> 150% MA20 Vol`). | Dòng tiền lớn thoát hàng quyết liệt, cấu trúc tăng giá bị phá vỡ. | **CẮT LỖ / BÁN DỨT KHOÁT 100%.** |
