# HỆ THỐNG PHÚ XUÂN ANTIGRAVITY OS — QUY TẮC GỐC & ĐỒNG BỘ 2 CHIỀU (CLOUD ↔ DESKTOP)

Kho lưu trữ này chứa mã nguồn dự án và bộ não AI (`00_AGENT_SYSTEM/sync_bundle`) của anh Quốc Tú (Công ty TNHH Xây dựng & Thương mại Phú Xuân / Công ty CP Phát triển Hạ tầng Phú Xuân).

## 1. Bản đồ các Project trong kho
- `00_AGENT_SYSTEM/` — Bộ script đồng bộ (`DAY_CODE_LEN_GITHUB.bat`, `KEO_CODE_TU_GITHUB_VE.bat`, `RESTORE_TRAM_CHU.ps1`), workflows và bản sao lưu plugin `phuxuan-finance-os` + 3 global skills (`sync_bundle/`).
- `LẬP TRÌNH/` — Các ứng dụng chính (`phuxuan_command_app`, `gsheets_app`, `nhac_viec_thong_minh`, `xsmb_analyzer`, `zalo_antigravity_bridge`).
- `LAP TRINH/` — Các dự án VBA/Web quản trị (`diezel`, `nhap-xuat-ton-vba-ai`, `quan-ly-dieu-chuyen-thiet-bi`, `quan-ly-sua-chua`, `xnt`).
- `MEDIA/` — Bộ script sáng tạo nội dung & tự động hóa kênh (KHÔNG bao giờ đọc/commit cookie hay thư mục phiên `.tiktok_session`, `tiktok_profile`, `suno_profile`, `token.json`).
- **Tài liệu, Excel, Chứng từ (`BÁO CÁO/`, `00_INBOX_CHUNG_TU/`, `BC vat tu/`, `hồ sơ đại long/`):** Đồng bộ 2 chiều qua **Google Drive** (`quoctu37@gmail.com`), KHÔNG đưa lên GitHub.

## 2. QUY TẮC BẮT BUỘC KHI CHẠY TRÊN CLOUD (`PhuXuan-Cloud-247`) ĐỂ TỰ ĐỘNG ĐỒNG BỘ VỀ DESKTOP

Khi làm việc trong môi trường **Remote Agents (Cloud)** thay vì chạy trực tiếp trên PC Windows:

1. **Tự động đọc bộ quy tắc & kỹ năng khi cần:** Nếu tác vụ thuộc mảng kế toán, công nợ, giá thành, nhiên liệu, chứng khoán hoặc quy chuẩn font chữ, hãy tham khảo các file `SKILL.md` trong `00_AGENT_SYSTEM/sync_bundle/plugins/phuxuan-finance-os/skills/` và `00_AGENT_SYSTEM/sync_bundle/skills/`.
2. **Với các thay đổi về Code / Script / Cấu hình / Skill (thuộc `LẬP TRÌNH/`, `LAP TRINH/`, `MEDIA/`, `00_AGENT_SYSTEM/`):**
   - Lưu file vào **đúng thư mục dự án tương ứng** trong repo.
   - Kiểm tra tuyệt đối **không chứa mật khẩu, API key, token, `.env` hay file nặng** (tuân thủ `.gitignore`).
   - Sau khi hoàn thành & kiểm tra chạy tốt, **tự động `git add`, `git commit` (ghi rõ tiếng Việt nội dung vừa làm) và `git push origin main`** để máy tính Desktop tự động kéo về đúng thư mục project!
3. **Với file kết quả là Báo cáo / Excel / Word / PDF:**
   - Upload/lưu trực tiếp file kết quả (đặt tên có dấu thời gian `YYYYMMDD_`, không ghi đè file gốc) vào đúng thư mục tương ứng trên **Google Drive** (`BÁO CÁO` hoặc `00_INBOX_CHUNG_TU`) để Google Drive for Desktop tự đồng bộ thẳng về ổ `C:\` của Desktop.
   - Ghi chú rõ nếu file Excel cần chạy lại bước chốt chặn Excel COM (`verify_completion_gate.py`) khi mở lại trên máy Windows.
