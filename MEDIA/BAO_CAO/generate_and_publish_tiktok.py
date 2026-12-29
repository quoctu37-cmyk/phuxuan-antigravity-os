import os
import sys
import io
import asyncio
import time
import edge_tts
from PIL import Image

# Fix for newer Pillow versions with Moviepy 1.0.3
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
from playwright.sync_api import sync_playwright

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Configuration
VOICE = "vi-VN-NamMinhNeural"  # Giọng nam miền Nam cực kỳ truyền cảm
SESSION_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".tiktok_session")
VIDEO_OUTPUT = "tiktok_viral_output.mp4"

# Default text scripts and images for the video
IMG1_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\expectation_tiktok_1780065125357.png"
IMG2_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\reality_tiktok_1780065150194.png"
IMG3_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\solution_tiktok_1780065168464.png"

TEXTS = [
    "Kỳ vọng khi tập tành xây kênh TikTok: Đăng một video là lên triệu view, nhận hoa hồng mỏi tay, đổi đời giàu sang nhanh chóng!",
    "Nhưng thực tế: Thức tới hai giờ sáng dựng video giật giật, đăng lên được đúng hai lượt xem, mà một lượt lại là nick phụ của mình!",
    "Đừng nản lòng! Hãy sử dụng bộ trợ lý TikTok Growth Suite, kịch bản viral và hashtag SEO có sẵn để tăng tương tác nhanh chóng nhé!"
]

async def generate_voiceover():
    """Generates the TTS mp3 files using edge-tts."""
    print("--- 1. BẮT ĐẦU TẠO GIỌNG NÓI AI ---")
    for i, text in enumerate(TEXTS):
        audio_file = f"temp_audio_{i}.mp3"
        print(f"Đang sinh giọng đọc AI cho đoạn {i+1}...")
        communicate = edge_tts.Communicate(text, VOICE)
        await communicate.save(audio_file)
        print(f"[✔] Đã lưu {audio_file}")

def assemble_video():
    """Combines images and TTS audios into a 9:16 vertical video."""
    print("\n--- 2. BẮT ĐẦU DỰNG VIDEO 9:16 ---")
    if not (os.path.exists(IMG1_PATH) and os.path.exists(IMG2_PATH) and os.path.exists(IMG3_PATH)):
        print("[LỖI] Không tìm thấy hình ảnh minh họa trong thư mục học tập!")
        return False

    try:
        # Load clips
        clip1 = ImageClip(IMG1_PATH)
        clip2 = ImageClip(IMG2_PATH)
        clip3 = ImageClip(IMG3_PATH)
        
        # Load audios
        audio1 = AudioFileClip("temp_audio_0.mp3")
        audio2 = AudioFileClip("temp_audio_1.mp3")
        audio3 = AudioFileClip("temp_audio_2.mp3")
        
        # Set durations
        clip1 = clip1.set_duration(audio1.duration).set_audio(audio1)
        clip2 = clip2.set_duration(audio2.duration).set_audio(audio2)
        clip3 = clip3.set_duration(audio3.duration).set_audio(audio3)
        
        print("Đang nối các đoạn video...")
        final_clip = concatenate_videoclips([clip1, clip2, clip3], method="compose")
        
        # Resize to standard TikTok vertical resolution (1080 x 1920)
        print("Đang căn chỉnh tỷ lệ khung hình dọc 9:16 (1080x1920)...")
        final_clip = final_clip.resize(height=1920)
        w = final_clip.w
        if w % 2 != 0: 
            w -= 1
        final_clip = final_clip.crop(x1=w/2-540, y1=0, x2=w/2+540, y2=1920)
        
        # Write output file
        print(f"Đang xuất tệp video: {VIDEO_OUTPUT}...")
        final_clip.write_videofile(
            VIDEO_OUTPUT, 
            fps=24, 
            codec="libx264", 
            audio_codec="aac", 
            temp_audiofile='temp-audio.m4a', 
            remove_temp=True
        )
        print(f"[✔] Dựng video thành công! Tệp tin: {os.path.abspath(VIDEO_OUTPUT)}")
        
        # Clean up temp audios
        for i in range(3):
            try:
                os.remove(f"temp_audio_{i}.mp3")
            except:
                pass
        return True
    except Exception as e:
        print(f"[LỖI] Quá trình ghép video thất bại: {e}")
        return False

def publish_to_tiktok(video_path, caption):
    """Launches Playwright and uploads the video to TikTok Creator Center."""
    print("\n--- 3. BẮT ĐẦU TỰ ĐỘNG HÓA TRÌNH DUYỆT ĐĂNG TIKTOK ---")
    
    if not os.path.exists(video_path):
        print(f"[LỖI] Không tìm thấy tệp video để đăng tại: {video_path}")
        return
        
    abs_video_path = os.path.abspath(video_path)
    
    with sync_playwright() as p:
        print(f"Khởi động trình duyệt ảo (Lưu session tại: {SESSION_DIR})...")
        # Launch persistent context to save login credentials/cookies
        context = p.chromium.launch_persistent_context(
            user_data_dir=SESSION_DIR,
            headless=False,  # Bắt buộc bằng False để người dùng nhìn thấy và đăng nhập lần đầu
            viewport={'width': 1280, 'height': 800}
        )
        
        page = context.new_page()
        page.goto("https://www.tiktok.com/creator-center/upload?lang=vi-VN", wait_until="domcontentloaded")
        
        print("Đang kiểm tra trạng thái đăng nhập tài...")
        # Check if login is needed. If we are on login screen or see login indicators
        time.sleep(5) # Chờ trang tải và check login
        
        # Detect if we need login (usually if url changes or we see sign-in boxes)
        if "login" in page.url or page.locator("text=Đăng nhập").is_visible() or not page.locator("input[type='file']").is_visible(timeout=5000):
            print("\n[!] PHÁT HIỆN CHƯA ĐĂNG NHẬP HOẶC PHIÊN LÀM VIỆC HẾT HẠN!")
            print("👉 VUI LÒNG ĐĂNG NHẬP TÀI KHOẢN TIKTOK CỦA BẠN TRÊN CỬA SỔ TRÌNH DUYỆT ĐANG MỞ...")
            print("Hệ thống sẽ tự động tạm dừng và đợi cho đến khi bạn đăng nhập thành công và trang Upload hiện ra.")
            
            # Loop until the file input of the upload page becomes visible (meaning login completed)
            while True:
                try:
                    if page.locator("input[type='file']").is_visible(timeout=2000):
                        print("[✔] Đã phát hiện đăng nhập thành công! Tiếp tục quy trình tự động...")
                        break
                except:
                    pass
                time.sleep(2)
        else:
            print("[✔] Đã đăng nhập sẵn từ phiên làm việc trước!")
            
        print("Đang chuẩn bị tải lên tệp video...")
        file_input = page.locator("input[type='file']")
        file_input.set_input_files(abs_video_path)
        print("[+] Đang đẩy tệp video lên máy chủ TikTok...")
        
        # Wait for uploading progress
        print("Đang chờ tải video lên hoàn tất và viết Caption...")
        
        # Try to write caption in the draft/editor text box
        # TikTok uses a draft contenteditable div for captions
        caption_editor = page.locator("div[role='textbox'], div[contenteditable='true'], .public-DraftEditor-content").first
        caption_editor.wait_for(state="visible", timeout=30000)
        
        # Clear existing text and fill caption
        caption_editor.click()
        # Select all and delete to clear any auto-generated text (like filename)
        page.keyboard.down("Control")
        page.keyboard.press("a")
        page.keyboard.up("Control")
        page.keyboard.press("Backspace")
        
        # Fill new caption
        caption_editor.fill(caption)
        print(f"[+] Đã ghi Caption thành công: '{caption}'")
        
        # Find Post/Đăng button. Normally it is a button with text "Đăng" or class containing button
        # On TikTok it's usually "button:has-text('Đăng')" or "button:has-text('Post')"
        post_btn = page.locator("button:has-text('Đăng'), button:has-text('Post')").first
        post_btn.wait_for(state="visible", timeout=60000)
        
        # Wait for the "Đăng" button to be enabled (not disabled) meaning upload is finished
        print("Đang đợi video tải lên hoàn tất (nút Đăng sáng lên)...")
        
        # Playwright automatically waits for button to be enabled when we call click()
        # We add a small delay to make sure everything is stable
        time.sleep(10)
        
        # Ask user before clicking post or do it automatically
        print("\n👉 Video đã được tải lên và viết caption sẵn sàng trên trình duyệt!")
        print("👉 Nhập 'y' vào console để ĐĂNG NGAY LẬP TỨC, hoặc 'n' để lưu bản nháp/tự thao tác tiếp trên màn hình:")
        user_choice = input("Đăng tự động? (y/n): ").strip().lower()
        
        if user_choice == 'y':
            print("Đang click nút Đăng...")
            post_btn.click()
            print("[✔] Đã nhấn nút Đăng bài! Đang chờ xác nhận từ TikTok...")
            time.sleep(8)
            print("[✔] QUY TRÌNH HOÀN TẤT THÀNH CÔNG!")
        else:
            print("[+] Đã bỏ qua nút Đăng tự động. Bạn có thể tự thao tác trên cửa sổ trình duyệt đang mở.")
            input("Nhấn Enter tại đây sau khi bạn đã tự đăng/xử lý xong để đóng trình duyệt...")
            
        context.close()

if __name__ == "__main__":
    print("=========================================================")
    print("  HỆ THỐNG TỰ ĐỘNG DỰNG VIDEO AI & ĐĂNG BÀI LÊN TIKTOK  ")
    print("=========================================================")
    
    # Run async TTS generator
    asyncio.run(generate_voiceover())
    
    # Run video assembler
    video_ok = assemble_video()
    
    if video_ok:
        caption_text = "Thử thách xây kênh TikTok triệu view cùng AI! Cảm ơn bộ công cụ TikTok Growth Suite siêu đỉnh. #tiktokgrowth #xaykenhtiktok #affiliate #antigravity"
        publish_to_tiktok(VIDEO_OUTPUT, caption_text)
    else:
        print("[LỖI] Dựng video thất bại. Vui lòng kiểm tra log lỗi ở trên.")
