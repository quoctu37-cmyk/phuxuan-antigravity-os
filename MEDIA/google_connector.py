import os.path
import sys
import io

# Thiết lập mã hóa UTF-8 cho console đầu ra trên Windows để tránh UnicodeEncodeError
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
# Scopes required: full access to Drive, Sheets, Docs, Slides, and Apps Script Projects
SCOPES = [
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/presentations',
    'https://www.googleapis.com/auth/script.projects'
]

def authenticate_google():
    """Authenticates the user with Google APIs and returns credentials.
    Looks for credentials.json in the current directory and creates token.json on success.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired Google credentials...")
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("\n[LỖI CHÍ MẠNG] Không tìm thấy tệp credentials.json trong thư mục!")
                print("Vui lòng tải tệp credentials.json từ Google Cloud Console về và đặt vào đây.")
                print("Đọc hướng dẫn chi tiết trong tin nhắn chat để biết cách lấy tệp này.")
                return None
            
            print("Opening browser for OAuth 2.0 authentication flow...")
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
            
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
            print("Authentication successful! token.json has been saved.")
            
    return creds

def test_drive_connection(creds):
    """Lists the top 10 files in Google Drive to verify connection."""
    try:
        service = build('drive', 'v3', credentials=creds)
        print("\n=== ĐANG KẾT NỐI GOOGLE DRIVE ===")
        results = service.files().list(
            pageSize=10, fields="nextPageToken, files(id, name)").execute()
        items = results.get('files', [])

        if not items:
            print('Không tìm thấy tệp tin nào trên Google Drive của bạn.')
            return
        
        print('Top 10 tệp tin gần nhất của bạn:')
        for item in items:
            print(f"- {item['name']} (ID: {item['id']})")
    except HttpError as error:
        print(f'Đã xảy ra lỗi khi kết nối Drive: {error}')

def read_google_sheet(creds, spreadsheet_id, range_name):
    """Reads data from a specified Google Sheet range."""
    try:
        service = build('sheets', 'v4', credentials=creds)
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
        values = result.get('values', [])

        print(f"\n=== ĐANG ĐỌC GOOGLE SHEET (ID: {spreadsheet_id}) ===")
        if not values:
            print('Không tìm thấy dữ liệu.')
            return []
        
        for row in values:
            print(row)
        return values
    except HttpError as error:
        print(f'Đã xảy ra lỗi khi đọc Sheet: {error}')
        return None

def read_google_doc(creds, document_id):
    """Reads text content from a specified Google Document."""
    try:
        service = build('docs', 'v1', credentials=creds)
        doc = service.documents().get(documentId=document_id).execute()
        print(f"\n=== ĐANG ĐỌC GOOGLE DOC: {doc.get('title')} ===")
        
        content = doc.get('body').get('content')
        text = ""
        for element in content:
            if 'paragraph' in element:
                elements = element.get('paragraph').get('elements')
                for elem in elements:
                    if 'textRun' in elem:
                        text += elem.get('textRun').get('content')
        
        print(text)
        return text
    except HttpError as error:
        print(f'Đã xảy ra lỗi khi đọc Doc: {error}')
        return None

def read_google_slide(creds, presentation_id):
    """Reads elements from a specified Google Slides presentation."""
    try:
        service = build('slides', 'v1', credentials=creds)
        presentation = service.presentations().get(presentationId=presentation_id).execute()
        slides = presentation.get('slides', [])
        
        print(f"\n=== ĐANG ĐỌC GOOGLE SLIDE: {presentation.get('title')} ===")
        print(f"Bản thuyết trình có {len(slides)} trang slide.")
        
        for i, slide in enumerate(slides):
            print(f"  Slide #{i + 1} (ID: {slide.get('objectId')})")
        return presentation
    except HttpError as error:
        print(f'Đã xảy ra lỗi khi đọc Slide: {error}')
        return None

if __name__ == '__main__':
    print("=== TRÌNH KẾT NỐI GOOGLE WORKSPACE API ===")
    creds = authenticate_google()
    if creds:
        print("\n[OK] Kết nối thành công với tài khoản Google của bạn!")
        test_drive_connection(creds)
        print("\nĐể sử dụng Sheets, Docs hoặc Slides, bạn có thể gọi hàm:")
        print("  read_google_sheet(creds, 'SPREADSHEET_ID', 'Sheet1!A1:C10')")
        print("  read_google_doc(creds, 'DOCUMENT_ID')")
        print("  read_google_slide(creds, 'PRESENTATION_ID')")
