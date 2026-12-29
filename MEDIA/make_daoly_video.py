import asyncio
import edge_tts
from PIL import Image

# Fix for newer Pillow versions with Moviepy 1.0.3
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
import os

# Paths to the images (using the ones generated earlier)
img1_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\ancient_scholar_1779263284953.png"
img2_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\zen_tea_1779263298589.png"
img3_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\misty_mountains_1779263346408.png"

# Texts for voiceover
texts = [
    "Cổ nhân dạy: Ở đời có ba kiểu người tuyệt đối đừng bao giờ kết giao.",
    "Một là kẻ thấy lợi quên nghĩa. Hai là người trước mặt nói cười, sau lưng đâm chọc.",
    "Ba là kẻ vô ơn. Tránh xa họ, đời bạn ắt bình an. Hãy tìm đọc cuốn Cổ Học Tinh Hoa ở giỏ hàng để thấu hiểu nhân tâm nhé."
]

voice = "vi-VN-NamMinhNeural"

async def generate_audio():
    for i, text in enumerate(texts):
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(f"audio_daoly_{i}.mp3")
        print(f"Generated audio_daoly_{i}.mp3")

def make_video():
    print("Loading media...")
    # Load images
    clip1 = ImageClip(img1_path)
    clip2 = ImageClip(img2_path)
    clip3 = ImageClip(img3_path)
    
    # Load audios
    audio1 = AudioFileClip("audio_daoly_0.mp3")
    audio2 = AudioFileClip("audio_daoly_1.mp3")
    audio3 = AudioFileClip("audio_daoly_2.mp3")
    
    # Set duration and audio
    clip1 = clip1.set_duration(audio1.duration).set_audio(audio1)
    clip2 = clip2.set_duration(audio2.duration).set_audio(audio2)
    clip3 = clip3.set_duration(audio3.duration).set_audio(audio3)
    
    print("Concatenating clips...")
    # Concatenate
    final_clip = concatenate_videoclips([clip1, clip2, clip3], method="compose")
    
    # Resize to 9:16 aspect ratio (1080x1920) for Tiktok/Reels
    final_clip = final_clip.resize(height=1920)
    w = final_clip.w
    if w % 2 != 0: w -= 1
    final_clip = final_clip.crop(x1=w/2-540, y1=0, x2=w/2+540, y2=1920)
    
    print("Writing video file...")
    final_clip.write_videofile("video_daoly.mp4", fps=24, codec="libx264", audio_codec="aac")
    
    print("Video generated successfully! Check video_daoly.mp4")

if __name__ == "__main__":
    print(f"Generating audio using edge-tts (Voice: {voice})...")
    try:
        asyncio.run(generate_audio())
    except Exception as e:
        print("Edge-tts failed, falling back to gTTS...")
        from gtts import gTTS
        for i, text in enumerate(texts):
            tts = gTTS(text, lang='vi')
            tts.save(f"audio_daoly_{i}.mp3")
    print("Assembling video...")
    make_video()
