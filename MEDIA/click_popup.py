from playwright.sync_api import sync_playwright
import sys

def click_button():
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://localhost:9222")
        context = browser.contexts[0]
        page = None
        for p_tab in context.pages:
            if "tiktok.com" in p_tab.url:
                page = p_tab
                break
        if page:
            # Click "Bật" button to dismiss the modal
            # We search for button with text "Bật" or "Enable"
            for text in ["Bật", "Enable", "Hủy", "Cancel"]:
                btn = page.locator(f"button:has-text('{text}')").first
                if btn.is_visible():
                    print(f"Clicking button: {text}")
                    btn.click()
                    return True
            print("No button found or visible.")
            return False
        else:
            print("TikTok tab not found.")
            return False

if __name__ == "__main__":
    click_button()
