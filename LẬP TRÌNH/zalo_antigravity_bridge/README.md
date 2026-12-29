# Kết nối 2 chiều Zalo Bot ↔ Antigravity

Dự án này kết nối trực tiếp **Zalo Bot chính chủ** (`bot.zapps.me` / `bot.zaloplatforms.com`) với **Antigravity Agent** (qua `google-antigravity` Python SDK) trên máy tính Windows — không cần tên miền, không cần mở port hay ngrok (dùng long-polling `getUpdates`).

## Tính năng chính
- **Chat 2 chiều từ điện thoại Zalo**: gửi câu hỏi, yêu cầu đọc/phân tích/chỉnh sửa file hoặc chạy tác vụ trên máy tính và nhận kết quả ngay trên Zalo.
- **Nhớ ngữ cảnh theo phiên**: mỗi `chat_id` giữ một phiên Antigravity riêng; reset bất cứ lúc nào bằng `/new`.
- **Bảo mật Whitelist**: chỉ các `ALLOWED_CHAT_IDS` được anh duyệt mới được điều khiển máy tính.
- **3 mức quyền an toàn**:
  - `readonly`: chỉ đọc file, tìm kiếm, tra cứu web.
  - `workspace` *(mặc định)*: đọc + tạo/sửa file trong thư mục Workspace, chặn lệnh terminal.
  - `full`: toàn quyền trong Workspace, bao gồm cả chạy lệnh terminal.
- **Tự động nạp Global Skills**: tự nhận bộ skills cá nhân của anh tại `~/.gemini/config/skills`.
- **Hỗ trợ 2 AI Backend**: `gemini` (Gemini API Key) hoặc `ollama` (chạy nội bộ miễn phí trên máy).
- **Tự động định dạng & chia nhỏ tin nhắn**: chia gọn gàng theo giới hạn 2.000 ký tự của Zalo Bot API, kèm trạng thái `typing` khi Antigravity đang xử lý.

---

## Hướng dẫn cài đặt (3 phút)

### Bước 1: Tạo Zalo Bot và lấy Token
1. Truy cập **https://bot.zapps.me** (hoặc **https://bot.zaloplatforms.com**) và đăng nhập bằng Zalo.
2. Tạo một Bot mới → copy **Bot Token** (dạng `123456789:abc-xyz...`).

### Bước 2: Chạy trình cài đặt nhanh
1. Nháy đúp vào **`CAI_DAT_CAUHINH.bat`**.
2. Dán **ZALO_BOT_TOKEN** (chương trình sẽ tự gọi `getMe` để kiểm tra token ngay lập tức).
3. Chọn AI Backend:
   - **`gemini`**: nhập `GEMINI_API_KEY` (lấy tại https://aistudio.google.com/apikey).
   - **`ollama`**: nhập model Ollama đang có trên máy (ví dụ `qwen2.5:7b`).
4. Ở mục `ALLOWED_CHAT_IDS`, nếu chưa biết mã của mình thì nhấn **Enter** để bỏ trống trước.

### Bước 3: Lấy Zalo Chat ID và kích hoạt
1. Nháy đúp vào **`CHAY_BOT_ZALO.bat`**.
2. Mở ứng dụng Zalo trên điện thoại, tìm bot vừa tạo và nhắn **`/id`**.
3. Bot sẽ trả về mã **Chat ID** của anh.
4. Dán mã đó vào `ALLOWED_CHAT_IDS=...` trong file `.env` (hoặc chạy lại `CAI_DAT_CAUHINH.bat`), rồi khởi động lại **`CHAY_BOT_ZALO.bat`**.

---

## Các lệnh dùng trực tiếp trên Zalo
| Lệnh | Tác dụng |
|---|---|
| `/help` | Xem hướng dẫn nhanh |
| `/id` | Xem Zalo Chat ID hiện tại |
| `/status` | Xem backend, model, workspace, chế độ quyền & số lượt chat |
| `/new` hoặc `/reset` | Xóa ngữ cảnh cũ, bắt đầu phiên Antigravity mới |
| `/mode readonly` | Chuyển sang chế độ chỉ đọc |
| `/mode workspace` | Cho phép đọc + tạo/sửa file trong Workspace |
| `/mode full` | Cho phép toàn quyền (gồm chạy lệnh terminal trong Workspace) |
| `/ws <đường_dẫn>` | Đổi thư mục Workspace cho phiên chat hiện tại |
