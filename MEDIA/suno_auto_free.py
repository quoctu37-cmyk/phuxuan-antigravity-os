import time
import os
from playwright.sync_api import sync_playwright

# Thông số đầu vào (bạn có thể thay đổi sau này)
LYRICS = """(Verse 1)
Bước chân trên đường dài
Lòng mang bao khát khao
(Chorus)
Vì ngày mai luôn tươi sáng
Đừng dừng lại nhé bạn ơi!"""
STYLE = "pop ballad, uplifting, male vocal"
TITLE = "Bài Hát Tương Lai"

# Thư mục lưu Profile để tránh phải đăng nhập lại nhiều lần
USER_DATA_DIR = os.path.join(os.getcwd(), "suno_profile")

def run():
    with sync_playwright() as p:
        print(f"[*] Mở trình duyệt Chrome. Dữ liệu (Cookies) được lưu tại: {USER_DATA_DIR}")
        
        # Mở Chrome có giao diện (headless=False) và tải Profile
        browser = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            channel="msedge",
            headless=False,
            viewport={"width": 1280, "height": 720}
        )
        
        page = browser.new_page()
        print("[*] Truy cập https://suno.com/create...")
        page.goto("https://suno.com/create")
        
        # Yêu cầu người dùng tự đăng nhập lần đầu tiên
        print("\n" + "="*50)
        print("⚠️ HƯỚNG DẪN DÀNH CHO BẠN:")
        print("1. Hãy nhìn vào cửa sổ trình duyệt Chrome vừa mở lên.")
        print("2. Nếu trang web chưa đăng nhập, hãy bấm vào 'Sign in' và đăng nhập bằng tài khoản Google/Discord của bạn.")
        print("3. SAU KHI BẠN ĐÃ ĐĂNG NHẬP THÀNH CÔNG, hãy quay lại cửa sổ Terminal này và bấm phím ENTER để Tool tiếp tục chạy.")
        print("="*50 + "\n")
        
        input("👉 Nhấn ENTER khi bạn đã đăng nhập xong trên trình duyệt: ")
        
        # Bắt đầu tự động hóa
        print("[*] Đang tiến hành tự động điền thông tin bài hát...")
        try:
            # 1. Bật chế độ Custom (Tùy chỉnh lời)
            # Nút Custom thường là một công tắc (switch) hoặc tab.
            # Dựa vào cấu trúc hiện tại của Suno, chúng ta sẽ tìm element có chứa chữ "Custom" hoặc label switch.
            # Dùng role "switch" hoặc tìm text "Custom"
            custom_switch = page.get_by_text("Custom", exact=True).first
            if custom_switch.is_visible():
                custom_switch.click()
                time.sleep(1)
                
            # 2. Điền Lời bài hát (Lyrics)
            print("[*] Nhập lời bài hát...")
            # Placeholder thường là "Enter your own lyrics"
            lyrics_box = page.locator("textarea[placeholder*='lyrics' i]").first
            lyrics_box.fill(LYRICS)
            
            # 3. Điền Thể loại (Style of Music)
            print("[*] Nhập thể loại nhạc...")
            style_box = page.locator("input[placeholder*='style' i], textarea[placeholder*='style' i]").first
            style_box.fill(STYLE)
            
            # 4. Điền Tiêu đề (Title)
            print("[*] Nhập tiêu đề...")
            title_box = page.locator("input[placeholder*='title' i]").first
            title_box.fill(TITLE)
            
            # 5. Bấm nút Create
            print("[*] Bấm nút Create...")
            create_button = page.get_by_role("button", name="Create").first
            create_button.click()
            
            print("✅ Đã ra lệnh cho Suno tạo bài hát thành công!")
            print("Bài hát của bạn đang được tạo ở phía bên phải màn hình.")
            print("Vui lòng đợi bài hát hoàn thành trên trình duyệt. Trình duyệt sẽ tự đóng sau 60 giây...")
            
            time.sleep(60)
            
        except Exception as e:
            print(f"❌ Có lỗi xảy ra trong quá trình tự động hóa: {e}")
            print("Có thể giao diện Suno đã thay đổi. Vui lòng giữ nguyên trình duyệt để kiểm tra.")
            input("Nhấn ENTER để đóng trình duyệt...")
            
        finally:
            browser.close()

if __name__ == "__main__":
    run()
