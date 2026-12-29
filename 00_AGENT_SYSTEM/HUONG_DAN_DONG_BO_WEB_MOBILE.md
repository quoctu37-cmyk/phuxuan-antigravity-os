# HƯỚNG DẪN ĐỒNG BỘ HỆ THỐNG PHÚ XUÂN LÊN WEB & ĐIỆN THOẠI (CÁCH 3 — BƯỚC 1)

## 1. Phân tách dữ liệu đã được cấu hình sẵn

| Luồng đồng bộ | Thư mục / Dữ liệu | Dung lượng hiện tại | Công cụ |
| :--- | :--- | :---: | :--- |
| **Luồng 1 — Tài liệu, Excel, Chứng từ** | `BÁO CÁO/`, `00_INBOX_CHUNG_TU/`, `BC vat tu/`, `hồ sơ đại long/` | ~2,62 GB *(Drive còn trống ~5,1 TB)* | **Google Drive for Desktop** (2 chiều) |
| **Luồng 2 — Code, App, Rules & Bộ não AI** | `00_AGENT_SYSTEM/` *(gồm bản sao lưu plugin `phuxuan-finance-os` + 3 global skills)*, `LẬP TRÌNH/`, `LAP TRÌNH/`, `LAP TRINH/`, `MEDIA/` *(chỉ script sạch)* | < 5 MB | **GitHub Private** |
| **Đã chặn tuyệt đối bởi `.gitignore`** | `.env`, `token.json`, `.tiktok_session/`, `tiktok_profile/`, `suno_profile/`, `my_telegram_bot/bot.py`, `firebase-config.js`, `*.db`, video/ảnh nặng | 0 byte lên Git | **An toàn bảo mật 100%** |

---

## 2. Ba thao tác anh cần bấm trên máy tính (tổng ~5 phút)

### Thao tác A — Bật Remote Control để dùng ngay trên Web & Điện thoại (2 phút)
1. Mở **Antigravity App** trên máy tính, nhấn `Ctrl + ,` (**Settings**) → **System** → **Environments**.
2. Bật **Enable Remote Control**, đặt tên máy là `PC-PhuXuan`.
3. Vào **Settings → App Settings** → bật **Keep computer awake** (để máy không tự ngủ khi anh đang chạy lệnh từ xa).
4. **Trên Web:** Mở https://antigravity.google.com, đăng nhập `quoctu37@gmail.com` → chọn `PC-PhuXuan` ở góc chọn thiết bị.
5. **Trên Điện thoại:** Cài **Antigravity Mobile** (Android 14+ / iOS 26+), đăng nhập `quoctu37@gmail.com` → quét mã QR ở bước 2.

### Thao tác B — Cài Google Drive for Desktop để đồng bộ 2 chiều Chứng từ & Báo cáo (2 phút)
1. Tải và cài đặt **Google Drive for Desktop**: https://www.google.com/drive/download/
2. Đăng nhập tài khoản **`quoctu37@gmail.com`** (gói 5 TB, đang trống > 5.100 GB).
3. Vào **Preferences (Cài đặt) → My Computer (Máy tính của tôi) → Add folder (Thêm thư mục)** và chọn đồng bộ 2 chiều 4 thư mục (giữ nguyên 100% đường dẫn trên ổ `C:\`, không phá công thức Excel):
   - `C:\Users\QUOC TU\Documents\antigravity\00_INBOX_CHUNG_TU`
   - `C:\Users\QUOC TU\Documents\antigravity\BÁO CÁO`
   - `C:\Users\QUOC TU\Documents\antigravity\BC vat tu`
   - `C:\Users\QUOC TU\Documents\antigravity\hồ sơ đại long`
4. Nếu anh dùng **Remote Agents (Cloud)** lúc tắt PC: tạo **New Project → Remote → + Add Resource → Google Drive** và chọn các thư mục vừa đồng bộ ở mục **Computers / Máy tính của tôi**.

### Thao tác C — Đẩy kho Git sạch lên GitHub Private (1 phút)
1. Mở https://github.com/new → tạo 1 repository mới đặt tên **`phuxuan-antigravity-os`**, chọn chế độ **Private** (để trống, không tick README/gitignore).
2. Mở PowerShell tại `C:\Users\QUOC TU\Documents\antigravity` và chạy 2 lệnh:
   ```powershell
   git remote add origin https://github.com/<ten-github-cua-anh>/phuxuan-antigravity-os.git
   git push -u origin main
   ```
3. Mỗi lần có cập nhật skill/plugin hoặc code mới, chạy lại script đóng gói rồi push:
   ```powershell
   powershell -ExecutionPolicy Bypass -File ".\00_AGENT_SYSTEM\SYNC_VA_SAO_LUU_HE_THONG.ps1"
   git add -A ; git commit -m "Cap nhat he thong" ; git push
   ```

---

## 3. Khi chuyển sang Trạm chủ Windows 24/7 (Mini PC / VPS — Bước 2)
1. Cài Git + Python + Microsoft Excel + Antigravity App + Google Drive for Desktop (`quoctu37@gmail.com`).
2. `git clone` repo Private về `C:\Users\QUOC TU\Documents\antigravity`.
3. Chạy 1 lệnh khôi phục toàn bộ Plugin `phuxuan-finance-os` + Global Skills:
   ```powershell
   powershell -ExecutionPolicy Bypass -File ".\00_AGENT_SYSTEM\RESTORE_TRAM_CHU.ps1"
   ```
4. Bật **Remote Control** trên Trạm chủ 24/7 → Hoàn tất!
