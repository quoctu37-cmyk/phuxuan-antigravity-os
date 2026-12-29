import asyncio
import edge_tts
from PIL import Image

# Fix for newer Pillow versions with Moviepy 1.0.3
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
import os

# Paths to the generated images
img1_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\expectation_tiktok_1780065125357.png"
img2_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\reality_tiktok_1780065150194.png"
img3_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\3561443e-5dba-405e-8916-7ea20b73423a\solution_tiktok_1780065168464.png"

# Texts for voiceover
texts = [
    "Kỳ vọng khi mới tập tành xây kênh TikTok: Đăng một video là lên triệu view, nhận hoa hồng mỏi tay, đổi đời giàu sang nhanh chóng!",
    "Nhưng thực tế: Thức tới hai giờ sáng để dựng video giật giật, đăng lên được đúng hai lượt xem, mà một lượt xem lại là của nick phụ của mình!",
    "Đừng nản lòng! Chỉ cần sử dụng bộ trợ lý TikTok Growth Suite, kịch bản viral và hashtag SEO có sẵn, view lên vèo vèo. Link ở bio nhé!"
]

voice = "vi-VN-NamMinhNeural"

async def generate_audio():
    for i, text in enumerate(texts):
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(f"audio_funny_{i}.mp3")
        print(f"Generated audio_funny_{i}.mp3")

def make_video():
    print("Loading media...")
    # Load images
    clip1 = ImageClip(img1_path)
    clip2 = ImageClip(img2_path)
    clip3 = ImageClip(img3_path)
    
    # Load audios
    audio1 = AudioFileClip("audio_funny_0.mp3")
    audio2 = AudioFileClip("audio_funny_1.mp3")
    audio3 = AudioFileClip("audio_funny_2.mp3")
    
    # Set duration and audio
    clip1 = clip1.set_duration(audio1.duration).set_audio(audio1)
    clip2 = clip2.set_duration(audio2.duration).set_audio(audio2)
    clip3 = clip3.set_duration(audio3.duration).set_audio(audio3)
    
    print("Concatenating clips...")
    # Concatenate
    final_clip = concatenate_videoclips([clip1, clip2, clip3], method="compose")
    
    # Resize to 9:16 aspect ratio (1080x1920) for Tiktok
    final_clip = final_clip.resize(height=1920)
    w = final_clip.w
    if w % 2 != 0: w -= 1
    final_clip = final_clip.crop(x1=w/2-540, y1=0, x2=w/2+540, y2=1920)
    
    print("Writing video file...")
    final_clip.write_videofile("video_haihuoc.mp4", fps=24, codec="libx264", audio_codec="aac")
    
    print("Video generated successfully! Check video_haihuoc.mp4")

if __name__ == "__main__":
    print(f"Generating funny voiceover using edge-tts (Voice: {voice})...")
    try:
        asyncio.run(generate_audio())
    except Exception as e:
        print("Edge-tts failed, falling back to gTTS...")
        from gtts import gTTS
        for i, text in enumerate(texts):
            tts = gTTS(text, lang='vi')
            tts.save(f"audio_funny_{i}.mp3")
    
    print("Assembling funny video...")
    make_video()
