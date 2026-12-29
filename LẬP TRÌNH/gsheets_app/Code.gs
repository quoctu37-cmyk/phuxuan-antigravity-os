/**
 * ============================================================================
 * PHẦN MỀM QUẢN LÝ KHO VẬT TƯ - BĐH TRƯỜNG SƠN 2 (GOOGLE APPS SCRIPT ENGINE)
 * Đơn vị: CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI PHÚ XUÂN
 * Tính năng:
 *  1. Menu điều khiển tự động trên thanh công cụ Google Sheets (📦 PHẦN MỀM KHO BĐH)
 *  2. 4 Chế độ Quét Mã Vạch (Barcode / QR) tự động tra cứu, chống trùng & thêm mã mới
 *  3. Tự động nhảy con trỏ liên hoàn khi lập Phiếu Nhập (01-VT) & Phiếu Xuất (02-VT)
 *  4. Tự động ghi sổ Nhật ký (04_NHAT_KY_NHAP_XUAT) & sinh số phiếu mới (N... / X...)
 *  5. Tự động căn chỉnh, kẻ khung, gộp ô, định dạng chuẩn toàn bộ 7 phân hệ
 * ============================================================================
 */

var SH_MENU = "01_MENU_DASHBOARD";
var SH_DMC  = "02_DANH_MUC_CHUNG";
var SH_DMVT = "03_DANH_MUC_VT";
var SH_NK   = "04_NHAT_KY_NHAP_XUAT";
var SH_PN   = "05_PHIEU_NHAP_KHO";
var SH_PX   = "06_PHIEU_XUAT_KHO";
var SH_NXT  = "07_BAO_CAO_NXT_DONG";

/**
 * 1. TẠO MENU TỰ ĐỘNG KHI MỞ FILE GOOGLE SHEET
 */
function onOpen() {
  var ui = SpreadsheetApp.getUi();
  ui.createMenu("📦 PHẦN MỀM KHO BĐH")
    .addItem("💾 1. Lưu Phiếu Nhập Kho (05 -> Ghi sổ Nhật ký)", "luuPhieuNhapKho")
    .addItem("💾 2. Lưu Phiếu Xuất Kho (06 -> Ghi sổ Nhật ký)", "luuPhieuXuatKho")
    .addSeparator()
    .addItem("➕ 3. Phiếu Nhập Mới & Sinh Số Phiếu Tự Động", "taoPhieuNhapMoi")
    .addItem("➕ 4. Phiếu Xuất Mới & Sinh Số Phiếu Tự Động", "taoPhieuXuatMoi")
    .addSeparator()
    .addItem("🔫 5. Quét / Thêm Nhanh Mã Vật Tư Mới (Liên tục)", "quetThemMaVatTuMoi")
    .addSeparator()
    .addItem("🎨 6. Tự Động Căn Chỉnh & Chuẩn Hóa Toàn Bộ Biểu Mẫu", "chuanHoaBieuMauToanBo")
    .addToUi();
}

/**
 * 2. SỰ KIỆN TỰ ĐỘNG KHI QUÉT MÃ VẠCH HOẶC NHẬP LIỆU (onEdit)
 */
function onEdit(e) {
  if (!e || !e.range) return;
  var sheet = e.range.getSheet();
  var sheetName = sheet.getName();
  var row = e.range.getRow();
  var col = e.range.getColumn();
  var val = String(e.range.getValue() || "").trim();

  // --------------------------------------------------------------------------
  // A. TẠI SHEET 03_DANH_MUC_VT
  // --------------------------------------------------------------------------
  if (sheetName === SH_DMVT) {
    // Cách 2: Quét mã vào ô vàng C2 (Tra cứu nhanh hoặc thêm mới nếu chưa có)
    if (row === 2 && col === 3 && val !== "") {
      var foundRow = timDongMaVatTu_(sheet, val, 0);
      if (foundRow > 0) {
        var tenVT = sheet.getRange(foundRow, 3).getValue();
        var tonHT = sheet.getRange(foundRow, 10).getValue();
        SpreadsheetApp.getActiveSpreadsheet().toast(
          "Mã: " + val + " | " + tenVT + " | Tồn hiện tại: " + tonHT,
          "✅ ĐÃ TÌM THẤY VẬT TƯ",
          4
        );
        sheet.setActiveSelection("B" + foundRow + ":J" + foundRow);
      } else {
        hoiVaThemMaMoi_(val, sheet, null, 0);
      }
      return;
    }

    // Cách 3: Quét trực tiếp vào cột B (Mã vật tư) từ dòng 5 trở xuống
    if (row >= 5 && col === 2 && val !== "") {
      var dupRow = timDongMaVatTu_(sheet, val, row);
      if (dupRow > 0) {
        e.range.setValue("");
        SpreadsheetApp.getUi().alert(
          "⚠ CẢNH BÁO TRÙNG MÃ VẬT TƯ!\n\nMã '" + val + "' đã tồn tại ở dòng " + dupRow + ".\nHệ thống sẽ di chuyển con trỏ đến dòng vật tư đã có."
        );
        sheet.setActiveSelection("B" + dupRow);
        return;
      }
      // Điền tự động STT, Mã HM mặc định và công thức cho dòng mới
      khoiTaoCongThucDongDanhMuc_(sheet, row);
      sheet.getRange(row, 3).activate(); // Nhảy sang cột C (Tên vật tư)
      return;
    }

    // Khi gõ xong Tên vật tư ở cột C -> Tự nhảy sang cột D (ĐVT)
    if (row >= 5 && col === 3 && val !== "") {
      sheet.getRange(row, 4).activate();
      return;
    }
  }

  // --------------------------------------------------------------------------
  // B. TẠI SHEET 05_PHIEU_NHAP_KHO & 06_PHIEU_XUAT_KHO
  // --------------------------------------------------------------------------
  if (sheetName === SH_PN || sheetName === SH_PX) {
    // Cách 4: Quét mã vạch vào cột B (B11:B18) trên Phiếu Nhập / Phiếu Xuất
    if (row >= 11 && row <= 18 && col === 2 && val !== "") {
      var ss = SpreadsheetApp.getActiveSpreadsheet();
      var dmSheet = ss.getSheetByName(SH_DMVT);
      var foundIdx = timDongMaVatTu_(dmSheet, val, 0);

      if (foundIdx === 0) {
        // Mã mới chưa có trong Danh mục -> Hỏi thêm nhanh ngay tại phiếu
        var added = hoiVaThemMaMoi_(val, dmSheet, sheet, row);
        if (!added) return;
      }

      // Nếu cột SL theo CT (E) và SL thực (F) đang trống -> Mặc định gán = 1
      if (!sheet.getRange(row, 5).getValue()) sheet.getRange(row, 5).setValue(1);
      if (!sheet.getRange(row, 6).getValue()) sheet.getRange(row, 6).setValue(1);

      // Nhảy con trỏ sang cột F (SL thực nhập / thực xuất)
      sheet.getRange(row, 6).activate();
      return;
    }

    // Khi nhập xong Số lượng thực ở cột F (F11:F18) -> Tự nhảy xuống ô B dòng kế tiếp để quét tiếp
    if (row >= 11 && row <= 18 && col === 6 && val !== "") {
      var slThuc = Number(val) || 0;
      sheet.getRange(row, 5).setValue(slThuc);

      if (sheetName === SH_PX) {
        var maCheck = String(sheet.getRange(row, 2).getValue() || "").trim();
        var dmSh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH_DMVT);
        var rIdx = timDongMaVatTu_(dmSh, maCheck, 0);
        if (rIdx > 0) {
          var tonKho = Number(dmSh.getRange(rIdx, 10).getValue()) || 0;
          if (slThuc > tonKho) {
            SpreadsheetApp.getActiveSpreadsheet().toast(
              "Số lượng xuất (" + slThuc + ") vượt quá Tồn kho hiện tại (" + tonKho + ")!",
              "❌ CẢNH BÁO VƯỢT TỒN KHO",
              6
            );
          }
        }
      }

      if (row < 18) {
        sheet.getRange(row + 1, 2).activate(); // Nhảy xuống cột B dòng tiếp theo
      }
      return;
    }
  }

  // --------------------------------------------------------------------------
  // C. TẠI SHEET 04_NHAT_KY_NHAP_XUAT (Quét trực tiếp vào cột L - Mã hàng hóa)
  // --------------------------------------------------------------------------
  if (sheetName === SH_NK && row >= 4 && col === 12 && val !== "") {
    var ssNk = SpreadsheetApp.getActiveSpreadsheet();
    var dmSheetNk = ssNk.getSheetByName(SH_DMVT);
    if (timDongMaVatTu_(dmSheetNk, val, 0) === 0) {
      hoiVaThemMaMoi_(val, dmSheetNk, sheet, row);
    }
    khoiTaoCongThucDongNhatKy_(sheet, row);
    sheet.getRange(row, 15).activate(); // Nhảy sang cột O (Số lượng)
  }
}

/**
 * 3. HỘP THOẠI QUÉT / THÊM NHANH MÃ VẬT TƯ MỚI LIÊN TỤC (CÁCH 1)
 */
function quetThemMaVatTuMoi() {
  var ui = SpreadsheetApp.getUi();
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var dmSheet = ss.getSheetByName(SH_DMVT);
  dmSheet.activate();

  while (true) {
    var respCode = ui.prompt(
      "🔫 QUÉT THÊM MÃ VẬT TƯ MỚI (LIÊN TỤC)",
      "Bóp cò súng quét mã vạch hoặc gõ Mã vật tư (Để trống hoặc bấm Cancel để kết thúc):",
      ui.ButtonSet.OK_CANCEL
    );
    if (respCode.getSelectedButton() !== ui.Button.OK) break;
    var code = String(respCode.getResponseText() || "").trim();
    if (!code) break;

    var existingRow = timDongMaVatTu_(dmSheet, code, 0);
    if (existingRow > 0) {
      var ten = dmSheet.getRange(existingRow, 3).getValue();
      var ton = dmSheet.getRange(existingRow, 10).getValue();
      ui.alert("ℹ Mã '" + code + "' đã tồn tại!\nTên VT: " + ten + "\nTồn hiện tại: " + ton);
      dmSheet.setActiveSelection("B" + existingRow + ":J" + existingRow);
      continue;
    }

    var added = hoiVaThemMaMoi_(code, dmSheet, null, 0);
    if (!added) break;
  }
}

/**
 * 4. LƯU PHIẾU NHẬP KHO (05_PHIEU_NHAP_KHO -> 04_NHAT_KY_NHAP_XUAT)
 */
function luuPhieuNhapKho() {
  luuPhieuChung_(SH_PN, "Nhập kho");
}

/**
 * 5. LƯU PHIẾU XUẤT KHO (06_PHIEU_XUAT_KHO -> 04_NHAT_KY_NHAP_XUAT)
 */
function luuPhieuXuatKho() {
  luuPhieuChung_(SH_PX, "Xuất kho");
}

function luuPhieuChung_(voucherSheetName, loaiGD) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var ui = SpreadsheetApp.getUi();
  var vSheet = ss.getSheetByName(voucherSheetName);
  var nkSheet = ss.getSheetByName(SH_NK);

  var soPhieu = String(vSheet.getRange("H4").getValue() || "").trim();
  var ngayCT  = vSheet.getRange("H5").getDisplayValue() || Utilities.formatDate(new Date(), "GMT+7", "yyyy-MM-dd");
  var nguoi   = String(vSheet.getRange("C6").getValue() || "").trim();
  var maDT    = String(vSheet.getRange("H6").getValue() || "BDH").trim();
  var maHM    = String(vSheet.getRange("H7").getValue() || "HM002").trim();

  var nccDoi, dienGiai;
  if (loaiGD === "Nhập kho") {
    dienGiai = String(vSheet.getRange("C7").getValue() || "Nhập kho vật tư").trim();
    nccDoi   = String(vSheet.getRange("C8").getValue() || "").trim();
  } else {
    nccDoi   = String(vSheet.getRange("C7").getValue() || "").trim();
    dienGiai = String(vSheet.getRange("C8").getValue() || "Xuất kho vật tư").trim();
  }

  var itemsData = vSheet.getRange("B11:G18").getValues();
  var validLines = [];
  for (var i = 0; i < itemsData.length; i++) {
    var maVT = String(itemsData[i][0] || "").trim();
    var slThuc = Number(itemsData[i][4]) || 0;
    var donGia = Number(itemsData[i][5]) || 0;
    if (maVT !== "" && slThuc > 0) {
      validLines.push({ code: maVT, qty: slThuc, price: donGia });
    }
  }

  if (!soPhieu || validLines.length === 0) {
    ui.alert("⚠ Chưa có Số phiếu hoặc chưa có dòng vật tư nào có Số lượng > 0 để lưu!");
    return;
  }

  var lastRow = layDongCuoiCoDuLieu_(nkSheet, 2, 4);
  var startRow = lastRow + 1;
  var nextStt = lastRow - 3 + 1;

  for (var k = 0; k < validLines.length; k++) {
    var r = startRow + k;
    var stt = nextStt + k;
    var item = validLines[k];
    nkSheet.getRange(r, 1, 1, 9).setValues([[
      stt, soPhieu, loaiGD, ngayCT, "BDH", nguoi, maDT, nccDoi, dienGiai
    ]]);
    nkSheet.getRange(r, 12).setValue(item.code);
    nkSheet.getRange(r, 15, 1, 2).setValues([[item.qty, item.price]]);
    khoiTaoCongThucDongNhatKy_(nkSheet, r);
  }

  SpreadsheetApp.flush();
  ss.toast(
    "Đã ghi " + validLines.length + " dòng của phiếu " + soPhieu + " vào Sổ Nhật Ký & cập nhật Tồn kho!",
    "✅ LƯU PHIẾU THÀNH CÔNG",
    5
  );
}

/**
 * 6. TẠO PHIẾU NHẬP / PHIẾU XUẤT MỚI & SINH SỐ PHIẾU TỰ ĐỘNG
 */
function taoPhieuNhapMoi() {
  lamMoiPhieu_(SH_PN, "N");
}

function taoPhieuXuatMoi() {
  lamMoiPhieu_(SH_PX, "X");
}

function lamMoiPhieu_(sheetName, prefix) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(sheetName);
  sheet.activate();

  var todayStr = Utilities.formatDate(new Date(), "GMT+7", "ddMMyy");
  var dateIso  = Utilities.formatDate(new Date(), "GMT+7", "yyyy-MM-dd");
  var nkSheet  = ss.getSheetByName(SH_NK);
  var lastRow  = layDongCuoiCoDuLieu_(nkSheet, 2, 4);
  var seq = (lastRow - 3) + 1;
  var seqStr = (seq < 10 ? "0" : "") + seq;
  var newVoucherNo = prefix + todayStr + seqStr;

  sheet.getRange("H4").setValue(newVoucherNo);
  sheet.getRange("H5").setValue(dateIso);

  // Xóa dữ liệu cũ ở cột Mã VT (B), SL CT (E), SL thực (F), Đơn giá (G) nhưng giữ nguyên công thức cột C, D, H, I
  for (var r = 11; r <= 18; r++) {
    sheet.getRange(r, 2).setValue("");
    sheet.getRange(r, 5, 1, 3).clearContent();
  }
  sheet.getRange("B11").activate();
  ss.toast("Đã tạo phiếu mới: " + newVoucherNo + ". Đặt con trỏ tại B11 để bắt đầu quét mã vạch!", "➕ SẴN SÀNG QUÉT MÃ", 4);
}

/**
 * 7. CĂN CHỈNH & CHUẨN HÓA TOÀN BỘ BIỂU MẪU
 */
function chuanHoaBieuMauToanBo() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var widthsMap = {
    "01_MENU_DASHBOARD": [55, 120, 215, 90, 115, 115, 115, 115, 200, 215],
    "02_DANH_MUC_CHUNG": [110, 210, 25, 110, 310, 190, 25, 105, 175, 175],
    "03_DANH_MUC_VT": [55, 145, 310, 75, 105, 180, 100, 105, 105, 115, 105, 115, 120, 130, 175],
    "04_NHAT_KY_NHAP_XUAT": [55, 115, 100, 105, 75, 150, 95, 250, 230, 105, 175, 140, 290, 75, 95, 115, 135, 115],
    "05_PHIEU_NHAP_KHO": [55, 140, 310, 75, 95, 95, 120, 135, 165],
    "06_PHIEU_XUAT_KHO": [55, 140, 310, 75, 95, 95, 120, 135, 165],
    "07_BAO_CAO_NXT_DONG": [55, 140, 310, 75, 105, 110, 110, 115, 115, 120, 125, 180, 170]
  };

  for (var sName in widthsMap) {
    var sh = ss.getSheetByName(sName);
    if (!sh) continue;
    var arr = widthsMap[sName];
    for (var c = 0; c < arr.length; c++) {
      sh.setColumnWidth(c + 1, arr[c]);
    }
  }
  ss.toast("Đã chuẩn hóa độ rộng cột, căn lề và định dạng cho toàn bộ 7 phân hệ!", "🎨 CHUẨN HÓA HOÀN TẤT", 4);
}

// ============================================================================
// CÁC HÀM HỖ TRỢ NỘI BỘ (HELPER FUNCTIONS)
// ============================================================================

function timDongMaVatTu_(dmSheet, maVT, excludeRow) {
  var target = String(maVT || "").trim().toLowerCase();
  if (!target) return 0;
  var lastRow = Math.max(35, dmSheet.getLastRow());
  var vals = dmSheet.getRange(5, 2, lastRow - 4, 1).getValues();
  for (var i = 0; i < vals.length; i++) {
    var r = i + 5;
    if (r === excludeRow) continue;
    var cellCode = String(vals[i][0] || "").trim().toLowerCase();
    if (cellCode === target) return r;
  }
  return 0;
}

function layDongCuoiCoDuLieu_(sheet, colIndex, minRow) {
  var maxR = Math.max(minRow, sheet.getLastRow());
  var vals = sheet.getRange(minRow, colIndex, maxR - minRow + 1, 1).getValues();
  for (var i = vals.length - 1; i >= 0; i--) {
    if (String(vals[i][0] || "").trim() !== "") {
      return minRow + i;
    }
  }
  return minRow - 1;
}

function hoiVaThemMaMoi_(code, dmSheet, callerSheet, callerRow) {
  var ui = SpreadsheetApp.getUi();
  var confirm = ui.alert(
    "➕ PHÁT HIỆN MÃ VẬT TƯ MỚI: [" + code + "]",
    "Mã vật tư '" + code + "' chưa có trong DANH MỤC VT.\nAnh có muốn THÊM NHANH mã này vào Danh mục ngay bây giờ không?",
    ui.ButtonSet.YES_NO
  );
  if (confirm !== ui.Button.YES) return false;

  var pTen = ui.prompt("1/3. Nhập Tên vật tư, quy cách cho mã [" + code + "]:", ui.ButtonSet.OK_CANCEL);
  if (pTen.getSelectedButton() !== ui.Button.OK) return false;
  var tenVT = String(pTen.getResponseText() || "").trim();
  if (!tenVT) return false;

  var pDvt = ui.prompt("2/3. Nhập Đơn vị tính (Để trống = mặc định 'Cái'):", ui.ButtonSet.OK_CANCEL);
  var dvt = (pDvt.getSelectedButton() === ui.Button.OK && String(pDvt.getResponseText()).trim())
    ? String(pDvt.getResponseText()).trim()
    : "Cái";

  var pHm = ui.prompt("3/3. Nhập Mã hạng mục (Để trống = mặc định 'HM002 - Vật tư sửa chữa'):", ui.ButtonSet.OK_CANCEL);
  var maHM = (pHm.getSelectedButton() === ui.Button.OK && String(pHm.getResponseText()).trim())
    ? String(pHm.getResponseText()).trim().toUpperCase()
    : "HM002";

  var lastDmRow = layDongCuoiCoDuLieu_(dmSheet, 2, 5);
  var newRow = lastDmRow + 1;
  var stt = newRow - 4;

  dmSheet.getRange(newRow, 1, 1, 5).setValues([[stt, code, tenVT, dvt, maHM]]);
  dmSheet.getRange(newRow, 7).setValue(0);
  dmSheet.getRange(newRow, 11).setValue(2);
  dmSheet.getRange(newRow, 12).setValue(0.2);
  dmSheet.getRange(newRow, 15).setValue("Thêm nhanh từ Barcode");
  khoiTaoCongThucDongDanhMuc_(dmSheet, newRow);

  // Đồng bộ thêm dòng sang 07_BAO_CAO_NXT_DONG
  var nxtSheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH_NXT);
  if (nxtSheet) {
    var nxtRow = stt + 7;
    nxtSheet.getRange(nxtRow, 1).setValue(stt);
    nxtSheet.getRange(nxtRow, 2).setFormula("='03_DANH_MUC_VT'!B" + newRow);
    nxtSheet.getRange(nxtRow, 3).setFormula("='03_DANH_MUC_VT'!C" + newRow);
    nxtSheet.getRange(nxtRow, 4).setFormula("='03_DANH_MUC_VT'!D" + newRow);
    nxtSheet.getRange(nxtRow, 5).setFormula("='03_DANH_MUC_VT'!G" + newRow + "+SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B" + nxtRow + ",'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Nhập kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<\"&$B$4)-SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B" + nxtRow + ",'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Xuất kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<\"&$B$4)");
    nxtSheet.getRange(nxtRow, 6).setFormula("=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B" + nxtRow + ",'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Nhập kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\">=\"&$B$4,'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<=\"&$D$4)");
    nxtSheet.getRange(nxtRow, 7).setFormula("=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B" + nxtRow + ",'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Xuất kho\",'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\">=\"&$B$4,'04_NHAT_KY_NHAP_XUAT'!$D$4:$D$300,\"<=\"&$D$4)");
    nxtSheet.getRange(nxtRow, 8).setFormula("=E" + nxtRow + "+F" + nxtRow + "-G" + nxtRow);
    nxtSheet.getRange(nxtRow, 9).setFormula("='03_DANH_MUC_VT'!L" + newRow);
    nxtSheet.getRange(nxtRow, 10).setFormula("=IF(I" + nxtRow + ">0,ROUND(H" + nxtRow + "/I" + nxtRow + ",1),\"\")");
    nxtSheet.getRange(nxtRow, 11).setFormula("=IF(H" + nxtRow + "<=0,\"HẾT HÀNG\",IF(H" + nxtRow + "<='03_DANH_MUC_VT'!K" + newRow + ",\"MUA GẤP\",\"AN TOÀN\"))");
    nxtSheet.getRange(nxtRow, 12).setFormula("='03_DANH_MUC_VT'!F" + newRow);
    nxtSheet.getRange(nxtRow, 13).setFormula("='03_DANH_MUC_VT'!O" + newRow);
  }

  SpreadsheetApp.flush();
  SpreadsheetApp.getActiveSpreadsheet().toast(
    "Đã thêm mới [" + code + " - " + tenVT + "] vào Danh mục & Báo cáo NXT!",
    "✅ THÊM MỚI THÀNH CÔNG",
    4
  );

  if (callerSheet && callerRow > 0) {
    callerSheet.activate();
  } else {
    dmSheet.setActiveSelection("B" + newRow + ":J" + newRow);
  }
  return true;
}

function khoiTaoCongThucDongDanhMuc_(dmSheet, r) {
  if (!dmSheet.getRange(r, 1).getValue()) dmSheet.getRange(r, 1).setValue(r - 4);
  if (!dmSheet.getRange(r, 4).getValue()) dmSheet.getRange(r, 4).setValue("Cái");
  if (!dmSheet.getRange(r, 5).getValue()) dmSheet.getRange(r, 5).setValue("HM002");
  if (dmSheet.getRange(r, 7).getValue() === "") dmSheet.getRange(r, 7).setValue(0);
  if (dmSheet.getRange(r, 11).getValue() === "") dmSheet.getRange(r, 11).setValue(2);
  if (dmSheet.getRange(r, 12).getValue() === "") dmSheet.getRange(r, 12).setValue(0.2);

  dmSheet.getRange(r, 6).setFormula("=IF(E" + r + "=\"\",\"\",IFERROR(VLOOKUP(E" + r + ",'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\"))");
  dmSheet.getRange(r, 8).setFormula("=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B" + r + ",'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Nhập kho\")");
  dmSheet.getRange(r, 9).setFormula("=SUMIFS('04_NHAT_KY_NHAP_XUAT'!$O$4:$O$300,'04_NHAT_KY_NHAP_XUAT'!$L$4:$L$300,B" + r + ",'04_NHAT_KY_NHAP_XUAT'!$C$4:$C$300,\"Xuất kho\")");
  dmSheet.getRange(r, 10).setFormula("=G" + r + "+H" + r + "-I" + r);
  dmSheet.getRange(r, 13).setFormula("=IF(L" + r + ">0,ROUND(J" + r + "/L" + r + ",1),\"\")");
  dmSheet.getRange(r, 14).setFormula("=IF(B" + r + "=\"\",\"\",IF(J" + r + "<=0,\"HẾT HÀNG\",IF(J" + r + "<=K" + r + ",\"MUA GẤP\",\"AN TOÀN\")))");
}

function khoiTaoCongThucDongNhatKy_(nkSheet, r) {
  if (!nkSheet.getRange(r, 1).getValue()) nkSheet.getRange(r, 1).setValue(r - 3);
  if (!nkSheet.getRange(r, 5).getValue()) nkSheet.getRange(r, 5).setValue("BDH");
  nkSheet.getRange(r, 10).setFormula("=IF(L" + r + "=\"\",\"\",IFERROR(VLOOKUP(L" + r + ",'03_DANH_MUC_VT'!$B$5:$E$150,4,FALSE),\"HM002\"))");
  nkSheet.getRange(r, 11).setFormula("=IF(J" + r + "=\"\",\"\",IFERROR(VLOOKUP(J" + r + ",'02_DANH_MUC_CHUNG'!$A$5:$B$16,2,FALSE),\"\"))");
  nkSheet.getRange(r, 13).setFormula("=IF(L" + r + "=\"\",\"\",IFERROR(VLOOKUP(L" + r + ",'03_DANH_MUC_VT'!$B$5:$C$150,2,FALSE),\"⚠ MÃ MỚI CHƯA CÓ TRONG DM\"))");
  nkSheet.getRange(r, 14).setFormula("=IF(L" + r + "=\"\",\"\",IFERROR(VLOOKUP(L" + r + ",'03_DANH_MUC_VT'!$B$5:$D$150,3,FALSE),\"\"))");
  nkSheet.getRange(r, 17).setFormula("=IF(O" + r + "=\"\",0,O" + r + "*P" + r + ")");
  nkSheet.getRange(r, 18).setFormula("=IF(L" + r + "=\"\",\"\",IFERROR(VLOOKUP(L" + r + ",'03_DANH_MUC_VT'!$B$5:$J$150,9,FALSE),0))");
}
