/**
 * PHẦN MỀM QUẢN LÝ THIẾT BỊ PHÚ XUÂN (PX-EMS) - MÃ NGUỒN TỰ ĐỘNG HÓA KHO
 * Tệp này chứa mã nguồn Google Apps Script (GAS) để cài đặt vào Google Sheet mới.
 * 
 * HƯỚNG DẪN CÀI ĐẶT:
 * 1. Trên tệp Google Sheet mới, click chọn: Extensions (Tiện ích mở rộng) -> Apps Script.
 * 2. Xóa toàn bộ mã mặc định trong tệp Code.gs.
 * 3. Copy toàn bộ phần mã [MÃ NGUỒN BACKEND (Code.gs)] bên dưới dán vào Code.gs.
 * 4. Nhấp vào dấu "+" bên cạnh phần Files ở menu bên trái -> Chọn HTML -> Đặt tên là: Sidebar
 * 5. Copy toàn bộ phần mã [GIAO DIỆN FORM NHẬP LIỆU (Sidebar.html)] ở dưới cùng dán vào tệp Sidebar.html mới tạo.
 * 6. Nhấn nút Save (Biểu tượng đĩa mềm) ở trên cùng -> Quay lại Google Sheet và nhấn phím F5 để tải lại trang.
 *    Bạn sẽ thấy xuất hiện Menu "🚀 Phú Xuân Pro" trên thanh công cụ!
 */

// ==========================================
// [PHẦN 1: MÃ NGUỒN BACKEND (Code.gs)]
// ==========================================

/**
 * Tạo Menu tùy biến khi mở bảng tính
 */
function onOpen() {
  var ui = SpreadsheetApp.getUi();
  ui.createMenu('🚀 Phú Xuân Pro')
    .addItem('1. Mở Form Nhập Giao Dịch', 'showSidebar')
    .addItem('2. Đồng Bộ & Tính Toán Tồn Kho', 'recalculateInventory')
    .addItem('3. Xuất Báo Cáo Kiểm Kê PDF', 'exportPDF')
    .addToUi();
}

/**
 * Trình kích hoạt tự động khi người dùng chỉnh sửa trực tiếp Nhật ký phát sinh
 */
function onEdit(e) {
  var sheet = e.source.getActiveSheet();
  var sheetName = sheet.getName();
  
  // Tự động tính toán lại khi có chỉnh sửa trong tab Nhật ký
  if (sheetName === '02_Nhat_Ky_Phat_Sinh') {
    recalculateInventory();
  }
}

/**
 * Hiển thị Sidebar Form nhập liệu dạng HTML
 */
function showSidebar() {
  var html = HtmlService.createTemplateFromFile('Sidebar')
    .evaluate()
    .setTitle('PX-EMS: Ghi Nhận Phiếu Kho')
    .setWidth(340);
  SpreadsheetApp.getUi().showSidebar(html);
}

/**
 * Hàm lấy danh sách thiết bị và cán bộ để điền vào dropdown của Form
 */
function getDropdownData() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  
  // Lấy danh sách thiết bị
  var dmSheet = ss.getSheetByName('01_Danh_Muc');
  var dmData = dmSheet.getRange(2, 2, dmSheet.getLastRow() - 1, 2).getValues(); // Mã TB, Tên TB
  var equipments = dmData.map(function(row) {
    return { code: row[0], name: row[1] };
  });
  
  // Lấy danh sách dự án và cán bộ từ dòng 3 và 4 của Bảng tổng hợp
  var thSheet = ss.getSheetByName('03_Bang_Tong_Hop');
  var headerProj = thSheet.getRange(3, 6, 1, thSheet.getLastColumn() - 5).getValues()[0];
  var headerMgrs = thSheet.getRange(4, 6, 1, thSheet.getLastColumn() - 5).getValues()[0];
  
  var locations = [];
  for (var i = 0; i < headerProj.length; i++) {
    if (headerProj[i]) {
      locations.append({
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

/**
 * Hàm ghi sổ giao dịch mới từ Form nhập liệu
 */
function addTransaction(date, type, fromLoc, toLoc, itemCode, itemName, qty, manager, note) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName('02_Nhat_Ky_Phat_Sinh');
  
  // Tạo mã phiếu tự động
  var lastRow = sheet.getLastRow();
  var prefix = (type === 'Nhập Kho') ? 'NK-' : (type === 'Xuất Kho' ? 'XK-' : 'DC-');
  var ticketNum = lastRow;
  var ticketCode = prefix + String(ticketNum).padStart(4, '0');
  
  // Ghi dữ liệu vào dòng cuối cùng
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
  
  // Kích hoạt tính toán lại số dư kho
  recalculateInventory();
  return "Ghi sổ phiếu " + ticketCode + " thành công!";
}

/**
 * ĐỘNG CƠ CORE: Tự động tổng hợp số dư kho không dùng công thức
 */
function recalculateInventory() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var nkSheet = ss.getSheetByName('02_Nhat_Ky_Phat_Sinh');
  var thSheet = ss.getSheetByName('03_Bang_Tong_Hop');
  
  if (!nkSheet || !thSheet) return;
  
  // Đọc dữ liệu nhật ký phát sinh
  var nkData = nkSheet.getRange(2, 1, nkSheet.getLastRow() - 1, 9).getValues();
  
  // Đọc khung Bảng tổng hợp
  var lastRowTH = thSheet.getLastRow();
  var lastColTH = thSheet.getLastColumn();
  var thItems = thSheet.getRange(5, 2, lastRowTH - 4, 1).getValues(); // Cột B: Mã Thiết bị
  var thHeaders = thSheet.getRange(3, 6, 1, lastColTH - 5).getValues()[0]; // Dòng 3: Các Dự án
  
  // Tạo bản đồ ánh xạ thiết bị và dự án để tìm kiếm O(1)
  var itemIndexMap = {};
  thItems.forEach(function(row, idx) {
    itemIndexMap[row[0]] = idx + 5; // Lưu số dòng tương ứng trong sheet Bảng tổng hợp
  });
  
  var projIndexMap = {};
  thHeaders.forEach(function(proj, idx) {
    projIndexMap[proj] = idx + 6; // Lưu số cột tương ứng trong sheet Bảng tổng hợp
  });
  
  // Tạo ma trận số dư rỗng trong bộ nhớ
  var matrix = [];
  for (var r = 0; r < thItems.length; r++) {
    var colArray = [];
    for (var c = 0; c < thHeaders.length; c++) {
      colArray.push(""); // Mặc định để trống
    }
    matrix.push(colArray);
  }
  
  // Quét toàn bộ Nhật ký phát sinh để tính toán
  nkData.forEach(function(row) {
    var type = row[2];      // Loại giao dịch
    var fromLoc = row[3];   // Dự án nguồn
    var toLoc = row[4];     // Dự án đích
    var itemCode = row[5];  // Mã Thiết bị
    var qty = parseInt(row[7]) || 0;
    
    // Nếu thiết bị nằm trong danh mục theo dõi
    if (itemCode in itemIndexMap) {
      var rowIdx = itemIndexMap[itemCode] - 5;
      
      // Xử lý xuất kho hoặc điều chuyển đi (trừ kho nguồn)
      if (fromLoc in projIndexMap && (type === 'Xuất Kho' || type === 'Điều Chuyển')) {
        var colIdx = projIndexMap[fromLoc] - 6;
        var current = parseInt(matrix[rowIdx][colIdx]) || 0;
        matrix[rowIdx][colIdx] = String(current - qty);
      }
      
      // Xử lý nhập kho hoặc điều chuyển đến (cộng kho đích)
      if (toLoc in projIndexMap && (type === 'Nhập Kho' || type === 'Xuất Kho' || type === 'Điều Chuyển')) {
        var colIdx = projIndexMap[toLoc] - 6;
        var current = parseInt(matrix[rowIdx][colIdx]) || 0;
        matrix[rowIdx][colIdx] = String(current + qty);
      }
    }
  });
  
  // Ghi đè giá trị tĩnh sạch sẽ vào Bảng tổng hợp (Tốc độ cực nhanh!)
  thSheet.getRange(5, 6, matrix.length, matrix[0].length).setValues(matrix);
  SpreadsheetApp.getActiveSpreadsheet().toast("Đã đồng bộ hóa dữ liệu thành công!", "PX-EMS", 3);
}

/**
 * Tự động tạo tệp báo cáo PDF và lưu trữ trên Google Drive
 */
function exportPDF() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName('03_Bang_Tong_Hop');
  
  // Cấu hình URL xuất bản PDF
  var url = ss.getUrl().replace(/edit$/, '') + 'export?';
  var exportOptions = {
    exportFormat: 'pdf',
    format: 'pdf',
    size: 'letter',          // Khổ giấy Letter
    portrait: 'false',        // Quay ngang (Landscape) để hiển thị hết dự án
    fitw: 'true',            // Vừa chiều ngang trang
    gridlines: 'true',
    printtitle: 'false',
    sheetnames: 'false',
    fzr: 'false',
    gid: sheet.getSheetId()  // Chỉ xuất sheet Bảng tổng hợp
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
  
  // Lưu vào Google Drive
  var file = DriveApp.createFile(blob);
  SpreadsheetApp.getUi().alert("Tạo báo cáo thành công!\nĐã lưu tệp PDF vào Google Drive của bạn:\n" + file.getUrl());
}

// ==========================================
// [PHẦN 2: GIAO DIỆN FORM NHẬP LIỆU (Sidebar.html)]
// ==========================================
/*
  Copy đoạn HTML bên dưới dán vào tệp Sidebar.html mới tạo trong Apps Script:
  
  <!DOCTYPE html>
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
        <!-- JS dynamic render -->
      </select>
    </div>
    
    <div class="form-group">
      <label>Chọn Thiết Bị / Vật Tư</label>
      <select id="tx-item">
        <!-- JS dynamic render -->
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
      
      // Thiết lập ngày mặc định là hôm nay
      document.getElementById('tx-date').value = new Date().toISOString().substring(0, 10);
      
      // Load dữ liệu từ Sheets
      google.script.run.withSuccessHandler(function(data) {
        dropdownData = data;
        
        // Render dropdown thiết bị
        var itemSelect = document.getElementById('tx-item');
        data.equipments.forEach(function(item) {
          var opt = document.createElement('option');
          opt.value = item.code;
          opt.text = item.code + " - " + item.name;
          itemSelect.add(opt);
        });
        
        // Render dropdown dự án nhận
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
        
        // Default From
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
          fromSelect.value = "Nhà Cung Cấp"; // Tự sinh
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
        var manager = toSelect.options[toSelect.selectedIndex].text.match(/\(([^)]+)\)/)[1];
        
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
        }).addTransaction(date, type, fromLoc, toLoc, itemCode, itemName, qty, manager, note);
      }
    </script>
  </body>
  </html>
*/
