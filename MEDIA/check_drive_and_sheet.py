import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def check_drive_and_sheet():
    creds = authenticate_google()
    if not creds:
        print("[!] Không thể kết nối tài khoản Google.")
        return
        
    drive_service = build('drive', 'v3', credentials=creds)
    sheets_service = build('sheets', 'v4', credentials=creds)
    
    # 1. Check Folder contents on Drive
    print("=== KIỂM TRA THƯ MỤC NOTEBOOKLM TRÊN DRIVE ===")
    try:
        query_folder = "mimeType = 'application/vnd.google-apps.folder' and name = 'Tài liệu NotebookLM' and trashed = false"
        folders = drive_service.files().list(q=query_folder, fields="files(id, name)").execute().get('files', [])
        
        if not folders:
            print("[-] Chưa tìm thấy thư mục 'Tài liệu NotebookLM'.")
        else:
            folder_id = folders[0]['id']
            print(f"[+] Thư mục 'Tài liệu NotebookLM' tồn tại. ID: {folder_id}")
            
            # List files inside this folder
            query_files = f"'{folder_id}' in parents and trashed = false"
            files = drive_service.files().list(q=query_files, fields="files(id, name, mimeType)").execute().get('files', [])
            print(f"[+] Tìm thấy {len(files)} tệp tin trong thư mục:")
            for f in files:
                print(f"  - Tên: {f['name']} | Loại: {f['mimeType']} | ID: {f['id']}")
    except Exception as e:
        print(f"[!] Lỗi khi kiểm tra Drive: {e}")
        
    # 2. Check Spreadsheet PX-EMS Status
    print("\n=== KIỂM TRA TRẠNG THÁI GOOGLE SHEETS PX-EMS ===")
    spreadsheet_id = '1KwfUgltx6qY_KMsZ487MVnmgkLmUGpJKC2b2YSAFA2k'
    try:
        meta = sheets_service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
        print(f"[+] Bảng tính PX-EMS hoạt động tốt! Tiêu đề: {meta.get('properties', {}).get('title')}")
        
        # Read the first transaction of 02_Nhat_Ky_Phat_Sinh to make sure it's valid
        res = sheets_service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range='02_Nhat_Ky_Phat_Sinh!A1:J3'
        ).execute()
        rows = res.get('values', [])
        print(f"[+] Số giao dịch kiểm tra: {len(rows) - 1} dòng dữ liệu mẫu.")
        for i, row in enumerate(rows):
            print(f"  - Dòng {i+1}: {row}")
            
    except Exception as e:
        print(f"[!] Lỗi khi kiểm tra Google Sheet: {e}")

if __name__ == '__main__':
    check_drive_and_sheet()
