from PIL import Image
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

from gtts import gTTS
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
import os

# Paths to the images
img1_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\dark_wardrobe_1779262270692.png"
img2_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\led_light_bar_1779262287758.png"
img3_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\bright_wardrobe_1779262306312.png"

# Texts for voiceover
texts = [
    "99% người dùng TikTok chưa biết mẹo này. Mở tủ quần áo ra lúc nào cũng tối thui khó tìm đồ đúng không?",
    "Nhưng với thanh đèn LED cảm biến siêu mỏng này, mọi chuyện đã khác.",
    "Chỉ cần gắn lên, mở tủ là đèn tự động sáng rực, vừa xịn vừa tiện. Link mua mình để dưới comment nhé!"
]

def generate_audio():
    for i, text in enumerate(texts):
        tts = gTTS(text, lang='vi')
        tts.save(f"audio_{i}.mp3")
        print(f"Generated audio_{i}.mp3")

def make_video():
    print("Loading media...")
    # Load images
    clip1 = ImageClip(img1_path)
    clip2 = ImageClip(img2_path)
    clip3 = ImageClip(img3_path)
    
    # Load audios
    audio1 = AudioFileClip("audio_0.mp3")
    audio2 = AudioFileClip("audio_1.mp3")
    audio3 = AudioFileClip("audio_2.mp3")
    
    # Set duration and audio
    clip1 = clip1.set_duration(audio1.duration).set_audio(audio1)
    clip2 = clip2.set_duration(audio2.duration).set_audio(audio2)
    clip3 = clip3.set_duration(audio3.duration).set_audio(audio3)
    
    print("Concatenating clips...")
    # Concatenate
    final_clip = concatenate_videoclips([clip1, clip2, clip3], method="compose")
    
    # Resize to 9:16 aspect ratio (1080x1920) for Tiktok/Reels
    # Ensure dimensions are even numbers as required by libx264
    final_clip = final_clip.resize(height=1920)
    w = final_clip.w
    if w % 2 != 0: w -= 1
    final_clip = final_clip.crop(x1=w/2-540, y1=0, x2=w/2+540, y2=1920)
    
    print("Writing video file...")
    final_clip.write_videofile("viral_video.mp4", fps=24, codec="libx264", audio_codec="aac")
    
    print("Video generated successfully! Check viral_video.mp4")

if __name__ == "__main__":
    print("Generating audio using gTTS...")
    generate_audio()
    print("Assembling video...")
    make_video()
