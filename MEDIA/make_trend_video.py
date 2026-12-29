import os
import sys
import io
import time
import urllib.request
from PIL import Image, ImageDraw, ImageFont

# Fix for newer Pillow versions with Moviepy 1.0.3
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

# Audio and Image Paths
import urllib.parse
_filename = "2 Phút Hơn (Prod By MouseT) - Pháo, Wack, Mouse T - Top V-POP REMIX Hot Nhất 2020 - V.A - Playlist NhacCuaTui.mp3"
AUDIO_URL = f"https://archive.org/download/2-phut-hon-prod-by-mouse-t-phao-wack-mouse-t-top-v-pop-remix-hot-nhat-2020-v.-a-/{urllib.parse.quote(_filename)}"
AUDIO_PATH = "2_phut_hon_remix.mp3"
VIDEO_OUTPUT = "trending_dance_video.mp4"

IMG1_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\casual_girl_intro_1780903986819.png"
IMG2_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\gorgeous_girl_dancing_1_1780852292465.png"
IMG3_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\gorgeous_girl_dancing_2_1780852312260.png"
IMG4_PATH = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\party_dance_stage_3_1780852340833.png"

# Temporary text-drawn images
TEMP_IMG1 = "temp_text_img1.png"
TEMP_IMG2 = "temp_text_img2.png"

def download_audio():
    if os.path.exists(AUDIO_PATH):
        print("[✔] Nhạc remix đã tải sẵn.")
        return True
    print("[+] Đang tải nhạc '2 Phút Hơn (Mouse T Remix)' siêu bốc...")
    try:
        urllib.request.urlretrieve(AUDIO_URL, AUDIO_PATH)
        print("[✔] Đã tải nhạc thành công!")
        return True
    except Exception as e:
        print(f"[LỖI] Không thể tải nhạc: {e}")
        return False

def draw_text_on_image(image_path, text, output_path, font_size=100, color=(255, 255, 255), offset_y_adjust=-200):
    """Draws outlined text on the image to ensure high readability on TikTok."""
    try:
        img = Image.open(image_path)
        draw = ImageDraw.Draw(img)
        
        # Load standard Arial font
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
            
        w, h = img.size
        
        # Measure text size
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        except:
            tw, th = draw.textsize(text, font=font)
            
        x = (w - tw) // 2
        y = (h - th) // 2 + offset_y_adjust
        
        # Draw black outline (shadow)
        for dx in [-4, 0, 4]:
            for dy in [-4, 0, 4]:
                draw.text((x + dx, y + dy), text, font=font, fill=(0, 0, 0))
                
        # Draw main text (white or neon yellow/pink)
        draw.text((x, y), text, font=font, fill=color)
        img.save(output_path)
        return True
    except Exception as e:
        print(f"[LỖI] Không thể vẽ chữ lên ảnh: {e}")
        return False

def build_video():
    print("\n--- BẮT ĐẦU DỰNG VIDEO BIẾN HÌNH CHUYÊN NGHIỆP 9:16 ---")
    if not (os.path.exists(IMG1_PATH) and os.path.exists(IMG2_PATH) and os.path.exists(IMG3_PATH) and os.path.exists(IMG4_PATH)):
        print("[LỖI] Không tìm thấy các hình ảnh đã tạo!")
        return False

    # Vẽ chữ đè lên các bức ảnh để tăng cảm xúc
    print("[+] Đang tạo chữ đè lên video...")
    draw_text_on_image(IMG1_PATH, "Trước khi biến hình...", TEMP_IMG1, font_size=90, color=(255, 255, 255))
    draw_text_on_image(IMG2_PATH, "Và cái kết cực cháy! 🔥", TEMP_IMG2, font_size=90, color=(255, 255, 0)) # chữ vàng neon nổi bật

    try:
        # Cấu hình thời lượng:
        # Clip 1 (Intro): 4.0 giây (nhạc chạy đệm chậm)
        # Clip 2 (Drop 1): 3.5 giây
        # Clip 3 (Drop 2): 3.5 giây
        # Clip 4 (Drop 3): 4.0 giây
        # Tổng cộng = 15.0 giây.
        
        # Tạo hiệu ứng Ken Burns (Zoom-in từ 100% lên 115% theo thời gian)
        print("[+] Đang áp dụng hiệu ứng Zoom động (Ken Burns) cho các phân cảnh...")
        
        clip1 = ImageClip(TEMP_IMG1).set_duration(4.0).resize(lambda t: 1.0 + 0.15 * (t / 4.0))
        clip2 = ImageClip(TEMP_IMG2).set_duration(3.5).resize(lambda t: 1.0 + 0.15 * (t / 3.5))
        clip3 = ImageClip(IMG3_PATH).set_duration(3.5).resize(lambda t: 1.0 + 0.15 * (t / 3.5))
        clip4 = ImageClip(IMG4_PATH).set_duration(4.0).resize(lambda t: 1.0 + 0.15 * (t / 4.0))
        
        # Ghép các clip
        print("Đang ghép nối các phân cảnh...")
        final_clip = concatenate_videoclips([clip1, clip2, clip3, clip4], method="compose")
        
        # Lồng nhạc và cắt đúng 15 giây đầu (có beat drop ở giây thứ 4)
        print("Đang đồng bộ hóa âm thanh theo nhịp beat...")
        audio = AudioFileClip(AUDIO_PATH).subclip(0, 15)
        final_clip = final_clip.set_audio(audio)
        
        # Resize về độ phân giải dọc 1080x1920 (9:16)
        print("Căn chỉnh kích thước dọc 9:16 cho TikTok...")
        final_clip = final_clip.resize(height=1920)
        w = final_clip.w
        if w % 2 != 0: 
            w -= 1
        final_clip = final_clip.crop(x1=w/2-540, y1=0, x2=w/2+540, y2=1920)
        
        # Xuất file video
        print(f"Đang xuất tệp video: {VIDEO_OUTPUT}...")
        final_clip.write_videofile(
            VIDEO_OUTPUT, 
            fps=24, 
            codec="libx264", 
            audio_codec="aac", 
            temp_audiofile='temp-trend-audio.m4a', 
            remove_temp=True
        )
        print(f"[✔] Dựng video thành công! Tệp tin: {os.path.abspath(VIDEO_OUTPUT)}")
        
        # Dọn dẹp tệp ảnh tạm
        for temp_img in [TEMP_IMG1, TEMP_IMG2]:
            try:
                os.remove(temp_img)
            except:
                pass
        return True
    except Exception as e:
        print(f"[LỖI] Ghép video thất bại: {e}")
        return False

if __name__ == "__main__":
    if download_audio():
        build_video()
