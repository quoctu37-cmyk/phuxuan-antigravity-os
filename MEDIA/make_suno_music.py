import requests
import time
import json

import sys
sys.stdout.reconfigure(encoding='utf-8')

# ==========================================
# CẤU HÌNH API SUNO
# ==========================================
API_KEY = "3e200c0f49e74efa80d456a3a4929d03"

# CHÚ Ý: Đã cập nhật Base URL theo hệ thống của Musicful.ai
BASE_URL = "https://api.musicful.ai/v1/music"


HEADERS = {
    "x-api-key": API_KEY,
    "Content-Type": "application/json"
}

def generate_suno_music(prompt, tags="pop", title="Bài hát AI", make_instrumental=False):
    """
    Gửi yêu cầu tạo nhạc lên API Suno.
    """
    print(f"Bắt đầu tạo bài hát: {title}...")
    
    url = f"{BASE_URL}/generate" # Endpoint phổ biến nhất
    
    payload = {
        "action": "custom",
        "prompt": prompt,
        "style": tags,
        "title": title,
        "mv": "MFV2.0",
        "instrumental": 1 if make_instrumental else 0
    }
    
    try:
        response = requests.post(url, headers=HEADERS, json=payload)
        response.raise_for_status()
        data = response.json()
        
        # In kết quả trả về
        print("\n✅ Đã gửi yêu cầu thành công!")
        print(json.dumps(data, indent=4, ensure_ascii=False))
        
        # Thường API sẽ trả về 2 bài hát (clip)
        if "data" in data and isinstance(data["data"], list):
            for i, clip in enumerate(data["data"]):
                audio_url = clip.get("audio_url")
                if audio_url:
                    print(f"🎵 Link bài hát {i+1}: {audio_url}")
                    # Tải file mp3 về máy
                    download_audio(audio_url, f"{title.replace(' ', '_')}_{i+1}.mp3")
        else:
            print("API đang xử lý (Pending). Cần kiểm tra lại sau ít phút bằng API get_status.")
            
        return data

    except requests.exceptions.RequestException as e:
        print(f"❌ Lỗi khi gọi API: {e}")
        if e.response is not None:
            print("Chi tiết lỗi:", e.response.text)
        return None

def download_audio(url, filename):
    print(f"Đang tải {filename}...")
    try:
        r = requests.get(url, stream=True)
        r.raise_for_status()
        with open(filename, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192): 
                f.write(chunk)
        print(f"✅ Đã lưu thành công: {filename}")
    except Exception as e:
        print(f"❌ Lỗi tải file: {e}")

if __name__ == "__main__":
    # Ví dụ tự động tạo 1 bài hát
    loi_bai_hat = """
    (Verse)
    Đêm nay mưa rơi qua ô cửa sổ,
    Lòng tôi nhớ về những ngày tháng cũ.
    (Chorus)
    Đừng khóc nữa người ơi,
    Vì ngày mai nắng sẽ lên thôi.
    """
    
    generate_suno_music(
        prompt=loi_bai_hat,
        tags="pop ballad, sad, male vocal, acoustic guitar",
        title="Ngày Nắng Sẽ Lên",
        make_instrumental=False
    )
