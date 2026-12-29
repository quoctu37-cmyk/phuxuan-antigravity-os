# Phu Xuan Finance & Construction OS (`phuxuan-finance-os`)

Plugin nội bộ hợp nhất toàn bộ tri thức nghiệp vụ, kịch bản Python và chốt chặn kiểm toán Excel tự động cho mảng **Tài chính – Kế toán – Giá thành – Kho – Công nợ – Nhiên liệu Xây dựng**.

## Thành phần đóng gói
- **5 Skills chuyên sâu:**
  1. `quan-ly-bao-cao-kho` — Bản đồ toàn bộ thư mục làm việc & 12 phân mục kho.
  2. `doi-chieu-cong-no-ho-so-thanh-toan-vat-tu` — Đối chiếu 3 chiều Thực tế vs. Thuế, lập PYCVT 0008B/0009B, BB đối chiếu và ĐNTT 04a/KT.
  3. `ke-toan-gia-thanh-xay-dung` — Tập hợp & phân bổ chi phí 621/622/623/627/154/241/335/632, VAS 15/16.
  4. `tai-chinh-thanh-toan-kiem-soat-chi-phi-xd` — Kiểm soát ngưỡng duyệt 50%–75%–100%, ngưỡng đại tu 4.000h/150tr, đo dầu ngày 25, hạch toán TT 99/2025/TT-BTC.
  5. `kiem-tra-gia-nha-cung-cap` — Kiểm tra, kiểm soát giá NCC (vật tư, thiết bị, vật liệu, phụ tùng, gia công, sửa chữa) so với giá thị trường & lịch sử mua hàng tại `12. KIỂM TRA GIÁ`.
- **Rules (`rules/AGENTS.md`):** Quy tắc kỷ luật điều hành tài chính – bảo vệ dữ liệu gốc luôn kích hoạt khi plugin bật.
- **Lifecycle Hooks (`hooks.json`):** Tự động giám sát các lệnh sinh/sửa file Excel và nhắc/buộc chạy chốt chặn `verify_completion_gate.py` bằng Excel COM thật trước khi kết thúc lượt làm việc.

> **Lưu ý:** Skill kiểm toán dùng chung `kiem-tra-hoan-thien-ket-qua` và skill đầu tư `chuyen-gia-chung-khoan-co-so-phai-sinh` được giữ độc lập tại `~/.gemini/config/skills/` để vẫn hoạt động ngay cả khi tắt plugin này.
