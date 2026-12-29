import os
import sys
import io
import time
import pyperclip

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

try:
    import pyautogui
except ImportError:
    print("[!] Đang tải thư viện pyautogui, vui lòng đợi giây lát...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyautogui"])
    import pyautogui

VIDEO_OUTPUT = "viral_genz_ai.mp4"

def run_semi_auto():
    print("=========================================================")
    # Giao diện tiếng Việt
    print("      QUY TRÌNH HỖ TRỢ ĐĂNG BÀI BẰNG BÀN PHÍM/CHUỘT      ")
    print("=========================================================")
    
    video_path = os.path.abspath(VIDEO_OUTPUT)
    if not os.path.exists(video_path):
        print(f"[LỖI] Không tìm thấy video tại: {video_path}")
        return
        
    caption = "Khi Gen Z dùng AI để giải quyết công việc và cái kết cười ra nước mắt! 😂 #genzlife #giaitri #funny #congnghe #antigravity #xaykenh"
    
    print("\n👉 HƯỚNG DẪN:")
    print("1. Mở Chrome của bạn lên và truy cập trang đăng bài TikTok:")
    print("   https://www.tiktok.com/tiktokstudio/upload?lang=vi-VN")
    print("2. Click vào nút 'Chọn tập tin' (để cửa sổ chọn file của Windows hiện lên).")
    print("3. QUAY LẠI đây và nhấn phím Enter để bắt đầu chạy script.")
    
    input("\n[Nhấn ENTER sau khi cửa sổ chọn file đã hiện lên để tiếp tục...]")
    
    print("\n[✔] Script bắt đầu chạy! Bạn có 5 giây để click chuột vào cửa sổ chọn file của Windows...")
    for i in range(5, 0, -1):
        print(f"Bắt đầu sau: {i} giây...")
        time.sleep(1)
        
    # Copy file path to clipboard
    pyperclip.copy(video_path)
    
    # Paste file path and press Enter
    print("[+] Đang dán đường dẫn video và xác nhận...")
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.5)
    pyautogui.press('enter')
    
    print("[✔] Đã chọn file video! Đang đợi video tải lên trong 15 giây...")
    time.sleep(15)
    
    print("\n👉 BƯỚC TIẾP THEO:")
    print("1. Click chuột vào ô nhập Caption (mô tả video) trên TikTok.")
    print("2. QUAY LẠI đây và nhấn phím Enter để dán Caption.")
    
    input("\n[Nhấn ENTER sau khi đã click vào ô nhập Caption...]")
    
    print("[✔] Đang chuẩn bị dán Caption trong 3 giây. Vui lòng click lại vào ô Caption...")
    time.sleep(3)
    
    # Copy caption and paste
    pyperclip.copy(caption)
    pyautogui.hotkey('ctrl', 'v')
    print("[✔] Đã dán Caption thành công!")
    
    print("\n👉 BƯỚC CUỐI CÙNG:")
    print("Bạn có thể tự tay nhấn nút 'Đăng' trên trình duyệt Chrome của bạn để hoàn tất đăng bài!")
    print("Chúc mừng bạn đã hoàn tất đăng bài!")

if __name__ == "__main__":
    run_semi_auto()
