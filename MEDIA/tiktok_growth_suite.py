import os
import sys
import io
import subprocess

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

def run_script(script_name):
    print(f"\n[+] Đang chạy tiến trình {script_name}...")
    try:
        # Run python script and stream output to console
        process = subprocess.Popen([sys.executable, script_name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print(output.strip())
        rc = process.poll()
        return rc == 0
    except Exception as e:
        print(f"[!] Lỗi khi chạy script: {e}")
        return False

def upload_video(video_path, caption):
    print(f"\n[+] Đang bắt đầu đăng tải video {video_path} lên TikTok...")
    try:
        # Run upload_video.py with arguments
        process = subprocess.Popen([sys.executable, "upload_video.py", video_path, caption], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print(output.strip())
        rc = process.poll()
        return rc == 0
    except Exception as e:
        print(f"[!] Lỗi khi đăng tải: {e}")
        return False

def main_menu():
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=========================================================")
        print("         TIKTOK GROWTH SUITE v1.0 - BẢNG ĐIỀU KHIỂN      ")
        print("=========================================================")
        print("  1. DỰNG VIDEO BIẾN HÌNH NHẠC DANCE (TRENDING - 15 giây)")
        print("  2. DỰNG VIDEO ĐẠO LÝ CUỘC SỐNG (CỔ NHÂN DẠY)")
        print("  3. DỰNG VIDEO KỲ VỌNG VS THỰC TẾ (HÀI HƯỚC)")
        print("---------------------------------------------------------")
        print("  4. ĐĂNG VIDEO BIẾN HÌNH NHẠC DANCE LÊN TIKTOK")
        print("  5. ĐĂNG VIDEO ĐẠO LÝ CUỘC SỐNG LÊN TIKTOK")
        print("  6. ĐĂNG VIDEO KỲ VỌNG VS THỰC TẾ LÊN TIKTOK")
        print("---------------------------------------------------------")
        print("  7. THOÁT")
        print("=========================================================")
        
        choice = input("👉 Nhập lựa chọn của bạn (1-7): ").strip()
        
        if choice == '1':
            print("\n[✔] Bắt đầu tiến trình dựng Video Biến Hình Nhạc Dance...")
            run_script("make_trend_video.py")
            input("\n[Nhấn Enter để quay lại menu...]")
            
        elif choice == '2':
            print("\n[✔] Bắt đầu tiến trình dựng Video Đạo Lý Cuộc Sống...")
            run_script("make_daoly_video.py")
            input("\n[Nhấn Enter để quay lại menu...]")
            
        elif choice == '3':
            print("\n[✔] Bắt đầu tiến trình dựng Video Kỳ vọng vs Thực tế...")
            run_script("make_funny_video.py")
            input("\n[Nhấn Enter để quay lại menu...]")
            
        elif choice == '4':
            video_file = "trending_dance_video.mp4"
            caption = "Học nhảy thôi các bạn ơi! Nhạc cực bốc và cuốn luôn. 💃🔥 #dance #music #edm #remix #trending #giaitri #gorgeous #xuhuong #bachkhao99"
            if not os.path.exists(video_file):
                print(f"\n[LỖI] Không tìm thấy file {video_file}. Bạn vui lòng chọn Option 1 để dựng video trước.")
            else:
                upload_video(video_file, caption)
            input("\n[Nhấn Enter để quay lại menu...]")
            
        elif choice == '5':
            video_file = "video_daoly.mp4"
            caption = "Cổ nhân dạy: 3 kiểu người tuyệt đối đừng bao giờ kết giao ở đời! 🧠✨ #daoly #cuocsong #conguctinhhoa #sachhay #chiase #antigravity"
            if not os.path.exists(video_file):
                print(f"\n[LỖI] Không tìm thấy file {video_file}. Bạn vui lòng chọn Option 2 để dựng video trước.")
            else:
                upload_video(video_file, caption)
            input("\n[Nhấn Enter để quay lại menu...]")
            
        elif choice == '6':
            video_file = "video_haihuoc.mp4"
            caption = "Kỳ vọng xây kênh TikTok triệu view và thực tế phũ phàng cười ra nước mắt! 😂 #funny #giaitri #xaykenh #tiktokgrowth #haihuoc"
            if not os.path.exists(video_file):
                print(f"\n[LỖI] Không tìm thấy file {video_file}. Bạn vui lòng chọn Option 3 để dựng video trước.")
            else:
                upload_video(video_file, caption)
            input("\n[Nhấn Enter để quay lại menu...]")
            
        elif choice == '7':
            print("\nCảm ơn bạn đã sử dụng TikTok Growth Suite! Hẹn gặp lại.")
            break
        else:
            print("\n[!] Lựa chọn không hợp lệ. Vui lòng nhập số từ 1 đến 7.")
            time.sleep(1.5)

if __name__ == "__main__":
    main_menu()
