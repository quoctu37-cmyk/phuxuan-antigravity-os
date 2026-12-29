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
            print("No TikTok tab found.")
            return
            
        print("Navigating to Upload page...")
        page.goto("https://www.tiktok.com/tiktokstudio/upload?lang=vi-VN")
        time.sleep(5)
        
        avatar = page.locator("img.ecpyekx0, img[src*='tos-alisg-avt']").first
        if avatar.count() > 0:
            print("[+] Tìm thấy avatar, đang click để mở menu...")
            avatar.click()
            time.sleep(3)
            
            # Đọc các text trong menu hiển thị
            menu_text = page.locator("body").first.text_content()
            print("\n--- NỘI DUNG MENU ĐÃ MỞ ---")
            lines = [line.strip() for line in menu_text.split("\n") if line.strip()]
            for line in lines:
                if "@" in line or "bachkhao" in line.lower() or "bách khoa" in line.lower() or "đăng xuất" in line.lower():
                    print("Dòng khớp:", line)
        else:
            print("Không tìm thấy phần tử avatar.")

if __name__ == "__main__":
    run()
