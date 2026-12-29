# 05. CẨM NANG HƯỚNG DẪN MUA – BÁN THỰC CHIẾN, ĐI VỐN KIM TỰ THÁP T+2.5 & QUẢN TRỊ RỦI RO DANH MỤC

## I. MA TRẬN PHÂN BỔ TỶ TRỌNG VỐN THEO TRẠNG THÁI THỊ TRƯỜNG (`MARKET REGIME ALLOCATION`)

3 trên 4 cổ phiếu trên sàn sẽ vận động cùng chiều với xu hướng của `VN-Index`. Vì vậy, trước khi giải ngân bất kỳ đồng vốn nào, phải xác định **Chế độ Thị trường (`Market Regime`)** để khóa trần tỷ trọng cổ phiếu tối đa:

| Trạng thái Thị trường (`VN-Index`) | Dấu hiệu Nhận diện Kỹ thuật & Dòng tiền | Tỷ trọng Cổ phiếu Cơ sở Tối đa | Tỷ trọng Tiền mặt Dự phòng | Chiến lược Hành động Chủ đạo |
|---|---|---:|---:|---|
| **1. UPTREND XÁC NHẬN (`Bùng nổ theo đà - FTD`)** | `VN-Index > MA20 > MA50`, đường `MA20` dốc lên; số mã tăng áp đảo mã giảm; có phiên bùng nổ theo đà (`tăng > 1.5%`, Vol vượt trung bình). | **`80% – 100% NAV`** | `0% – 20% NAV` | Tập trung đánh vào **Cổ phiếu Hạng S & Hạng A** thuộc ngành dẫn dắt; mua cả điểm `Pullback` lẫn điểm `Breakout`; gồng lãi theo `MA20/MA50`. |
| **2. TÍCH LŨY ĐI NGANG (`Sideway Box`)** | `VN-Index` dao động trong biên độ `±3% – 5%` quanh `MA20/MA50`, `ADX < 20`, dòng tiền phân hóa luân phiên từng ngành ngắn hạn (`T+3 đến T+7`). | **`50% – 60% NAV`** | `40% – 50% NAV` | **Tuyệt đối không mua đuổi khi cổ phiếu nổ xanh mạnh (> +4%)**; chỉ mua tại nền hỗ trợ khi test cung Vol cạn; chủ động chốt lời ngắn hạn khi chạm kháng cự (`+10%..12%`). |
| **3. CẢNH BÁO PHÂN PHỐI (`Distribution Top`)** | Xuất hiện từ **4 – 5 phiên phân phối** trong vòng 3 tuần (chỉ số giảm `> 0.5%` với thanh khoản cao hơn phiên trước); `VN-Index` thủng `MA20` với Volume lớn. | **`20% – 30% NAV`** | `70% – 80% NAV` | Chốt lời toàn bộ các mã yếu; kéo chặn lãi (`Trailing Stop`) sát lên cho mã khỏe; mở vị thế **`Short VN30F1M Hedging`** bảo vệ phần danh mục còn giữ. |
| **4. DOWNTREND (`Sóng Giảm Trung Hạn`)** | `VN-Index < MA20 < MA50` và `MA50` chúc xuống; các nhịp hồi đều bị bán dội ngược với thanh khoản thấp. | **`0% – 15% NAV`** | `85% – 100% NAV` | **Nghỉ ngơi bảo toàn tiền mặt ở Cơ sở** (gửi tiết kiệm/MMF qua đêm); chỉ giao dịch ngắn hạn Phái sinh `VN30F1M` thuận xu hướng giảm. |

---

## II. KỸ THUẬT ĐI VỐN KIM TỰ THÁP 3 BƯỚC (`30% – 50% – 20%`) THÍCH ỨNG CHU KỲ `T+2.5`

Trên thị trường chứng khoán Việt Nam, cổ phiếu mua ngày `T+0` phải đến **chiều ngày `T+2` (tức `T+2.5`, sau 13h00)** mới về tài khoản để có thể bán. Nếu anh mua `100%` tiền vào một mã trong cùng 1 phiên (đặc biệt là phiên đua lệnh giá cao), khi gặp biến cố bất ngờ ngay chiều hôm đó hoặc ngày `T+1`, anh sẽ hoàn toàn bị động!

Để khắc phục triệt để rủi ro `T+2.5`, luôn giải ngân theo **Mô hình Kim Tự Tháp Đúng (`Right-Side-Up Pyramid` – `30% → 50% → 20%`)**:

```
                  ┌───────────────┐
                  │ BƯỚC 3: 20%   │ ◄── Mua nốt 20% khi Giá VƯỢT ĐỈNH NỀN (Breakout)
                  │ (Breakout)    │     với Volume >= 150% MA20 (Đã có 80% hàng lãi sẵn!)
              ┌───┴───────────────┴───┐
              │     BƯỚC 2: 50%       │ ◄── Mua 50% khi xuất hiện NẾN XÁC NHẬN DÒNG TIỀN
              │   (Pocket Pivot)      │     (Pocket Pivot) và Lô 30% Bước 1 đã về TK / đang lãi.
          ┌───┴───────────────────────┴───┐
          │         BƯỚC 1: 30%           │ ◄── Mua thăm dò 30% tại NỀN HỖ TRỢ (MA20 / Đáy VCP)
          │     (Mua Thăm Dò Tại Nền)     │     khi xuất hiện phiên Test Cung cạn Volume.
          └───────────────────────────────┘
```

### Quy tắc Thực thi Chi tiết:
1. **Bước 1 – Giải ngân Thăm dò `30%` vị thế tại nền (`Chân móng`):**
   - Khi cổ phiếu đạt **Hạng S / Hạng A** trong bảng lọc, đang siết nền chặt quanh `MA20` và có phiên `Test cung` cạn kiệt khối lượng → Giải ngân trước **`30%`** số lượng cổ phiếu dự kiến mua.
   - *Lợi ích:* Có ngay vị thế giá vốn cực thấp tại nền và bắt đầu đếm thời gian `T+2.5` để hàng về tài khoản.
2. **Bước 2 – Giải ngân Gia tăng `50%` khi Dòng tiền vào (`Thân tháp`):**
   - Chỉ thực hiện khi **Lô 30% ở Bước 1 đang có lãi** (hoặc đã về tài khoản khả dụng) VÀ cổ phiếu xuất hiện phiên **`Pocket Pivot`** (giá bật tăng từ nền với `Volume > 120%–130% MA20`).
   - *Lưu ý:* Nếu sau khi mua Bước 1 mà cổ phiếu không tăng như kỳ vọng mà lại **thủng điểm Cắt lỗ (`SL`)** → Anh chỉ cần bán cắt lỗ đúng `30%` vị thế thăm dò đó, thiệt hại trên tổng NAV chỉ khoảng **`0.4% – 0.5% NAV`** (rất nhẹ nhàng!).
3. **Bước 3 – Giải ngân Hoàn tất `20%` tại Điểm Nổ Vượt Đỉnh (`Đỉnh tháp`):**
   - Khi cổ phiếu chính thức bùng nổ vượt đỉnh nền tích lũy (`Breakout`) với khối lượng lớn → Mua nốt **`20%`** cuối cùng ngay đầu phiên bùng nổ.
   - *Lợi ích:* Giá vốn trung bình của toàn bộ `100%` vị thế vẫn nằm rất sâu ở vùng nền (thấp hơn giá Breakout `4%–6%`), và trong tài khoản đã có sẵn `80%` lượng hàng khả dụng sẵn sàng chốt lời hoặc bảo vệ thành quả bất cứ lúc nào!

---

## III. CÔNG THỨC TÍNH KHỐI LƯỢNG MUA TỐI ƯU THEO RỦI RO (`POSITION SIZING FORMULA`)

Không bao giờ hỏi *"Mua mã gì?"* mà quên hỏi *"Mua bao nhiêu cổ phiếu?"*. Công thức chuẩn của các nhà giao dịch huyền thoại (William O'Neil, Mark Minervini, Alexander Elder):

### Bước 1: Xác định Số tiền Rủi ro Tối đa cho phép trên 1 Thương vụ (`Max Risk per Trade - R`)
$$\text{Rủi ro tối đa 1 lệnh (VNĐ)} = \text{Tổng Vốn Cơ sở (NAV)} \times r_{\text{risk}} \quad \left(r_{\text{risk}} = 1.0\% \text{ đến } 2.0\%, \text{ chuẩn khuyến nghị } = \mathbf{1.5\%}\right)$$
- Ví dụ: Với `NAV = 1.000.000.000 VNĐ` (1 tỷ đồng) và mức chịu rủi ro `1.5% / lệnh`:
  $$\text{Số tiền tối đa được phép mất nếu lệnh này phải cắt lỗ} = 1.000.000.000 \times 1.5\% = \mathbf{15.000.000 \text{ VNĐ}}$$

### Bước 2: Tính Số lượng Cổ phiếu Tối đa được phép mua
$$\text{Khoảng cách Cắt lỗ 1 cổ phiếu} = \text{Giá Mua Dự Kiến} - \text{Giá Cắt Lỗ (SL)}$$
$$\text{Số lượng CP theo Rủi ro} = \frac{\text{Rủi ro tối đa 1 lệnh (VNĐ)}}{\text{Khoảng cách Cắt lỗ 1 cổ phiếu}}$$
Đồng thời kiểm tra **Trần Tỷ trọng Tối đa trên 1 Cổ phiếu (`Max Allocation = 25% NAV`)**:
$$\text{Số lượng CP theo Trần Tỷ trọng} = \frac{\text{NAV} \times 25\%}{\text{Giá Mua Dự Kiến}}$$
**Số lượng Cổ phiếu Khuyến nghị Mua Chuẩn (Làm tròn về lô 100 cổ phiếu sàn HOSE):**
$$\mathbf{Q_{\text{Mua Chuẩn}} = \text{FLOOR}\left(\min\left(\text{Số lượng CP theo Rủi ro}, \text{Số lượng CP theo Trần Tỷ trọng}\right), 100\right)}$$

---

## IV. HƯỚNG DẪN BÁN CỔ PHIẾU: 3 QUY TẮC CẮT LỖ & 4 QUY TẮC CHỐT LỜI

Mua cổ phiếu chỉ mới là một nửa công việc; **Bán đúng lúc** mới là bước biến lợi nhuận trên giấy thành tiền thật trong tài khoản của anh.

### A. 3 Quy Tắc Cắt Lỗ Kỷ Luật Thép (`Stop-Loss Rules`)
1. **Quy tắc Cắt lỗ Tuyệt đối `-7%` (Hoặc theo Điểm `SL = Hỗ trợ - 1.5×ATR`):**
   - Bất kỳ cổ phiếu nào sau khi mua mà giảm chạm điểm `SL` đã định sẵn trong Kế hoạch Giao dịch (và tối đa không quá `-7%` từ giá vốn) vào khung giờ sau `14h15` → **Bán cắt lỗ không do dự, không chờ ngày mai hồi, không trung bình giá xuống**.
2. **Quy tắc Cắt lỗ Sớm khi Gãy Nền Khối Lượng Lớn (`Failed Breakout / Squat`):**
   - Nếu vừa mua phiên Breakout nhưng chỉ 1–2 phiên sau cổ phiếu quay đầu giảm ngược xuyên thủng lại điểm Pivot kèm khối lượng bán lớn hơn phiên nổ → Đó là `Bull-trap`, hạ ngay `50% – 100%` ngay khi hàng về dù mới lỗ `-2% đến -3%`.
3. **Quy tắc Cắt lỗ theo Thời gian (`Time Stop`):**
   - Nếu mua cổ phiếu đã quá `15 – 20 phiên giao dịch` (3–4 tuần) mà giá vẫn dậm chân tại chỗ trong khi thị trường chung và các ngành khác tăng mạnh → Cơ cấu vốn sang cổ phiếu dẫn dắt có dòng tiền mạnh hơn (chi phí cơ hội).

### B. 4 Quy Tắc Chốt Lời Giữ Thành Quả (`Take-Profit & Trailing Stop Rules`)
1. **Quy tắc "Đút túi 1/2 tại TP1 (`+12% đến +15%`)" trong Thị trường Sideway/Phân hóa:**
   - Khi cổ phiếu đạt lợi nhuận `+12% đến +15%` hoặc chạm vùng kháng cự đỉnh cũ / `R:R = 2.0` → Chủ động chốt lời **`40% – 50%` khối lượng** để hiện thực hóa lợi nhuận, đồng thời **nâng điểm chặn lãi (`Stop-Loss`) của phần còn lại lên bằng đúng Giá vốn (`Breakeven Stop`)**. Từ thời điểm này, thương vụ của anh **100% bất bại**!
2. **Quy tắc Chốt lời tại Mục tiêu Định giá (`TP2 – Fair Value / +20%..25%`):**
   - Khi giá chạm vùng **Giá Hợp Lý Định Giá (`Fair Value`)** hoặc đạt `+20% đến +25%` và `RSI > 75` → Chốt tiếp **`30%` khối lượng**.
3. **Quy tắc Gồng Lãi Siêu Cổ Phiếu theo Đường `EMA10 / MA20` (`Trailing Stop`):**
   - Giữ lại **`20% – 30%` vị thế cuối cùng** và tuyệt đối không đoán đỉnh nếu cổ phiếu vẫn đóng cửa ngày nằm trên `MA20`. Chỉ bán nốt phần này khi có phiên đóng cửa **xuyên thủng `MA20` với `Volume > 130% MA20 Vol`**.
4. **Quy tắc Bán Chủ Động Trên Đường Lên khi Xuất hiện Chạy Nước Rút (`Climax Top`):**
   - Nếu cổ phiếu đã tăng `> +40% – 50%` từ nền, sau đó mở `Gap tăng (Exhaustion Gap)` và tăng trần/gần trần 3–4 phiên liên tiếp với khối lượng kỷ lục lịch sử → Bán chốt lời ngay trong sự hưng phấn của đám đông!
