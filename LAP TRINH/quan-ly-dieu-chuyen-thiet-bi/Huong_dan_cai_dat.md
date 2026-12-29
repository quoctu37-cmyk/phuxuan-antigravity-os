# HƯỚNG DẪN CÀI ĐẶT HỆ THỐNG ĐIỀU CHUYỂN THIẾT BỊ NÂNG CẤP
## (Tích hợp Fullscreen ⛶ | AI OCR Đọc Ảnh/PDF 🤖 | Kết xuất Excel & PDF 📈)

Tài liệu này hướng dẫn Sếp cách cập nhật bộ mã nguồn mới nhất để kích hoạt 3 tính năng đỉnh cao:
1. **Phóng to/Thu nhỏ màn hình (Fullscreen):** Nhập liệu song song 2 cột cực kỳ rộng rãi và chuyên nghiệp.
2. **AI OCR bóc tách file tự điền Form:** Kéo thả ảnh chụp hoặc file PDF lệnh điều động để AI tự điền Form trong 2 giây.
3. **Trích xuất báo cáo chuyên nghiệp:** Nút xuất Excel (toàn bộ file) và PDF (tờ Nhật ký điều động mẫu A4 nằm ngang) trực tiếp chỉ với 1 click chuột.

---

## 💻 PHẦN 1: CẬP NHẬT MÃ NGUỒN TRÊN APPS SCRIPT

Sếp mở trình duyệt soạn thảo **Google Apps Script** của bảng tính (Tiện ích mở rộng > Apps Script) và thực hiện dán đè mã nguồn mới nhất của em vào các file tương ứng:

### 1. File `Code.gs` (Chọn tệp `Mã.gs` hoặc `Code.gs` ở cột trái)
* Sếp chọn tất cả code cũ trong tệp này, xóa đi và **dán đè toàn bộ nội dung trong tệp `Code.gs` mới** mà em vừa cập nhật vào.
* *Lưu ý: Tệp này đã tích hợp Advanced OCR của Google và bộ tạo link xuất báo cáo.*

### 2. File `Sidebar.html` (Chọn tệp `Sidebar.html` ở cột trái)
* Sếp chọn tất cả nội dung cũ, xóa đi và **dán đè toàn bộ nội dung trong tệp `Sidebar.html` mới** vào.
* *Lưu ý: Tệp này đã tích hợp nút Phóng to màn hình, Dropzone OCR nét đứt màu xanh và bảng trích xuất báo cáo.*

### 3. File `style.css.html` (Chọn tệp `style.css.html` ở cột trái)
* Sếp chọn tất cả nội dung cũ, xóa đi và **dán đè toàn bộ nội dung tệp `style.css.html` mới** vào.
* *Lưu ý: Tệp này đã được lập trình Responsive thông minh co giãn layout 2 cột khi phóng to.*

### 4. File `client.js.html` (Chọn tệp `client.js.html` ở cột trái)
* Sếp chọn tất cả nội dung cũ, xóa đi và **dán đè toàn bộ nội dung tệp `client.js.html` mới** vào.
* *Lưu ý: Tệp này chứa bộ phân tích Regex bóc tách chữ tiếng Việt và bộ xử lý kết xuất file.*

---

## 💾 PHẦN 2: LƯU TRỮ VÀ TIẾN HÀNH CHẠY THỬ NGHIỆM

1. Nhấp chuột vào biểu tượng **Lưu dự án (Ctrl + S)** hình đĩa mềm trên thanh công cụ Apps Script.
2. Quay lại tab **Google Sheets**, bấm phím **F5 (Tải lại trang)**.

---

## 🚀 TRẢI NGHIỆM CÁC TÍNH NĂNG ĐỈNH CAO MỚI:

### 1. Tính năng Phóng To Toàn Màn Hình:
* Sếp chọn menu **`🔧 Quản Lý Thiết Bị`** > chọn **`📋 Bàn Giao Điều Chuyển`**.
* Trên thanh tiêu đề Sidebar, Sếp nhấp vào nút **`⛶ Phóng to`**.
* **Kết quả mong đợi:** Một cửa sổ lớn rộng rãi 95% màn hình sẽ mở ra ngay giữa bảng tính. Giao diện co giãn thành 2 cột song song tuyệt đẹp: Cột trái chứa Form kéo thả và nhập liệu, Cột phải chứa bảng xuất báo cáo và Timeline lịch trình. Nhập liệu siêu nhanh và trực quan! Sếp có thể bấm **`Thu nhỏ`** để quay lại thanh bên bất cứ lúc nào!
* Sếp cũng có thể mở nhanh chế độ này bằng cách vào menu: **`🔧 Quản Lý Thiết Bị`** > **`⛶ Phóng To Trình Nhập Liệu`**!

### 2. Tính năng AI Tự Động Đọc File PDF / Ảnh Lệnh:
* Tại đầu Form nhập liệu, Sếp sẽ thấy khung nét đứt màu xanh rất công nghệ: **`🤖 TỰ ĐỘNG BẰNG AI PDF / ẢNH LỆNH`**.
* Sếp kéo thả trực tiếp file ảnh chụp lệnh điều động hoặc file PDF lệnh vào khung này (hoặc click vào để chọn tệp từ máy tính).
* **Kết quả mong đợi:** Vòng xoay báo *"AI đang đọc tài liệu..."*. Chỉ trong vòng 2 giây, một thông báo xanh lá dịu mắt hiện lên: *"AI đã bóc tách dữ liệu thành công!"* và toàn bộ các ô: **Mã máy, Số lệnh, Nhiên liệu, Địa điểm đến, Đơn vị tiếp nhận, Ngày bàn giao** sẽ được điền tự động 100%! Sếp chỉ cần kiểm tra nhanh và bấm **Lưu bàn giao**!

### 3. Tính năng Trích Xuất Báo Cáo Siêu Tốc:
* Sếp chuyển sang Tab **`LỊCH SỬ`** (hoặc nhìn ở cột phải khi đang phóng to màn hình).
* Sếp sẽ thấy bảng **`⚙️ TRÍCH XUẤT & BÁO CÁO`** với hai nút bấm:
  * **`📊 Xuất Excel`:** Tải ngay file Excel định dạng chuẩn của toàn bộ bảng tính này về máy tính.
  * **`📄 Xuất Báo Cáo`:** Tự động định dạng trang A4 nằm ngang, căn lề co giãn vừa khít trang giấy, lặp lại hàng tiêu đề và xuất đúng trang **Nhật Ký Điều Chuyển** thành file PDF báo cáo gửi ban lãnh đạo đẹp chuẩn chỉ!

Chúc Sếp có những trải nghiệm tuyệt vời và năng suất vượt trội với hệ thống mới nâng cấp này! Có điểm nào cần hỗ trợ, em luôn sẵn sàng thưa Sếp!
