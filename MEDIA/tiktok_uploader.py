import time
import os
from playwright.sync_api import sync_playwright

USER_DATA_DIR = os.path.join(os.getcwd(), "suno_profile")
VIDEO_PATH = os.path.join(os.getcwd(), "cyberpunk_day2_video.mp4")
CAPTION = "Bùng nổ năng lượng ngày mới với điệu nhạc này! 🚀🔥 Đừng quên thả tim nếu bạn thích Vibe này nhé 🎧 #cyberpunk #xuhuong #edmtiktok #nhactre #remix"

def run():
    with sync_playwright() as p:
        print(f"[*] Đang kết nối tới trình duyệt TikTok_Auto_Browser của bạn (Cổng 9222)...")
        browser = p.chromium.connect_over_cdp("http://localhost:9222")
        context = browser.contexts[0]
        page = context.new_page()
        print("[*] Đã kết nối thành công! Đang truy cập trang Upload...")
        try:
            page.goto("https://www.tiktok.com/tiktokstudio/upload", timeout=60000)
        except Exception as e:
            print("[*] Mạng chậm, vẫn tiếp tục chờ...")
            
        print(f"[*] Bắt đầu tải video lên: {VIDEO_PATH}")
        try:
            # Tìm thẻ input type="file" để upload
            file_input = page.locator("input[type='file']")
            file_input.set_input_files(VIDEO_PATH, timeout=60000)
            
            print("[*] Đang chờ video tải lên và xử lý (khoảng 15 giây)...")
            time.sleep(15)
            
            # Điền Caption
            print("[*] Đang điền Caption...")
            # TikTok sử dụng Draft.js editor
            editor = page.locator(".public-DraftEditor-content")
            if editor.is_visible():
                editor.click()
                page.keyboard.press("Control+A")
                page.keyboard.press("Backspace")
                page.keyboard.type(CAPTION, delay=50)
                # Dừng lại để người dùng tự chèn nhạc trend và tự bấm Đăng
            print("[*] Đã tải video và điền Caption xong!")
            print("="*50)
            print("⚠️ BƯỚC QUAN TRỌNG ĐỂ LÊN XU HƯỚNG:")
            print("1. Hãy nhìn vào màn hình trình duyệt của bạn.")
            print("2. Bấm vào nút 'Edit video' (Chỉnh sửa video) trên màn hình tải lên.")
            print("3. Chọn mục 'Âm nhạc' (Music) và tìm một bài hát Hot Trend để chèn vào.")
            print("4. Chỉnh âm lượng bài hát trend nhỏ lại (khoảng 10%) để làm nhạc nền, giữ lại âm thanh gốc của video.")
            print("5. Tự tay bấm nút ĐĂNG (POST) nhé!")
            print("="*50)
            
            input("Nhấn ENTER ở đây sau khi bạn ĐÃ ĐĂNG XONG để đóng trình duyệt...")
            
        except Exception as e:
            print(f"❌ Có lỗi xảy ra: {e}")
            input("Nhấn ENTER để đóng trình duyệt...")
        finally:
            browser.close()

if __name__ == "__main__":
    if not os.path.exists(VIDEO_PATH):
        print(f"Lỗi: Không tìm thấy file {VIDEO_PATH}")
    else:
        run()
