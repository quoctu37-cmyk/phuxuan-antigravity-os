import json
from google_connector import authenticate_google
from googleapiclient.discovery import build

def create_and_migrate():
    creds = authenticate_google()
    if not creds:
        print("Lỗi xác thực Google.")
        return
    
    sheets_service = build('sheets', 'v4', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)
    
    source_spreadsheet_id = '1uawo1AoedhmSTDIYxi0UbwALW5FFBVMDPDzEFl-UWso'
    
    try:
        print("1. Đang đọc dữ liệu danh mục thiết bị và cán bộ từ file gốc...")
        # Read the raw source sheet data
        result = sheets_service.spreadsheets().values().get(
            spreadsheetId=source_spreadsheet_id,
            range='Bảng tổng hợp!A6:Y40'
        ).execute()
        rows = result.get('values', [])
        
        if not rows:
            print("Không đọc được dữ liệu gốc.")
            return
            
        # Parse project locations (row 6) and managers (row 7)
        project_locations = [col for col in rows[0][4:] if col] # Row 6 columns 4+
        managers = [col for col in rows[1][4:] if col] # Row 7 columns 4+
        
        # Parse equipment list (STT, Name, Unit, Total Imported) from rows 3+
        equipments = []
        for row in rows[2:]:
            if len(row) >= 4 and row[0] and row[1] and row[1] != "CÁN BỘ PHỤ TRÁCH":
                # Skip category headers like "I", "II", "III"
                if row[0] in ["I", "II", "III", "IV"]:
                    continue
                equipments.append({
                    "stt": row[0],
                    "name": row[1],
                    "unit": row[2] if len(row) > 2 else "Cái",
                    "total_imported": row[3] if len(row) > 3 else "0"
                })
        
        print(f"Đã đọc xong: {len(project_locations)} dự án, {len(managers)} quản lý, và {len(equipments)} thiết bị.")
        
        print("\n2. Đang tạo tệp Google Sheets tự động mới (PX-EMS)...")
        # Create a new spreadsheet
        spreadsheet_body = {
            'properties': {
                'title': 'PHẦN MỀM QUẢN LÝ THIẾT BỊ PHÚ XUÂN (PX-EMS) - TỰ ĐỘNG HÓA'
            },
            'sheets': [
                {'properties': {'title': '01_Danh_Muc'}},
                {'properties': {'title': '02_Nhat_Ky_Phat_Sinh'}},
                {'properties': {'title': '03_Bang_Tong_Hop'}}
            ]
        }
        
        new_sheet = sheets_service.spreadsheets().create(body=spreadsheet_body, fields='spreadsheetId').execute()
        new_spreadsheet_id = new_sheet.get('spreadsheetId')
        print(f"[OK] Đã tạo thành công tệp mới với ID: {new_spreadsheet_id}")
        
        # 3. Write data to '01_Danh_Muc'
        print("\n3. Đang ghi dữ liệu vào tab '01_Danh_Muc'...")
        danh_muc_values = [["STT", "Mã Thiết Bị", "Tên Thiết Bị", "ĐVT", "Định Mức An Toàn", "Tổng Nhập"]]
        for i, eq in enumerate(equipments):
            eq_code = f"TB-{str(i+1).zfill(3)}"
            danh_muc_values.append([eq['stt'], eq_code, eq['name'], eq['unit'], 2, eq['total_imported']])
            
        sheets_service.spreadsheets().values().update(
            spreadsheetId=new_spreadsheet_id,
            range='01_Danh_Muc!A1',
            valueInputOption='USER_ENTERED',
            body={'values': danh_muc_values}
        ).execute()
        
        # 4. Write headers to '02_Nhat_Ky_Phat_Sinh'
        print("4. Đang ghi tiêu đề vào tab '02_Nhat_Ky_Phat_Sinh'...")
        nhat_ky_headers = [["Ngày Ghi Sổ", "Mã Phiếu", "Loại Giao Dịch", "Dự Án Nguồn / Kho", "Dự Án Đích đến", "Mã Thiết Bị", "Tên Thiết Bị", "Số Lượng", "Cán Bộ Nhận bàn giao", "Ghi Chú"]]
        
        # Write some demo data of past allocations so it is not completely empty
        # We can simulate allocations based on their current sheet allocations
        demo_nhat_ky = list(nhat_ky_headers)
        
        # Scan through the allocation matrix and generate corresponding transactions
        # to populate '02_Nhat_Ky_Phat_Sinh' automatically!
        ticket_counter = 1
        for row_idx, row in enumerate(rows[2:]):
            if len(row) >= 4 and row[0] and row[1] and row[1] != "CÁN BỘ PHỤ TRÁCH" and row[0] not in ["I", "II", "III"]:
                eq_name = row[1]
                eq_code = f"TB-{str(ticket_counter).zfill(3)}" # Dummy code map
                eq_unit = row[2] if len(row) > 2 else "Cái"
                
                # Check allocations across columns
                for col_idx, col_val in enumerate(row[4:]):
                    if col_val and col_val.strip().isdigit() and int(col_val.strip()) > 0:
                        qty = int(col_val.strip())
                        proj_dest = project_locations[col_idx] if col_idx < len(project_locations) else "Mũi thi công"
                        manager_name = managers[col_idx] if col_idx < len(managers) else "Cán bộ phụ trách"
                        
                        ticket_code = f"XK-{str(ticket_counter).zfill(4)}"
                        demo_nhat_ky.append([
                            "2026-05-29",
                            ticket_code,
                            "Xuất Kho",
                            "Kho Tổng Phú Xuân",
                            proj_dest,
                            eq_code,
                            eq_name,
                            qty,
                            manager_name,
                            "Khởi tạo phân bổ ban đầu tự động"
                        ])
                        ticket_counter += 1
                        
        sheets_service.spreadsheets().values().update(
            spreadsheetId=new_spreadsheet_id,
            range='02_Nhat_Ky_Phat_Sinh!A1',
            valueInputOption='USER_ENTERED',
            body={'values': demo_nhat_ky}
        ).execute()
        
        # 5. Write headers to '03_Bang_Tong_Hop'
        print("5. Đang ghi tiêu đề và khung dữ liệu vào tab '03_Bang_Tong_Hop'...")
        # Columns: STT, Mã Thiết Bị, Tên Thiết Bị, ĐVT, Tổng Nhập, [list of project locations...]
        bang_tong_hop_headers = [
            ["BẢNG TỔNG HỢP CÔNG CỤ DỤNG CỤ CẦM TAY DỰ ÁN (HỆ THỐNG TỰ ĐỘNG HÓA)"],
            [],
            ["STT", "Mã Thiết Bị", "Tên Thiết Bị", "ĐVT", "Tổng Nhập"] + project_locations,
            ["CÁN BỘ PHỤ TRÁCH", "", "", "", ""] + managers
        ]
        
        # Add equipment rows, but leave allocations blank.
        # When Apps Script runs, it will calculate these blank values automatically!
        for i, eq in enumerate(equipments):
            eq_code = f"TB-{str(i+1).zfill(3)}"
            bang_tong_hop_headers.append([eq['stt'], eq_code, eq['name'], eq['unit'], eq['total_imported']])
            
        sheets_service.spreadsheets().values().update(
            spreadsheetId=new_spreadsheet_id,
            range='03_Bang_Tong_Hop!A1',
            valueInputOption='USER_ENTERED',
            body={'values': bang_tong_hop_headers}
        ).execute()
        
        print("\n=== HOÀN THÀNH KHOỞI TẠO & DI CƯ DỮ LIỆU ===")
        print(f"Bản sao tự động mới đã được tạo tại link sau:")
        print(f"👉 https://docs.google.com/spreadsheets/d/{new_spreadsheet_id}/edit")
        print("\nHãy đọc hướng dẫn trong tin nhắn để copy-paste mã Google Apps Script để kích hoạt phần mềm!")
        
    except Exception as e:
        print(f"Đã xảy ra lỗi trong quá trình di cư: {e}")

if __name__ == '__main__':
    create_and_migrate()
