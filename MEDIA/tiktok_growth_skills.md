# CẨM NANG SKILL: QUY TRÌNH XỬ LÝ & ĐĂNG TẢI TIKTOK LÊN XU HƯỚNG

Tài liệu này ghi nhớ toàn bộ quy trình chuẩn để xử lý video và đăng tải tối ưu cho kênh TikTok `@bachkhao99` nhằm mục tiêu **lách lỗi kiểm duyệt trùng lặp** và **tăng tối đa lượt xem, lượt tim, bình luận và follow**.

---

## 🛠️ SKILL 1: Lách Kiểm Duyệt & Tái Tạo Vân Tay Video (FFmpeg)

Mỗi khi đăng video được tải từ nguồn khác (Facebook, Instagram, YouTube), bắt buộc phải chạy qua thuật toán xử lý lách bản quyền nâng cao dưới đây để tái tạo hoàn toàn cấu trúc tệp (vân tay số) trước khi upload.

### Lệnh chạy chuẩn (dùng script `reoriginalize.py`):
```powershell
python reoriginalize.py
```

### Công thức lọc video nâng cao (FFmpeg Filter Chain):
*   **Trimming (`-ss 0.3`):** Cắt `0.3s` đầu video để làm lệch tổng thời lượng và mốc thời gian khung hình.
*   **Cropping & Scaling (`crop=680:1208,scale=720:1280`):** Cắt bớt `5%` viền để loại bỏ sạch watermark, logo chèn mờ ở góc, sau đó scale lại chuẩn dọc TikTok.
*   **Mirroring (`hflip`):** Lật ngược khung hình theo chiều ngang để đổi hướng chuyển động.
*   **Corner Vignette (`vignette=0.4`):** Làm tối nhẹ các góc khung hình để thay đổi mã phân bố màu của các pixel.
*   **Color Tuning (`eq=contrast=1.03:brightness=0.01:saturation=1.03`):** Tăng nhẹ độ tương phản và màu sắc để thay đổi mã băm màu (color hash).
*   **Temporal Noise (`noise=alls=1:allf=t`):** Chèn một lớp nhiễu động hạt cực mỏng thay đổi liên tục theo thời gian, phá vỡ thuật toán quét điểm ảnh của AI TikTok mà không làm giảm chất lượng xem.
*   **Audio Pitch Shifting (`asetrate=44100*1.03,aresample=44100`):** Tăng tốc âm thanh gốc và đổi cao độ (pitch) lên `3%` để làm lệch dấu vân tay âm thanh (audio fingerprint).
*   **Stripping Metadata (`-map_metadata -1`):** Xóa sạch thông tin thiết bị, ngày tạo, lịch sử chỉnh sửa ẩn trong tệp.

---

## 🚀 SKILL 2: Chiến Thuật Đăng Bài & Tối Ưu Thuật Toán Đề Xuất

Sau khi xử lý file video sạch, áp dụng quy trình đăng tải sau để kéo tối đa lượng traffic:

### 1. Tuyệt chiêu lách nhạc Trend (Trending Sound Hack)
*   **Vấn đề:** Đăng nhạc gốc tự tải lên thường bị bóp tương tác hoặc dính lỗi bản quyền âm thanh.
*   **Cách xử lý:** Khi đăng video qua điện thoại hoặc TikTok Studio:
    1.  Bấm chọn **Thêm âm thanh (Add Sound)** và chọn một bài nhạc đang cực kỳ hot/trending trên TikTok.
    2.  Vào phần **Cài đặt âm lượng (Volume)**:
        *   Kéo thanh âm lượng **Nhạc thịnh hành** về **`0`** (tắt tiếng nhạc trend).
        *   Kéo thanh âm lượng **Âm thanh gốc (Original sound)** lên **`100`** (giữ nguyên nhạc gốc cực bốc của ta).
    3.  *Hiệu quả:* AI TikTok nhận diện video của bạn đang ăn theo nhạc trend để đề xuất mạnh, nhưng người xem thực tế vẫn nghe thấy nhạc gốc chất lượng của bạn.

### 2. Thiết kế Visual Hook (2 giây đầu quyết định)
*   **Cách làm:** Chèn một tiêu đề hoặc câu hỏi dạng sticker/chữ đè lên khung hình trong **2 giây đầu tiên** của video.
    *   *Ví dụ:* *"Phong cách phong trần này liệu có làm ai mất ngủ không? 👇"*
*   **Hiệu quả:** Tăng tỷ lệ xem hết (Completion Rate) do người xem dừng lại để đọc chữ và kích thích họ bấm vào ô bình luận để trả lời câu hỏi.

### 3. Cấu trúc Caption & Hashtags đa tầng
*   **Caption mở (Comment Baiting):** Đặt câu hỏi kích thích bình luận thay vì chỉ mô tả đơn thuần.
*   **Hashtag đa tầng:**
    *   *Thẻ ngách:* `#dance`, `#remix`, `#gaixinh`, `#clubdance`.
    *   *Thẻ xu hướng:* `#xuhuong`, `#trending`, `#fyp`.
    *   *Thẻ định danh thương hiệu:* `#bachkhao99`.

### 4. Khung giờ vàng đăng tải (Giờ Việt Nam)
*   **Ngày thường (Thứ 2 - Thứ 6):** **11:30 - 12:30** (giờ nghỉ trưa) và **19:45 - 21:30** (giờ lướt mạng sau ăn tối).
*   **Cuối tuần (Thứ 7 - Chủ Nhật):** **17:30 - 18:30** (khung giờ nghỉ ngơi sớm) và **20:30 - 21:45** (khung giờ vàng cuối tuần).
