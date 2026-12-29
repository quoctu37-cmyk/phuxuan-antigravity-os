# 00_AGENT_SYSTEM — KHUNG ĐIỀU PHỐI ĐA AGENT (`run_workflow`)

Thư mục này lưu trữ toàn bộ kịch bản Python điều phối đội ngũ AI Agent liên hoàn bằng công cụ `run_workflow` của Antigravity.

## Danh sách Workflow trong hệ thống
| File kịch bản | Chuỗi Agent liên hoàn | Trạng thái |
| :--- | :--- | :--- |
| `template_phuxuan_pipeline.py` | **A1 (Intake/OCR) → A2 (Đối chiếu Công nợ) → A3 (CFO/Giá thành) → B (QA Excel COM)** (kèm vòng tự sửa Auto-Fix tối đa 2 lượt) | Sẵn sàng (Khung lõi) |

## Cách chạy một Workflow
Trong phiên Antigravity mở tại `C:\Users\QUOC TU\Documents\antigravity`, anh chỉ cần nhắn:
> *"Chạy workflow `00_AGENT_SYSTEM\workflows\template_phuxuan_pipeline.py` cho thư mục đầu vào `<đường_dẫn>` và kỳ `<MM/YYYY>`."*

Antigravity sẽ gọi `run_workflow(ScriptPath=..., Args=...)` để chạy tuần tự hoặc song song toàn bộ chuỗi Agent và trả về báo cáo nghiệm thu duy nhất cho anh.
