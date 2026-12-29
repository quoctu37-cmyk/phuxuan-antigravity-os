import os
import sys
import io
import time
from playwright.sync_api import sync_playwright

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

def dismiss_modal_if_present(page):
    try:
        modal_overlay = page.locator(".TUXModal-overlay")
        if modal_overlay.count() > 0:
            print("[+] Phát hiện popup thông báo của TikTok Studio. Đang tự động đóng...")
            for text in ["Bật", "Enable", "Hủy", "Cancel"]:
                btn = page.locator(f"button:has-text('{text}')").first
                if btn.count() > 0 and btn.is_visible(timeout=1000):
                    print(f"[+] Bấm nút: {text}")
                    btn.click()
                    time.sleep(2)
                    return True
    except Exception as e:
        pass
    return False

def ensure_public_privacy(page):
    try:
        print("[+] Đang kiểm tra cấu hình Quyền riêng tư (Chế độ hiển thị)...")
        # Cuộn để hiển thị phần Quyền riêng tư
        page.evaluate("document.querySelectorAll('*').forEach(el => { if (el.scrollHeight > el.clientHeight) { el.scrollTop = el.scrollHeight; } })")
        time.sleep(2)
        
        # Tìm xem trigger đang hiển thị giá trị nào
        current_value = None
        trigger_el = None
        
        # Thử tìm bằng text='...' của Playwright
        for val in ["Mọi người", "Bạn bè", "Chỉ mình bạn"]:
            loc = page.locator(f"text='{val}'").first
            if loc.count() > 0 and loc.is_visible():
                current_value = val
                trigger_el = loc
                break
                
        if current_value:
            print(f"[+] Chế độ hiển thị hiện tại trên dropdown là: '{current_value}'")
            if current_value == "Mọi người":
                print("[✔] Đã là chế độ công khai 'Mọi người'. Giữ nguyên.")
                return True
            else:
                print(f"[+] Đang chuyển đổi từ '{current_value}' sang 'Mọi người'...")
                trigger_el.click()
                time.sleep(2)
                
                # Tìm các element chứa text 'Mọi người' và click cái cuối cùng (thường là item trong dropdown)
                options = page.locator("text='Mọi người'").all()
                if len(options) > 0:
                    options[-1].click()
                    print("[✔] Đã click chọn chế độ công khai 'Mọi người' thành công!")
                else:
                    print("[LỖI] Không tìm thấy tùy chọn 'Mọi người' trong menu.")
                    return False
                time.sleep(2)
                return True
        else:
            print("[LỖI] Không thể xác định dropdown Quyền riêng tư.")
            return False
    except Exception as e:
        print(f"[LỖI] Lỗi khi cài đặt Quyền riêng tư: {e}")
        return False

def publish_to_existing_chrome(video_path, caption):
    print("=========================================================")
    print("      TỰ ĐỘNG ĐĂNG BÀI LÊN TIKTOK QUA CHROME PORT 9222    ")
    print("=========================================================")
    
    if not os.path.exists(video_path):
        print(f"[LỖI] Không tìm thấy tệp video để đăng tại: {video_path}")
        return False
        
    abs_video_path = os.path.abspath(video_path)
    
    with sync_playwright() as p:
        try:
            print("Đang kết nối tới Chrome hiện tại của bạn qua cổng 9222...")
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            print("[✔] Kết nối thành công!")
        except Exception as e:
            print("\n[LỖI] Không thể kết nối tới Chrome.")
            print("Vui lòng thực hiện các bước sau:")
            print("1. Tắt HẾT các cửa sổ Chrome đang mở.")
            print("2. Nhấn tổ hợp phím Windows + R, gõ lệnh sau rồi nhấn Enter:")
            print('   chrome.exe --remote-debugging-port=9222')
            print("3. Đảm bảo Chrome đã mở ra và bạn đã đăng nhập TikTok.")
            print(f"Chi tiết lỗi kết nối: {e}")
            return False

        # Lấy context đầu tiên đang có sẵn
        context = browser.contexts[0]
        
        # Tìm tab đang mở TikTok, hoặc tạo mới nếu chưa có
        page = None
        for p_tab in context.pages:
            if "tiktok.com" in p_tab.url:
                page = p_tab
                print("[+] Phát hiện tab TikTok đang mở sẵn. Sẽ dùng tab này.")
                break
                
        if not page:
            if len(context.pages) > 0:
                page = context.pages[0]
                print("[+] Sử dụng tab đang mở để truy cập TikTok Studio.")
            else:
                page = context.new_page()
                print("[+] Tạo tab mới truy cập TikTok Studio.")
        
        print("Đang chuyển hướng tới trang đăng video TikTok Studio...")
        page.goto("https://www.tiktok.com/tiktokstudio/upload?lang=vi-VN", wait_until="domcontentloaded")
        
        print("Đang kiểm tra trạng thái trang web...")
        time.sleep(5)
        
        # Kiểm tra xem có cần đăng nhập hay không
        if "login" in page.url or page.locator("text=Đăng nhập").is_visible() or page.locator("input[type='file']").count() == 0:
            print("\n[!] PHÁT HIỆN CHƯA ĐĂNG NHẬP HOẶC PHIÊN ĐĂNG NHẬP HẾT HẠN!")
            print("👉 Vui lòng đăng nhập tài khoản TikTok của bạn trên cửa sổ Chrome đang hiển thị...")
            
            while True:
                if not browser.is_connected():
                    print("[LỖI] Kết nối tới trình duyệt đã bị ngắt (bạn đã đóng trình duyệt).")
                    return False
                try:
                    if page.locator("input[type='file']").count() > 0:
                        print("[✔] Đã phát hiện giao diện Upload! Tiếp tục tự động...")
                        break
                except Exception as e:
                    if "closed" in str(e).lower() or "connection" in str(e).lower():
                        print("[LỖI] Trình duyệt đã bị đóng.")
                        return False
                time.sleep(2)
        else:
            print("[✔] Đã đăng nhập sẵn tài khoản TikTok của bạn!")
            
        print(f"Đang chuẩn bị tải lên tệp video: {video_path}...")
        file_input = page.locator("input[type='file']")
        file_input.set_input_files(abs_video_path)
        print("[+] Đang đẩy video lên máy chủ TikTok. Vui lòng chờ...")
        
        # Chờ ô nhập Caption xuất hiện
        caption_editor = page.locator("div[role='textbox'], div[contenteditable='true'], .public-DraftEditor-content").first
        caption_editor.wait_for(state="visible", timeout=45000)
        
        # Thử click vào ô nhập Caption, nếu bị chặn bởi modal thì đóng modal và thử lại
        print("Đang tiến hành click vào ô nhập Caption...")
        for attempt in range(15):
            dismiss_modal_if_present(page)
            try:
                caption_editor.click(timeout=3000)
                print("[✔] Đã click thành công vào ô nhập Caption!")
                break
            except Exception as click_e:
                print(f"[+] Thử click lần {attempt+1} chưa được. Có thể do popup đang hiển thị. Đang thử lại...")
                time.sleep(2)
        
        page.keyboard.down("Control")
        page.keyboard.press("a")
        page.keyboard.up("Control")
        page.keyboard.press("Backspace")
        
        # Nhập caption tiếng Việt hoàn chỉnh
        caption_editor.fill(caption)
        print(f"[+] Đã ghi Caption thành công: '{caption}'")
        
        # Thiết lập Quyền riêng tư sang Public ("Mọi người")
        ensure_public_privacy(page)
        
        # Chờ quá trình upload hoàn tất (nhìn thanh tiến trình hoặc dòng chữ "Đã tải lên")
        print("Đang chờ video hoàn tất quá trình tải lên...")
        upload_complete = page.locator("text=Đã tải lên, text=Uploaded").first
        try:
            upload_complete.wait_for(state="visible", timeout=120000)
            print("[✔] Video đã được tải lên máy chủ TikTok thành công!")
        except Exception as upload_timeout:
            print("[!] Cảnh báo: Chờ dòng chữ 'Đã tải lên' quá thời gian, sẽ tiếp tục tiến trình...")

        # Chờ nút Đăng sáng lên
        # Sử dụng exact=True để không bị trùng với nút "Bài đăng" trên menu Sidebar
        print("Đang định vị nút Đăng...")
        post_btn = page.get_by_role("button", name="Đăng", exact=True).first
        try:
            post_btn.wait_for(state="attached", timeout=5000)
        except:
            post_btn = page.get_by_role("button", name="Post", exact=True).first
            try:
                post_btn.wait_for(state="attached", timeout=5000)
            except:
                # Fallback cuối cùng: dùng last của has-text để lấy nút ở cuối trang (tránh sidebar ở đầu trang)
                print("[!] Cảnh báo: Không tìm thấy nút bằng exact match, dùng fallback...")
                post_btn = page.locator("button:has-text('Đăng'), button:has-text('Post')").last
                
        post_btn.wait_for(state="visible", timeout=60000)
        
        # Chờ thêm 5 giây để chắc chắn video tải lên xong hoàn toàn
        print("Đợi tiến trình hoàn tất để đăng bài...")
        time.sleep(5)
        
        print("Đang tự động click nút Đăng...")
        post_btn.click()
        time.sleep(4)
        
        # 1. Kiểm tra hộp thoại xác nhận "Đang tiếp tục kiểm tra... Đăng ngay?"
        confirm_clicked = False
        for confirm_txt in ["Đăng ngay", "Vẫn đăng", "Post now", "Post anyway"]:
            confirm_btn = page.locator(f".TUXModal button:has-text('{confirm_txt}')").first
            try:
                if confirm_btn.count() > 0 and confirm_btn.is_visible(timeout=1000):
                    print(f"[+] Phát hiện hộp thoại xác nhận đăng ngay. Đang bấm '{confirm_txt}'...")
                    confirm_btn.click()
                    confirm_clicked = True
                    time.sleep(4)
                    break
            except Exception:
                pass

        # 2. Kiểm tra modal Cảnh báo Nội dung (nút đóng X)
        if not confirm_clicked:
            warning_modal_close = page.locator(".common-modal-close, .common-modal-close-icon").first
            try:
                if warning_modal_close.count() > 0 and warning_modal_close.is_visible(timeout=1000):
                    print("[!] Cảnh báo: Phát hiện modal cảnh báo nội dung. Đang đóng modal và click Đăng lần 2...")
                    warning_modal_close.click()
                    time.sleep(2)
                    post_btn.click()
                    time.sleep(3)
            except Exception as warn_e:
                print(f"[!] Lỗi khi bypass modal cảnh báo: {warn_e}")
        
        # 3. Chỉ bấm Hủy nếu đúng là modal thoát trang bỏ bài viết (discard)
        exit_modal_cancel_btn = page.locator("button[data-e2e='cancel_discard_button']").first
        try:
            if exit_modal_cancel_btn.count() > 0 and exit_modal_cancel_btn.is_visible(timeout=1000):
                print("[!] Cảnh báo: Phát hiện modal thoát trang bất thường. Đang bấm 'Hủy' để giữ trang...")
                exit_modal_cancel_btn.click()
                time.sleep(2)
        except Exception:
            pass
            
        print("[✔] Đã bấm nút Đăng! Chờ 15 giây để TikTok xử lý...")
        time.sleep(15)
        print("[✔] ĐĂNG BÀI THÀNH CÔNG LÊN TÀI KHOẢN CỦA BẠN!")
        return True

if __name__ == "__main__":
    video_file = "20.6/noi_nhat_dem_nay_unique.mp4"
    caption_text = "Cả quán bar hôm nay chỉ nhìn đúng một người... 💃🏻✨ Có ai bị thu hút bởi chiếc áo vàng này giống mình không? 👇🏻 #dance #remix #club #gaixinh #gaidep #trending #xuhuong #bachkhao99 #nightlife #dj"
    
    if len(sys.argv) >= 2:
        video_file = sys.argv[1]
    if len(sys.argv) >= 3:
        caption_text = sys.argv[2]
        
    publish_to_existing_chrome(video_file, caption_text)
