# XSMB Analytics Pro

Ứng dụng web & PWA (cài lên màn hình chính điện thoại) phân tích thống kê khoa học kết quả Xổ số Miền Bắc trên dữ liệu 3–5 năm (lưu trữ đầy đủ từ năm 2005).

## Khởi chạy nhanh

1. Nháy đúp **`Chay_XSMB_Pro.bat`** (hoặc chạy `python server.py` trong thư mục này).
2. Trên máy tính: tự mở `http://localhost:8686`.
3. Trên điện thoại (cùng mạng Wi-Fi với máy tính):
   - Nhấn biểu tượng **Cài đặt** (góc trên bên phải) để quét **mã QR**, hoặc gõ địa chỉ `http://<IP-may-tinh>:8686`.
   - Nếu điện thoại không tải được trang, nháy chuột phải vào **`Mo_Cong_Firewall.bat`** → **Run as administrator** để mở cổng `8686` trong mạng Wi-Fi nội bộ.
   - **Cài như app điện thoại:**
     - **iPhone (Safari):** nút Chia sẻ → *Thêm vào MH chính* (*Add to Home Screen*).
     - **Android (Chrome):** menu `⋮` → *Thêm vào màn hình chính* / *Cài đặt ứng dụng*.

## Các chức năng chính

- **Tổng quan:** kết quả mới nhất, đếm ngược kỳ quay (tự cập nhật sau 18:40), kiểm định ngẫu nhiên $\chi^2$, bản đồ nhiệt 30 ngày, top lô gan & lô về nhiều.
- **Kết quả XSMB:** bảng kết quả chuẩn (ĐB → G7) + bảng đầu–đuôi + tra cứu theo ngày.
- **Thống kê chuyên sâu:** tần suất 30/100/365 ngày & 3–5 năm, bảng lô/đề gan, đầu–đuôi, phân phối khoảng cách & lô rơi, ma trận bạc nhớ kèm hiệu chỉnh Bonferroni & kiểm chứng ngoài mẫu.
- **Gợi ý số hôm nay:** bộ số lô/đề theo 6 chiến lược (Nóng, Lạnh, Gan, Lô rơi, Bạc nhớ, Ngẫu nhiên đối chứng), luôn đi kèm tỷ lệ trúng thật, ROI backtest 3–5 năm và xác suất lý thuyết.
- **Phòng thí nghiệm:**
  - *Backtest chiến lược* (không nhìn trước tương lai) so với dải may rủi 95% của 300 người chọn ngẫu nhiên.
  - *Tối ưu hóa & kiểm tra chéo (Walk-Forward)* nửa đầu → nửa sau.
  - *Mô phỏng Monte Carlo* 5.000 người chơi (biểu đồ dải vốn, xác suất có lãi & xác suất cháy vốn).
- **Chi tiết từng số (00–99):** chạm vào bất kỳ quả bóng/ô số nào để xem 60 kỳ gần nhất, lịch sử theo năm, phân phối khoảng cách và bạc nhớ của riêng số đó.
