# QUY TẮC BẮT BUỘC: KIỂM TRA – HOÀN THIỆN – ĐÚNG 100% MỚI ĐƯỢC HOÀN THÀNH CÔNG TÁC

Khi thực hiện mọi tác vụ kế toán, tính giá thành xây dựng – bất động sản và xử lý file Excel cho anh, luôn tuân thủ nghiêm ngặt quy trình khép kín sau:

1. **Tuyệt đối không báo cáo hoàn thành khi chưa kiểm chứng thực tế:**
   - Sau khi tạo mới hoặc chỉnh sửa bất kỳ file Excel nào, **BẮT BUỘC** chạy script nghiệm thu bằng Excel COM thật:
     `python "$env:USERPROFILE\.gemini\config\skills\kiem-tra-hoan-thien-ket-qua\scripts\verify_completion_gate.py" "<duong_dan_file.xlsx>"`
2. **Vòng lặp Tự sửa & Hoàn thiện (Auto-Fix Loop):**
   - Nếu phát hiện bất kỳ lỗi công thức (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`), lệch tổng ngang – dọc, lệch giữa các sheet (`SUMIFS` sót khoản mục, lệch dòng tham chiếu), hoặc lệch phân bổ quỹ căn (`Checking != 0`) → **BẮT BUỘC tự sửa ngay, hoàn thiện lại và chạy kiểm tra lại** cho đến khi đạt trạng thái `[PASS - ĐỦ ĐIỀU KIỆN HOÀN THÀNH CÔNG TÁC]`.
3. **Báo cáo Biên bản Nghiệm thu khi bàn giao:**
   - Mọi câu trả lời hoàn thành công việc phải kèm tóm tắt kết quả nghiệm thu: Trạng thái Gate (`PASS`), Số ô lỗi (`0`), Kết quả đối chiếu chéo (`Chênh lệch = 0`) và đường dẫn file đã hoàn thiện.
