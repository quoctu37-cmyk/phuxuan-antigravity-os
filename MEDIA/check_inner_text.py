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
            
        print("Navigating to TikTok Studio Content page...")
        page.goto("https://www.tiktok.com/tiktokstudio/content")
        print("Waiting 10 seconds for content to render...")
        time.sleep(10)
        
        print("\n--- VISIBLE TEXT ON THE PAGE ---")
        visible_text = page.evaluate("document.body.innerText")
        print(visible_text)

if __name__ == "__main__":
    run()
