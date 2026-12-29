from google_connector import authenticate_google
from googleapiclient.discovery import build

def check_files():
    creds = authenticate_google()
    if not creds:
        print("Lỗi xác thực.")
        return
        
    script_service = build('script', 'v1', credentials=creds)
    project_id = '1RNyIeTL5pcaf8Zy-_Ms2usWspnGJgqj-u5D6c0Ia8i2d5AG0-n7cCjuz'
    
    try:
        content = script_service.projects().getContent(scriptId=project_id).execute()
        print("Các tệp hiện tại trong Apps Script:")
        for f in content.get('files', []):
            print(f"- Tên: {f.get('name')}, Loại: {f.get('type')}")
    except Exception as e:
        print(f"Lỗi khi đọc file: {e}")

if __name__ == '__main__':
    check_files()
