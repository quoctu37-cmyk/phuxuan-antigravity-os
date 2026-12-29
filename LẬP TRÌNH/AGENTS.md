# QUY TẮC KHU VỰC: KỸ THUẬT & TỰ ĐỘNG HÓA (`Toolsmith`)

Áp dụng chung cho cả `LẬP TRÌNH\`, `LAP TRINH\` và `my_telegram_bot\` (giữ nguyên tên 2 thư mục cũ để không làm vỡ đường dẫn đang chạy).

## 1. Quy tắc Chống Phân mảnh Công cụ (Bắt buộc)
- **Kiểm tra trước khi tạo mới:** Trước khi viết bất kỳ app/script mới nào, phải rà soát cả `LAP TRINH\`, `LẬP TRÌNH\`, `my_telegram_bot\` và `00_AGENT_SYSTEM\workflows\` để ưu tiên nâng cấp công cụ có sẵn thay vì tạo bản trùng lặp.
- **1 Kênh Điều khiển Từ xa duy nhất:** Chốt sử dụng **Telegram Bot** (`my_telegram_bot\`) làm đầu mối tương tác từ điện thoại (nhận ảnh/file chứng từ, nhắc việc, gửi báo cáo). Dự án `zalo_antigravity_bridge` giữ ở trạng thái lưu trữ tham khảo, không mở rộng song song trừ khi anh chỉ thị riêng.

## 2. Chuẩn Kỹ thuật & Bảo mật
- **Không hardcode bí mật:** Mọi API key, Bot Token, OAuth secret chỉ đặt trong `.env` (kèm `.env.example` không chứa giá trị thật). Không in khóa bí mật ra log hoặc file báo cáo.
- **VBA & Excel Automation:** Khi sinh hoặc sửa macro VBA / Python xử lý `.xlsx`/`.xlsm`, luôn sao lưu 1 bản `_backup` trước khi ghi và chạy kiểm chứng qua `verify_completion_gate.py` trên file kết quả.
- **Workflow Liên hoàn:** Mọi kịch bản điều phối nhiều Agent (`run_workflow`) phải lưu tập trung tại `C:\Users\QUOC TU\Documents\antigravity\00_AGENT_SYSTEM\workflows\` và có chú thích đầu vào/đầu ra rõ ràng.
