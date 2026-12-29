import os
import zipfile

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ZIP_PATH = os.path.join(os.path.dirname(SRC_DIR), "TroLyCongViec_TamLinh_BanChiaSe_Sach.zip")

INCLUDE_FILES = [
    "index.html",
    "manifest.json",
    "icon.svg",
    "sw.js",
    "server.py",
    "spiritual_assistant.py",
    "Dockerfile",
    "Procfile",
    "render.yaml",
    ".gitignore",
    "HUONG_DAN_CHAY_ONLINE_24_7_KHONG_CAN_MAY_TINH.md",
    os.path.join("css", "styles.css"),
    os.path.join("js", "lunar_spiritual.js"),
    os.path.join("js", "app.js"),
]

REPLACEMENTS = [
    ("TRỢ LÝ QUỐC TÚ", "TRỢ LÝ CÁ NHÂN"),
    ("Trợ Lý Công Việc & Lịch Tâm Linh Quốc Tú", "Trợ Lý Công Việc & Lịch Tâm Linh Cá Nhân"),
    ("Anh Quốc Tú", "Chủ Nhân"),
    ("Anh Quoc Tu", "Ca Nhan"),
    ("QuocTuSmartAssistant", "SmartPersonalAssistant"),
    ("Quoc_Tu", "Ca_Nhan"),
    ("Bot Troly-tu", "Zalo Bot của bạn"),
    ("BOT TROLY-TU", "ZALO BOT CA NHAN"),
    ("anh Quốc Tú", "bạn"),
]

SMART_BAT = r"""@echo off
chcp 65001 >nul
title Tro Ly Cong Viec, Lich Van Nien, Tu Vi Tron Doi & Zalo Bot
cd /d "%~dp0"

echo ====================================================================
echo   TRO LY CONG VIEC, LICH AM DUONG, TU VI TRON DOI & ZALO NHAC VIEC
echo ====================================================================
echo.

where python >nul 2>nul
if %errorlevel%==0 (
    echo [OK] Da phat hien Python. Dang khoi dong Che do Day Du ^(Dong bo Dien thoai + Zalo + Auto-Backup^)...
    echo      - Mo tren May tinh:   http://localhost:8088
    echo      - Mo tren Dien thoai: Bam nut "Dong bo Dien thoai" de quet Ma QR!
    echo.
    start "" "http://localhost:8088"
    python server.py
    pause
    exit /b
)

where py >nul 2>nul
if %errorlevel%==0 (
    echo [OK] Da phat hien Python Launcher. Dang khoi dong Che do Day Du...
    start "" "http://localhost:8088"
    py server.py
    pause
    exit /b
)

echo [THONG BAO] May tinh chua cai Python nen dang mo o Che do Dung Ngay ^(Ngoai tuyen^)!
echo             Ban van dung duoc 100%% Quan ly Cong viec, Ghi chu, Lich Am Duong,
echo             Ngay Le trong nam, Chon Ngay Dai Cat, Tu Vi Tron Doi va Tro Chuyen Tro Ly!
echo.
echo             ^(Neu muon dung them Dong bo Dien thoai qua QR va Tu dong nhan Zalo Bot,
echo              chi can cai Python 3 mien phi tai https://www.python.org roi mo lai file nay^)
echo.
start "" "%~dp0index.html"
pause
"""

README_TXT = """======================================================================
  TRỢ LÝ CÔNG VIỆC, LỊCH VẠN NIÊN, TỬ VI TRỌN ĐỜI & ZALO NHẮC VIỆC
  (Bản Chia Sẻ Độc Lập 100% — Giải Nén Là Dùng Được Ngay!)
======================================================================

CÁCH SỬ DỤNG CỰC ĐƠN GIẢN (CHỈ 2 BƯỚC):

  BƯỚC 1: Giải nén (Extract All) file .zip này ra 1 thư mục riêng
          (Ví dụ: D:\\TroLyCongViec).

  BƯỚC 2: Nhấp đúp chuột vào file:
          👉  KHOI_DONG_UNG_DUNG.bat

          • Nếu máy tính ĐÃ cài Python:
            Tự động chạy đầy đủ 100% tính năng (Web App + Đồng bộ Điện thoại QR
            + Tự động nhắn Zalo Bot + Trợ lý trò chuyện AI + Auto-Backup 14 bản).
          • Nếu máy tính CHƯA cài Python:
            File sẽ tự động mở thẳng ứng dụng trên trình duyệt Chrome/Edge
            để bạn sử dụng NGAY LẬP TỨC (Công việc, Checklist việc con, Ghi chú,
            Lịch Âm-Dương, 40+ Ngày lễ trong năm, Chọn Ngày Đại Cát,
            Xem Tử Vi Trọn Đời 8 mục & Trò chuyện Trợ lý)!

CÀI ĐẶT TUỔI THẬT & ZALO BOT RIÊNG CỦA BẠN:
  1. Bấm nút "☯️ Tuổi thật" ở thanh trên cùng → Nhập đúng Ngày-Tháng-Năm-Giờ sinh
     của bạn (Dương lịch hoặc Âm lịch) → Toàn bộ Lịch tốt xấu, Quét Ngày Đại Cát
     và Tử Vi Trọn Đời (Sao Cửu Diệu, Bát Hạn, Tam Tai, Kim Lâu, Hoang Ốc) sẽ
     tự động tính chuẩn theo đúng tuổi của bạn!
  2. Mở trên Điện thoại (iPhone / Android cùng WiFi): Bấm "📱 Đồng bộ Điện thoại"
     để quét mã QR → Thêm vào màn hình chính như App thật!
  3. Kết nối Zalo Bot cá nhân miễn phí: Bấm "💬 Kết nối Zalo" và làm theo hướng
     dẫn 3 bước ngay trên màn hình (mất 2 phút, miễn phí 100%).
  4. Muốn chạy Online 24/7 không cần bật máy tính & dùng bằng 4G/5G mọi nơi:
     Xem file HUONG_DAN_CHAY_ONLINE_24_7_KHONG_CAN_MAY_TINH.md đi kèm!

Chúc bạn làm việc hiệu quả và vạn sự cát tường!
"""


GUIDE_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hướng Dẫn Cài Đặt & Sử Dụng — Trợ Lý Công Việc & Lịch Tâm Linh</title>
<style>
  body { font-family: "Segoe UI", Arial, sans-serif; background: #f1f5f9; color: #0f172a; line-height: 1.65; margin: 0; padding: 24px 14px; }
  .wrap { max-width: 860px; margin: 0 auto; background: #fff; border-radius: 18px; padding: 32px; box-shadow: 0 8px 28px rgba(15,23,42,.08); }
  h1 { color: #312e81; margin-top: 0; font-size: 24px; border-bottom: 2px solid #e0e7ff; padding-bottom: 12px; }
  h2 { color: #4f46e5; margin-top: 28px; font-size: 18px; }
  .box { background: #eef2ff; border-left: 4px solid #4f46e5; padding: 14px 16px; border-radius: 10px; margin: 12px 0; }
  .gold { background: #fffbeb; border-left: 4px solid #d97706; padding: 14px 16px; border-radius: 10px; margin: 12px 0; }
  code { background: #f1f5f9; padding: 2px 7px; border-radius: 5px; font-weight: 700; color: #1e1b4b; }
  ul, ol { padding-left: 22px; }
  li { margin-bottom: 6px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 12px; margin-top: 10px; }
  .card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 14px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>🌕 HƯỚNG DẪN CÀI ĐẶT & SỬ DỤNG TRỢ LÝ CÔNG VIỆC, LỊCH ÂM-DƯƠNG & TỬ VI TRỌN ĐỜI</h1>
  <div class="box">
    <strong>🔒 An toàn & Độc lập 100%:</strong> Phiên bản này hoàn toàn sạch, chạy độc lập trên máy tính & điện thoại của riêng bạn. Mọi công việc, ghi chú, ngày sinh và Zalo Bot đều lưu riêng tư tại máy bạn.
  </div>

  <h2>PHẦN 1: CÀI ĐẶT & KHỞI ĐỘNG NHANH (CHỈ 2 BƯỚC)</h2>
  <ol>
    <li><strong>Giải nén file <code>.zip</code>:</strong> Nhấp chuột phải vào file <code>TroLyCongViec_TamLinh_BanChiaSe_Sach.zip</code> → Chọn <strong>Extract All... (Giải nén tất cả)</strong> vào 1 thư mục cố định (VD: <code>D:\\TroLyCongViec</code>).</li>
    <li><strong>Mở phần mềm:</strong> Vào thư mục vừa giải nén → Nhấp đúp file <code>KHOI_DONG_UNG_DUNG.bat</code>:
      <ul>
        <li><strong>Nếu máy đã cài Python 3:</strong> Chạy tự động ở <strong>Chế độ Đầy đủ</strong> tại <code>http://localhost:8088</code> (có đủ Đồng bộ Điện thoại QR, Zalo Bot nhắc việc, Trợ lý trò chuyện AI và Auto-Backup 14 bản).</li>
        <li><strong>Nếu máy chưa cài Python:</strong> Tự động mở ngay <code>index.html</code> ở <strong>Chế độ Dùng ngay ngoại tuyến</strong> (vẫn dùng đủ Công việc, Checklist, Ghi chú, Giọng nói, Lịch Âm-Dương, 40+ Ngày Lễ, Chọn Ngày Đại Cát, Tử Vi Trọn Đời & Trò chuyện Trợ lý!). <em>(Muốn dùng thêm QR Điện thoại & Zalo Bot, tải Python miễn phí tại <a href="https://www.python.org" target="_blank">python.org</a> — nhớ tích ô "Add Python to PATH" khi cài).</em></li>
      </ul>
    </li>
  </ol>

  <h2>PHẦN 2: MỞ & CÀI THÀNH APP TRÊN ĐIỆN THOẠI (IPHONE / ANDROID)</h2>
  <ol>
    <li>Đảm bảo Điện thoại và Máy tính bắt chung mạng WiFi.</li>
    <li>Trên màn hình máy tính, bấm nút <strong>📱 Đồng bộ Điện thoại</strong> → Dùng Camera điện thoại hoặc Zalo <strong>quét Mã QR</strong> hiện trên màn hình.</li>
    <li><strong>Cài lên màn hình chính như App thật:</strong>
      <ul>
        <li><strong>iPhone (Safari):</strong> Bấm biểu tượng <strong>Chia sẻ (Share)</strong> ở thanh dưới cùng → Chọn <strong>"Thêm vào MH chính" (Add to Home Screen)</strong>.</li>
        <li><strong>Android (Chrome):</strong> Bấm dấu <strong>3 chấm</strong> góc trên phải → Chọn <strong>"Cài đặt ứng dụng" / "Thêm vào màn hình chính"</strong>.</li>
      </ul>
    </li>
  </ol>

  <h2>PHẦN 3: HƯỚNG DẪN SỬ DỤNG 6 TÍNH NĂNG CỐT LÕI</h2>
  <div class="grid">
    <div class="card">
      <strong>1. ☯️ Cài Tuổi Thật & Xem Tử Vi Trọn Đời</strong><br/>
      Bấm nút <code>☯️ Tuổi thật</code> ở góc trên cùng để nhập đúng Ngày-Tháng-Năm-Giờ sinh (Dương hoặc Âm lịch). Vào tab <strong>Tử Vi Trọn Đời & Tâm Linh</strong> để xem 8 mục luận giải trọn đời, Sao Hạn Cửu Diệu – Tam Tai – Kim Lâu – Hoang Ốc 4 năm và <strong>Quét Top 6 Ngày Đại Cát</strong> theo mục đích.
    </div>
    <div class="card">
      <strong>2. 📋 Quản Lý Công Việc & Định Kỳ</strong><br/>
      Bấm <code>+ Thêm Công Việc</code>: hỗ trợ đọc bằng giọng nói 🎤, gắn <strong>Người phụ trách</strong>, tạo <strong>Checklist việc con (% tiến độ)</strong>, hẹn giờ đổ chuông và lặp lại định kỳ theo Dương lịch hoặc Âm lịch (Rằm/Mùng 1).
    </div>
    <div class="card">
      <strong>3. 📝 Sổ Ghi Chú & Nhật Ký Nhanh</strong><br/>
      Lưu nhanh biên bản họp, số liệu, ý tưởng… có nút <strong>📌 Ghim lên đầu</strong>, tìm kiếm tức thì và bấm <strong>➡️</strong> để chuyển thẳng ghi chú thành công việc có hạn chót.
    </div>
    <div class="card">
      <strong>4. 📅 Lịch Kế Hoạch & 40+ Ngày Lễ</strong><br/>
      Xem lịch theo Tháng / Tuần / Ngày hiển thị song song Dương lịch & Âm lịch, đánh dấu Mùng 1, Rằm, toàn bộ Lễ Tết Âm-Dương lịch và Sinh nhật bạn thân/gia đình (tự quy đổi ngày Âm ra Dương lịch mỗi năm).
    </div>
    <div class="card">
      <strong>5. 💬 Trò Chuyện Trợ Lý AI Tự Nhiên</strong><br/>
      Hỏi đáp tự nhiên như người thật: <em>"Hôm nay có việc gì?", "Nhắc tôi 15h ngày mai gọi đối tác", "Xong 1", "Tử vi & sao hạn năm nay", "Xem ngày 15/12/2026", "Văn khấn Mùng 1 / Thần Tài"</em>.
    </div>
    <div class="card">
      <strong>6. 🛡️ Auto-Backup 14 Bản & Xuất Lịch</strong><br/>
      Máy chủ tự động lưu dự phòng mỗi ngày (giữ 14 bản). Vào <code>📱 Đồng bộ Điện thoại</code> để tạo bản sao lưu ngay hoặc khôi phục lại 1 chạm.
    </div>
  </div>

  <h2>PHẦN 4: KẾT NỐI ZALO BOT TỰ ĐỘNG NHẮC VIỆC (MIỄN PHÍ 100%)</h2>
  <div class="gold">
    <ol>
      <li>Mở Zalo trên điện thoại → Tìm Mini App <strong>"Zalo Bot Creator"</strong> (hoặc vào <a href="https://bot.zapps.me" target="_blank">https://bot.zapps.me</a>) → Bấm <strong>Tạo Bot mới</strong> và chép <strong>Bot Token</strong>.</li>
      <li>Mở khung chat với con Bot vừa tạo trên Zalo và nhắn <strong>"Xin chào"</strong>.</li>
      <li>Vào ứng dụng bấm nút xanh <strong>💬 Kết nối Zalo</strong> → Dán <strong>Bot Token</strong> → Bấm <strong>🔍 Tự động lấy Chat ID</strong> → Bấm <strong>💾 Lưu Cấu Hình Zalo</strong>.</li>
      <li><em>Tùy chọn nâng cao:</em> Dán thêm <strong>Gemini API Key</strong> miễn phí (lấy tại <a href="https://aistudio.google.com" target="_blank">aistudio.google.com</a>) để Bot đàm đạo AI tự do sâu rộng hơn nữa!</li>
    </ol>
  </div>

  <h2>PHẦN 5: CHẠY ONLINE 24/7 KHÔNG CẦN BẬT MÁY TÍNH (DÙNG 4G/5G MỌI NƠI)</h2>
  <p>Xem chi tiết 3 bước triển khai miễn phí lên Render.com / Koyeb.com trong file <code>HUONG_DAN_CHAY_ONLINE_24_7_KHONG_CAN_MAY_TINH.md</code> đi kèm trong thư mục này.</p>
</div>
</body>
</html>
"""


def main():
    root_folder = "TroLyCongViec_TamLinh/"
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(root_folder + "DOC_TRUOC_KHI_DUNG.txt", README_TXT.encode("utf-8"))
        zf.writestr(root_folder + "HUONG_DAN_CAI_DAT_VA_SU_DUNG.html", GUIDE_HTML.encode("utf-8"))
        zf.writestr(root_folder + "KHOI_DONG_UNG_DUNG.bat", SMART_BAT.encode("utf-8"))
        for rel in INCLUDE_FILES:
            full_p = os.path.join(SRC_DIR, rel)
            with open(full_p, "r", encoding="utf-8") as f:
                content = f.read()
            for old, new in REPLACEMENTS:
                content = content.replace(old, new)
            arcname = root_folder + rel.replace("\\", "/")
            zf.writestr(arcname, content.encode("utf-8"))

    forbidden_secrets = ["2605308889876866727", "QiJjcmwfyx", "NGUYỄN QUỐC TÚ", "sang cát bà độ", "Sinh nhật vợ"]
    leaks = []
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        names = zf.namelist()
        for n in names:
            if "data/" in n or n.endswith("database.json"):
                leaks.append((n, "personal_data_file"))
            txt = zf.read(n).decode("utf-8", errors="ignore")
            for kw in forbidden_secrets:
                if kw in txt:
                    leaks.append((n, kw))

    size_kb = round(os.path.getsize(ZIP_PATH) / 1024, 1)
    print("ZIP_CREATED:", ZIP_PATH)
    print("SIZE_KB:", size_kb)
    print("FILE_COUNT:", len(names))
    print("LEAK_CHECK:", "PASS (0 leaks)" if not leaks else f"FAIL: {leaks}")


if __name__ == "__main__":
    main()
