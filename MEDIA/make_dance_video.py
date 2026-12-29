import os
from PIL import Image

# Fix for Pillow and Moviepy compatibility
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

from moviepy.editor import ImageClip, TextClip, CompositeVideoClip

def create_trending_video(image_path, output_path):
    print("Đang xử lý hình ảnh và tạo hiệu ứng...")
    
    # Load image
    clip = ImageClip(image_path).set_duration(7) # 7 seconds is optimal for TikTok loops
    
    # Resize and crop to 9:16 (1080x1920)
    w, h = clip.size
    target_ratio = 1080 / 1920.0
    current_ratio = w / float(h)
    
    if current_ratio > target_ratio:
        # Image is wider, crop width
        new_w = int(h * target_ratio)
        clip = clip.crop(x_center=w/2, width=new_w)
    else:
        # Image is taller, crop height
        new_h = int(w / target_ratio)
        clip = clip.crop(y_center=h/2, height=new_h)
        
    clip = clip.resize((1080, 1920))
    
    # Add a slow zoom-in effect
    def zoom(get_frame, t):
        # Zoom from 1.0 to 1.15 over 7 seconds
        zoom_factor = 1.0 + 0.02 * t
        
        frame = get_frame(t)
        img = Image.fromarray(frame)
        
        # Calculate new size
        w, h = img.size
        new_w = int(w * zoom_factor)
        new_h = int(h * zoom_factor)
        
        img = img.resize((new_w, new_h), Image.LANCZOS)
        
        # Crop back to center
        left = (new_w - w) // 2
        top = (new_h - h) // 2
        img = img.crop((left, top, left + w, top + h))
        
        import numpy as np
        return np.array(img)

    # Apply the zoom effect (fl_time is used to modify frames)
    # Actually, fl_image or making a custom frame generator is safer in moviepy
    def make_frame(t):
        frame = clip.get_frame(t)
        img = Image.fromarray(frame)
        zoom_factor = 1.0 + 0.02 * t
        w, h = img.size
        new_w = int(w * zoom_factor)
        new_h = int(h * zoom_factor)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        left = (new_w - w) // 2
        top = (new_h - h) // 2
        img = img.crop((left, top, left + w, top + h))
        import numpy as np
        return np.array(img)

    from moviepy.video.VideoClip import VideoClip
    zoomed_clip = VideoClip(make_frame, duration=clip.duration)
    
    # Export without audio (Audio should be added in TikTok)
    zoomed_clip.write_videofile(output_path, fps=30, codec="libx264")
    print(f"✅ Đã tạo video: {output_path}")

if __name__ == "__main__":
    img_path = r"C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\hot_girl_dance_1781190078891.png"
    out_path = r"C:\Users\QUOC TU\Documents\antigravity\MEDIA\trending_dance.mp4"
    create_trending_video(img_path, out_path)
