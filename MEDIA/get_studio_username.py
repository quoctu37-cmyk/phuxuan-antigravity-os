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
            
        print("Navigating to TikTok Studio Upload page...")
        page.goto("https://www.tiktok.com/tiktokstudio/upload?lang=vi-VN")
        time.sleep(5)
        
        # Lấy HTML của phần avatar góc trên bên phải để xem tên tài khoản
        # Trong TikTok Studio, avatar thường có cấu trúc đặc biệt hoặc nằm trong thẻ div/header
        print("Đang quét thông tin tài khoản đang đăng nhập...")
        
        # Thử tìm các liên kết chứa tên tài khoản
        html_content = page.content()
        
        # Tìm các chuỗi dạng "@username" hoặc tìm các nút/avatar liên quan đến profile
        # Trích xuất các liên kết có chứa @
        links = page.locator("a").all()
        names = []
        for lnk in links:
            try:
                href = lnk.get_attribute("href")
                if href and "@" in href:
                    names.append(href)
            except:
                pass
                
        print("Các liên kết tài khoản tìm thấy:", names)
        
        # Thử lấy text content của các thẻ liên quan đến user profile
        try:
            profile_text = page.locator("header, [class*='header'], [class*='profile'], [class*='avatar'], [class*='User']").first.text_content()
            print("Thông tin Header/Avatar:", profile_text.strip()[:200])
        except Exception as e:
            print("Không đọc được text profile:", e)

if __name__ == "__main__":
    run()
