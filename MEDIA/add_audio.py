import urllib.request
import moviepy.editor as mpe
import os

def add_music_to_video(video_path, output_path):
    print("Đang tải nhạc nền sôi động...")
    audio_url = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3" # Bản nhạc EDM/Upbeat mẫu
    audio_path = "temp_beat.mp3"
    
    urllib.request.urlretrieve(audio_url, audio_path)
    
    print("Đang ghép nhạc vào video...")
    video = mpe.VideoFileClip(video_path)
    audio = mpe.AudioFileClip(audio_path).subclip(0, video.duration)
    
    final = video.set_audio(audio)
    final.write_videofile(output_path, fps=30, codec="libx264", audio_codec="aac")
    
    # Dọn dẹp file tạm
    if os.path.exists(audio_path):
        os.remove(audio_path)
        
    print(f"✅ Đã tạo xong video có nhạc: {output_path}")

if __name__ == "__main__":
    vid_path = r"C:\Users\QUOC TU\Documents\antigravity\MEDIA\trending_dance.mp4"
    out_path = r"C:\Users\QUOC TU\Documents\antigravity\MEDIA\trending_dance_audio.mp4"
    add_music_to_video(vid_path, out_path)
