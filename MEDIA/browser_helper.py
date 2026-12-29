from playwright.sync_api import sync_playwright

def get_connected_browser(playwright_instance):
    """
    Hàm chuẩn hóa để luôn luôn kết nối tới trình duyệt TikTok_Auto_Browser của người dùng.
    Mọi ứng dụng sau này sẽ import hàm này thay vì tự mở trình duyệt mới.
    """
    print("[*] Đang kết nối tới TikTok_Auto_Browser (Cổng 9222)...")
    try:
        browser = playwright_instance.chromium.connect_over_cdp("http://localhost:9222")
        return browser
    except Exception as e:
        print(f"❌ Không thể kết nối. Vui lòng đảm bảo bạn đã mở TikTok_Auto_Browser ngoài Desktop! Lỗi: {e}")
        raise
