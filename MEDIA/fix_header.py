import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def fix():
    creds = authenticate_google()
    if not creds:
        return
        
    sheets_service = build('sheets', 'v4', credentials=creds)
    spreadsheet_id = '1KwfUgltx6qY_KMsZ487MVnmgkLmUGpJKC2b2YSAFA2k'
    
    try:
        print("Fixing A1 in 02_Nhat_Ky_Phat_Sinh...")
        sheets_service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range='02_Nhat_Ky_Phat_Sinh!A1',
            valueInputOption='USER_ENTERED',
            body={'values': [['Ngày Phát Sinh']]}
        ).execute()
        print("Success! Fixed header.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    fix()
