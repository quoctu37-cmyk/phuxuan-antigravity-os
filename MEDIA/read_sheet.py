import json
from google_connector import authenticate_google
from googleapiclient.discovery import build

def fetch_and_save_data():
    creds = authenticate_google()
    if not creds:
        print("Authentication failed.")
        return
    
    service = build('sheets', 'v4', credentials=creds)
    spreadsheet_id = '1uawo1AoedhmSTDIYxi0UbwALW5FFBVMDPDzEFl-UWso'
    
    try:
        print("Reading Google Sheet data...")
        
        # Read the 'Bảng tổng hợp' sheet values from A1 to Y40
        result = service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range='Bảng tổng hợp!A1:Y40'
        ).execute()
        values = result.get('values', [])
        
        # Save to JSON for analysis
        with open('sheet_data.json', 'w', encoding='utf-8') as f:
            json.dump(values, f, ensure_ascii=False, indent=2)
            
        print(f"Success! Read {len(values)} rows and saved to sheet_data.json.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    fetch_and_save_data()
