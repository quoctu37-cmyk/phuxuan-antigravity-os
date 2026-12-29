import sys
import io
import os
from google_connector import authenticate_google
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def find_or_create_folder(drive_service, folder_name):
    """Finds a folder by name or creates it if it doesn't exist."""
    try:
        query = f"mimeType = 'application/vnd.google-apps.folder' and name = '{folder_name}' and trashed = false"
        results = drive_service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])
        
        if items:
            print(f"[+] Thư mục '{folder_name}' đã tồn tại trên Drive với ID: {items[0]['id']}")
            return items[0]['id']
        else:
            print(f"[-] Không tìm thấy thư mục '{folder_name}'. Tiến hành tạo mới...")
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            folder = drive_service.files().create(body=folder_metadata, fields='id').execute()
            print(f"[+] Đã tạo thành công thư mục '{folder_name}' với ID: {folder.get('id')}")
            return folder.get('id')
    except Exception as e:
        print(f"Lỗi khi tìm/tạo thư mục: {e}")
        return None

def upload_to_drive_as_doc(drive_service, local_file_path, doc_title, parent_folder_id):
    """Uploads a local markdown file and converts it into a Google Doc inside the specified folder."""
    if not os.path.exists(local_file_path):
        print(f"[!] Không tìm thấy tệp nội bộ tại: {local_file_path}")
        return
        
    try:
        # Check if a file with the same name already exists in the folder to overwrite/update or create
        query = f"name = '{doc_title}' and '{parent_folder_id}' in parents and trashed = false"
        results = drive_service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])
        
        file_metadata = {
            'name': doc_title,
            'mimeType': 'application/vnd.google-apps.document',
            'parents': [parent_folder_id]
        }
        
        media = MediaFileUpload(local_file_path, mimetype='text/plain', resumable=True)
        
        if items:
            file_id = items[0]['id']
            print(f"[~] Đang cập nhật nội dung cho tệp '{doc_title}' đã tồn tại (ID: {file_id})...")
            # For update, we don't need 'parents' in metadata, and we call update
            drive_service.files().update(
                fileId=file_id,
                media_body=media
            ).execute()
            print(f"[+] Đã cập nhật thành công tệp '{doc_title}'!")
        else:
            print(f"[+] Đang tải lên tệp mới '{doc_title}'...")
            file = drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id'
            ).execute()
            print(f"[+] Đã tải lên thành công tệp mới '{doc_title}' với ID: {file.get('id')}")
            
    except Exception as e:
        print(f"Lỗi khi tải tệp lên Drive: {e}")

def main():
    print("=== ĐANG BẮT ĐẦU ĐỒNG BỘ TÀI LIỆU SANG NOTEBOOKLM TRÊN DRIVE ===")
    
    # 1. Authenticate with Google
    creds = authenticate_google()
    if not creds:
        print("[LỖI] Không thể xác thực tài khoản Google.")
        return
        
    drive_service = build('drive', 'v3', credentials=creds)
    
    # 2. Find or create the 'Tài liệu NotebookLM' folder
    folder_name = "Tài liệu NotebookLM"
    folder_id = find_or_create_folder(drive_service, folder_name)
    if not folder_id:
        print("[LỖI] Không thể tạo hoặc truy cập thư mục đích.")
        return
        
    # 3. Define the list of files to upload
    files_to_sync = [
        {
            'path': r'c:\Users\QUOC TU\Documents\antigravity\MEDIA\Huong_Dan_Su_Dung_PX_EMS.md',
            'title': '01. Hướng Dẫn Sử Dụng Phần Mềm Kho PX-EMS'
        },
        {
            'path': r'c:\Users\QUOC TU\Documents\antigravity\MEDIA\BAO_CAO\Bao_Cao_Nghiem_Thu.md',
            'title': '02. Báo Cáo Nghiệm Thu Tổng Thể Cả Hai Dự Án'
        },
        {
            'path': r'c:\Users\QUOC TU\Documents\antigravity\MEDIA\TICTOK\README.md',
            'title': '03. Cẩm Nang Xây Kênh & Hướng Dẫn TikTok Growth Suite'
        }
    ]
    
    # 4. Upload and convert each file
    print("\n--- TIẾN HÀNH TẢI VÀ CHUYỂN ĐỔI FILE SANG GOOGLE DOCS ---")
    for file_info in files_to_sync:
        upload_to_drive_as_doc(
            drive_service=drive_service,
            local_file_path=file_info['path'],
            doc_title=file_info['title'],
            parent_folder_id=folder_id
        )
        
    print("\n[✔] HOÀN THÀNH QUY TRÌNH ĐỒNG BỘ TÀI LIỆU NOTEBOOKLM!")
    print(f"👉 Bây giờ anh/chị có thể truy cập Google Drive của mình, mở thư mục '{folder_name}' để xem các tài liệu dạng Google Docs đã được tạo.")
    print("👉 Sau đó, mở https://notebooklm.google.com và thêm nguồn từ thư mục này là xong!")

if __name__ == '__main__':
    main()
