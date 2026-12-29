# HƯỚNG DẪN CHẠY ONLINE 24/7 KHÔNG CẦN BẬT MÁY TÍNH & KHÔNG CẦN CHUNG WIFI

Toàn bộ phần mềm (Web App cài lên điện thoại + Trợ lý trò chuyện + Zalo `Bot Troly-tu`) đã được tối ưu sẵn múi giờ Việt Nam (`UTC+7`), hỗ trợ biến môi trường `PORT`, `ZALO_BOT_TOKEN`, `ZALO_CHAT_ID`, `GEMINI_API_KEY` để anh có thể đưa lên máy chủ Cloud chạy Online 24/7 chỉ trong 3 phút!

## Quyền lợi khi chạy Online 24/7 trên Cloud (Render / Koyeb / Railway)
1. **Không cần bật máy tính ở nhà:** Tắt máy tính hoàn toàn mà `Bot Troly-tu` vẫn trực 24/7 trên Zalo, sáng `07:00` vẫn tự động gửi báo cáo công việc & tâm linh.
2. **Không cần chung WiFi:** Điện thoại dùng 4G/5G ở công trường hay đi công tác xa vẫn mở được đường link Web App (ví dụ `https://tro-ly-quoc-tu.onrender.com`) và nhắn trò chuyện với `Bot Troly-tu` trên Zalo mọi lúc mọi nơi.

## 3 Bước Triển Khai Miễn Phí (Ví dụ với Render.com hoặc Koyeb.com)
1. **Đẩy thư mục `nhac_viec_thong_minh` lên 1 kho Private GitHub** (đã có sẵn `.gitignore` chặn tuyệt đối thư mục `data/` nên không lo lộ dữ liệu cá nhân hay Token).
2. Vào **https://render.com** (hoặc **https://app.koyeb.com**) → Đăng nhập bằng GitHub → Chọn **New Web Service** → Chọn kho vừa tạo:
   - **Start Command:** `python server.py`
   - Trong mục **Environment Variables**, thêm:
     - `ZALO_BOT_TOKEN` = *(dán mã Bot Token Zalo của anh)*
     - `GEMINI_API_KEY` = *(tùy chọn — lấy miễn phí tại https://aistudio.google.com để AI trò chuyện sâu rộng hơn)*
3. Bấm **Deploy** → Chờ 1 phút nhận đường Link `https://...` Online 24/7! Mở link đó trên điện thoại chọn **"Thêm vào màn hình chính"**, còn trên Zalo chỉ cần nhắn **"Xin chào"** cho `Bot Troly-tu` là dùng vĩnh viễn mọi lúc mọi nơi!

*(Mẹo: Với gói miễn phí của Render, nếu muốn server không bao giờ ngủ sau 15 phút không truy cập, anh có thể tạo 1 lịch ping miễn phí 10 phút/lần trên https://uptimerobot.com trỏ vào đường link Web Service của anh).*
