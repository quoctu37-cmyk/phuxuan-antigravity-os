import yt_dlp
from moviepy.editor import VideoFileClip, AudioFileClip
import os
import glob

def add_trending_audio(search_query, video_path, output_path):
    print(f"[*] Đang tìm và tải bài hát: '{search_query}' từ YouTube...")
    
    # 1. Cấu hình tải Audio bằng yt-dlp
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'trending_audio.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'default_search': 'ytsearch1:', # Chỉ lấy kết quả tìm kiếm đầu tiên
        'quiet': False
    }
    
    # Xóa file cũ nếu có
    for f in glob.glob("trending_audio.*"):
        os.remove(f)
        
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([search_query])
    except Exception as e:
        print(f"❌ Lỗi tải nhạc: {e}")
        return

    # Tìm file mp3 vừa tải
    audio_file = None
    for f in glob.glob("trending_audio.*"):
        if f.endswith(".mp3"):
            audio_file = f
            break
            
    if not audio_file:
        print("❌ Không tìm thấy file âm thanh sau khi tải.")
        return
        
    print(f"[*] Đã tải xong: {audio_file}. Đang tiến hành ghép vào video...")
    
    # 2. Ghép Audio vào Video
    try:
        video = VideoFileClip(video_path)
        audio = AudioFileClip(audio_file)
        
        # Nếu audio dài hơn video, cắt audio cho bằng video
        # Nếu video dài hơn, cắt video cho bằng audio (hoặc lặp audio)
        # Ở đây ta cắt theo video
        final_audio = audio.subclip(0, min(video.duration, audio.duration))
        video = video.subclip(0, min(video.duration, audio.duration))
        
        final_video = video.set_audio(final_audio)
        
        print(f"[*] Đang render video mới: {output_path}...")
        final_video.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=24, verbose=False, logger=None)
        print("✅ Hoàn tất ghép nhạc Trend!")
        
    except Exception as e:
        print(f"❌ Lỗi ghép nhạc: {e}")
        
if __name__ == "__main__":
    search_query = "Ta về nấu nước pha trà AI cover tiktok"
    video_path = r"C:\Users\QUOC TU\Documents\antigravity\MEDIA\lofi_chill_video.mp4"
    output_path = r"C:\Users\QUOC TU\Documents\antigravity\MEDIA\lofi_chill_video_trend.mp4"
    add_trending_audio(search_query, video_path, output_path)
