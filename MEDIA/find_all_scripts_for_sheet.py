import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def find_bound_scripts():
    creds = authenticate_google()
    if not creds:
        return
        
    drive_service = build('drive', 'v3', credentials=creds)
    sheet_id = '1KwfUgltx6qY_KMsZ487MVnmgkLmUGpJKC2b2YSAFA2k'
    
    try:
        print(f"Quét toàn bộ Drive để tìm các tệp có parent là Sheet {sheet_id}...")
        # A bound script is located inside the spreadsheet container, sometimes listed in parents as the sheet ID
        query = f"'{sheet_id}' in parents"
        results = drive_service.files().list(
            q=query,
            pageSize=50,
            fields="nextPageToken, files(id, name, mimeType)"
        ).execute()
        items = results.get('files', [])
        
        print(f"Tìm thấy {len(items)} tệp con:")
        for item in items:
            print(f"- Tên: {item['name']} | ID: {item['id']} | MimeType: {item['mimeType']}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    find_bound_scripts()
