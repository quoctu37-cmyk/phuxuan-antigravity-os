import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def find_projects():
    creds = authenticate_google()
    if not creds:
        return
        
    drive_service = build('drive', 'v3', credentials=creds)
    
    try:
        print("Searching for PX-EMS files in Drive...")
        results = drive_service.files().list(
            q="name contains 'PX-EMS' or name contains 'PHÚ XUÂN'",
            pageSize=50,
            fields="nextPageToken, files(id, name, mimeType, parents)"
        ).execute()
        items = results.get('files', [])
        
        print(f"Found {len(items)} matching files:")
        for item in items:
            print(f"- Name: {item['name']} | ID: {item['id']} | MimeType: {item['mimeType']} | Parents: {item.get('parents')}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    find_projects()
