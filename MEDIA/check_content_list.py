import sys
import io
import time
from playwright.sync_api import sync_playwright

if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

def run():
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://localhost:9222")
        context = browser.contexts[0]
        page = None
        for p_tab in context.pages:
            if "tiktok.com" in p_tab.url:
                page = p_tab
                break
        if not page:
            print("[LỖI] Không tìm thấy tab TikTok.")
            return

        print("Đang chuyển hướng tới trang Quản lý bài đăng (TikTok Studio Content)...")
        page.goto("https://www.tiktok.com/tiktokstudio/content", wait_until="domcontentloaded")
        time.sleep(5)

        # In tiêu đề trang
        print(f"Tiêu đề hiện tại: '{page.title()}'")
        print(f"URL hiện tại: '{page.url}'")

        print("\n--- DANH SÁCH BÀI ĐĂNG GẦN ĐÂY ---")
        
        # Tìm các dòng mô tả video
        texts = page.locator("body").first.text_content()
        
        # Kiểm tra xem có chứa từ khóa của video dance chúng ta vừa đăng không
        search_keyword = "Học nhảy"
        if search_keyword in texts:
            print(f"[✔] PHÁT HIỆN bài đăng chứa từ khóa '{search_keyword}' trên trang quản lý!")
            # Trích xuất đoạn chứa từ khóa để xem cụ thể
            idx = texts.find(search_keyword)
            start_idx = max(0, idx - 50)
            end_idx = min(len(texts), idx + 200)
            print(f"Chi tiết hiển thị xung quanh bài đăng:\n...\n{texts[start_idx:end_idx]}\n...")
        else:
            print("[!] Không tìm thấy từ khóa 'Học nhảy' trên trang quản lý.")
            # In ra 500 ký tự đầu của trang để xem trang đang hiển thị gì
            print("Nội dung đầu trang:")
            print(texts[:1000].strip())

if __name__ == "__main__":
    run()
