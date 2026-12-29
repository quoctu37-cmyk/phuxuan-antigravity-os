import sys
import io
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
            
        print("--- SEARCHING FOR POST/PUBLISH BUTTONS ---")
        buttons = page.locator("button").all()
        for i, btn in enumerate(buttons):
            try:
                text = btn.text_content().strip()
                is_vis = btn.is_visible(timeout=500)
                print(f"Button [{i}] - Text: '{text}', Visible: {is_vis}")
                if "đăng" in text.lower() or "post" in text.lower() or "chia sẻ" in text.lower() or "publish" in text.lower():
                    print(f"  -> MATCH: '{text}'")
            except Exception as e:
                pass

if __name__ == "__main__":
    run()
