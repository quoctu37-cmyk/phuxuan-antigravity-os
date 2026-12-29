# Tài liệu Tham chiếu: Quy chuẩn Công thức & Xử lý Ngoại lệ Kiểm soát Giá

## 1. Cấu trúc 9 Sheet trong File Kết quả (`03_KET_QUA_KIEM_TRA`)

1. **`00_HUONG_DAN`**: Giải thích vai trò từng sheet và bảng màu 6 mức rủi ro.
2. **`01_THAM_SO`**: Chứa các `Defined Names` (`NgayKT`, `TuoiMax`, `MinNguon`, `NguongTrongYeu`, `NguongDaiTu`, `XH_A`, `XH_B`, `XH_C`, `tblNhom`, `dsNhom`, `tblNguon`, `dsNguon`, `tblRuiRo`). Toàn bộ công thức các sheet sau đều tham chiếu động về sheet này.
3. **`02_GIA_NCC`**: Dữ liệu giá chào/đề nghị thanh toán của NCC (chưa VAT), chừa sẵn `spare` dòng trống (mặc định 20 dòng) để kế toán bổ sung trực tiếp trên Excel mà không đứt công thức.
4. **`03_GIA_THI_TRUONG`**: Kho giá tham chiếu quy đổi về **đơn giá chưa VAT trên 1 ĐVT chuẩn**:
   - `Đơn giá quy đổi` = `Đơn giá nguồn / Hệ số quy đổi / (1 + Thuế suất VAT nếu C)`
   - `Tuổi dữ liệu` = `NgayKT - Ngày giá`
   - `Hợp lệ (1/0)` = `1` khi có Mã hàng, Đơn giá quy đổi `> 0`, có Ngày giá, `Tuổi ≤ TuoiMax` và `Trọng số > 0`.
5. **`04_DOI_CHIEU`**: Bảng đối chiếu trung tâm:
   - `Số nguồn hợp lệ` (`COUNTIFS`), `Số nguồn TT độc lập ≠ LS` (`COUNTIFS`), `Giá TT thấp nhất` (`MINIFS`), `Giá TT cao nhất` (`MAXIFS`), `Giá TT chuẩn` (`SUMIFS(Giá×Trọng số)/SUMIFS(Trọng số)`).
   - Phân loại rủi ro 7 trạng thái (`ĐỎ - GIÁ CAO`, `VÀNG - GIÁ CAO`, `XANH - HỢP LÝ`, `VÀNG - GIÁ THẤP`, `ĐỎ - GIÁ THẤP BẤT THƯỜNG`, `XÁM - THIẾU GIÁ THAM CHIẾU`, `LỖI MÃ NHÓM`).
   - Cột ẩn nhóm (outline) cho 4 cột ngưỡng nhóm (`T:W`) và 2 cột đánh số ngoại lệ (`AH:AI`).
6. **`05_TONG_HOP_NCC`**: Đếm theo từng mức rủi ro, tổng giá trị, tiền đề nghị giảm trừ và xếp hạng `A / B / C / D` hoặc `CHƯA ĐỦ DỮ LIỆU` (nếu 100% dòng của NCC là `XÁM` hoặc `LỖI MÃ NHÓM`).
7. **`06_TONG_HOP_NHOM`**: Tổng hợp theo 10 nhóm hàng `VL, VT, DM, PT, TB, GC, SC, NL, VC, KH`.
8. **`07_BAO_CAO`**: Báo cáo trình ký A4 ngang gồm 4 phần (Tổng quan, Xếp hạng NCC, Danh sách ngoại lệ tự trích lọc bằng `INDEX/MATCH` không khoảng trắng, Kết luận & Khung 04 chữ ký chuẩn Phú Xuân).
9. **`99_KIEM_TRA`**: 12 chốt chặn toàn vẹn `CHK-01`..`CHK-12` (mọi dòng phải `= KHỚP`, chênh lệch `< 1`) và 5 chỉ số giám sát `INF-01`..`INF-05`.

---

## 2. Quy tắc Xử lý Từng Mức Rủi ro Khi Kiểm tra

| Mức rủi ro | Hành động bắt buộc | Hồ sơ lưu chứng minh |
| :--- | :--- | :--- |
| **`ĐỎ - GIÁ CAO`** | Dừng duyệt. Gửi yêu cầu NCC giải trình giá hoặc chào lại bằng/thấp hơn `Giá trần chấp nhận`. Nếu NCC không giảm $\rightarrow$ lấy thêm 2 báo giá NCC khác hoặc trình BLĐ quyết định. | Biên bản đàm phán giá / 03 báo giá cạnh tranh / Tờ trình BLĐ |
| **`VÀNG - GIÁ CAO`** | Đàm phán giảm giá về vùng `XANH`; kiểm tra xem đơn giá đã bao gồm cước vận chuyển công trường, bốc xếp hay điều kiện công nợ chậm trả chưa. | Ghi chú kết quả đàm phán tại cột `AJ` của `04_DOI_CHIEU` |
| **`ĐỎ - GIÁ THẤP BẤT THƯỜNG`** | Không vội duyệt rẻ. Kiểm tra hàng có đúng hãng, đúng mã hiệu (tránh hàng Trung Quốc loại 2 thay cho hàng Nhật/chính hãng), kiểm tra độ dày/trọng lượng thực tế (thép, phụ tùng). | CO/CQ, ảnh chụp tem nhãn khi nhập kho công trường, BB nghiệm thu kỹ thuật |
| **`VÀNG - GIÁ THẤP`** | Lưu ý thủ kho/kỹ thuật kiểm tra kỹ quy cách và số lượng khi nhận hàng. | Biên bản giao nhận có đủ chữ ký Thủ kho – Kỹ thuật |
| **`XÁM - THIẾU GIÁ THAM CHIẾU`** | Bổ sung giá lịch sử hoặc lấy báo giá thị trường. Nếu mặt hàng độc quyền/đặc thù không có thị trường $\rightarrow$ lập biên bản xác nhận giá đơn vị thi công/phòng QL Máy-TB. | File báo giá bổ sung hoặc xác nhận Phòng QL Máy-TB |
| **`CHẠM NGƯỠNG ĐẠI TU`** | Tách riêng khỏi chi phí bảo dưỡng thường xuyên 75%, chuyển luồng lập Tờ trình Đại tu trình BLĐ Công ty phê duyệt trước khi thực hiện. | Tờ trình đại tu + biên bản giám định kỹ thuật đầu máy |

---

## 3. Lưu ý Kỹ thuật Khi Mở rộng hoặc Sửa Dữ liệu trên Excel

- Nếu bổ sung thêm dòng vào sheet `02_GIA_NCC` vượt quá số dòng trống đã chừa sẵn, cần chạy lại `kiem_tra_gia.py build` từ file nhập liệu để các công thức trên `04_DOI_CHIEU` và `07_BAO_CAO` mở rộng tương ứng.
- Nếu bổ sung tên nhà cung cấp mới vào `02_GIA_NCC`, nhớ thêm tên nhà cung cấp đó vào cột `B` ở vùng dòng trống của `05_TONG_HOP_NCC` (chốt chặn `CHK-02` sẽ tự báo `LỆCH` ngay nếu bị sót NCC!).
- Không đổi tên các sheet chuẩn (`01_THAM_SO` .. `99_KIEM_TRA`) và không xóa các hàng `CHK-` trên `99_KIEM_TRA`.
