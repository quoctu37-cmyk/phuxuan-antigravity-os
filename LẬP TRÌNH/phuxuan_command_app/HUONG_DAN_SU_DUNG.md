# SỔ TAY HƯỚNG DẪN SỬ DỤNG — PHÚ XUÂN AI COMMAND CENTER (V2.0 PRO)

> **Địa chỉ truy cập trên máy tính:** `http://127.0.0.1:8787`  
> **File khởi động 1 chạm:** `C:\Users\QUOC TU\Documents\antigravity\LẬP TRÌNH\phuxuan_command_app\KHOI_DONG_COMMAND_APP.bat`  
> **Thư mục gốc dữ liệu (Master Workspace):** `C:\Users\QUOC TU\Documents\antigravity`

---

## 1. KHỞI ĐỘNG NHANH TRONG 30 GIÂY

1. Nhấp đúp vào file **`KHOI_DONG_COMMAND_APP.bat`** (anh có thể bấm chuột phải → *Send to → Desktop (create shortcut)* để đưa biểu tượng ra màn hình chính).
2. Cửa sổ đen khởi chạy máy chủ cục bộ sẽ mở lên — **giữ nguyên cửa sổ này (có thể thu nhỏ xuống thanh taskbar)** trong lúc sử dụng.
3. Trình duyệt sẽ tự mở địa chỉ `http://127.0.0.1:8787`. Khi muốn tắt hẳn ứng dụng, đóng cửa sổ đen hoặc bấm `Ctrl + C` trong đó.

### Ý nghĩa 4 đèn trạng thái trên thanh tiêu đề
| Đèn trạng thái | Ý nghĩa |
| :--- | :--- |
| **Phú Xuân OS: BẬT** *(Xanh)* | Plugin `phuxuan-finance-os` (4 skill Xây dựng – Kế toán – Công nợ – Kho + Hook tự động kiểm toán) đang hoạt động. |
| **AI: GEMINI / OLLAMA** *(Xanh)* | Động cơ AI trực tiếp đã sẵn sàng chạy lệnh ngay trong App. Nếu báo vàng *Chưa có Key*, anh vẫn dùng 100% tính năng Nạp file, QA Excel COM và Copy sang Antigravity 2.0. |
| **Inbox: N file** | Số lượng chứng từ mới đang nằm chờ xử lý trong `00_INBOX_CHUNG_TU`. |
| **Trí nhớ: N lượt** | Số câu hỏi nối tiếp AI đang ghi nhớ trong phiên hiện tại. Đổi sang chủ đề khác hãy bấm **🔄 Phiên mới**. |

---

## 2. HƯỚNG DẪN SỬ DỤNG 3 CỘT CHỨC NĂNG CHÍNH

### CỘT 1 (TRÁI): Nạp Dữ liệu & Trình duyệt Kho
Dùng để đưa chứng từ từ máy tính/Zalo vào đúng vị trí chuẩn mà **không bao giờ lo ghi đè mất file gốc**:

1. **Chọn thư mục đích:** Mở danh sách **Chọn nhanh Khu vực / Thư mục** (nên chọn 3 ngăn trong `00_INBOX_CHUNG_TU` cho chứng từ mới, hoặc chọn thẳng 1 trong 11 thư mục `BÁO CÁO\TỔNG HỢP KHO`).
2. **Gắn nhãn dự án (tùy chọn):** Gõ ngắn gọn như `TS2_T11`, `NamCam`, `NghiThiet` → tên file tự động được lưu theo chuẩn `YYYYMMDD_HHMMSS_TS2_T11_tenfile.xlsx`.
3. **3 cách nạp file siêu nhanh:**
   - **Cách 1 — Kéo & thả:** Kéo 1 hoặc nhiều file Excel, PDF, Word, ảnh thả thẳng vào khung nét đứt.
   - **Cách 2 — Bấm chọn file:** Nhấp vào khung nét đứt để chọn từ máy tính.
   - **Cách 3 — Dán ảnh `Ctrl + V` trực tiếp:** Chụp ảnh phiếu giao hàng / hóa đơn trên Zalo hoặc màn hình (Snipping Tool) → quay lại tab App bấm **`Ctrl + V`** → App tự lưu thành file `.png` gắn ngày giờ và tự động đính kèm vào khung lệnh!
4. **Duyệt thư mục & thao tác trực tiếp trên từng file:**
   - Bấm vào dòng **📁 Tên thư mục con** để đi sâu vào bên trong; bấm **⬆️ Lên** để quay lại thư mục cha.
   - Gõ từ khóa vào ô **🔎 Lọc tên file** để tìm nhanh trong thư mục đang mở.
   - **Tick ô vuông** trước tên file để đính kèm vào câu lệnh gửi cho AI (có thể chọn nhiều file cùng lúc).
   - Bấm **`QA`** *(màu xanh lá, hiện ở file Excel)* để chạy kiểm toán Excel COM thật ngay lập tức.
   - Bấm **`🗄️`** *(hiện khi đang ở trong Inbox)* để chuyển gọn file đã xử lý xong vào `00_INBOX_CHUNG_TU\99_DA_XU_LY\YYYY-MM` (lưu trữ an toàn, không xóa).
   - Bấm **`Mở`** để mở file trực tiếp bằng Excel/Word/PDF trên Windows, hoặc **`📂 Mở Explorer`** để mở thư mục chứa file.

---

### CỘT 2 (GIỮA): Điều phối Đội ngũ 6 Vai AI Agent
Dùng để ra lệnh xử lý nghiệp vụ theo đúng chuyên môn:

1. **Chọn Vai Agent chủ trì:**
   - **Commander (Tổng Điều phối):** Tiếp nhận yêu cầu tổng hợp, kiểm kê Inbox, định hướng công việc.
   - **A2. Đối chiếu Công nợ & Vật tư:** Đối chiếu 3 chiều (Biên bản ↔ Báo giá ↔ Hóa đơn GTGT 8%/10%), tách Thực tế vs. Thuế, lập biểu mẫu `0008B`, `0009B`, `ĐNTT 04a/KT`.
   - **A3. Kế toán Giá thành & CFO:** Kiểm soát ngưỡng phê duyệt `50%–75%–100%`, ngưỡng đại tu (`≥ 4.000 giờ` hoặc `≥ 150 triệu`), đo dầu ngày 25, hạch toán TK `621–627/154/335/136/336` theo TT 99/2025/TT-BTC.
   - **B. Kiểm toán Độc lập (QA Excel COM):** Soát lỗi công thức, đối chiếu chéo `99_KIEM_TRA`, chạy `verify_completion_gate.py`.
   - **C. Chuyên gia Chứng khoán & VN30F1M:** Phân tích BCTC/CANSLIM/VSA, kế hoạch mua/bán, cắt lỗ T+2.5 và phái sinh VN30F1M.
   - **D. Media Growth Studio:** Viết kịch bản TikTok 60 giây kèm Hook 3 giây đầu, visual/Suno prompt và hashtag.

2. **Chọn Mức quyền thực thi an toàn:**
   - **🔒 Chỉ đọc (Readonly):** AI chỉ đọc file, phân tích, tư vấn — tuyệt đối không sửa file hay chạy lệnh máy tính *(an toàn nhất khi hỏi đáp/tra cứu)*.
   - **📝 Làm việc File (Workspace):** AI được đọc và tạo/sửa file mới trong Workspace, chặn chạy lệnh terminal.
   - **⚡ Toàn quyền Script (Full):** Cho phép AI chạy script Python, tự chạy `verify_completion_gate.py` bằng Excel COM thật *(dùng khi lập bộ hồ sơ tự động)*.

3. **Bật công tắc `⚡ Chế độ Liên hoàn 2 bước` (Khuyên dùng cho việc quan trọng):**
   - Khi bật, App sẽ chạy tự động **2 Agent độc lập**:
     - *Bước 1:* Chuyên viên (A2/A3/C...) xử lý yêu cầu.
     - *Bước 2:* **B. Kiểm toán & CFO** mở một phiên sạch độc lập để phản biện số liệu, soi rủi ro xuất toán/sai ngưỡng duyệt và chốt **[ĐẠT]** hoặc **[CẦN SỬA]**.

4. **2 cách thực thi lệnh linh hoạt:**
   - **`🚀 Chạy AI Agent Trực tiếp`** *(phím tắt `Ctrl + Enter`)*: Chạy ngay trong App, hỗ trợ hỏi đáp nối tiếp nhiều lượt và hiển thị kết quả Markdown có bảng rõ ràng.
   - **`📋 Copy sang Antigravity 2.0`:** Tự động đóng gói câu lệnh chuẩn kèm đường dẫn `@[file]` của tất cả file anh đang chọn để anh bấm `Ctrl + V` dán thẳng vào cửa sổ **Antigravity Desktop** (tận dụng gói Gemini Pro/Neon sẵn có mà không tốn hạn mức API Key ngoài).

5. **Xuất & chia sẻ kết quả ngay dưới khung kết quả:**
   - **`💾 Lưu .md`:** Lưu biên bản/báo cáo thành file có dấu thời gian tại `00_AGENT_SYSTEM\reports_exported\`.
   - **`✈️ Telegram`:** Gửi thẳng toàn bộ nội dung báo cáo về điện thoại qua Telegram Bot của anh.
   - **`📋 Copy`:** Sao chép nhanh nội dung gốc để dán sang Word/Zalo/Email.

---

### CỘT 3 (PHẢI): Nhật ký Hệ thống (SQLite)
- **Tab `Lệnh đã chạy`:** Lưu lại toàn bộ lịch sử lệnh, thời gian chạy, trạng thái `✅ / ⚠️`. Nhấp vào bất kỳ dòng cũ nào để xem lại kết quả đầy đủ hoặc sửa nhẹ rồi chạy lại.
- **Tab `File đã nạp`:** Theo dõi mọi file đã nạp; nhấp vào để mở ngay thư mục chứa file đó trên Windows.

---

## 3. HAI CÔNG CỤ ĐẶC BIỆT TRÊN BẢN V2.0 PRO

### A. Radar 11 Thư mục Kho (`📡 Radar 11 Kho`)
- Bấm nút **`📡 Radar 11 Kho`** trên thanh tiêu đề để quét tức thì toàn bộ 11 thư mục trong `BÁO CÁO\TỔNG HỢP KHO`.
- Mỗi ô hiển thị rõ: **Tổng số file**, **Số file Excel**, **Tên file mới cập nhật nhất** và **Ngày giờ cập nhật**.
- Nhấp vào bất kỳ ô nào → App tự nhảy thẳng vào thư mục đó ở Cột 1 để anh thao tác ngay.

### B. Kiểm toán Excel COM Hàng loạt (`✅ QA Hàng loạt`)
- Khi anh tick chọn từ **1 file Excel trở lên** ở Cột 1, nút xanh **`✅ QA Hàng loạt (N Excel)`** tự hiện ra ở khu vực File đính kèm.
- Bấm 1 lần → hệ thống lần lượt mở từng file bằng **Excel thật (COM)**, ép tính toán lại 100% công thức, kiểm tra `0 ô lỗi` (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`), đối chiếu sheet `99_KIEM_TRA` và xuất **Bảng tổng hợp nghiệm thu PASS/FAIL** cho cả lô file!

---

## 4. QUY TRÌNH THỰC CHIẾN MẪU CHO 3 NGHIỆP VỤ HÀNG NGÀY

### Quy trình 1: Đối chiếu Công nợ & Lập Hồ sơ Thanh toán
1. Cột 1 chọn **`📥 Inbox — 01. Công nợ & Vật tư`**, gõ nhãn `TS2_Dot42`.
2. Kéo-thả bảng tổng hợp Excel + PDF hóa đơn + ảnh biên bản (hoặc dán ảnh `Ctrl+V` từ Zalo).
3. Cột 2 bấm macro **`🧾 Đối chiếu Công nợ`**, bật công tắc **`⚡ Liên hoàn 2 bước`**.
4. Nếu chạy trực tiếp chọn quyền **⚡ Toàn quyền Script (Full)** rồi bấm **🚀 Chạy AI Agent**; hoặc bấm **📋 Copy sang Antigravity 2.0** dán sang cửa sổ Antigravity Desktop để chạy workflow nhiều dự án song song.
5. Sau khi có file Excel trình ký → bấm nút **`QA`** (hoặc **`✅ QA Hàng loạt`**) xác nhận **100% PASS** → bấm **`🗄️`** cất chứng từ đầu vào vào `99_DA_XU_LY`.

### Quy trình 2: Đo dầu tồn kho định kỳ ngày 25
1. Cột 1 chọn **`📥 Inbox — 02. Đo dầu & Nhiên liệu`**, dán ảnh biên bản đo dầu bằng **`Ctrl+V`** hoặc thả file Excel hiện trường.
2. Cột 2 bấm macro **`⛽ Đo dầu ngày 25`** → nhận báo cáo đối chiếu sổ sách vs. thực tế và danh sách đầu máy vượt định mức.
3. Bấm **`✈️ Telegram`** gửi tóm tắt cảnh báo ngay về điện thoại để chỉ đạo hiện trường.

### Quy trình 3: Kiểm toán nhanh file Excel nhân viên gửi trình ký
1. Kéo-thả các file Excel nhân viên vừa gửi vào Inbox (hoặc mở qua **📡 Radar 11 Kho**).
2. Tick chọn tất cả các file cần soát → bấm **`✅ QA Hàng loạt`**.
3. Trong vòng vài chục giây nhận bảng tổng hợp file nào **PASS (được ký)**, file nào **FAIL (lỗi ở sheet nào, ô nào)** để trả lại nhân viên sửa ngay lập tức.

---

## 5. CÀI ĐẶT AI ENGINE & TELEGRAM (LÀM 1 LẦN DÙNG LÂU DÀI)

Bấm nút **`⚙️ Cài đặt`** ở góc trên bên phải:
1. **Động cơ AI:**
   - Mặc định dùng **Google Gemini API** (đã tự kế thừa cấu hình hiện có trên máy anh; có thể đổi Model như `gemini-2.5-flash` hoặc `gemini-2.5-pro`).
   - Hoặc chuyển sang **Ollama nội bộ** nếu muốn chạy AI hoàn toàn miễn phí offline trên máy tính.
2. **Kết nối gửi báo cáo về Telegram:**
   - Dán **Telegram Bot Token** (từ `@BotFather`) và **Telegram Chat ID** của anh → bấm **💾 Lưu cấu hình**.
   - Từ đó về sau, bấm nút **`✈️ Telegram`** ở khung kết quả là báo cáo tự bắn thẳng vào điện thoại anh (tự chia đoạn gọn nếu báo cáo dài).
3. **Bảo mật:** Mọi Token/Key chỉ lưu tại `LẬP TRÌNH\phuxuan_command_app\.env` trên máy tính cá nhân và không bao giờ hiển thị lại lên màn hình web.

---

## 6. XỬ LÝ NHANH CÁC LỖI THƯỜNG GẶP

| Tình huống | Nguyên nhân & Cách xử lý |
| :--- | :--- |
| Mở `http://127.0.0.1:8787` báo *Không kết nối được* | Cửa sổ đen máy chủ đã bị tắt → nhấp đúp lại **`KHOI_DONG_COMMAND_APP.bat`**. |
| Chạy `QA` Excel báo quá thời gian (Timeout) hoặc lỗi khóa file | File Excel đó đang được mở trên màn hình Excel Windows → đóng file Excel rồi bấm `QA` lại. |
| AI trả lời bị lẫn ngữ cảnh của việc trước | Bấm nút **`🔄 Phiên mới`** ở góc trên Cột 2 để xóa trí nhớ phiên cũ. |
| Muốn chạy việc siêu nặng (đối chiếu 8 công ty con / Swarm) | Nạp & tick chọn toàn bộ file ở Cột 1 → bấm **`📋 Copy sang Antigravity 2.0`** rồi dán vào cửa sổ Antigravity Desktop (kèm lệnh `/teamwork` nếu muốn chạy song song nhiều Agent). |
