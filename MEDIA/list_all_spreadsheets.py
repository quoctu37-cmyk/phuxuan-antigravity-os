import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def list_all_spreadsheets():
    creds = authenticate_google()
    if not creds:
        print("Lỗi xác thực.")
        return
        
    drive_service = build('drive', 'v3', credentials=creds)
    
    try:
        print("Đang quét toàn bộ Google Drive để tìm các tệp Google Sheets...")
        results = drive_service.files().list(
            q="mimeType = 'application/vnd.google-apps.spreadsheet'",
            pageSize=100,
            fields="nextPageToken, files(id, name, createdTime)"
        ).execute()
        items = results.get('files', [])

        if not items:
            print('Không tìm thấy tệp Google Sheets nào.')
            return
        
        print('\nDanh sách các tệp Google Sheets tìm thấy:')
        for item in items:
            print(f"- Tên: {item['name']} (ID: {item['id']}) | Created: {item.get('createdTime')}")
            
    except Exception as e:
        print(f"Lỗi: {e}")

if __name__ == '__main__':
    list_all_spreadsheets()
