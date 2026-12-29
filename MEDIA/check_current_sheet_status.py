import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def check_status():
    creds = authenticate_google()
    if not creds:
        print("Lỗi xác thực.")
        return
        
    sheets_service = build('sheets', 'v4', credentials=creds)
    spreadsheet_id = '1KwfUgltx6qY_KMsZ487MVnmgkLmUGpJKC2b2YSAFA2k'
    
    try:
        print(f"Đang kiểm tra bảng tính ID: {spreadsheet_id}...")
        meta = sheets_service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
        print("Bảng tính tồn tại!")
        print(f"Tiêu đề: {meta.get('properties', {}).get('title')}")
        print("Các tab hiện có:")
        for sheet in meta.get('sheets', []):
            title = sheet.get('properties', {}).get('title')
            print(f"- Tab: {title}")
            
            # Read first few rows of each tab
            result = sheets_service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id,
                range=f"'{title}'!A1:C5"
            ).execute()
            values = result.get('values', [])
            print(f"  Số dòng đọc được (A1:C5): {len(values)}")
            for idx, row in enumerate(values):
                print(f"    Dòng {idx+1}: {row}")
                
    except Exception as e:
        print(f"Lỗi khi đọc bảng tính: {e}")

if __name__ == '__main__':
    check_status()
