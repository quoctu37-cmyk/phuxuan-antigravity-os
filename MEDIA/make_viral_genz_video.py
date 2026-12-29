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

# Set console encoding to UTF-8 and make it unbuffered
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

# Configuration
VOICE = "vi-VN-HoaiMyNeural"  # Đổi sang giọng nữ miền Nam Hoài Mỹ cực kỳ thân thiện và năng động hợp với giới trẻ
SESSION_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".tiktok_session")
VIDEO_OUTPUT = "viral_genz_ai.mp4"
AUTO_POST = True  # Thiết lập đăng tự động

# Image paths generated for the Gen Z AI trend
IMG1_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\expectation_genz_ai_1780846015006.png"
IMG2_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\reality_genz_ai_1780846035491.png"
IMG3_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\solution_genz_ai_1780846056978.png"

TEXTS = [
    "Kỳ vọng của Gen Z khi dùng AI gánh việc: Vừa nằm võng bãi biển vừa uống nước dừa, việc cứ để AI tự động chạy từ A đến Z nhàn tênh!",
    "Thực tế: Thức tới ba giờ sáng gõ prompt muốn rụng tay, cãi nhau với chatbot để sửa lỗi, kết quả màn hình vẫn đỏ lòm đầy lỗi!",
    "Đừng lo! Dùng ngay trợ lý Antigravity AI để tự động hóa công việc và đăng bài TikTok 1-click. Xem hướng dẫn ở bio để thử ngay nhé!"
]

async def generate_voiceover():
    """Generates the TTS mp3 files using edge-tts with gTTS fallback."""
    print("--- 1. BẮT ĐẦU TẠO GIỌNG NÓI AI (GIỌNG NỮ HOÀI MỸ) ---")
    for i, text in enumerate(TEXTS):
        audio_file = f"temp_audio_genz_{i}.mp3"
        print(f"Đang sinh giọng đọc AI cho đoạn {i+1}...")
        try:
            communicate = edge_tts.Communicate(text, VOICE)
            await communicate.save(audio_file)
            print(f"[✔] Đã lưu {audio_file} (edge-tts)")
        except Exception as e:
            print(f"[!] Lỗi edge-tts: {e}. Tiến hành dùng gTTS làm phương án dự phòng...")
            from gtts import gTTS
            tts = gTTS(text, lang='vi')
            tts.save(audio_file)
            print(f"[✔] Đã lưu {audio_file} (gTTS dự phòng)")

def assemble_video():
    """Combines images and TTS audios into a 9:16 vertical video."""
    print("\n--- 2. BẮT ĐẦU DỰNG VIDEO 9:16 HỢP XU HƯỚNG ---")
    if not (os.path.exists(IMG1_PATH) and os.path.exists(IMG2_PATH) and os.path.exists(IMG3_PATH)):
        print("[LỖI] Không tìm thấy hình ảnh minh họa Gen Z AI trong thư mục!")
        return False

    try:
        # Load clips
        clip1 = ImageClip(IMG1_PATH)
        clip2 = ImageClip(IMG2_PATH)
        clip3 = ImageClip(IMG3_PATH)
        
        # Load audios
        audio1 = AudioFileClip("temp_audio_genz_0.mp3")
        audio2 = AudioFileClip("temp_audio_genz_1.mp3")
        audio3 = AudioFileClip("temp_audio_genz_2.mp3")
        
        # Set durations
        clip1 = clip1.set_duration(audio1.duration).set_audio(audio1)
        clip2 = clip2.set_duration(audio2.duration).set_audio(audio2)
        clip3 = clip3.set_duration(audio3.duration).set_audio(audio3)
        
        print("Đang ghép nối các phân cảnh video...")
        final_clip = concatenate_videoclips([clip1, clip2, clip3], method="compose")
        
        # Resize to standard TikTok vertical resolution (1080 x 1920)
        print("Đang căn chỉnh tỷ lệ khung hình dọc 9:16 (1080x1920)...")
        final_clip = final_clip.resize(height=1920)
        w = final_clip.w
        if w % 2 != 0: 
            w -= 1
        final_clip = final_clip.crop(x1=w/2-540, y1=0, x2=w/2+540, y2=1920)
        
        # Write output file
        print(f"Đang xuất tệp video viral: {VIDEO_OUTPUT}...")
        final_clip.write_videofile(
            VIDEO_OUTPUT, 
            fps=24, 
            codec="libx264", 
            audio_codec="aac", 
            temp_audiofile='temp-audio-genz.m4a', 
            remove_temp=True
        )
        print(f"[✔] Dựng video thành công! Tệp tin: {os.path.abspath(VIDEO_OUTPUT)}")
        
        # Clean up temp audios
        for i in range(3):
            try:
                os.remove(f"temp_audio_genz_{i}.mp3")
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
        context = p.chromium.launch_persistent_context(
            user_data_dir=SESSION_DIR,
            channel="chrome",
            headless=False,
            viewport={'width': 1280, 'height': 800},
            args=[
                "--disable-blink-features=AutomationControlled", # Ẩn cờ tự động để tránh TikTok phát hiện bot và chặn 403
                "--disable-infobars",
                "--no-sandbox"
            ]
        )
        
        # Nạp cookies từ tệp tin lưu trữ
        storage_state_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiktok_storage_state.json")
        if os.path.exists(storage_state_path):
            print(f"[+] Nạp cookies từ: {storage_state_path}...")
            import json
            try:
                with open(storage_state_path, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                cookies = state.get("cookies", [])
                context.add_cookies(cookies)
                print(f"[✔] Đã nạp thành công {len(cookies)} cookies vào trình duyệt ảo!")
            except Exception as e:
                print(f"[!] Lỗi khi nạp cookies: {e}")
        
        page = context.new_page()
        page.goto("https://www.tiktok.com/creator-center/upload?lang=vi-VN", wait_until="domcontentloaded")
        
        print("Đang kiểm tra trạng thái đăng nhập...")
        time.sleep(5)
        
        # Detect if we need login
        if "login" in page.url or page.locator("text=Đăng nhập").is_visible() or not page.locator("input[type='file']").is_visible(timeout=5000):
            print("\n[!] PHÁT HIỆN CHƯA ĐĂNG NHẬP HOẶC PHIÊN LÀM VIỆC HẾT HẠN!")
            print("👉 VUI LÒNG ĐĂNG NHẬP TÀI KHOẢN TIKTOK CỦA BẠN TRÊN CỬA SỔ TRÌNH DUYỆT ĐANG MỞ...")
            
            # Loop until the file input of the upload page becomes visible (meaning login completed)
            while True:
                try:
                    if "creator-center/upload" not in page.url:
                        page.goto("https://www.tiktok.com/creator-center/upload?lang=vi-VN", wait_until="domcontentloaded")
                        time.sleep(3)
                    if page.locator("input[type='file']").is_visible(timeout=2000):
                        print("[✔] Đã đăng nhập thành công! Tiếp tục quy trình tự động...")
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
        caption_editor = page.locator("div[role='textbox'], div[contenteditable='true'], .public-DraftEditor-content").first
        caption_editor.wait_for(state="visible", timeout=30000)
        
        # Clear existing text and fill caption
        caption_editor.click()
        page.keyboard.down("Control")
        page.keyboard.press("a")
        page.keyboard.up("Control")
        page.keyboard.press("Backspace")
        
        # Fill new caption
        caption_editor.fill(caption)
        print(f"[+] Đã ghi Caption thành công: '{caption}'")
        
        # Find Post/Đăng button
        post_btn = page.locator("button:has-text('Đăng'), button:has-text('Post')").first
        post_btn.wait_for(state="visible", timeout=60000)
        
        # Wait for upload to finish
        print("Đang đợi video tải lên hoàn tất...")
        time.sleep(10)
        
        if AUTO_POST:
            print("Đang đăng bài tự động sau 10 giây (AUTO_POST = True)...")
            time.sleep(10)
            print("Đang click nút Đăng...")
            post_btn.click()
            print("[✔] Đã nhấn nút Đăng bài! Đang chờ xác nhận...")
            time.sleep(15)
            print("[✔] QUY TRÌNH TỰ ĐỘNG ĐĂNG BÀI HOÀN TẤT THÀNH CÔNG!")
        else:
            print("[+] Chế độ AUTO_POST tắt. Vui lòng tự click nút Đăng trên trình duyệt...")
            print("Trình duyệt tự đóng sau 60 giây.")
            time.sleep(60)
            
        context.close()

if __name__ == "__main__":
    print("=========================================================")
    print("  HỆ THỐNG TẠO VIDEO VIRAL GEN Z & ĐĂNG BÀI LÊN TIKTOK   ")
    print("=========================================================")
    
    caption_text = "Khi Gen Z dùng AI để giải quyết công việc và cái kết cười ra nước mắt! 😂 #genzlife #giaitri #funny #congnghe #antigravity #xaykenh"
    
    if os.path.exists(VIDEO_OUTPUT):
        print(f"[✔] Đã tìm thấy tệp video có sẵn: {VIDEO_OUTPUT}. Tiến hành đăng bài ngay...")
        publish_to_tiktok(VIDEO_OUTPUT, caption_text)
    else:
        # Run async TTS generator
        asyncio.run(generate_voiceover())
        
        # Run video assembler
        video_ok = assemble_video()
        
        if video_ok:
            publish_to_tiktok(VIDEO_OUTPUT, caption_text)
        else:
            print("[LỖI] Dựng video thất bại.")
