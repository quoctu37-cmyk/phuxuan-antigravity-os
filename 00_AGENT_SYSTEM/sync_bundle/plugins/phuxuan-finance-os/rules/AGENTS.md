# QUY TẮC PLUGIN PHÚ XUÂN FINANCE OS

Khi plugin `phuxuan-finance-os` đang bật, áp dụng nghiêm ngặt các nguyên tắc sau cho mọi tác vụ Tài chính – Kế toán – Kho – Công nợ – Giá thành Xây dựng:

1. **Tách biệt Thực tế vs. Thuế:** Mọi bảng đối chiếu công nợ và đề nghị thanh toán bắt buộc tách rõ Giá trị Thực tế (chưa thuế) và Giá trị Hóa đơn Thuế GTGT (8%/10%), đối chiếu đủ 3 chiều (Biên bản bàn giao ↔ Báo giá dự án ↔ Hóa đơn).
2. **Bảo toàn dữ liệu gốc:** Không ghi đè file trong `1. Dữ liệu đầu vào`, `01_RAW`, `00_INBOX_CHUNG_TU` hay biểu mẫu gốc. Luôn xuất bản mới có dấu thời gian `YYYYMMDD_`.
3. **Chốt chặn kiểm toán Excel COM thật:** Mọi file `.xlsx`/`.xlsm` tạo mới hoặc chỉnh sửa phải có công thức sống 100%, sheet kiểm tra chéo `99_KIEM_TRA` (Chênh lệch = 0) và vượt qua `verify_completion_gate.py` đạt `[PASS]` (được giám sát tự động bởi `hooks.json`).
4. **Cảnh báo quản trị chủ động:** Luôn gắn cờ rõ các khoản chạm ngưỡng phân cấp thẩm quyền (50%–75%–100%), ngưỡng đại tu (≥ 4.000 giờ hoặc ≥ 150 triệu đồng), chênh lệch đo dầu ngày 25 và nguy cơ xuất toán chi phí.
