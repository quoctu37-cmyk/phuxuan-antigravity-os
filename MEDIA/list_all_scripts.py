from google_connector import authenticate_google
from googleapiclient.discovery import build

def list_all_scripts():
    creds = authenticate_google()
    if not creds:
        print("Lỗi xác thực.")
        return
        
    drive_service = build('drive', 'v3', credentials=creds)
    
    try:
        print("Đang quét toàn bộ Google Drive để tìm các tệp Apps Script...")
        # Search for all script files
        results = drive_service.files().list(
            q="mimeType = 'application/vnd.google-apps.script'",
            pageSize=50,
            fields="nextPageToken, files(id, name, parents)"
        ).execute()
        items = results.get('files', [])

        if not items:
            print('Không tìm thấy tệp Apps Script nào.')
            return
        
        print('\nDanh sách các tệp Apps Script tìm thấy:')
        for item in items:
            print(f"- Tên: {item['name']} (ID: {item['id']}) | Parents: {item.get('parents')}")
            
    except Exception as e:
        print(f"Lỗi: {e}")

if __name__ == '__main__':
    list_all_scripts()
