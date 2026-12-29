# HƯỚNG DẪN SỬ DỤNG PHẦN MỀM QUẢN LÝ THIẾT BỊ PHÚ XUÂN (PX-EMS)
*(Tài liệu lưu hành nội bộ dành cho Cán bộ Nhân viên - Công ty CP Phát triển Hạ tầng Phú Xuân)*

Hệ thống **PX-EMS** là phần mềm tự động hóa kho và CCDC cầm tay chạy trực tiếp trên nền tảng Google Sheets. Hệ thống sử dụng công nghệ tự động hóa **Google Apps Script** để tính toán tự động số dư kho thời gian thực, loại bỏ hoàn toàn các công thức Excel nặng nề giúp bảng tính luôn tải nhanh và chính xác 100%.

---

## 📂 I. Cấu Trúc Các Tab Cơ Sở Dữ Liệu
Bảng tính quản lý của chúng ta được chia làm **3 Tab chức năng chính** cực kỳ rõ ràng:

1. **`01_Danh_Muc` (Danh mục Thiết bị):** Nơi quản lý danh sách toàn bộ các loại CCDC cầm tay, mã thiết bị (dạng `TB-001`), đơn vị tính, định mức tồn kho an toàn và tổng lượng hàng nhập về kho tổng.
2. **`02_Nhat_Ky_Phat_Sinh` (Sổ Nhật Ký):** Sổ ghi chép chi tiết từng giao dịch phát sinh (Ngày tháng, mã phiếu, loại giao dịch, nơi xuất, nơi nhận, mã thiết bị, số lượng, cán bộ phụ trách).
3. **`03_Bang_Tong_Hop` (Dashboard Tồn Kho):** Bảng tổng hợp tồn kho thực tế hiển thị số lượng thiết bị đang phân bổ tại **21 dự án/mũi thi công** dưới quyền quản lý của các **cán bộ phụ trách**.

---

## 📲 II. Hướng Dẫn Nhập Liệu Phiếu Kho Bằng Form Trực Quan

Để đảm bảo số liệu chính xác và không bị lỗi nhập liệu, CBCNV thực hiện ghi sổ phiếu kho (Nhập/Xuất/Điều chuyển) thông qua **Form Nhập Liệu thông minh** bằng các bước sau:

```
[Mở menu 🚀 Phú Xuân Pro] ➔ [Chọn Mở Form Nhập Giao Dịch] ➔ [Điền thông tin trên Form] ➔ [Nhấn Ghi Sổ]
```

### Hướng dẫn chi tiết từng bước:

* **Bước 1:** Trên thanh công cụ trên cùng của Google Sheet, click chọn: **`🚀 Phú Xuân Pro`** -> Chọn dòng **`1. Mở Form Nhập Giao Dịch`**.
* **Bước 2:** Một Form màu tối neon tuyệt đẹp sẽ trượt ra ở phía bên phải màn hình. Bạn hãy điền thông tin phiếu kho:
  1. **Ngày Phát Sinh:** Mặc định là ngày hôm nay, bạn có thể chỉnh lại ngày mong muốn.
  2. **Loại Giao Dịch:** Chọn 1 trong 3 loại:
     - **Xuất Kho:** Khi xuất phân bổ thiết bị từ kho tổng về cho các dự án/mũi thi công.
     - **Nhập Kho:** Khi nhập thêm thiết bị mới về kho tổng từ Nhà cung cấp.
     - **Điều Chuyển:** Khi di chuyển thiết bị từ dự án này sang dự án khác.
  3. **Dự Án Nguồn / Kho Xuất:** Chọn địa điểm xuất thiết bị đi (Mặc định là *Kho Tổng Phú Xuân* khi làm phiếu xuất).
  4. **Dự Án Đích / Cán Bộ Nhận:** Chọn mũi thi công nhận thiết bị. Hệ thống sẽ tự động hiển thị tên Cán bộ phụ trách ở bên cạnh dự án để bạn đối chiếu.
  5. **Chọn Thiết Bị / Vật Tư:** Click chọn mã và tên thiết bị trong dropdown danh mục.
  6. **Số Lượng:** Nhập số lượng thiết bị cần giao dịch (phải lớn hơn 0).
  7. **Ghi Chú:** Ghi rõ lý do bàn giao hoặc ghi số biên bản thực tế.
* **Bước 3:** Nhấn nút **`GHI SỔ PHIẾU KHO`** màu đỏ ở dưới cùng.
  - Hệ thống sẽ hiện chữ *"Đang xử lý ghi sổ..."* trong 1-2 giây.
  - Sau khi ghi sổ thành công, màn hình sẽ hiện hộp thoại thông báo: **`Ghi sổ phiếu thành công!`** và tự động tính toán lại số dư tồn kho lập tức!

---

## 📈 III. Xem Báo Cáo Tồn Kho Thời Gian Thực (Dashboard)
* Để xem báo cáo phân bổ thiết bị hiện tại, bạn chỉ cần chuyển sang tab **`03_Bang_Tong_Hop`**.
* Toàn bộ các ô số liệu phân bổ tại đây đều được **tự động tính toán tĩnh bằng Apps Script**, đảm bảo tốc độ phản hồi tức thì và hoàn toàn không lo bị lỗi công thức hoặc lỗi liên kết file.
* Số liệu tồn kho sẽ **tự động cập nhật ngay lập tức** mỗi khi có phiếu kho mới được ghi nhận thành công từ Form!

---

## 📄 IV. Hướng Dẫn Xuất Báo Cáo & Biên Bản Bàn Giao Dạng PDF
Khi cần lập báo cáo nhanh gửi Ban Giám đốc hoặc gửi biên bản bàn giao kiểm kê cho Cán bộ phụ trách:

1. Click chọn menu **`🚀 Phú Xuân Pro`** trên thanh công cụ.
2. Chọn dòng **`3. Xuất Báo Cáo Kiểm Kê PDF`**.
3. Hệ thống Apps Script sẽ tự động chụp lại bảng tổng hợp tồn kho, xuất bản thành tệp **PDF khổ Landscape ngang chuyên nghiệp** và tự động lưu vào Google Drive của bạn.
4. Một hộp thoại thông báo sẽ hiện ra, kèm theo **đường link trực tiếp của file PDF**. Bạn chỉ cần click vào link đó để xem, in báo cáo hoặc gửi nhanh tệp qua Zalo cho đối tác!

---

## 🛠️ V. Hướng Dẫn Sửa Sai & Điều Chỉnh Số Liệu

Trong trường hợp nhập sai thông tin trên Form (Ví dụ nhập sai số lượng hoặc sai cán bộ nhận) và đã lỡ bấm ghi sổ:

1. **Bước 1:** Chuyển sang tab **`02_Nhat_Ky_Phat_Sinh`**.
2. **Bước 2:** Cuộn xuống dòng cuối cùng (hoặc tìm theo mã phiếu), bạn chỉ cần **sửa trực tiếp** các ô bị sai (như sửa lại Số lượng hoặc Cán bộ nhận) bằng cách gõ tay đè lên bình thường.
3. **Bước 3:** Click vào menu **`🚀 Phú Xuân Pro`** -> Chọn **`2. Đồng Bộ & Tính Toán Tồn Kho`**.
   - Động cơ Apps Script sẽ tự động tính toán quét lại toàn bộ Sổ nhật ký và cập nhật giá trị chính xác tuyệt đối vào tab **`03_Bang_Tong_Hop`** chỉ trong 1 giây!

---
*Chúc các phòng ban, đội ngũ kĩ sư và thủ kho của Công ty CP Phát triển Hạ tầng Phú Xuân vận hành hệ thống PX-EMS hiệu quả, chính xác và chuyên nghiệp!* 🚀
