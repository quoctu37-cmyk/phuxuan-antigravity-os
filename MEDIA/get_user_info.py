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
            
        print("Navigating to TikTok home page to read user info...")
        page.goto("https://www.tiktok.com/")
        time.sleep(5)
        
        print(f"Current URL: {page.url}")
        
        # Lấy tất cả thẻ chứa @ để tìm tên đăng nhập của bạn
        links = page.locator("a").all()
        user_names = []
        for lnk in links:
            try:
                href = lnk.get_attribute("href")
                if href and "/@" in href:
                    user_name = href.split("/@")[1].split("?")[0]
                    if user_name not in user_names:
                        user_names.append(user_name)
            except:
                pass
        print("Tài khoản phát hiện trên trang:", user_names)

if __name__ == "__main__":
    run()
