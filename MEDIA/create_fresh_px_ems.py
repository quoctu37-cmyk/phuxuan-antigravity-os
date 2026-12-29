import sys
import io
import time
from google_connector import authenticate_google
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Set console encoding to UTF-8
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# The exact Apps Script code to inject
CODE_GS = """/**
 * PHẦN MỀM QUẢN LÝ THIẾT BỊ PHÚ XUÂN (PX-EMS) - ENGINE TỰ ĐỘNG HÓA
 */

function onOpen() {
  var ui = SpreadsheetApp.getUi();
  ui.createMenu('🚀 Phú Xuân Pro')
    .addItem('1. Mở Form Nhập Giao Dịch', 'showSidebar')
    .addItem('2. Đồng Bộ & Tính Toán Tồn Kho', 'recalculateInventory')
    .addItem('3. Xuất Báo Cáo Kiểm Kê PDF', 'exportPDF')
    .addToUi();
}

function onEdit(e) {
  var sheet = e.source.getActiveSheet();
  var sheetName = sheet.getName();
  if (sheetName === '02_Nhat_Ky_Phat_Sinh') {
    recalculateInventory();
  }
}

function showSidebar() {
  var html = HtmlService.createTemplateFromFile('Sidebar')
    .evaluate()
    .setTitle('PX-EMS: Ghi Nhận Phiếu Kho')
    .setWidth(340);
  SpreadsheetApp.getUi().showSidebar(html);
}

function getDropdownData() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  
  var dmSheet = ss.getSheetByName('01_Danh_Muc');
  var dmData = dmSheet.getRange(2, 2, dmSheet.getLastRow() - 1, 2).getValues();
  var equipments = dmData.map(function(row) {
    return { code: row[0], name: row[1] };
  });
  
  var thSheet = ss.getSheetByName('03_Bang_Tong_Hop');
  var headerProj = thSheet.getRange(3, 6, 1, thSheet.getLastColumn() - 5).getValues()[0];
  var headerMgrs = thSheet.getRange(4, 6, 1, thSheet.getLastColumn() - 5).getValues()[0];
  
  var locations = [];
  for (var i = 0; i < headerProj.length; i++) {
    if (headerProj[i]) {
      locations.push({
        project: headerProj[i],
        manager: headerMgrs[i] || 'Cán bộ phụ trách'
      });
    }
  }
  
  return {
    equipments: equipments,
    locations: locations
  };
}

function addTransaction(date, type, fromLoc, toLoc, itemCode, itemName, qty, manager, note) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName('02_Nhat_Ky_Phat_Sinh');
  
  var lastRow = sheet.getLastRow();
  var prefix = (type === 'Nhập Kho') ? 'NK-' : (type === 'Xuất Kho' ? 'XK-' : 'DC-');
  var ticketNum = lastRow;
  var ticketCode = prefix + String(ticketNum).padStart(4, '0');
  
  sheet.appendRow([
    date,
    ticketCode,
    type,
    fromLoc,
    toLoc,
    itemCode,
    itemName,
    parseInt(qty),
    manager,
    note
  ]);
  
  recalculateInventory();
  return "Ghi sổ phiếu " + ticketCode + " thành công!";
}

function recalculateInventory() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var nkSheet = ss.getSheetByName('02_Nhat_Ky_Phat_Sinh');
  var thSheet = ss.getSheetByName('03_Bang_Tong_Hop');
  
  if (!nkSheet || !thSheet) return;
  
  var nkData = nkSheet.getRange(2, 1, nkSheet.getLastRow() - 1, 9).getValues();
  
  var lastRowTH = thSheet.getLastRow();
  var lastColTH = thSheet.getLastColumn();
  var thItems = thSheet.getRange(5, 2, lastRowTH - 4, 1).getValues();
  var thHeaders = thSheet.getRange(3, 6, 1, lastColTH - 5).getValues()[0];
  
  var itemIndexMap = {};
  thItems.forEach(function(row, idx) {
    itemIndexMap[row[0]] = idx + 5;
  });
  
  var projIndexMap = {};
  thHeaders.forEach(function(proj, idx) {
    projIndexMap[proj] = idx + 6;
  });
  
  var matrix = [];
  for (var r = 0; r < thItems.length; r++) {
    var colArray = [];
    for (var c = 0; c < thHeaders.length; c++) {
      colArray.push("");
    }
    matrix.push(colArray);
  }
  
  nkData.forEach(function(row) {
    var type = row[2];
    var fromLoc = row[3];
    var toLoc = row[4];
    var itemCode = row[5];
    var qty = parseInt(row[7]) || 0;
    
    if (itemCode in itemIndexMap) {
      var rowIdx = itemIndexMap[itemCode] - 5;
      
      if (fromLoc in projIndexMap && (type === 'Xuất Kho' || type === 'Điều Chuyển')) {
        var colIdx = projIndexMap[fromLoc] - 6;
        var current = parseInt(matrix[rowIdx][colIdx]) || 0;
        matrix[rowIdx][colIdx] = String(current - qty);
      }
      
      if (toLoc in projIndexMap && (type === 'Nhập Kho' || type === 'Xuất Kho' || type === 'Điều Chuyển')) {
        var colIdx = projIndexMap[toLoc] - 6;
        var current = parseInt(matrix[rowIdx][colIdx]) || 0;
        matrix[rowIdx][colIdx] = String(current + qty);
      }
    }
  });
  
  thSheet.getRange(5, 6, matrix.length, matrix[0].length).setValues(matrix);
  SpreadsheetApp.getActiveSpreadsheet().toast("Đã đồng bộ hóa dữ liệu thành công!", "PX-EMS", 3);
}

function exportPDF() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName('03_Bang_Tong_Hop');
  
  var url = ss.getUrl().replace(/edit$/, '') + 'export?';
  var exportOptions = {
    exportFormat: 'pdf',
    format: 'pdf',
    size: 'letter',
    portrait: 'false',
    fitw: 'true',
    gridlines: 'true',
    printtitle: 'false',
    sheetnames: 'false',
    fzr: 'false',
    gid: sheet.getSheetId()
  };
  
  var urlParts = [];
  for (var key in exportOptions) {
    urlParts.push(key + '=' + exportOptions[key]);
  }
  var exportUrl = url + urlParts.join('&');
  
  var response = UrlFetchApp.fetch(exportUrl, {
    headers: {
      'Authorization': 'Bearer ' +  ScriptApp.getOAuthToken(),
      'Mute-Http-Exceptions': true
    }
  });
  
  var blob = response.getBlob().setName("Báo_Cáo_CCDC_Phú_Xuân_" + Utilities.formatDate(new Date(), "GMT+7", "yyyyMMdd_HHmmss") + ".pdf");
  var file = DriveApp.createFile(blob);
  SpreadsheetApp.getUi().alert("Tạo báo cáo thành công!\\nĐã lưu tệp PDF vào Google Drive của bạn:\\n" + file.getUrl());
}
"""

SIDEBAR_HTML = """<!DOCTYPE html>
<html>
<head>
  <base target="_top">
  <style>
    body {
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      background-color: #0B0E14;
      color: #F3F4F6;
      padding: 15px;
    }
    .form-group {
      display: flex;
      flex-direction: column;
      margin-bottom: 12px;
    }
    label {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      color: #9CA3AF;
      margin-bottom: 4px;
      letter-spacing: 0.5px;
    }
    input, select, textarea {
      background-color: rgba(255,255,255,0.05);
      border: 1px solid rgba(255,255,255,0.1);
      border-radius: 8px;
      padding: 8px 10px;
      color: #fff;
      font-size: 13px;
      outline: none;
      transition: 0.3s;
    }
    input:focus, select:focus, textarea:focus {
      border-color: #25F4EE;
      box-shadow: 0 0 8px rgba(37,244,238,0.2);
    }
    .btn {
      background: linear-gradient(90deg, #FE2C55, #FF4D74);
      color: white;
      border: none;
      border-radius: 8px;
      padding: 10px;
      font-weight: 700;
      cursor: pointer;
      width: 100%;
      margin-top: 15px;
      font-size: 14px;
      box-shadow: 0 0 10px rgba(254,44,85,0.3);
      transition: 0.3s;
    }
    .btn:hover {
      transform: translateY(-1px);
      box-shadow: 0 0 15px rgba(254,44,85,0.5);
    }
    .loading {
      font-size: 12px;
      color: #25F4EE;
      text-align: center;
      margin-top: 10px;
      display: none;
    }
  </style>
</head>
<body>
  <div style="font-weight: 800; font-size: 16px; margin-bottom: 15px; color: #25F4EE;">🎬 Ghi Phiếu Phát Sinh</div>
  
  <div class="form-group">
    <label>Ngày Phát Sinh</label>
    <input type="date" id="tx-date">
  </div>
  
  <div class="form-group">
    <label>Loại Giao Dịch</label>
    <select id="tx-type" onchange="toggleLocations()">
      <option value="Xuất Kho">Xuất Kho (Phân bổ dự án)</option>
      <option value="Nhập Kho">Nhập Kho (Nhập thêm hàng)</option>
      <option value="Điều Chuyển">Điều Chuyển (Giữa các mũi)</option>
    </select>
  </div>
  
  <div class="form-group" id="from-group">
    <label>Dự Án Nguồn / Kho Xuất</label>
    <select id="tx-from">
      <option value="Kho Tổng Phú Xuân">Kho Tổng Phú Xuân</option>
    </select>
  </div>
  
  <div class="form-group" id="to-group">
    <label>Dự Án Đích / Cán Bộ Nhận</label>
    <select id="tx-to">
    </select>
  </div>
  
  <div class="form-group">
    <label>Chọn Thiết Bị / Vật Tư</label>
    <select id="tx-item">
    </select>
  </div>
  
  <div class="form-group">
    <label>Số Lượng</label>
    <input type="number" id="tx-qty" min="1" value="1">
  </div>
  
  <div class="form-group">
    <label>Ghi Chú</label>
    <textarea id="tx-note" rows="2" placeholder="Nhập ghi chú..."></textarea>
  </div>
  
  <button class="btn" onclick="submitForm()">GHI SỔ PHIẾU KHO</button>
  <div class="loading" id="loader">Đang xử lý ghi sổ...</div>

  <script>
    var dropdownData = {};
    document.getElementById('tx-date').value = new Date().toISOString().substring(0, 10);
    
    google.script.run.withSuccessHandler(function(data) {
      dropdownData = data;
      var itemSelect = document.getElementById('tx-item');
      data.equipments.forEach(function(item) {
        var opt = document.createElement('option');
        opt.value = item.code;
        opt.text = item.code + " - " + item.name;
        itemSelect.add(opt);
      });
      
      var toSelect = document.getElementById('tx-to');
      var fromSelect = document.getElementById('tx-from');
      data.locations.forEach(function(loc) {
        var optTo = document.createElement('option');
        optTo.value = loc.project;
        optTo.text = loc.project + " (" + loc.manager + ")";
        toSelect.add(optTo);
        
        var optFrom = document.createElement('option');
        optFrom.value = loc.project;
        optFrom.text = loc.project + " (" + loc.manager + ")";
        fromSelect.add(optFrom);
      });
      
      var defaultOpt = document.createElement('option');
      defaultOpt.value = "Kho Tổng Phú Xuân";
      defaultOpt.text = "Kho Tổng Phú Xuân";
      defaultOpt.selected = true;
      fromSelect.add(defaultOpt, 0);
    }).getDropdownData();
    
    function toggleLocations() {
      var type = document.getElementById('tx-type').value;
      var fromSelect = document.getElementById('tx-from');
      if (type === 'Nhập Kho') {
        fromSelect.value = "Nhà Cung Cấp";
      } else if (type === 'Xuất Kho') {
        fromSelect.value = "Kho Tổng Phú Xuân";
      }
    }
    
    function submitForm() {
      var date = document.getElementById('tx-date').value;
      var type = document.getElementById('tx-type').value;
      var fromLoc = document.getElementById('tx-from').value;
      var toLoc = document.getElementById('tx-to').value;
      var itemCode = document.getElementById('tx-item').value;
      var itemSelect = document.getElementById('tx-item');
      var itemName = itemSelect.options[itemSelect.selectedIndex].text.split(" - ")[1];
      var qty = document.getElementById('tx-qty').value;
      var toSelect = document.getElementById('tx-to');
      var managerName = "Cán bộ phụ trách";
      try {
        managerName = toSelect.options[toSelect.selectedIndex].text.match(/\\(([^)]+)\\)/)[1];
      } catch(e) {}
      var note = document.getElementById('tx-note').value;
      
      if (!qty || qty <= 0) {
        alert("Vui lòng nhập số lượng hợp lệ!");
        return;
      }
      document.getElementById('loader').style.display = 'block';
      google.script.run.withSuccessHandler(function(res) {
        document.getElementById('loader').style.display = 'none';
        alert(res);
        document.getElementById('tx-qty').value = "1";
        document.getElementById('tx-note').value = "";
      }).addTransaction(date, type, fromLoc, toLoc, itemCode, itemName, qty, managerName, note);
    }
  </script>
</body>
</html>
"""

def create_and_inject():
    creds = authenticate_google()
    if not creds:
        print("Lỗi xác thực Google.")
        return
        
    sheets_service = build('sheets', 'v4', credentials=creds)
    script_service = build('script', 'v1', credentials=creds)
    
    source_spreadsheet_id = '1uawo1AoedhmSTDIYxi0UbwALW5FFBVMDPDzEFl-UWso'
    
    try:
        print("1. Đang đọc dữ liệu CCDC từ bảng tính cũ...")
        result = sheets_service.spreadsheets().values().get(
            spreadsheetId=source_spreadsheet_id,
            range='Bảng tổng hợp!A6:Y40'
        ).execute()
        rows = result.get('values', [])
        
        project_locations = [col for col in rows[0][4:] if col]
        managers = [col for col in rows[1][4:] if col]
        
        equipments = []
        for row in rows[2:]:
            if len(row) >= 4 and row[0] and row[1] and row[1] != "CÁN BỘ PHỤ TRÁCH":
                if row[0] in ["I", "II", "III"]:
                    continue
                equipments.append({
                    "stt": row[0],
                    "name": row[1],
                    "unit": row[2] if len(row) > 2 else "Cái",
                    "total_imported": row[3] if len(row) > 3 else "0"
                })
        
        print("\n2. Đang tạo bảng tính Google Sheets tự động mới hoàn toàn...")
        spreadsheet_body = {
            'properties': {
                'title': 'PHẦN MỀM QUẢN LÝ KHO PHÚ XUÂN (PX-EMS) - TỰ ĐỘNG HÓA CHUYÊN NGHIỆP'
            },
            'sheets': [
                {'properties': {'title': '01_Danh_Muc'}},
                {'properties': {'title': '02_Nhat_Ky_Phat_Sinh'}},
                {'properties': {'title': '03_Bang_Tong_Hop'}}
            ]
        }
        new_sheet = sheets_service.spreadsheets().create(body=spreadsheet_body, fields='spreadsheetId').execute()
        new_id = new_sheet.get('spreadsheetId')
        print(f"[OK] Bảng tính mới được tạo với ID: {new_id}")
        
        # 3. Write '01_Danh_Muc'
        print("\n3. Đang ghi dữ liệu vào tab '01_Danh_Muc'...")
        danh_muc_values = [["STT", "Mã Thiết Bị", "Tên Thiết Bị", "ĐVT", "Định Mức An Toàn", "Tổng Nhập"]]
        for i, eq in enumerate(equipments):
            eq_code = f"TB-{str(i+1).zfill(3)}"
            danh_muc_values.append([eq['stt'], eq_code, eq['name'], eq['unit'], 2, eq['total_imported']])
            
        sheets_service.spreadsheets().values().update(
            spreadsheetId=new_id,
            range='01_Danh_Muc!A1',
            valueInputOption='USER_ENTERED',
            body={'values': danh_muc_values}
        ).execute()
        
        # 4. Write '02_Nhat_Ky_Phat_Sinh'
        print("4. Đang ghi Sổ Nhật Ký phát sinh tự động...")
        demo_nhat_ky = [["Ngày Ghi Sổ", "Mã Phiếu", "Loại Giao Dịch", "Dự Án Nguồn / Kho", "Dự Án Đích đến", "Mã Thiết Bị", "Tên Thiết Bị", "Số Lượng", "Cán Bộ Nhận bàn giao", "Ghi Chú"]]
        
        ticket_counter = 1
        for row_idx, row in enumerate(rows[2:]):
            if len(row) >= 4 and row[0] and row[1] and row[0] not in ["I", "II", "III"] and row[1] != "CÁN BỘ PHỤ TRÁCH":
                eq_name = row[1]
                eq_code = f"TB-{str(ticket_counter).zfill(3)}"
                for col_idx, col_val in enumerate(row[4:]):
                    if col_val and col_val.strip().isdigit() and int(col_val.strip()) > 0:
                        qty = int(col_val.strip())
                        proj_dest = project_locations[col_idx]
                        manager_name = managers[col_idx]
                        ticket_code = f"XK-{str(ticket_counter).zfill(4)}"
                        demo_nhat_ky.append([
                            "2026-05-30",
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
            spreadsheetId=new_id,
            range='02_Nhat_Ky_Phat_Sinh!A1',
            valueInputOption='USER_ENTERED',
            body={'values': demo_nhat_ky}
        ).execute()
        
        # 5. Write '03_Bang_Tong_Hop'
        print("5. Đang ghi Tiêu đề khung vào tab '03_Bang_Tong_Hop'...")
        bang_tong_hop_headers = [
            ["BẢNG TỔNG HỢP CÔNG CỤ DỤNG CỤ CẦM TAY DỰ ÁN (PX-EMS TỰ ĐỘNG)"],
            [],
            ["STT", "Mã Thiết Bị", "Tên Thiết Bị", "ĐVT", "Tổng Nhập"] + project_locations,
            ["CÁN BỘ PHỤ TRÁCH", "", "", "", ""] + managers
        ]
        for i, eq in enumerate(equipments):
            eq_code = f"TB-{str(i+1).zfill(3)}"
            bang_tong_hop_headers.append([eq['stt'], eq_code, eq['name'], eq['unit'], eq['total_imported']])
            
        sheets_service.spreadsheets().values().update(
            spreadsheetId=new_id,
            range='03_Bang_Tong_Hop!A1',
            valueInputOption='USER_ENTERED',
            body={'values': bang_tong_hop_headers}
        ).execute()
        
        # 6. INJECT APPS SCRIPT IMMEDIATELY (Single-project guarantee)
        print("\n6. Đang khởi tạo và cài đặt mã nguồn phần mềm Apps Script trực tiếp...")
        project_body = {
            'title': 'PX-EMS Core Engine',
            'parentId': new_id
        }
        project = script_service.projects().create(body=project_body).execute()
        project_id = project.get('scriptId')
        
        content_body = {
            'files': [
                {
                    'name': 'appsscript',
                    'type': 'JSON',
                    'source': '{\n  "timeZone": "Asia/Ho_Chi_Minh",\n  "exceptionLogging": "CLOUD"\n}'
                },
                {
                    'name': 'Code',
                    'type': 'SERVER_JS',
                    'source': CODE_GS
                },
                {
                    'name': 'Sidebar',
                    'type': 'HTML',
                    'source': SIDEBAR_HTML
                }
            ]
        }
        script_service.projects().updateContent(scriptId=project_id, body=content_body).execute()
        
        print("\n🎉🎉 THÀNH CÔNG HOÀN HẢO! PHẦN MỀM ĐÃ ĐƯỢC THIẾT LẬP VÀ ACTIVE 100%!")
        print("Tệp này chỉ có duy nhất 1 dự án tập lệnh độc quyền, cam kết không xung đột!")
        print("👉 Link truy cập duy nhất của bạn:")
        print(f"👉 https://docs.google.com/spreadsheets/d/{new_id}/edit")
        
        # Save new ID for external reference
        with open('latest_sheet_id.txt', 'w') as f:
            f.write(new_id)
            
    except Exception as e:
        print(f"Lỗi: {e}")

if __name__ == '__main__':
    create_and_inject()
