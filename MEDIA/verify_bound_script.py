import sys
import io
from google_connector import authenticate_google
from googleapiclient.discovery import build

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def verify_script():
    creds = authenticate_google()
    if not creds:
        return
        
    script_service = build('script', 'v1', credentials=creds)
    project_id = '1RNyIeTL5pcaf8Zy-_Ms2usWspnGJgqj-u5D6c0Ia8i2d5AG0-n7cCjuz'
    
    try:
        print(f"Reading Apps Script project {project_id}...")
        project = script_service.projects().get(scriptId=project_id).execute()
        print(f"Project Title: {project.get('title')}")
        print(f"Parent ID: {project.get('parentId')}")
        
        content = script_service.projects().getContent(scriptId=project_id).execute()
        print("Files in project:")
        for f in content.get('files', []):
            print(f"- Name: {f.get('name')}, Type: {f.get('type')}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    verify_script()
