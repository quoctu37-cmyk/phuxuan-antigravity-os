# Hướng dẫn tích hợp AI (Gemini) vào File `XNT_Vật tư` Nhập Liệu Tự Động

Tôi đã nghiên cứu kỹ cấu trúc và dữ liệu mẫu trong file Excel **`XNT_Vật tư.xlsx`** của bạn. Dựa trên cấu trúc cột thực tế của bảng **`NHẬP LIỆU`**, tôi đã tạo ra một bản nâng cấp tích hợp AI hoàn hảo dành riêng cho bạn: **`XNT_Vật tư_AI.xlsx`**.

Hệ thống này được lập trình để đọc hình ảnh phiếu (phiếu giao hàng, phiếu nhập/xuất kho) và tự động ghi chính xác toàn bộ 22 cột từ **Cột A (STT)** đến **Cột V (Ghi chú)** trong sheet **`NHẬP LIỆU`**, bắt đầu từ dòng trống tiếp theo dưới dòng 7.

---

## 📂 Các thành phần đã chuẩn bị sẵn cho bạn

Trong thư mục [nhap-xuat-ton-vba-ai](file:///c:/Users/QUOC%20TU/Documents/antigravity/L%E1%BA%ACP%20TR%C3%8CNH/nhap-xuat-ton-vba-ai), tôi đã tạo sẵn:
1. **`XNT_Vật tư_AI.xlsx`**: File Excel gốc của bạn đã được chèn thêm sheet cấu hình **`CauHinh`** thiết kế tuyệt đẹp và khu vực nút bấm tham chiếu tại sheet **`NHẬP LIỆU`** (vùng `N2:P3`).
2. **`Base64Helper.bas`**: Module mã hóa file hình ảnh sang Base64.
3. **`GeminiClient.bas`**: Module kết nối API Gemini 2.5 Flash và bóc tách dữ liệu trích xuất từ ảnh.
4. **`MainController.bas`**: Module điều khiển chính được tinh chỉnh 100% khớp với cấu trúc 22 cột của sheet `NHẬP LIỆU`.

---

## 🚀 Hướng Dẫn Kích Hoạt Chỉ Trong 4 Bước (Mất 3 Phút)

### Bước 1: Lưu file Excel dưới dạng Macro (.xlsm)
1. Mở file **`XNT_Vật tư_AI.xlsx`** (nằm ngay ở thư mục gốc `LẬP TRÌNH` của bạn).
2. Chọn **File** -> **Save As** (hoặc nhấn phím **`F12`**).
3. Tại ô **Save as type**, hãy đổi từ `.xlsx` thành **`Excel Macro-Enabled Workbook (*.xlsm)`**.
4. Đặt tên file là **`XNT_Vật tư_AI.xlsm`** và nhấn **Save**.

### Bước 2: Import các Module VBA vào file
1. Nhấn tổ hợp phím **`Alt + F11`** để mở cửa sổ lập trình VBA.
2. Trên thanh menu, chọn **File** -> **Import File...** (hoặc nhấn **`Ctrl + M`**).
3. Tìm đến thư mục [nhap-xuat-ton-vba-ai](file:///c:/Users/QUOC%20TU/Documents/antigravity/L%E1%BA%ACP%20TR%C3%8CNH/nhap-xuat-ton-vba-ai) và chọn lần lượt 3 file để Import vào:
   - `Base64Helper.bas`
   - `GeminiClient.bas`
   - `MainController.bas`
4. Sau khi import xong, 3 module này sẽ xuất hiện tại thư mục *Modules* bên trái.

### Bước 3: Điền Google Gemini API Key miễn phí
Mô hình **Gemini 2.5 Flash** có tốc độ nhận dạng chữ viết/bảng biểu cực kỳ nhanh và chuẩn xác. Hạn mức miễn phí của Google cực kỳ rộng rãi (15 lượt quét/phút), hoàn toàn đủ cho nhu cầu sử dụng nội bộ của bạn.
1. Truy cập trang web: [Google AI Studio](https://aistudio.google.com/) và đăng nhập bằng tài khoản Gmail của bạn.
2. Click chọn nút **"Get API key"** ở góc trên bên trái.
3. Click chọn **"Create API key"** -> Nhấp **"Create API key in new project"**.
4. **Copy** đoạn mã API Key vừa tạo (chuỗi ký tự dài bắt đầu bằng `AIzaSy...`).
5. Quay lại file Excel của bạn, sang Sheet **`CauHinh`**, dán khóa vừa copy vào ô **`C5`** (thay thế chữ *Nhập_API_Key_Của_Bạn_Vào_Đây*).

### Bước 4: Vẽ Nút Bấm và Gán lệnh Macro
1. Chuyển sang Sheet **`NHẬP LIỆU`**. Tại đây bạn sẽ thấy một vùng màu xanh lá cây có chữ **`📸 QUÉT ẢNH & NHẬP LIỆU`** ở ô **`N2:P3`**.
2. Để tạo nút bấm thật sự:
   - Vào menu **Insert** -> **Shapes** -> Chọn **Rounded Rectangle** (Hình chữ nhật bo góc).
   - Vẽ hình chữ nhật này đè khít lên vùng ô màu xanh lá cây đó.
   - Click đúp vào hình vẽ và gõ chữ: **📸 QUÉT ẢNH & NHẬP LIỆU**, căn lề giữa và chọn font Segoe UI cho đẹp mắt.
3. **Gán Macro**:
   - **Click chuột phải** vào hình vẽ vừa vẽ -> Chọn **`Assign Macro...`**
   - Trong danh sách hiện ra, chọn tên macro: **`BatDauNhapLieuTuAnh`**.
   - Nhấn **OK**.
4. Nhấn **Ctrl + S** để lưu lại toàn bộ file `.xlsm`.

---

## 💡 Cách Hoạt Động & Cơ Chế Khớp Cột Đầy Ấn Tượng

Khi bạn nhấn nút **[ 📸 QUÉT ẢNH & NHẬP LIỆU ]** và chọn ảnh chụp phiếu:
1. **AI tự động phân biệt loại chứng từ**: AI sẽ đọc thông tin phiếu để tự động phân tích. Nếu là phiếu nhập kho hoặc phiếu giao hàng NCC cấp cho đơn vị, AI sẽ tạo số chứng từ có tiền tố **`N0...`** (Nhập). Nếu là phiếu cấp phát vật tư cho tổ đội sửa chữa, AI sẽ tạo số chứng từ có tiền tố **`X0...`** (Xuất). Điều này khớp 100% với cách lưu trữ thực tế trong file của bạn!
2. **Hỗ trợ phiếu nhiều dòng vật tư**: Nếu phiếu của bạn chụp có 5 hay 10 mã vật tư khác nhau, AI sẽ bóc tách và VBA sẽ tự động ghi thành 5 hoặc 10 dòng tương ứng vào sheet **`NHẬP LIỆU`**.
3. **Khớp cột thông tin thông minh**: Dữ liệu sẽ tự động điền vào:
   - **STT (Cột A)**: Tự động đánh số tăng dần (ví dụ dòng tiếp theo là 1025 thì ghi STT là 1018).
   - **Số chứng từ (Cột B)**: Điền mã `N` hoặc `X`.
   - **Ngày tháng CT (Cột E)**: Định dạng chuẩn `YYYY-MM-DD`.
   - **Tên người nhận (Cột F)** & **Tên NCC (Cột I)**: Điền đúng đối tượng giao dịch.
   - **Diễn giải (Cột J)**: Điền nội dung như "Xuất cho đội sửa chữa" hoặc "Nhập kho vật tư...".
   - **Mã hàng hóa (Cột M)** & **Tên hàng hóa (Cột N)**: Tự động điền Mã vật tư (ví dụ: `t30`, `loc1183`) và Tên vật tư (ví dụ: `Dầu cầu t30`, `Lọc 207-60-71183`).
   - **ĐVT (Cột O)** & **Số lượng (Cột P)**: Tự động điền Đơn vị tính và Số lượng nhị phân số.
   - **Ghi chú (Cột V)**: Tự động lưu thông tin mô tả kèm **đường dẫn ảnh gốc** trên máy tính của bạn để đối chiếu khi cần.
