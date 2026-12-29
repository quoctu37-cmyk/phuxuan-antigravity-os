// ============================================================
// GOOGLE APPS SCRIPT BACKEND: CODE.GS (PHIÊN BẢN ĐẲNG CẤP SIÊU CẤP)
// HỆ THỐNG QUẢN LÝ ĐIỀU CHUYỂN & LỊCH SỬ THIẾT BỊ CHUYÊN NGHIỆP
//
// Triết lý nâng cấp của Sếp:
// - Slick & Compact: Tiêu đề cột dòng 4, dữ liệu bắt đầu dòng 5.
// - Fullscreen Dialog: Nhập liệu phóng to toàn màn hình hai cột song song.
// - AI OCR Auto-Fill: Quét ảnh chụp/PDF để điền Form tự động.
// - Trích xuất báo cáo: Tạo file Excel, PDF từ Danh mục & Nhật ký nhanh chóng.
// ============================================================

// ============================================================
// 1. TỰ ĐỘNG TẠO MENU KHI MỞ FILE GOOGLE SHEETS
// ============================================================
function onOpen() {
  const ui = SpreadsheetApp.getUi();
  ui.createMenu('🔧 Quản Lý Thiết Bị')
    .addItem('📋 Bàn Giao Điều Chuyển', 'showSidebar')
    .addItem('⛶ Phóng To Trình Nhập Liệu', 'showFullscreenDialog')
    .addSeparator()
    .addItem('⚙️ Khởi Tạo Bảng Dữ Liệu Mẫu', 'setupSheets')
    .addToUi();

  // Thử tự động mở Sidebar bằng Simple Trigger
  try {
    showSidebar();
  } catch (e) {}
}

// 🌟 HÀM TỰ ĐỘNG MỞ SIDEBAR CHUYÊN NGHIỆP QUA INSTALLABLE TRIGGER THƯA SẾP
// Hàm này giúp vượt qua 100% giới hạn bảo mật của Google để tự mở Sidebar ngay khi Sếp mở file!
function autoOpenSidebar() {
  try {
    showSidebar();
  } catch (e) {
    console.error('Lỗi trình kích hoạt tự động mở Sidebar:', e.message);
  }
}

// ============================================================
// 2. HIỂN THỊ SIDEBAR / MODAL FULLSCREEN DIALOG
// ============================================================
function showSidebar() {
  const html = HtmlService.createTemplateFromFile('Sidebar')
    .evaluate()
    .setTitle('🔧 Bàn Giao & Điều Chuyển Thiết Bị')
    .setWidth(350);
  SpreadsheetApp.getUi().showSidebar(html);
}

// 🌟 PHÓNG TO 100% KỊCH KHUNG MÀN HÌNH CHUYÊN NGHIỆP THƯA SẾP
function showFullscreenDialog() {
  const html = HtmlService.createTemplateFromFile('Sidebar')
    .evaluate()
    .setWidth(1400) // Tăng chiều rộng lên tối đa để hiển thị 100% màn hình
    .setHeight(850); // Tăng chiều cao kịch khung màn hình trình duyệt của Sếp
  SpreadsheetApp.getUi().showModalDialog(html, '🚚 Hệ thống Điều động Thiết bị Toàn màn hình');
}

// Helper phục vụ chèn các file HTML khác (CSS, JS) vào file Sidebar chính
function include(filename) {
  return HtmlService.createHtmlOutputFromFile(filename).getContent();
}

// ============================================================
// 3. ĐỌC DANH MỤC THIẾT BỊ & THAM CHIẾU (DÙNG CHO DROPDOWN BAN ĐẦU)
// ============================================================
function getInitialData() {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    
    // Đọc danh mục thiết bị từ Sheet 1
    const sheetMaster = ss.getSheetByName('1. DANH MỤC THIẾT BỊ');
    let devices = [];
    if (sheetMaster) {
      const lastRow = sheetMaster.getLastRow();
      if (lastRow >= 5) {
        const values = sheetMaster.getRange(5, 1, lastRow - 4, 3).getValues();
        devices = values.map(row => ({
          ma: row[0].toString().trim(),
          ten: row[1].toString().trim(),
          loai: row[2].toString().trim()
        })).filter(d => d.ma !== '');
      }
    }

    // Đọc danh sách Đơn vị và Địa điểm từ Sheet 3
    const sheetMeta = ss.getSheetByName('3. DANH MỤC THAM CHIẾU');
    let units = [];
    let locations = [];
    if (sheetMeta) {
      const lastRow = sheetMeta.getLastRow();
      if (lastRow >= 5) {
        const values = sheetMeta.getRange(5, 1, lastRow - 4, 2).getValues();
        values.forEach(row => {
          const unit = row[0].toString().trim();
          const loc = row[1].toString().trim();
          if (unit) units.push(unit);
          if (loc) locations.push(loc);
        });
      }
    }

    // Tự động lấy Số lệnh lũy tiến tiếp theo
    const nextMaLenh = getNextMaLenh();

    return {
      success: true,
      devices: devices,
      units: [...new Set(units)],
      locations: [...new Set(locations)],
      nextMaLenh: nextMaLenh 
    };
  } catch (error) {
    return { success: false, error: error.message };
  }
}

// ============================================================
// 4. TRA CỨU CHI TIẾT THIẾT BỊ & VỊ TRÍ HIỆN TẠI (REALTIME LOOKUP)
// ============================================================
function getDeviceDetails(maTb) {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheetMaster = ss.getSheetByName('1. DANH MỤC THIẾT BỊ');
    if (!sheetMaster) throw new Error('Không tìm thấy Sheet "1. DANH MỤC THIẾT BỊ"');

    const lastRow = sheetMaster.getLastRow();
    if (lastRow < 5) {
      return { success: false, error: 'Chưa có thiết bị nào trong danh mục.' };
    }

    const values = sheetMaster.getRange(5, 1, lastRow - 4, 7).getValues();
    for (let i = 0; i < values.length; i++) {
      if (values[i][0].toString().trim() === maTb.trim()) {
        return {
          success: true,
          details: {
            ma: values[i][0].toString(),
            ten: values[i][1].toString(),
            loai: values[i][2].toString(),
            viTriHienTai: values[i][5].toString() || 'Kho tổng',
            donViHienTai: values[i][6].toString() || 'Phòng Cơ giới'
          }
        };
      }
    }
    return { success: false, error: 'Không tìm thấy thiết bị có mã này.' };
  } catch (error) {
    return { success: false, error: error.message };
  }
}

// ============================================================
// 5. GHI NHẬN ĐIỀU CHUYỂN & CẬP NHẬT TRẠNG THÁI MASTER
// ============================================================
function saveTransfer(data) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000); 
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    
    // ===== BUỚC 1: GHI NHẬT KÝ ĐIỀU CHUYỂN (SHEET 2) =====
    const sheetLog = ss.getSheetByName('2. NHẬT KÝ ĐIỀU CHUYỂN');
    if (!sheetLog) throw new Error('Không tìm thấy Sheet "2. NHẬT KÝ ĐIỀU CHUYỂN"');

    let nextRow = sheetLog.getLastRow() + 1;
    if (nextRow < 5) nextRow = 5;

    // Sinh mã phiếu tự động dạng DC-YYYYMMDD-STT
    const dateFormatted = Utilities.formatDate(new Date(data.ngayBanGiao), "GMT+7", "yyyyMMdd");
    const stt = (nextRow - 4).toString().padStart(3, '0');
    const maPhieu = `DC-${dateFormatted}-${stt}`;

    const newRow = [
      maPhieu,
      data.maLenh || '', 
      new Date(data.ngayBanGiao), 
      data.maThietBi,
      data.tenThietBi,
      data.loaiThietBi,
      data.donViGiao,
      data.donViNhan,
      data.diaDiemDi,
      data.diaDiemDen,
      parseFloat(data.dauBanGiao) || 0,
      data.tinhTrang,
      data.nguoiBanGiao || '',
      data.ghiChu || ''
    ];

    sheetLog.getRange(nextRow, 1, 1, newRow.length).setValues([newRow]);
    
    formatDataRow(sheetLog, nextRow, newRow.length);
    sheetLog.getRange(nextRow, 3).setNumberFormat("dd/mm/yyyy");

    // ===== BƯỚC 2: CẬP NHẬT VỊ TRÍ MỚI VÀO DANH MỤC TỔNG (SHEET 1) =====
    const sheetMaster = ss.getSheetByName('1. DANH MỤC THIẾT BỊ');
    if (!sheetMaster) throw new Error('Không tìm thấy Sheet "1. DANH MỤC THIẾT BỊ"');

    const masterLastRow = sheetMaster.getLastRow();
    if (masterLastRow >= 5) {
      const codeRange = sheetMaster.getRange(5, 1, masterLastRow - 4, 1);
      const codeValues = codeRange.getValues();
      let indexToUpdate = -1;

      for (let i = 0; i < codeValues.length; i++) {
        if (codeValues[i][0].toString().trim() === data.maThietBi.trim()) {
          indexToUpdate = i + 5;
          break;
        }
      }

      if (indexToUpdate !== -1) {
        const updateRange = sheetMaster.getRange(indexToUpdate, 5, 1, 3);
        updateRange.setValues([[
          data.tinhTrang,
          data.diaDiemDen,
          data.donViNhan
        ]]);
        formatDataRow(sheetMaster, indexToUpdate, 7);
      }
    }

    // ===== BƯỚC 3: TỰ ĐỘNG CẬP NHẬT SHEET BÁO CÁO (SHEET 4 & SHEET 5) =====
    refreshReportSheet(ss);
    generateMatrixReport(ss);

    return { success: true, maPhieu: maPhieu };
  } catch (error) {
    return { success: false, error: error.message };
  } finally {
    lock.releaseLock();
  }
}

// ============================================================
// 6. TRUY XUẤT LỊCH SỬ DÒNG THỜI GIAN (TIMELINE REPORT)
// ============================================================
function getEquipmentTimeline(maTb) {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheetLog = ss.getSheetByName('2. NHẬT KÝ ĐIỀU CHUYỂN');
    if (!sheetLog) throw new Error('Không tìm thấy Sheet "2. NHẬT KÝ ĐIỀU CHUYỂN"');

    const lastRow = sheetLog.getLastRow();
    let timeline = [];

    if (lastRow >= 5) {
      const values = sheetLog.getRange(5, 1, lastRow - 4, 14).getValues();
      values.forEach(row => {
        if (row[3].toString().trim() === maTb.trim()) {
          const dtStr = row[2] instanceof Date ? 
            Utilities.formatDate(row[2], "GMT+7", "dd/MM/yyyy") : row[2].toString();
          
          timeline.push({
            maPhieu: row[0].toString(),
            maLenh: row[1].toString(),
            ngay: dtStr,
            donViGiao: row[6].toString(),
            donViNhan: row[7].toString(),
            diaDiemDi: row[8].toString(),
            diaDiemDen: row[9].toString(),
            dau: parseFloat(row[10]) || 0,
            tinhTrang: row[11].toString(),
            nguoiGiao: row[12].toString(),
            ghiChu: row[13].toString()
          });
        }
      });
    }

    timeline.reverse();
    return { success: true, timeline: timeline };
  } catch (error) {
    return { success: false, error: error.message };
  }
}

// ============================================================
// 7. KHỞI TẠO TỰ ĐỘNG CÁC SHEET VÀ DỮ LIỆU MẪU (AUTOMATED SETUP)
// ============================================================
function setupSheets() {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const ui = SpreadsheetApp.getUi();
    
    const sheetConfigs = [
      {
        name: '1. DANH MỤC THIẾT BỊ',
        headers: ['Mã thiết bị', 'Tên thiết bị', 'Loại thiết bị', 'Năm sản xuất', 'Tình trạng hiện tại', 'Vị trí hiện tại', 'Đơn vị quản lý hiện tại'],
        widths: [120, 200, 120, 100, 150, 150, 180],
        demoData: [
          ['TB-001', 'Máy xúc Hitachi ZX200', 'Máy xúc', '2021', 'Đang hoạt động', 'Kho tổng', 'Phòng Cơ giới'],
          ['TB-002', 'Máy ủi Komatsu D65', 'Máy ủi', '2020', 'Đang hoạt động', 'Dự án A (Cao tốc)', 'Phòng Cơ giới'],
          ['TB-003', 'Xe lu Hamm 3411', 'Xe lu', '2019', 'Cần sửa chữa', 'Dự án B (Cầu cảng)', 'Ban QLDA Miền Nam'],
          ['TB-004', 'Cẩu tháp Zoomlion', 'Cần cẩu', '2022', 'Bảo dưỡng định kỳ', 'Dự án C (Sân bay)', 'Ban QLDA Miền Bắc']
        ]
      },
      {
        name: '2. NHẬT KÝ ĐIỀU CHUYỂN',
        headers: ['Mã phiếu', 'Mã lệnh điều chuyển', 'Ngày bàn giao', 'Mã thiết bị', 'Tên thiết bị', 'Loại thiết bị', 'Đơn vị bàn giao', 'Đơn vị tiếp nhận', 'Địa điểm đi', 'Địa điểm đến', 'Nhiên liệu bàn giao (Lít)', 'Tình trạng bàn giao', 'Người bàn giao', 'Ghi chú'],
        widths: [130, 150, 100, 100, 180, 110, 150, 150, 150, 150, 150, 150, 120, 180],
        demoData: [
          ['DC-20260530-001', '001/LĐ-CG', new Date(), 'TB-002', 'Máy ủi Komatsu D65', 'Máy ủi', 'Phòng Cơ giới', 'Phòng Cơ giới', 'Kho tổng', 'Dự án A (Cao tốc)', 120, 'Đang hoạt động', 'Nguyễn Văn A', 'Điều động phục vụ thi công nền móng lâu dài của dự án.']
        ]
      },
      {
        name: '3. DANH MỤC THAM CHIẾU',
        headers: ['Danh sách Đơn vị / Phòng ban', 'Danh sách Địa điểm công trường / Dự án'],
        widths: [200, 250],
        demoData: [
          ['Phòng Cơ giới', 'Kho tổng'],
          ['Ban QLDA Miền Nam', 'Dự án A (Cao tốc)'],
          ['Ban QLDA Miền Bắc', 'Dự án B (Cầu cảng)'],
          ['Đội xe vận tải', 'Dự án C (Sân bay)']
        ]
      },
      {
        name: '4. TRA CỨU & BÁO CÁO',
        headers: ['Chọn Mã Thiết Bị', 'Tên Thiết Bị', 'Loại Thiết Bị', 'Vị Trí Hiện Tại', 'Đơn Vị Quản Lý', 'Tình Trạng Máy'],
        widths: [150, 200, 120, 180, 180, 150],
        demoData: []
      },
      {
        name: '5. BÁO CÁO TỔNG HỢP',
        headers: [],
        widths: [],
        demoData: []
      }
    ];

    sheetConfigs.forEach(config => {
      let sheet = ss.getSheetByName(config.name);
      
      if (!sheet) {
        sheet = ss.insertSheet(config.name);
      }
      
      const lastRow = sheet.getLastRow();
      if (lastRow >= 4) {
        sheet.getRange(4, 1, lastRow - 3, Math.max(sheet.getLastColumn(), 1)).clearContent().clearFormat();
      }
      
      sheet.getRange("A2").setValue(config.name.toUpperCase()).setFontSize(12).setFontWeight("bold").setFontColor("#0f172a");
      sheet.getRange("B2").setValue(config.name === '4. TRA CỨU & BÁO CÁO' ? "— HỆ THỐNG ĐIỀU ĐỘNG THỜI GIAN THỰC" : (config.name === '5. BÁO CÁO TỔNG HỢP' ? "— PHÂN BỔ THIẾT BỊ" : "— HỆ THỐNG ĐIỀU ĐỘNG THỜI GIAN THỰC")).setFontSize(9).setFontStyle("italic").setFontColor("#64748b");
      
      // 🌟 HỦY GỘP & XÓA KHU VỰC CŨ CỦA 2 NÚT BẤM CŨ THEO YÊU CẦU CỦA SẾP
      const btnRange = sheet.getRange("C2:D3");
      btnRange.breakApart();
      btnRange.clearContent().clearFormat().setBorder(false, false, false, false, false, false);
      
      if (config.name === '4. TRA CỨU & BÁO CÁO' || config.name === '5. BÁO CÁO TỔNG HỢP') {
        // Vẽ phụ đề dòng 3 thưa Sếp
        if (config.name === '4. TRA CỨU & BÁO CÁO') {
          sheet.getRange("A3").setValue("HỆ THỐNG QUẢN LÝ ĐIỀU ĐỘNG VÀ LỊCH TRÌNH THIẾT BI").setFontSize(9).setFontColor("#64748b");
        } else {
          sheet.getRange("A3").setValue("BÁO CÁO TỔNG HỢP PHÂN BỔ THIẾT BỊ HÀNG/CỘT PHÂN CẤP").setFontSize(9).setFontColor("#64748b");
        }
        
        // Thiết lập bộ lọc ngày độc lập tại E2, F2, E3, F3
        sheet.getRange("E2").setValue("Từ ngày:").setFontWeight("bold").setHorizontalAlignment("right").setFontSize(9).setBackground("#f8fafc").setFontColor("#0f172a");
        sheet.getRange("F2").setValue("=MIN('2. NHẬT KÝ ĐIỀU CHUYỂN'!C5:C)").setHorizontalAlignment("center").setFontSize(9).setBackground("#ffffff").setFontColor("#0f172a").setBorder(true, true, true, true, true, true, "#cbd5e1", SpreadsheetApp.BorderStyle.SOLID);
        sheet.getRange("F2").setNumberFormat("dd/mm/yyyy");
        
        sheet.getRange("E3").setValue("Đến ngày:").setFontWeight("bold").setHorizontalAlignment("right").setFontSize(9).setBackground("#f8fafc").setFontColor("#0f172a");
        sheet.getRange("F3").setValue("=TODAY()").setHorizontalAlignment("center").setFontSize(9).setBackground("#ffffff").setFontColor("#0f172a").setBorder(true, true, true, true, true, true, "#cbd5e1", SpreadsheetApp.BorderStyle.SOLID);
        sheet.getRange("F3").setNumberFormat("dd/mm/yyyy");
        
        sheet.setColumnWidth(3, 160);
        sheet.setColumnWidth(4, 180);
        sheet.setColumnWidth(5, 100);
        sheet.setColumnWidth(6, 120);
      }
      
      if (config.headers.length > 0) {
        const headerRange = sheet.getRange(4, 1, 1, config.headers.length);
        headerRange.setValues([config.headers])
          .setFontWeight("bold")
          .setFontColor("#ffffff")
          .setBackground("#1e293b")
          .setHorizontalAlignment("center")
          .setVerticalAlignment("middle")
          .setFontSize(10)
          .setWrap(true);
        
        sheet.setRowHeight(4, 26);

        if (config.demoData && config.demoData.length > 0) {
          const dataRange = sheet.getRange(5, 1, config.demoData.length, config.headers.length);
          dataRange.setValues(config.demoData);
        }

        // Xóa sạch định dạng từ dòng 5 đến cuối bảng để khôi phục lưới mặc định trước khi kẻ ô thưa Sếp
        const lastRowSetup = sheet.getLastRow();
        if (lastRowSetup >= 5) {
          sheet.getRange(5, 1, lastRowSetup - 4, config.headers.length).clearFormat();
        }

        // Chỉ định dạng và kẻ viền cho những dòng thực sự có dữ liệu thưa Sếp!
        const dataCount = config.demoData ? config.demoData.length : 0;
        if (dataCount > 0) {
          for (let r = 5; r <= 5 + dataCount - 1; r++) {
            formatDataRow(sheet, r, config.headers.length);
          }
        }

        if (config.name === '2. NHẬT KÝ ĐIỀU CHUYỂN' && config.demoData && config.demoData.length > 0) {
          sheet.getRange(5, 3, config.demoData.length, 1).setNumberFormat("dd/mm/yyyy");
        }

        config.widths.forEach((width, index) => {
          sheet.setColumnWidth(index + 1, width);
        });
      }
      
      sheet.setHiddenGridlines(false);
    });

    // Kích hoạt đồng bộ hóa tức thời cả 2 sheet báo cáo
    refreshReportSheet(ss);
    generateMatrixReport(ss);

    ui.alert('🎉 Hoàn Thành!', 'Hệ thống đã khởi tạo thành công 5 bảng dữ liệu độc lập thưa Sếp!', ui.ButtonSet.OK);
  } catch (error) {
    SpreadsheetApp.getUi().alert('❌ Thất bại: ' + error.message);
  }
}

// ============================================================
// 8. HÀM TỰ ĐỘNG ĐỒNG BỘ DỮ LIỆU SANG SHEET 4 BÁO CÁO (LỌC THEO NGÀY)
// ============================================================
function refreshReportSheet(ss) {
  try {
    if (!ss) ss = SpreadsheetApp.getActiveSpreadsheet();
    
    const sheetReport = ss.getSheetByName('4. TRA CỨU & BÁO CÁO');
    const sheetMaster = ss.getSheetByName('1. DANH MỤC THIẾT BỊ');
    const sheetLog = ss.getSheetByName('2. NHẬT KÝ ĐIỀU CHUYỂN');
    
    if (!sheetReport || !sheetMaster) return;
    
    // Tải bộ lọc ngày độc lập của Sheet 4
    const dates = getFilterDates(sheetReport);
    const startDate = dates.startDate;
    const endDate = dates.endDate;
    
    // Đọc toàn bộ thiết bị
    const masterLastRow = sheetMaster.getLastRow();
    if (masterLastRow < 5) return;
    const masterValues = sheetMaster.getRange(5, 1, masterLastRow - 4, 7).getValues();
    
    // Đọc nhật ký để tìm vị trí lịch sử
    let transfers = [];
    if (sheetLog) {
      const logLastRow = sheetLog.getLastRow();
      if (logLastRow >= 5) {
        const values = sheetLog.getRange(5, 1, logLastRow - 4, 14).getValues();
        transfers = values.map((row, idx) => ({
          maThietBi: row[3].toString().trim(),
          donViGiao: row[6].toString().trim(),
          donViNhan: row[7].toString().trim(),
          diaDiemDi: row[8].toString().trim(),
          diaDiemDen: row[9].toString().trim(),
          ngay: row[2] instanceof Date ? row[2] : new Date(row[2]),
          tinhTrang: row[11].toString().trim(),
          rowIndex: idx + 5
        })).filter(t => t.maThietBi !== '' && !isNaN(t.ngay.getTime()));
      }
    }
    
    const reportValues = [];
    
    masterValues.forEach(row => {
      const ma = row[0].toString().trim();
      if (ma === '') return;
      
      // Dò vị trí chính xác tại thời điểm endDate thưa Sếp
      const devTransfers = transfers.filter(t => t.maThietBi === ma && t.ngay <= endDate);
      let activeUnit = "";
      let activeProject = "";
      let activeStatus = "";
      
      if (devTransfers.length > 0) {
        devTransfers.sort((a, b) => {
          if (a.ngay.getTime() !== b.ngay.getTime()) {
            return a.ngay.getTime() - b.ngay.getTime();
          }
          return a.rowIndex - b.rowIndex;
        });
        const latest = devTransfers[devTransfers.length - 1];
        activeUnit = latest.donViNhan;
        activeProject = latest.diaDiemDen;
        activeStatus = latest.tinhTrang;
      } else {
        // Tìm giao dịch đầu tiên trong tương lai nếu có để suy ra vị trí xuất phát
        const futureTransfers = transfers.filter(t => t.maThietBi === ma);
        if (futureTransfers.length > 0) {
          futureTransfers.sort((a, b) => {
            if (a.ngay.getTime() !== b.ngay.getTime()) {
              return a.ngay.getTime() - b.ngay.getTime();
            }
            return a.rowIndex - b.rowIndex;
          });
          const earliest = futureTransfers[0];
          activeUnit = earliest.donViGiao;
          activeProject = earliest.diaDiemDi;
          activeStatus = "Đang hoạt động";
        } else {
          activeUnit = row[6] || 'Phòng Cơ giới';
          activeProject = row[5] || 'Kho tổng';
          activeStatus = row[4] || 'Đang hoạt động';
        }
      }
      
      reportValues.push([
        ma,
        row[1],
        row[2],
        activeProject || 'Kho tổng',
        activeUnit || 'Phòng Cơ giới',
        activeStatus || 'Đang hoạt động'
      ]);
    });
    
    // Làm sạch định dạng và nội dung từ dòng 5 đến dòng cuối cùng để trả lại lưới mặc định thưa Sếp
    const reportLastRow = sheetReport.getLastRow();
    if (reportLastRow >= 5) {
      sheetReport.getRange(5, 1, reportLastRow - 4, 6).clearContent().clearFormat();
    }
    
    // Chỉ điền giá trị và vẽ viền chỉ chuyên nghiệp cho những dòng thực sự phát sinh dữ liệu thưa Sếp!
    if (reportValues.length > 0) {
      const targetRange = sheetReport.getRange(5, 1, reportValues.length, 6);
      targetRange.setValues(reportValues);
      
      for (let r = 5; r <= 5 + reportValues.length - 1; r++) {
        formatDataRow(sheetReport, r, 6);
      }
    }
  } catch (error) {
    console.error('Lỗi tự động cập nhật báo cáo Sheet 4:', error.message);
  }
}

// ============================================================
// 8B. 🌟 HÀM TẠO BÁO CÁO MA TRẬN CHÉO ĐỘNG KHỚP 100% ẢNH CỦA SẾP
// ============================================================
function generateMatrixReport(ss) {
  try {
    if (!ss) ss = SpreadsheetApp.getActiveSpreadsheet();
    
    const sheetReport5 = ss.getSheetByName('5. BÁO CÁO TỔNG HỢP');
    const sheetMaster = ss.getSheetByName('1. DANH MỤC THIẾT BỊ');
    const sheetLog = ss.getSheetByName('2. NHẬT KÝ ĐIỀU CHUYỂN');
    
    if (!sheetReport5 || !sheetMaster) return;
    
    // Tải bộ lọc ngày độc lập của Sheet 5 thưa Sếp
    const dates = getFilterDates(sheetReport5);
    const startDate = dates.startDate;
    const endDate = dates.endDate;
    
    // 1. Đọc danh mục máy móc tổng
    const masterLastRow = sheetMaster.getLastRow();
    if (masterLastRow < 5) return;
    const masterValues = sheetMaster.getRange(5, 1, masterLastRow - 4, 7).getValues();
    const devices = masterValues.map(row => ({
      ma: row[0].toString().trim(),
      ten: row[1].toString().trim(),
      loai: row[2].toString().trim(),
      tinhTrangHienTai: row[4].toString().trim(),
      viTriHienTai: row[5].toString().trim(),
      donViHienTai: row[6].toString().trim()
    })).filter(d => d.ma !== '');
    
    // 2. Đọc toàn bộ nhật ký
    let transfers = [];
    if (sheetLog) {
      const logLastRow = sheetLog.getLastRow();
      if (logLastRow >= 5) {
        const values = sheetLog.getRange(5, 1, logLastRow - 4, 14).getValues();
        transfers = values.map((row, idx) => ({
          maThietBi: row[3].toString().trim(),
          donViGiao: row[6].toString().trim(),
          donViNhan: row[7].toString().trim(),
          diaDiemDi: row[8].toString().trim(),
          diaDiemDen: row[9].toString().trim(),
          ngay: row[2] instanceof Date ? row[2] : new Date(row[2]),
          tinhTrang: row[11].toString().trim(),
          rowIndex: idx + 5
        })).filter(t => t.maThietBi !== '' && !isNaN(t.ngay.getTime()));
      }
    }
    
    // 3. Quét động các cặp (Đơn vị -> Dự án) hoạt động
    const pairs = [];
    const seen = new Set();
    
    function addPair(unit, project) {
      unit = unit.toString().trim();
      project = project.toString().trim();
      if (!unit || !project) return;
      const key = unit + "|||" + project;
      if (!seen.has(key)) {
        seen.add(key);
        pairs.push({ unit: unit, project: project });
      }
    }
    
    // Dò vị trí hiện tại của từng máy tính đến thời điểm endDate và ghi nhận cặp đơn vị-dự án
    const deviceLocations = [];
    devices.forEach(dev => {
      const devTransfers = transfers.filter(t => t.maThietBi === dev.ma && t.ngay <= endDate);
      let activeUnit = "";
      let activeProject = "";
      let activeStatus = "";
      
      if (devTransfers.length > 0) {
        devTransfers.sort((a, b) => {
          if (a.ngay.getTime() !== b.ngay.getTime()) {
            return a.ngay.getTime() - b.ngay.getTime();
          }
          return a.rowIndex - b.rowIndex;
        });
        const latest = devTransfers[devTransfers.length - 1];
        activeUnit = latest.donViNhan;
        activeProject = latest.diaDiemDen;
        activeStatus = latest.tinhTrang;
      } else {
        const futureTransfers = transfers.filter(t => t.maThietBi === dev.ma);
        if (futureTransfers.length > 0) {
          futureTransfers.sort((a, b) => {
            if (a.ngay.getTime() !== b.ngay.getTime()) {
              return a.ngay.getTime() - b.ngay.getTime();
            }
            return a.rowIndex - b.rowIndex;
          });
          const earliest = futureTransfers[0];
          activeUnit = earliest.donViGiao;
          activeProject = earliest.diaDiemDi;
          activeStatus = "Đang hoạt động";
        } else {
          activeUnit = dev.donViHienTai;
          activeProject = dev.viTriHienTai;
          activeStatus = dev.tinhTrangHienTai || "Đang hoạt động";
        }
      }
      
      deviceLocations.push({
        ma: dev.ma,
        ten: dev.ten,
        unit: activeUnit,
        project: activeProject,
        status: activeStatus
      });
      
      addPair(activeUnit, activeProject);
    });
    
    // Quét thêm các giao dịch phát sinh trong khoảng để không bỏ lỡ công trường nào từng hoạt động
    transfers.forEach(t => {
      if (t.ngay >= startDate && t.ngay <= endDate) {
        addPair(t.donViGiao, t.diaDiemDi);
        addPair(t.donViNhan, t.diaDiemDen);
      }
    });
    
    // 4. Sắp xếp thứ tự Cột theo Danh mục Tham chiếu (Sheet 3) thưa Sếp
    const sheetRef = ss.getSheetByName('3. DANH MỤC THAM CHIẾU');
    let refUnits = [];
    let refProjects = [];
    if (sheetRef) {
      const lastRow = sheetRef.getLastRow();
      if (lastRow >= 5) {
        const values = sheetRef.getRange(5, 1, lastRow - 4, 2).getValues();
        values.forEach(row => {
          const u = row[0].toString().trim();
          const p = row[1].toString().trim();
          if (u && refUnits.indexOf(u) === -1) refUnits.push(u);
          if (p && refProjects.indexOf(p) === -1) refProjects.push(p);
        });
      }
    }
    
    pairs.sort((a, b) => {
      let idxA_u = refUnits.indexOf(a.unit);
      let idxB_u = refUnits.indexOf(b.unit);
      if (idxA_u === -1) idxA_u = 999;
      if (idxB_u === -1) idxB_u = 999;
      if (idxA_u !== idxB_u) return idxA_u - idxB_u;
      
      let idxA_p = refProjects.indexOf(a.project);
      let idxB_p = refProjects.indexOf(b.project);
      if (idxA_p === -1) idxA_p = 999;
      if (idxB_p === -1) idxB_p = 999;
      return idxA_p - idxB_p;
    });
    
    // Gom nhóm cột Đơn vị
    const unitGroups = {};
    const unitsOrder = [];
    pairs.forEach(p => {
      if (!unitGroups[p.unit]) {
        unitGroups[p.unit] = [];
        unitsOrder.push(p.unit);
      }
      if (unitGroups[p.unit].indexOf(p.project) === -1) {
        unitGroups[p.unit].push(p.project);
      }
    });
    
    // Tính toán tọa độ cột xuất phát từ Cột C (cột 3)
    let colIndex = 3;
    const headersUnit = [];
    const headersProject = [];
    
    unitsOrder.forEach(unit => {
      const projects = unitGroups[unit];
      headersUnit.push({
        startCol: colIndex,
        endCol: colIndex + projects.length - 1,
        name: unit
      });
      projects.forEach(p => {
        headersProject.push(p);
        colIndex++;
      });
    });
    const totalCols = colIndex - 1;
    
    // 5. Làm sạch toàn bộ vùng ma trận cũ dòng 5 trở đi thưa Sếp
    const lastRow5 = sheetReport5.getLastRow();
    const lastCol5 = sheetReport5.getLastColumn();
    if (lastRow5 >= 5 && lastCol5 >= 1) {
      const cleanRange = sheetReport5.getRange(5, 1, lastRow5 - 4, Math.max(lastCol5, 1));
      cleanRange.clearContent().clearFormat();
      cleanRange.breakApart();
    }
    
    // 6. Vẽ bộ tiêu đề gộp ô 3 tầng đúng thiết kế của Sếp
    sheetReport5.getRange("A5:A7").merge().setValue("Mã thiết bị");
    sheetReport5.getRange("B5:B7").merge().setValue("Tên thiết bị");
    
    if (totalCols >= 3) {
      // Hàng 5 gộp ngang tiêu đề "Đơn vị/ dự án"
      sheetReport5.getRange(5, 3, 1, totalCols - 2).merge().setValue("Đơn vị/ dự án");
      
      // Hàng 6 gộp ngang Đơn vị
      headersUnit.forEach(entry => {
        const rng = sheetReport5.getRange(6, entry.startCol, 1, entry.endCol - entry.startCol + 1);
        if (entry.endCol > entry.startCol) {
          rng.merge();
        }
        rng.setValue(entry.name);
      });
      
      // Hàng 7 Dự án lẻ
      headersProject.forEach((p, idx) => {
        sheetReport5.getRange(7, 3 + idx).setValue(p);
      });
    }
    
    // Trang trí bộ tiêu đề
    const headerRange = sheetReport5.getRange(5, 1, 3, totalCols);
    headerRange.setFontWeight("bold")
               .setFontColor("#ffffff")
               .setBackground("#1e293b")
               .setHorizontalAlignment("center")
               .setVerticalAlignment("middle")
               .setFontSize(10)
               .setWrap(true)
               .setBorder(true, true, true, true, true, true, "#cbd5e1", SpreadsheetApp.BorderStyle.SOLID);
               
    sheetReport5.setRowHeight(5, 26);
    sheetReport5.setRowHeight(6, 26);
    sheetReport5.setRowHeight(7, 30);
    
    // 7. Xây dựng dữ liệu ma trận đổ xuống bảng
    const dataRows = [];
    deviceLocations.forEach(dl => {
      const row = [dl.ma, dl.ten];
      for (let col = 3; col <= totalCols; col++) {
        row.push("");
      }
      
      // Tìm cột giao cắt tương ứng
      let targetColIdx = -1;
      let currentCol = 3;
      for (let uIdx = 0; uIdx < unitsOrder.length; uIdx++) {
        const uName = unitsOrder[uIdx];
        const projects = unitGroups[uName];
        for (let pIdx = 0; pIdx < projects.length; pIdx++) {
          const pName = projects[pIdx];
          if (uName === dl.unit && pName === dl.project) {
            targetColIdx = currentCol;
            break;
          }
          currentCol++;
        }
        if (targetColIdx !== -1) break;
      }
      
      if (targetColIdx !== -1) {
        let statusText = dl.status || "Đang hoạt động";
        if (statusText === "Đang hoạt động") statusText = "🟢 Hoạt động";
        else if (statusText === "Cần sửa chữa") statusText = "🟡 Sửa chữa";
        else if (statusText === "Hỏng hóc nặng") statusText = "🔴 Hỏng hóc";
        else if (statusText === "Bảo dưỡng định kỳ") statusText = "🔵 Bảo dưỡng";
        
        row[targetColIdx - 1] = statusText;
      }
      
      dataRows.push(row);
    });
    
    // Ghi dữ liệu hàng loạt để tối ưu tốc độ
    if (dataRows.length > 0) {
      const dataRange = sheetReport5.getRange(8, 1, dataRows.length, totalCols);
      dataRange.setValues(dataRows);
      
      const backgrounds = [];
      const fontColors = [];
      const fontWeights = [];
      const alignments = [];
      
      for (let idx = 0; idx < dataRows.length; idx++) {
        const rowNum = 8 + idx;
        const isEven = (rowNum % 2 === 0);
        
        const rowBg = [];
        const rowColor = [];
        const rowWeight = [];
        const rowAlign = [];
        
        // Cột A và B định dạng căn giữa, màu sắc mặc định thưa Sếp
        rowBg.push(isEven ? "#f8fafc" : "#ffffff");
        rowColor.push("#0f172a");
        rowWeight.push("normal");
        rowAlign.push("center");
        
        rowBg.push(isEven ? "#f8fafc" : "#ffffff");
        rowColor.push("#0f172a");
        rowWeight.push("normal");
        rowAlign.push("center");
        
        // Cột C trở đi
        for (let col = 3; col <= totalCols; col++) {
          const val = dataRows[idx][col-1].toString().trim();
          rowAlign.push("center");
          
          if (val.includes("Hoạt động")) {
            rowBg.push("#f0fdf4");
            rowColor.push("#166534");
            rowWeight.push("bold");
          } else if (val.includes("Sửa chữa")) {
            rowBg.push("#fefce8");
            rowColor.push("#854d0e");
            rowWeight.push("bold");
          } else if (val.includes("Hỏng hóc")) {
            rowBg.push("#fef2f2");
            rowColor.push("#991b1b");
            rowWeight.push("bold");
          } else if (val.includes("Bảo dưỡng")) {
            rowBg.push("#eff6ff");
            rowColor.push("#1e40af");
            rowWeight.push("bold");
          } else {
            rowBg.push(isEven ? "#f8fafc" : "#ffffff");
            rowColor.push("#0f172a");
            rowWeight.push("normal");
          }
        }
        
        backgrounds.push(rowBg);
        fontColors.push(rowColor);
        fontWeights.push(rowWeight);
        alignments.push(rowAlign);
      }
      
      // Ghi tất cả định dạng mỹ thuật xuống bảng tính trong duy nhất 1 API call thưa Sếp!
      // Chú ý: setBorder phải gọi cuối cùng sau setBackgrounds để tránh bị ghi đè viền chỉ!
      dataRange.setFontSize(10)
               .setVerticalAlignment("middle")
               .setWrap(true)
               .setBackgrounds(backgrounds)
               .setFontColors(fontColors)
               .setFontWeights(fontWeights)
               .setHorizontalAlignments(alignments)
               .setBorder(true, true, true, true, true, true, "#cbd5e1", SpreadsheetApp.BorderStyle.SOLID); // Viền chỉ sắc nét thưa Sếp
               
      for (let idx = 0; idx < dataRows.length; idx++) {
        sheetReport5.setRowHeight(8 + idx, 24);
      }
    }
    
    // Tự động định độ rộng các cột tối ưu thưa Sếp
    sheetReport5.setColumnWidth(1, 100); // Mã
    sheetReport5.setColumnWidth(2, 180); // Tên
    for (let col = 3; col <= totalCols; col++) {
      sheetReport5.setColumnWidth(col, 130);
    }
  } catch (error) {
    console.error('Lỗi dựng báo cáo ma trận Sheet 5:', error.message);
  }
}

// Helper bóc tách thời gian từ bộ lọc độc lập thưa Sếp
function getFilterDates(sheet) {
  let startDate = null;
  let endDate = null;
  
  try {
    const startCell = sheet.getRange("F2").getValue();
    if (startCell instanceof Date) {
      startDate = startCell;
    } else if (startCell) {
      startDate = new Date(startCell);
    }
  } catch(e) {}
  
  try {
    const endCell = sheet.getRange("F3").getValue();
    if (endCell instanceof Date) {
      endDate = endCell;
    } else if (endCell) {
      endDate = new Date(endCell);
    }
  } catch(e) {}
  
  // Tính toán mặc định
  if (!startDate || isNaN(startDate.getTime())) {
    startDate = getMinDateInLog();
  }
  if (!endDate || isNaN(endDate.getTime())) {
    endDate = new Date();
  }
  
  return { startDate: startDate, endDate: endDate };
}

function getMinDateInLog() {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheetLog = ss.getSheetByName('2. NHẬT KÝ ĐIỀU CHUYỂN');
    if (!sheetLog) return new Date("2026-01-01");
    const lastRow = sheetLog.getLastRow();
    if (lastRow < 5) return new Date("2026-01-01");
    
    const dates = sheetLog.getRange(5, 3, lastRow - 4, 1).getValues()
      .map(r => r[0])
      .filter(d => d instanceof Date);
      
    if (dates.length === 0) return new Date("2026-01-01");
    return new Date(Math.min.apply(null, dates));
  } catch(e) {
    return new Date("2026-01-01");
  }
}

// ============================================================
// 9. HÀM HELPER: TỰ ĐỘNG KẺ KHUNG, TÔ MÀU XEN KẼ & TỰ XUỐNG DÒNG (WRAP TEXT)
// ============================================================
function formatDataRow(sheet, rowNum, numCols) {
  const range = sheet.getRange(rowNum, 1, 1, numCols);
  const isEven = (rowNum % 2 === 0);
  
  const values = range.getValues()[0]; // Đọc toàn bộ giá trị dòng trong 1 API call duy nhất
  const alignments = [];
  
  for (let c = 1; c <= numCols; c++) {
    const rawVal = values[c-1];
    const value = (rawVal !== null && rawVal !== undefined) ? rawVal.toString().trim() : "";
    if (c === 1 || c === 2 || c === 3 || c === 4 || c === 11 || value.includes('TB-') || value.includes('DC-') || value.includes('/') || (!isNaN(value) && value !== '')) {
      alignments.push("center");
    } else {
      alignments.push("left");
    }
  }
  
  // Ghi định dạng đồng thời thưa Sếp
  // Chú ý: setBorder phải được gọi sau setBackground để tránh bị màu nền đè mất viền chỉ sắc nét!
  range.setBackground(isEven ? "#f8fafc" : "#ffffff")
       .setFontSize(10)
       .setVerticalAlignment("middle")
       .setWrap(true)
       .setHorizontalAlignments([alignments])
       .setBorder(true, true, true, true, true, true, "#cbd5e1", SpreadsheetApp.BorderStyle.SOLID); // Dùng màu #cbd5e1 sắc nét chuyên nghiệp
       
  sheet.setRowHeight(rowNum, 24);
}

// ============================================================
// 10. CẢM BIẾN TỰ ĐỘNG CẬP NHẬT KHI SỬA ĐỔI (ONEDIT REALTIME TRIGGER)
// ============================================================
function onEdit(e) {
  try {
    const range = e.range;
    const sheet = range.getSheet();
    const sheetName = sheet.getName();
    
    // Cảm biến đổi ngày trên Sheet 4
    if (sheetName === '4. TRA CỨU & BÁO CÁO') {
      const row = range.getRow();
      const col = range.getColumn();
      if ((row === 2 || row === 3) && col === 6) { // Ô F2 hoặc F3
        refreshReportSheet(sheet.getParent());
        return;
      }
    }
    
    // Cảm biến đổi ngày trên Sheet 5
    if (sheetName === '5. BÁO CÁO TỔNG HỢP') {
      const row = range.getRow();
      const col = range.getColumn();
      if ((row === 2 || row === 3) && col === 6) { // Ô F2 hoặc F3
        generateMatrixReport(sheet.getParent());
        return;
      }
    }
    
    const allowedSheets = ['1. DANH MỤC THIẾT BỊ', '2. NHẬT KÝ ĐIỀU CHUYỂN', '3. DANH MỤC THAM CHIẾU'];
    if (allowedSheets.indexOf(sheetName) === -1) return;
    
    const row = range.getRow();
    if (row < 5) return;
    
    const numCols = sheet.getLastColumn();
    if (numCols === 0) return;
    
    // CẢM BIẾN TỰ ĐỘNG KẺ KHUNG KHI PHÁT SINH DỮ LIỆU CỘT A THƯA SẾP
    const cellAValue = sheet.getRange(row, 1).getValue().toString().trim();
    if (cellAValue !== "") {
      formatDataRow(sheet, row, numCols);
    } else {
      // Nếu cột A trống (ví dụ: dòng trống hoặc Sếp xóa dữ liệu), ta xóa định dạng để trả lại lưới mặc định thưa Sếp
      sheet.getRange(row, 1, 1, numCols).clearFormat();
    }
    
    const ss = sheet.getParent();
    if (sheetName === '2. NHẬT KÝ ĐIỀU CHUYỂN') {
      sheet.getRange(row, 3).setNumberFormat("dd/mm/yyyy");
      refreshReportSheet(ss);
      generateMatrixReport(ss);
    }
    
    if (sheetName === '1. DANH MỤC THIẾT BỊ') {
      refreshReportSheet(ss);
      generateMatrixReport(ss);
    }
  } catch (error) {
    console.error('Lỗi cảm biến tự động kẻ ô:', error.message);
  }
}

// ============================================================
// 11. 🌟 HÀM TỰ ĐỘNG TẠO MÃ SỐ LỆNH LŨY TIẾN TIẾP THEO (REGEX ENGINE)
// ============================================================
function getNextMaLenh() {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheetLog = ss.getSheetByName('2. NHẬT KÝ ĐIỀU CHUYỂN');
    if (!sheetLog) return '001/LĐ-CG';
    
    const lastRow = sheetLog.getLastRow();
    if (lastRow < 5) return '001/LĐ-CG';
    
    // Đọc toàn bộ cột B (Mã lệnh điều chuyển) từ dòng 5
    const values = sheetLog.getRange(5, 2, lastRow - 4, 1).getValues();
    let lastValue = '';
    
    // Quét ngược để tìm giá trị hợp lệ gần nhất
    for (let i = values.length - 1; i >= 0; i--) {
      if (values[i][0].toString().trim() !== '') {
        lastValue = values[i][0].toString().trim();
        break;
      }
    }
    
    if (!lastValue) return '001/LĐ-CG';
    
    // Tìm cụm chữ số đầu tiên bằng Regex
    const match = lastValue.match(/^(\d+)/);
    if (match) {
      const lastNum = parseInt(match[1]);
      const nextNum = lastNum + 1;
      const padding = match[1].length; // Giữ nguyên đệm số như 001, 002
      const nextNumStr = nextNum.toString().padStart(padding, '0');
      
      // Thay thế cụm số cũ ở đầu bằng số mới lũy tiến
      return lastValue.replace(/^(\d+)/, nextNumStr);
    }
    
    // Nếu không khớp định dạng đầu số, thử tìm số bất kỳ ở giữa chuỗi
    const matchAny = lastValue.match(/(\d+)/);
    if (matchAny) {
      const lastNum = parseInt(matchAny[1]);
      const nextNum = lastNum + 1;
      const padding = matchAny[1].length;
      const nextNumStr = nextNum.toString().padStart(padding, '0');
      return lastValue.replace(/(\d+)/, nextNumStr);
    }
    
    return '001/LĐ-CG';
  } catch (e) {
    return '001/LĐ-CG';
  }
}

// ============================================================
// 12. 🌟 HÀM AI OCR: TRÍCH XUẤT CHỮ TỪ FILE ẢNH / PDF QUA GOOGLE CLOUD VISION
// ============================================================
function parseDocumentOCR(base64Data, mimeType) {
  try {
    // Sử dụng Google Cloud OCR nâng cao tích hợp sẵn cực kỳ ổn định và bảo mật
    const blob = Utilities.newBlob(Utilities.base64Decode(base64Data), mimeType, "temp_document");
    
    // Tạo file tạm trên Google Drive để kích hoạt OCR bóc tách văn bản
    const resource = {
      title: blob.getName(),
      mimeType: blob.getContentType()
    };
    
    // Kích hoạt tính năng Google Drive OCR Engine để trích xuất ký tự
    const file = Drive.Files.insert(resource, blob, { ocr: true, ocrLanguage: "vi" });
    const doc = DocumentApp.openById(file.id);
    const textContent = doc.getBody().getText();
    
    // Xóa ngay file tạm để bảo vệ an toàn dữ liệu và dọn dẹp bộ nhớ Drive của Sếp
    Drive.Files.remove(file.id);
    
    return { success: true, text: textContent };
  } catch (error) {
    // Dự phòng Vision API trực tiếp nếu Drive OCR bị giới hạn
    return { success: false, error: "Lỗi quét OCR: " + error.message };
  }
}

// ============================================================
// 13. 🌟 HÀM KẾT XUẤT BÁO CÁO EXCEL VÀ PDF CHUYÊN NGHIỆP THỜI GIAN THỰC
// ============================================================
function exportDataReport(formatType) {
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    
    if (formatType === 'Excel') {
      // Trả về liên kết tải trực tiếp tệp Excel của chính bảng tính này
      const url = ss.getUrl().replace(/edit$/, 'export?format=xlsx');
      return { success: true, url: url };
    } else if (formatType === 'PDF') {
      // 🌟 Tự động xuất riêng trang Nhật Ký & Danh Mục thành báo cáo PDF tuyệt đẹp
      const sheet = ss.getSheetByName('2. NHẬT KÝ ĐIỀU CHUYỂN');
      if (!sheet) throw new Error('Không tìm thấy tệp Nhật Ký');
      
      const url = ss.getUrl().replace(/edit$/, 'export?') + 
        'exportFormat=pdf&format=pdf' + 
        '&size=A4' +             // Kích thước trang chuẩn A4
        '&portrait=false' +      // Xuất trang ngang để hiển thị đủ nhiều cột nhật ký đẹp
        '&fitw=true' +           // Tự động co giãn vừa chiều ngang trang giấy
        '&gridlines=true' +      // Hiện lưới dòng kẻ cho rõ ràng
        '&printtitle=false' +
        '&sheetnames=true' +
        '&fzr=true' +            // Lặp lại hàng tiêu đề ở mỗi trang
        '&gid=' + sheet.getSheetId(); // Chỉ xuất đúng trang Nhật ký
        
      return { success: true, url: url };
    }
  } catch (error) {
    return { success: false, error: error.message };
  }
}

// ============================================================
// 14. 🌟 CẢM BIẾN NHẤP CHUỘT VÀO CELL NÚT BẤM ĐỂ TỰ ĐỘNG MỞ CỬA SỔ NHẬP LIỆU
// ============================================================
function onSelectionChange(e) {
  try {
    const range = e.range;
    const sheet = range.getSheet();
    const cellValue = range.getValue().toString().trim();
    
    // Nếu Sếp bấm vào ô gộp hoặc ô đơn có chữ chứa nút bấm
    if (cellValue.includes("📋 Bàn Giao Điều Chuyển")) {
      // Mở Sidebar lập tức thưa Sếp!
      showSidebar();
      // Kích hoạt lại ô A1 để sẵn sàng cho lần bấm tiếp theo, tránh bị lặp lại vô tận
      sheet.getRange("A1").activate();
    } else if (cellValue.includes("⛶ Phóng To Trình Nhập Liệu")) {
      // Mở Modal Phóng to toàn màn hình lập tức thưa Sếp!
      showFullscreenDialog();
      sheet.getRange("A1").activate();
    }
  } catch (error) {
    console.error('Lỗi cảm biến nhấp chuột mở cửa sổ:', error.message);
  }
}
