import time
from playwright.sync_api import sync_playwright

def run_bot():
    print("[*] Đang kết nối tới trình duyệt TikTok_Auto_Browser (Cổng 9222)...")
    try:
        with sync_playwright() as p:
            # Kết nối vào trình duyệt có sẵn để vượt rào đăng nhập
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.new_page()
            
            print("[*] Đang mở Google VideoFX (AI Test Kitchen)...")
            try:
                page.goto("https://aitestkitchen.withgoogle.com/tools/video-fx", timeout=60000, wait_until="domcontentloaded")
            except Exception:
                print("[*] Tải trang chậm, bỏ qua chờ đợi...")
                pass
                
            print("\n" + "="*50)
            print("⚠️ HƯỚNG DẪN QUAN TRỌNG:")
            print("1. Hãy mở cửa sổ trình duyệt đang chạy lên.")
            print("2. Nếu Google yêu cầu đăng nhập, hoặc bắt bạn vào danh sách chờ (Waitlist), bạn hãy tự thao tác bằng tay.")
            print("3. Bot đang chờ tự động... Ngay khi giao diện gõ chữ xuất hiện, Bot sẽ tự động chạy tiếp!")
            print("="*50 + "\n")
            
            prompt_text = "A hyper-realistic video of a beautiful girl dancing energetically to EDM music, dynamic camera angles, neon lights, cyberpunk style, highly detailed."
            print(f"[*] Đang chờ ô gõ chữ xuất hiện trên màn hình của bạn (tối đa 2 phút)...")
            
            try:
                # Đợi tối đa 120 giây để người dùng đăng nhập
                textarea = page.locator('textarea, [contenteditable="true"], input[type="text"]').first
                textarea.wait_for(state="visible", timeout=120000)
                
                if textarea.is_visible():
                    print(f"[*] Đã thấy ô gõ chữ! Đang tự động nhập lệnh...")
                    textarea.fill(prompt_text)
                    print("[*] Đã gõ lệnh thành công. Đang tìm nút Generate...")
                    time.sleep(2)
                    
                    # Cố gắng tìm nút Tạo video
                    generate_btn = page.locator('button', has_text="Generate").first
                    if not generate_btn.is_visible(timeout=3000):
                        generate_btn = page.locator('button', has_text="Tạo").first 
                        
                    if generate_btn.is_visible():
                        generate_btn.click()
                        print("✅ Đã bấm tạo Video! Vui lòng chờ Google xử lý trên trình duyệt.")
                    else:
                        print("❌ Không tìm thấy nút Generate, giao diện Google quá phức tạp, bạn hãy dùng chuột bấm chữ Generate nhé.")
                else:
                    print("❌ Không tìm thấy ô gõ văn bản, giao diện đã thay đổi, bạn hãy tự copy paste lệnh vào nhé.")
            except Exception as e:
                print(f"❌ Lỗi tự động tìm phần tử web: {e}")
                
            print("\n" + "="*50)
            print("Lệnh tạo video (để bạn tự copy nếu tool trượt):")
            print(prompt_text)
            print("="*50 + "\n")
            
            input("Nhấn ENTER để kết thúc Tool này...")
            
    except Exception as e:
        print(f"❌ Lỗi kết nối trình duyệt: {e}")
        print("💡 Hãy chắc chắn bạn ĐÃ NHẤP ĐÚP vào icon TikTok_Auto_Browser ngoài Desktop để mở nó lên trước khi chạy Tool này.")

if __name__ == "__main__":
    run_bot()
