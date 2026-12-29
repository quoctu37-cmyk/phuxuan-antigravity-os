import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def check_headers():
    creds = authenticate_google()
    if not creds:
        return
        
    sheets_service = build('sheets', 'v4', credentials=creds)
    spreadsheet_id = '1KwfUgltx6qY_KMsZ487MVnmgkLmUGpJKC2b2YSAFA2k'
    
    try:
        print("--- 01_Danh_Muc Row 1 ---")
        res1 = sheets_service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id, range='01_Danh_Muc!A1:Z1'
        ).execute()
        print(res1.get('values', [[]])[0])
        
        print("--- 02_Nhat_Ky_Phat_Sinh Row 1 ---")
        res2 = sheets_service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id, range='02_Nhat_Ky_Phat_Sinh!A1:Z1'
        ).execute()
        print(res2.get('values', [[]])[0])
        
        print("--- 03_Bang_Tong_Hop Row 3 ---")
        res3 = sheets_service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id, range='03_Bang_Tong_Hop!A3:Z3'
        ).execute()
        print(res3.get('values', [[]])[0])
        
        print("--- 03_Bang_Tong_Hop Row 4 ---")
        res4 = sheets_service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id, range='03_Bang_Tong_Hop!A4:Z4'
        ).execute()
        print(res4.get('values', [[]])[0])
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_headers()
