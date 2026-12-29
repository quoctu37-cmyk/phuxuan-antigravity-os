import os
import subprocess
import sys
import io

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

def advanced_reoriginalize_video(input_path, output_path):
    print(f"\n--- Starting ADVANCED processing: {input_path} ---")
    if not os.path.exists(input_path):
        print(f"[ERROR] Input video not found at: {input_path}")
        return False
        
    # Advanced FFmpeg Filters to bypass strict TikTok duplication policy:
    # 1. duration crop: -ss 0.3 (start at 0.3s) to strip the exact beginning of original video
    # 2. crop=680:1208: Zoom & crop by ~5% to completely remove edge watermarks
    # 3. scale=720:1280: Standard vertical TikTok resolution
    # 4. hflip: Horizontal mirror flip
    # 5. vignette=pi/8: Adds a subtle vignette at corners, changing the frame pixel color profiles
    # 6. eq=contrast=1.03:brightness=0.01:saturation=1.03: Adjust color profiles
    # 7. setpts=0.97*PTS: Speed up video by ~3%
    # 8. Audio filters: asetrate=44100*1.03,aresample=44100: Changes speed and shifts pitch slightly to break audio fingerprinting
    # 9. -map_metadata -1: Strips all original exif, hardware, and timestamp data
    
    cmd = [
        "ffmpeg", "-y",
        "-ss", "0.3", # Trim start
        "-i", input_path,
        "-vf", "crop=680:1208,scale=720:1280,hflip,vignette=0.4,eq=contrast=1.03:brightness=0.01:saturation=1.03,noise=alls=1:allf=t,setpts=0.97*PTS",
        "-af", "asetrate=44100*1.03,aresample=44100",
        "-map_metadata", "-1",
        "-c:v", "libx264",
        "-preset", "superfast",
        "-crf", "22",
        "-c:a", "aac",
        "-b:a", "128k",
        output_path
    ]
    
    print("Running Advanced FFmpeg command...")
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        print(f"[✔] Success! Advanced unique video created at: {output_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] FFmpeg failed with error: {e}")
        print(f"Stderr: {e.stderr}")
        return False

def main():
    video1_in = "21.6/FSave_Reels_Em-la-nam-o-No-actman-cute-dj_Media_790855437446155_001_720p.mp4"
    video1_out = "21.6/em_la_nhat_unique.mp4"
    
    video2_in = "21.6/FSave_Reels_Cung-ghe-cute-actman-dj_Media_1706225754131230_001_720p.mp4"
    video2_out = "21.6/cung_ghe_unique.mp4"
    
    video3_in = "21.6/FSave_Reels_Chat-ngat-cute-actman-dj_Media_26687919927552832_001_720p.mp4"
    video3_out = "21.6/chat_ngat_unique.mp4"
    
    success1 = advanced_reoriginalize_video(video1_in, video1_out)
    success2 = advanced_reoriginalize_video(video2_in, video2_out)
    success3 = advanced_reoriginalize_video(video3_in, video3_out)
    
    if success1 and success2 and success3:
        print("\n[✔] ADVANCED RE-ORIGINALIZATION COMPLETED FOR ALL THREE VIDEOS!")
    else:
        print("\n[!] SOME ERRORS OCCURRED DURING ADVANCED VIDEO PROCESSING.")

if __name__ == "__main__":
    main()
