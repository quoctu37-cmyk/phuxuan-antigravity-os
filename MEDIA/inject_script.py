import sys
import io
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
  </script>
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

def inject_code():
    spreadsheet_id = '1KwfUgltx6qY_KMsZ487MVnmgkLmUGpJKC2b2YSAFA2k'
    
    # Authenticate and build services
    creds = authenticate_google()
    if not creds:
        print("Lỗi xác thực Google.")
        return
        
    script_service = build('script', 'v1', credentials=creds)
    
    try:
        print("Đang khởi tạo dự án Google Apps Script bound bên trong tệp Google Sheet...")
        
        # 1. Create a script project bound to the Spreadsheet
        project_body = {
            'title': 'PX-EMS Core Engine',
            'parentId': spreadsheet_id
        }
        project = script_service.projects().create(body=project_body).execute()
        project_id = project.get('scriptId')
        print(f"[OK] Đã tạo thành công dự án script với ID: {project_id}")
        
        # 2. Write content files (appsscript.json, Code.gs, Sidebar.html)
        print("\nĐang biên dịch và tải mã nguồn tự động hóa lên tệp Google Sheet...")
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
        print("\n🎉 THÀNH CÔNG RỰC RỠ! ĐÃ TỰ ĐỘNG INJECT TOÀN BỘ CODE VÀ FORM VÀO GOOGLE SHEET CỦA BẠN!")
        print("Bây giờ bạn chỉ cần mở lại Google Sheet và nhấn F5 (Tải lại trang) là Menu và Form sẽ hoạt động ngay lập tức!")
        print("👉 Link tệp của bạn: https://docs.google.com/spreadsheets/d/1KwfUgltx6qY_KMsZ487MVnmgkLmUGpJKC2b2YSAFA2k/edit")
        
    except HttpError as error:
        print(f"\n[LỖI API] Không thể tự động ghi mã nguồn: {error}")
        print("\nLÝ DO PHỔ BIẾN:")
        print("Google yêu cầu bạn phải kích hoạt quyền 'Google Apps Script API' thủ công trong tài khoản của mình.")
        print("👉 Vui lòng truy cập đường dẫn sau trên trình duyệt:")
        print("   https://script.google.com/home/settings")
        print("👉 Tìm dòng 'Google Apps Script API' ở dưới cùng và gạt công tắc sang BẬT (ON).")
        print("Sau đó chạy lại tệp này, tôi sẽ tự động ghi code trực tiếp vào Google Sheet cho bạn!")

if __name__ == '__main__':
    inject_code()
