import subprocess
import os
import sys

def main():
    cent_path = r"C:\Users\QUOC TU\AppData\Local\CentBrowser\Application\chrome.exe"
    
    if not os.path.exists(cent_path):
        print(f"Error: Cent Browser not found at {cent_path}")
        # Try standard Chrome
        cent_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        if not os.path.exists(cent_path):
            print("Error: Google Chrome not found either!")
            sys.exit(1)
            
    print(f"Starting browser from: {cent_path}")
    print("Command arguments: --remote-debugging-port=9222")
    
    try:
        # Launch using Popen to avoid shell escaping issues on Windows
        subprocess.Popen([cent_path, "--remote-debugging-port=9222"])
        print("Browser started successfully!")
    except Exception as e:
        print(f"Failed to start browser: {e}")

if __name__ == "__main__":
    main()
