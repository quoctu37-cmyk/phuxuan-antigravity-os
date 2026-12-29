import urllib.request
import moviepy.editor as mpe
import numpy as np
import os
from PIL import Image

if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

def create_audio_reactive_video(img_path, output_path, duration=30):
    audio_url = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3"
    audio_path = "full_beat.mp3"
    
    print("[*] Đang tải bài nhạc EDM...")
    if not os.path.exists(audio_path):
        urllib.request.urlretrieve(audio_url, audio_path)
        
    print("[*] Đang phân tích sóng âm thanh (Audio Waveform)...")
    audio = mpe.AudioFileClip(audio_path).subclip(0, duration)
    
    # Lấy dữ liệu âm thanh (sửa lỗi tương thích numpy)
    fps = 30
    frames_generator = audio.iter_frames(fps=44100)
    sound_array = np.vstack(list(frames_generator))
    
    # Cập nhật lại số fps cho đúng với mảng sound_array (ở đây sample rate là 44100)
    samples_per_frame = 44100 / fps
    volumes = []
    
    for i in range(int(duration * fps)):
        start = int(i * samples_per_frame)
        end = int((i + 1) * samples_per_frame)
        chunk = sound_array[start:end]
        if len(chunk) > 0:
            rms = np.sqrt(np.mean(chunk**2))
            volumes.append(rms)
        else:
            volumes.append(0)
            
    volumes = np.array(volumes)
    
    # Làm mượt tín hiệu (Smoothing)
    window_size = 5
    volumes = np.convolve(volumes, np.ones(window_size)/window_size, mode='same')
    
    # Chuẩn hóa về khoảng [0, 1]
    max_vol = np.max(volumes)
    if max_vol > 0:
        volumes = volumes / max_vol
        
    # Chuẩn bị ảnh gốc (resize về 9:16)
    base_img = Image.open(img_path)
    w, h = base_img.size
    target_ratio = 1080 / 1920.0
    current_ratio = w / float(h)
    
    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        base_img = base_img.crop((w/2 - new_w/2, 0, w/2 + new_w/2, h))
    else:
        new_h = int(w / target_ratio)
        base_img = base_img.crop((0, h/2 - new_h/2, w, h/2 + new_h/2))
        
    base_img = base_img.resize((1080, 1920), Image.LANCZOS)
    
    print("[*] Đang Render Video với hiệu ứng giật Bass...")
    def make_frame(t):
        frame_idx = int(t * fps)
        if frame_idx >= len(volumes):
            frame_idx = len(volumes) - 1
            
        vol = volumes[frame_idx]
        
        # Cường độ giật Bass: Phóng to tối đa 1.15 lần (15%) khi nhạc mạnh nhất
        zoom_factor = 1.0 + (vol * 0.15)
        
        w, h = base_img.size
        new_w = int(w * zoom_factor)
        new_h = int(h * zoom_factor)
        
        img = base_img.resize((new_w, new_h), Image.LANCZOS)
        
        # Crop lại vùng trung tâm
        left = (new_w - w) // 2
        top = (new_h - h) // 2
        img = img.crop((left, top, left + w, top + h))
        
        return np.array(img)

    from moviepy.video.VideoClip import VideoClip
    video_clip = VideoClip(make_frame, duration=duration)
    
    # Ghép âm thanh vào video
    final = video_clip.set_audio(audio)
    
    final.write_videofile(output_path, fps=fps, codec="libx264", audio_codec="aac")
    print(f"✅ Đã tạo xong video: {output_path}")

if __name__ == "__main__":
    img_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\cyberpunk_dj_day2_1781929823144.png"
    out_path = r"C:\Users\QUOC TU\Documents\antigravity\MEDIA\cyberpunk_day2_video.mp4"
    create_audio_reactive_video(img_path, out_path, duration=65)
