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
            
        print("Listing all images on the page...")
        imgs = page.locator("img").all()
        for i, img in enumerate(imgs):
            try:
                src = img.get_attribute("src")
                cls = img.get_attribute("class")
                alt = img.get_attribute("alt")
                is_vis = img.is_visible(timeout=500)
                print(f"Image [{i}] - Src: {src[:100]}..., Class: {cls}, Alt: {alt}, Visible: {is_vis}")
            except:
                pass

if __name__ == "__main__":
    run()
