from playwright.sync_api import sync_playwright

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
            
        print("--- VISIBLE BUTTONS ---")
        buttons = page.locator("button").all()
        for i, btn in enumerate(buttons):
            try:
                if btn.is_visible(timeout=500):
                    text = btn.text_content()
                    cls = btn.get_attribute("class")
                    print(f"[{i}] Text: '{text}', Class: '{cls}'")
            except:
                pass
                
        print("--- DETECTED MODALS ---")
        selectors = [
            ".TUXModal-overlay",
            "div[role='dialog']",
            "[class*='modal']",
            "[class*='Modal']",
            "[class*='overlay']",
            "[class*='Overlay']"
        ]
        for sel in selectors:
            loc = page.locator(sel)
            count = loc.count()
            print(f"Selector '{sel}': {count} elements found.")
            if count > 0:
                try:
                    print(f"  Visible: {loc.first.is_visible(timeout=500)}")
                except Exception as e:
                    print(f"  Error checking visibility: {e}")

if __name__ == "__main__":
    run()
