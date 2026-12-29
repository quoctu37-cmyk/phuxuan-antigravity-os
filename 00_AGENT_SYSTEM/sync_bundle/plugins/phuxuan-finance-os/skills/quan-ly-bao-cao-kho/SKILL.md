---
name: quan-ly-bao-cao-kho
description: Bản đồ điều hướng toàn bộ hệ thống thư mục công việc tại C:\Users\QUOC TU\Documents\antigravity và thư mục cốt lõi BÁO CÁO\TỔNG HỢP KHO (12 phân mục). Giúp Agent định vị chính xác dữ liệu kho, nhiên liệu, công nợ, giá thành, tài chính, kiểm tra giá, chứng khoán, media và lập trình mà không cần dò tìm lặp lại.
---

# Bản đồ Điều hướng Hệ sinh thái Thư mục Antigravity

> **Nguyên tắc an toàn:** Giữ nguyên cấu trúc đường dẫn thư mục hiện hữu để bảo toàn 100% đường link VBA/Excel và script cũ. Mọi file dữ liệu gốc trong `1. Dữ liệu đầu vào` / `01_RAW` là **chỉ đọc (Read-only)**.

## 1. Thư mục Gốc (Master Workspace)
**Đường dẫn gốc:** `C:\Users\QUOC TU\Documents\antigravity`

| Khu vực | Đường dẫn | Vai trò chính |
| :--- | :--- | :--- |
| **Hộp thư đầu vào** | `00_INBOX_CHUNG_TU\` | Nơi thả ảnh phiếu giao hàng, PDF hóa đơn, file hiện trường mới chờ phân loại & OCR. |
| **Khung Hệ thống Agent** | `00_AGENT_SYSTEM\` | Chứa các kịch bản `workflows/` (`run_workflow`), cấu hình điều phối và mẫu chuẩn. |
| **Cốt lõi Xây dựng – Tài chính** | `BÁO CÁO\TỔNG HỢP KHO\` & `BC vat tu\` | Toàn bộ nghiệp vụ Kho, Nhiên liệu, Công nợ, Vật tư, Giá thành, Tài chính Ban Điều hành. |
| **Kỹ thuật & Tự động hóa** | `LAP TRINH\` & `LẬP TRÌNH\` & `my_telegram_bot\` | Các ứng dụng VBA-AI, quản lý thiết bị/sửa chữa, `gsheets_app`, `nhac_viec_thong_minh`, và **Telegram Bot** (kênh điều khiển từ xa chính). |
| **Media & Sáng tạo nội dung** | `MEDIA\` | Nghiên cứu chủ đề, kịch bản TikTok, Suno AI, tài sản truyền thông. |
| **Hồ sơ Pháp lý lẻ** | `hồ sơ đại long\` | Hồ sơ giải thể, công văn thuế doanh nghiệp liên quan. |

## 2. Chi tiết 12 Thư mục con trong `BÁO CÁO\TỔNG HỢP KHO`

**Đường dẫn:** `C:\Users\QUOC TU\Documents\antigravity\BÁO CÁO\TỔNG HỢP KHO`

1. **`1. ĐO DẦU TỒN KHO ĐỊNH KỲ`** *(Nghiệp vụ Xây dựng — Chu kỳ ngày 25 hàng tháng)*
   - Biên bản đo dầu tồn kho định kỳ, ảnh/số liệu thực tế tại bồn/máy, bảng so sánh tồn sổ sách vs. tồn thực tế và phân tích chênh lệch.
2. **`2. ĐỐI CHIẾU CÔNG NỢ`** *(Nghiệp vụ Xây dựng — Trọng tâm thanh toán)*
   - Biên bản bàn giao vật tư/sửa chữa, báo giá theo dự án (TS2, TBA Nam Cấm, Cảng Nghi Thiết, Động Trìm...), bảng tổng hợp công nợ NCC/công ty con, hóa đơn GTGT 8%/10%, bộ hồ sơ trình ký (PYCVT 0008B/0009B, BB đối chiếu, ĐNTT 04a/KT).
3. **`03. BÁO CÁO NHIÊN LIỆU`** *(Nghiệp vụ Xây dựng)*
   - Dữ liệu nhập – xuất – tồn nhiên liệu (dầu diesel, xăng), định mức tiêu hao theo đầu máy/thiết bị, phân tích vượt định mức.
4. **`4. BÁO CÁO VẬT TƯ SỬA CHỮA., SẢN XUẤT`** *(Nghiệp vụ Xây dựng)*
   - Nhập xuất tồn vật tư sửa chữa thường xuyên, trung tu/đại tu máy thi công (lưu ý ngưỡng đại tu 4.000 giờ / 150 triệu đồng), phụ tùng thay thế và vật tư sản xuất.
5. **`05. VẬT LIỆU XÂY DỰNG`** *(Nghiệp vụ Xây dựng)*
   - Hợp đồng, báo giá, phiếu nhập/xuất, tồn kho vật liệu xây dựng chính (cát, đá, xi măng, sắt thép, bê tông...).
6. **`06. HÀNH CHÍNH VĂN PHÒNG`** *(Nghiệp vụ Nội bộ)*
   - Chi phí hành chính, văn phòng phẩm, công cụ dụng cụ văn phòng, biểu mẫu hành chính.
7. **`07. QUY TIN DUNG`** *(Nghiệp vụ Tài chính — Quỹ tín dụng / Tín dụng)*
   - Hồ sơ vay vốn, hạn mức tín dụng, lịch trả nợ gốc/lãi, tài liệu làm việc với tổ chức tín dụng/ngân hàng.
8. **`08. GIÁ THÀNH`** *(Nghiệp vụ Kế toán Giá thành)*
   - Tập hợp & phân bổ chi phí xây lắp/BĐS (TK 621/622/623/627/154/241/335/632), bảng trích trước chi phí, phân bổ giá vốn theo quỹ căn/diện tích/công trình.
9. **`09. TÀI CHÍNH`** *(Nghiệp vụ CFO / Kế toán trưởng)*
   - Kế hoạch nhu cầu vốn, hồ sơ tạm ứng & quyết toán hoàn ứng với Tập đoàn, dòng tiền, phân cấp thẩm quyền duyệt 50%–75%–100%, báo cáo tài chính tổng hợp.
10. **`10. GIAO DỊCH CHỨNG KHOÁN`** *(Mảng Đầu tư cá nhân — Tách biệt với Kế toán Công ty)*
    - Dữ liệu cổ phiếu, hệ thống lọc cổ phiếu Excel/Python, phân tích cơ sở & phái sinh VN30F1M, nhật ký giao dịch. Kích hoạt skill `chuyen-gia-chung-khoan-co-so-phai-sinh` khi làm việc tại đây.
11. **`11. GIA PHẢ`** *(Mảng Cá nhân / Dòng họ — Tách biệt hoàn toàn với Công ty)*
    - Tư liệu, trích lược, biên soạn gia phả dòng họ của anh. Không gộp lẫn vào dữ liệu kế toán hay dự án phần mềm.
12. **`12. KIỂM TRA GIÁ`** *(Nghiệp vụ Kiểm soát Giá Đầu vào — Chốt chặn trước Đối chiếu Công nợ)*
    - Kiểm tra, đối chiếu đơn giá nhà cung cấp (vật tư, thiết bị, vật liệu xây dựng, phụ tùng, gia công cơ khí, bảo dưỡng sửa chữa, nhiên liệu, vận chuyển) so với giá thị trường & thư viện giá lịch sử (`THU_VIEN_GIA_LICH_SU.xlsx`). Kích hoạt skill `kiem-tra-gia-nha-cung-cap`.
