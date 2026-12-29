/**
 * ============================================================================
 * TRỢ LÝ CÔNG VIỆC, LỊCH ÂM-DƯƠNG, TỬ VI TRỌN ĐỜI & ZALO BOT ONLINE 24/7
 * Chạy 100% trên Google Drive / Google Sheets (Không cần bật máy tính, không cần chung WiFi!)
 * ============================================================================
 */

var TZ_VN = 'Asia/Ho_Chi_Minh';
var SHEET_DB = 'DATABASE_JSON';
var SHEET_TASKS = 'CONG_VIEC';
var SHEET_LOG = 'NHAT_KY_ZALO';
var SHEET_BACKUPS = 'BACKUPS';

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('🌕 Trợ Lý Quốc Tú 24/7')
    .addItem('🚀 1. Kích hoạt Chạy Ngầm 24/7 (Báo sáng & Nhắc hẹn)', 'setupTriggers24x7')
    .addItem('🔗 2. Gắn Link Web App làm Webhook Zalo (Chat 2 chiều 24/7)', 'registerZaloWebhookPrompt')
    .addItem('💬 3. Gửi Bản Tin Công Việc Hôm Nay Sang Zalo Ngay', 'menuSendDailyBriefNow')
    .addItem('📱 4. Xem Link Web App Mở Trên Điện Thoại (4G/5G)', 'menuShowWebAppUrl')
    .addToUi();
}

function doGet(e) {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('Trợ Lý Công Việc, Tử Vi Trọn Đời & Lịch Tâm Linh (Online 24/7)')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

/**
 * Nhận tin nhắn Zalo tức thì 24/7 qua Webhook (khi đã Deploy Web App & Đăng ký Webhook)
 */
function doPost(e) {
  try {
    var raw = (e && e.postData && e.postData.contents) ? e.postData.contents : '{}';
    var payload = JSON.parse(raw);
    var msg = payload.message || payload.edited_message || payload;
    var chat = msg.chat || {};
    var sender = msg.from || msg.sender || {};
    var chatId = String(chat.id || msg.chat_id || sender.id || '');
    var text = String(msg.text || '').trim();

    if (chatId && text) {
      var db = _loadDb();
      db.zalo = db.zalo || {};
      if (!db.zalo.chatId) {
        db.zalo.chatId = chatId;
        db.zalo.enabled = true;
        _saveDb(db);
      }
      var res = _generateAssistantReply(text, db, 'zalo');
      if (db.zalo.botToken) {
        _sendZaloMessage(db.zalo.botToken, chatId, res.reply);
        _appendLog('ZALO WEBHOOK', 'OK', 'Khách: ' + text.slice(0, 60) + ' -> Đã trả lời');
      }
    }
    return ContentService.createTextOutput(JSON.stringify({ ok: true })).setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    _appendLog('ZALO WEBHOOK', 'LỖI', String(err));
    return ContentService.createTextOutput(JSON.stringify({ ok: false, error: String(err) })).setMimeType(ContentService.MimeType.JSON);
  }
}

// ==================== API CẦU NỐI CHO GIAO DIỆN WEB APP (Index.html) ====================
function gasGetInfo() {
  var webUrl = '';
  try {
    webUrl = ScriptApp.getService().getUrl() || '';
  } catch (e) {}
  return {
    lanIp: 'Google Cloud 24/7',
    port: 443,
    lanUrl: webUrl || SpreadsheetApp.getActiveSpreadsheet().getUrl()
  };
}

function gasLoadData() {
  return _loadDb();
}

function gasSaveData(incoming) {
  var existing = _loadDb();
  var exZalo = existing.zalo || {};
  var inZalo = incoming.zalo;
  if (!inZalo) {
    if (exZalo && Object.keys(exZalo).length > 0) incoming.zalo = exZalo;
  } else {
    if (!inZalo.botToken && exZalo.botToken) inZalo.botToken = exZalo.botToken;
    if (!inZalo.chatId && exZalo.chatId) inZalo.chatId = exZalo.chatId;
    if (!inZalo.geminiApiKey && exZalo.geminiApiKey) inZalo.geminiApiKey = exZalo.geminiApiKey;
    incoming.zalo = inZalo;
  }
  _saveDb(incoming);
  return { status: 'ok' };
}

function gasChat(message, history) {
  var db = _loadDb();
  var res = _generateAssistantReply(String(message || ''), db, 'web', history || []);
  return { ok: true, reply: res.reply, mutated: res.mutated, mode: res.mode };
}

function gasDetectZaloChat(botToken) {
  var res = _zaloRequest(botToken, 'getUpdates', { timeout: 5 });
  if (!res.ok) {
    if (res.error_code === 408) {
      return { ok: false, error: "Chưa thấy tin nhắn mới gửi tới Bot. Hãy nhắn 'Xin chào' vào Bot trên Zalo rồi thử lại!" };
    }
    return res;
  }
  var updates = Array.isArray(res.result) ? res.result : (res.result ? [res.result] : []);
  for (var i = updates.length - 1; i >= 0; i--) {
    var m = updates[i].message || updates[i].edited_message || updates[i];
    var cid = (m.chat && m.chat.id) || m.chat_id || (m.from && m.from.id);
    if (cid) {
      var dname = (m.from && (m.from.display_name || m.from.first_name)) || 'Tài khoản Zalo';
      return { ok: true, chat_id: String(cid), display_name: dname };
    }
  }
  return { ok: false, error: "Chưa tìm thấy Chat ID. Hãy nhắn 'Xin chào' tới Bot trên Zalo rồi bấm lại!" };
}

function gasSendZalo(botToken, chatId, text) {
  var db = _loadDb();
  var z = db.zalo || {};
  var tok = botToken || z.botToken || '';
  var cid = chatId || z.chatId || '';
  var msg = text || _buildDailyBriefText(db);
  var r = _sendZaloMessage(tok, cid, msg);
  _appendLog('GỬI THỦ CÔNG', r.ok ? 'OK' : 'LỖI', r.ok ? 'Đã gửi thành công' : String(r.error || ''));
  return r;
}

function gasListBackups() {
  var sh = _getOrCreateSheet(SHEET_BACKUPS, ['Tên bản sao lưu', 'Thời gian lưu', 'Kích thước (KB)', 'Dữ liệu JSON']);
  var vals = sh.getDataRange().getValues();
  var out = [];
  for (var i = vals.length - 1; i >= 1; i--) {
    if (vals[i][0]) {
      out.push({ name: String(vals[i][0]), modified: String(vals[i][1]), sizeKb: Number(vals[i][2]) || 0 });
    }
  }
  return { ok: true, backups: out };
}

function gasCreateBackup() {
  var db = _loadDb();
  var name = 'manual_' + Utilities.formatDate(new Date(), TZ_VN, 'yyyyMMdd_HHmmss') + '.json';
  _writeBackupRow(name, db);
  return { ok: true, filename: name };
}

function gasRestoreBackup(filename) {
  var sh = _getOrCreateSheet(SHEET_BACKUPS, ['Tên bản sao lưu', 'Thời gian lưu', 'Kích thước (KB)', 'Dữ liệu JSON']);
  var vals = sh.getDataRange().getValues();
  for (var i = vals.length - 1; i >= 1; i--) {
    if (String(vals[i][0]) === String(filename)) {
      var restored = JSON.parse(String(vals[i][3] || '{}'));
      var cur = _loadDb();
      if (!restored.zalo && cur.zalo) restored.zalo = cur.zalo;
      _saveDb(restored);
      return { ok: true, filename: filename };
    }
  }
  return { ok: false, error: 'Không tìm thấy bản sao lưu: ' + filename };
}

// ==================== MENU & BỘ LẬP LỊCH TỰ ĐỘNG 24/7 TRÊN GOOGLE CLOUD ====================
function setupTriggers24x7() {
  var triggers = ScriptApp.getProjectTriggers();
  for (var i = 0; i < triggers.length; i++) {
    if (triggers[i].getHandlerFunction() === 'cronZaloScheduler') {
      ScriptApp.deleteTrigger(triggers[i]);
    }
  }
  ScriptApp.newTrigger('cronZaloScheduler').timeBased().everyMinutes(5).create();
  _appendLog('CÀI ĐẶT 24/7', 'OK', 'Đã bật bộ hẹn giờ chạy ngầm 5 phút/lần trên Google Cloud');
  try {
    SpreadsheetApp.getUi().alert('✅ ĐÃ KÍCH HOẠT CHẠY NGẦM 24/7 THÀNH CÔNG!\n\nTừ giờ dù anh TẮT HẲN MÁY TÍNH, hệ thống Google Cloud vẫn tự động gửi Báo cáo sáng (07:00) và nhắc từng giờ hẹn công việc sang Zalo của anh mỗi ngày!');
  } catch (e) {}
}

function registerZaloWebhookPrompt() {
  var ui = SpreadsheetApp.getUi();
  var db = _loadDb();
  var tok = (db.zalo && db.zalo.botToken) || '';
  if (!tok) {
    ui.alert('⚠️ Chưa có Zalo Bot Token trong sheet DATABASE_JSON.');
    return;
  }
  var defaultUrl = '';
  try { defaultUrl = ScriptApp.getService().getUrl() || ''; } catch (e) {}
  var resp = ui.prompt(
    '🔗 Đăng ký Webhook Zalo Chat 2 Chiều 24/7',
    'Dán đường link Web App (dạng https://script.google.com/macros/s/.../exec) vừa nhận sau khi bấm Triển khai (Deploy):',
    ui.ButtonSet.OK_CANCEL
  );
  if (resp.getSelectedButton() !== ui.Button.OK) return;
  var url = resp.getResponseText().trim() || defaultUrl;
  if (!url || url.indexOf('https://') !== 0) {
    ui.alert('❌ Link Web App không hợp lệ (phải bắt đầu bằng https://).');
    return;
  }
  var res = _zaloRequest(tok, 'setWebhook', { url: url });
  if (res.ok) {
    _appendLog('SET WEBHOOK', 'OK', url);
    ui.alert('✅ ĐĂNG KÝ ZALO WEBHOOK 24/7 THÀNH CÔNG!\n\nBây giờ anh có thể TẮT MÁY TÍNH và nhắn tin trò chuyện với Bot Troly-tu trên Zalo bằng 4G/5G từ bất cứ đâu!');
  } else {
    ui.alert('❌ Zalo trả về lỗi: ' + JSON.stringify(res));
  }
}

function menuSendDailyBriefNow() {
  var r = gasSendZalo();
  SpreadsheetApp.getUi().alert(r.ok ? '✅ Đã gửi Bản tin Công việc & Tâm Linh hôm nay sang Zalo thành công!' : ('❌ Lỗi: ' + JSON.stringify(r)));
}

function menuShowWebAppUrl() {
  var url = '';
  try { url = ScriptApp.getService().getUrl() || ''; } catch (e) {}
  SpreadsheetApp.getUi().alert(url ? ('📱 Đường link mở Web App trên Điện thoại (4G/5G mọi nơi):\n\n' + url) : 'Anh hãy bấm nút "Triển khai (Deploy) → Triển khai mới → Ứng dụng web" ở góc trên phải trình soạn thảo Apps Script trước để lấy link nhé!');
}

function cronZaloScheduler() {
  var db = _loadDb();
  var z = db.zalo || {};
  if (!z.enabled || !z.botToken || !z.chatId) return;

  var now = new Date();
  var todayIso = Utilities.formatDate(now, TZ_VN, 'yyyy-MM-dd');
  var hhmm = Utilities.formatDate(now, TZ_VN, 'HH:mm');
  var sentLog = _loadSentLog();
  var changed = false;

  // 1. Báo cáo sáng hằng ngày
  if (z.dailyBriefEnabled !== false) {
    var briefTime = z.dailyBriefTime || '07:00';
    var dailyKey = 'daily_' + todayIso;
    if (!sentLog[dailyKey] && hhmm >= briefTime && hhmm <= _addMinutesHHMM(briefTime, 120)) {
      var briefMsg = _buildDailyBriefText(db);
      var r = _sendZaloMessage(z.botToken, z.chatId, briefMsg);
      if (r.ok) {
        sentLog[dailyKey] = Utilities.formatDate(now, TZ_VN, 'dd/MM/yyyy HH:mm:ss');
        changed = true;
        _appendLog('BÁO SÁNG 24/7', 'OK', 'Gửi tự động lúc ' + hhmm);
      }
    }
  }

  // 2. Nhắc đúng giờ hẹn từng công việc
  if (z.taskAlertEnabled !== false) {
    var tasks = db.tasks || [];
    for (var i = 0; i < tasks.length; i++) {
      var t = tasks[i];
      if (t.completed || !t.dueDate) continue;
      var dueTime = t.dueTime || '08:00';
      var remindMin = Number(t.remindBefore) || 0;
      var targetMs = _parseVnDateTimeMs(t.dueDate, dueTime) - remindMin * 60000;
      var diffSec = (now.getTime() - targetMs) / 1000;
      var tKey = 'task_' + t.id + '_' + t.dueDate + '_' + dueTime + '_' + remindMin;
      if (diffSec >= 0 && diffSec <= 420 && !sentLog[tKey]) {
        var msg = '🔔 NHẮC LỊCH HẸN CÔNG VIỆC\n━━━━━━━━━━━━━━━━━━━━\n📌 ' + t.title +
          '\n⏰ Hạn: ' + dueTime + ' ngày ' + _fmtDisplayDate(t.dueDate) +
          '\n📁 ' + (t.category || 'Công việc') +
          (t.desc ? ('\n📝 ' + t.desc) : '');
        var rt = _sendZaloMessage(z.botToken, z.chatId, msg);
        if (rt.ok) {
          sentLog[tKey] = hhmm;
          changed = true;
          _appendLog('NHẮC HẸN 24/7', 'OK', t.title);
        }
      }
    }
  }

  if (changed) _saveSentLog(sentLog);
}

// ==================== LƯU TRỮ GOOGLE SHEETS (DATABASE_JSON, CONG_VIEC, BACKUPS) ====================
function _getOrCreateSheet(name, headers) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    if (headers) sh.appendRow(headers);
  }
  return sh;
}

function _loadDb() {
  var sh = _getOrCreateSheet(SHEET_DB, ['KEY', 'VALUE', 'UPDATED_AT']);
  var vals = sh.getDataRange().getValues();
  var map = {};
  for (var i = 1; i < vals.length; i++) {
    if (vals[i][0]) map[String(vals[i][0])] = String(vals[i][1] || '');
  }
  var count = Number(map['DB_CHUNK_COUNT']) || 0;
  var jsonStr = '';
  for (var c = 0; c < count; c++) {
    jsonStr += (map['DB_CHUNK_' + c] || '');
  }
  try {
    return jsonStr ? JSON.parse(jsonStr) : {};
  } catch (e) {
    return {};
  }
}

function _saveDb(db) {
  var sh = _getOrCreateSheet(SHEET_DB, ['KEY', 'VALUE', 'UPDATED_AT']);
  var nowStr = Utilities.formatDate(new Date(), TZ_VN, 'dd/MM/yyyy HH:mm:ss');
  var sentLogStr = JSON.stringify(_loadSentLog());
  var raw = JSON.stringify(db);
  var chunks = [];
  for (var i = 0; i < raw.length; i += 40000) {
    chunks.push(raw.slice(i, i + 40000));
  }
  if (chunks.length === 0) chunks.push('{}');

  var rows = [['KEY', 'VALUE', 'UPDATED_AT'], ['DB_CHUNK_COUNT', String(chunks.length), nowStr]];
  for (var c = 0; c < chunks.length; c++) {
    rows.push(['DB_CHUNK_' + c, chunks[c], nowStr]);
  }
  rows.push(['SENT_LOG_JSON', sentLogStr, nowStr]);

  sh.clearContents();
  sh.getRange(1, 1, rows.length, 3).setValues(rows);

  // Đồng bộ bảng công việc dễ đọc trên sheet CONG_VIEC
  _syncTasksReadableSheet(db.tasks || []);
  // Auto-backup theo ngày
  var autoName = 'auto_' + Utilities.formatDate(new Date(), TZ_VN, 'yyyy-MM-dd') + '.json';
  _writeBackupRow(autoName, db, true);
}

function _syncTasksReadableSheet(tasks) {
  var sh = _getOrCreateSheet(SHEET_TASKS, ['Trạng thái', 'Mức độ', 'Ngày hạn', 'Giờ', 'Mảng việc', 'Người phụ trách', 'Tên công việc', 'Lặp lại', 'Ghi chú']);
  var rows = [['Trạng thái', 'Mức độ', 'Ngày hạn', 'Giờ', 'Mảng việc', 'Người phụ trách', 'Tên công việc', 'Lặp lại', 'Ghi chú']];
  for (var i = 0; i < tasks.length; i++) {
    var t = tasks[i];
    rows.push([
      t.completed ? 'Đã xong' : 'Cần làm',
      t.priority || 'normal',
      t.dueDate || '',
      t.dueTime || '',
      t.category || '',
      t.assignee || '',
      t.title || '',
      t.recurrence || 'none',
      t.desc || ''
    ]);
  }
  sh.clearContents();
  sh.getRange(1, 1, rows.length, 9).setValues(rows);
}

function _writeBackupRow(name, db, replaceIfSameName) {
  var sh = _getOrCreateSheet(SHEET_BACKUPS, ['Tên bản sao lưu', 'Thời gian lưu', 'Kích thước (KB)', 'Dữ liệu JSON']);
  var nowStr = Utilities.formatDate(new Date(), TZ_VN, 'dd/MM/yyyy HH:mm:ss');
  var raw = JSON.stringify(db);
  var sizeKb = Math.round((raw.length / 1024) * 10) / 10;
  var vals = sh.getDataRange().getValues();
  if (replaceIfSameName) {
    for (var i = 1; i < vals.length; i++) {
      if (String(vals[i][0]) === name) {
        sh.getRange(i + 1, 1, 1, 4).setValues([[name, nowStr, sizeKb, raw.slice(0, 48000)]]);
        return;
      }
    }
  }
  sh.appendRow([name, nowStr, sizeKb, raw.slice(0, 48000)]);
  // Giữ tối đa 14 bản sao lưu gần nhất
  if (sh.getLastRow() > 15) {
    sh.deleteRow(2);
  }
}

function _loadSentLog() {
  var sh = _getOrCreateSheet(SHEET_DB, ['KEY', 'VALUE', 'UPDATED_AT']);
  var vals = sh.getDataRange().getValues();
  for (var i = 1; i < vals.length; i++) {
    if (String(vals[i][0]) === 'SENT_LOG_JSON') {
      try { return JSON.parse(String(vals[i][1] || '{}')); } catch (e) { return {}; }
    }
  }
  return {};
}

function _saveSentLog(logObj) {
  var sh = _getOrCreateSheet(SHEET_DB, ['KEY', 'VALUE', 'UPDATED_AT']);
  var nowStr = Utilities.formatDate(new Date(), TZ_VN, 'dd/MM/yyyy HH:mm:ss');
  var vals = sh.getDataRange().getValues();
  for (var i = 1; i < vals.length; i++) {
    if (String(vals[i][0]) === 'SENT_LOG_JSON') {
      sh.getRange(i + 1, 2, 1, 2).setValues([[JSON.stringify(logObj), nowStr]]);
      return;
    }
  }
  sh.appendRow(['SENT_LOG_JSON', JSON.stringify(logObj), nowStr]);
}

function _appendLog(type, status, summary) {
  try {
    var sh = _getOrCreateSheet(SHEET_LOG, ['Thời gian (VN)', 'Loại thông báo', 'Trạng thái', 'Tóm tắt nội dung']);
    var nowStr = Utilities.formatDate(new Date(), TZ_VN, 'dd/MM/yyyy HH:mm:ss');
    sh.appendRow([nowStr, type, status, summary]);
    if (sh.getLastRow() > 200) sh.deleteRow(2);
  } catch (e) {}
}

// ==================== ZALO BOT API & GEMINI AI ====================
function _zaloRequest(botToken, method, payload) {
  var tok = String(botToken || '').trim();
  if (!tok) return { ok: false, error: 'Chưa có Zalo Bot Token.' };
  if (tok.toLowerCase().indexOf('bot') === 0 && tok.indexOf(':') > 0) tok = tok.slice(3);
  var url = 'https://bot-api.zapps.me/bot' + tok + '/' + method;
  try {
    var resp = UrlFetchApp.fetch(url, {
      method: 'post',
      contentType: 'application/json',
      payload: JSON.stringify(payload || {}),
      muteHttpExceptions: true
    });
    return JSON.parse(resp.getContentText() || '{}');
  } catch (e) {
    return { ok: false, error: String(e) };
  }
}

function _sendZaloMessage(botToken, chatId, text) {
  var remaining = String(text || '').trim();
  var last = { ok: false, error: 'Nội dung trống' };
  while (remaining.length > 0) {
    var chunk = remaining;
    if (remaining.length > 1900) {
      var cut = remaining.lastIndexOf('\n', 1900);
      if (cut <= 0) cut = 1900;
      chunk = remaining.slice(0, cut).trim();
      remaining = remaining.slice(cut).trim();
    } else {
      remaining = '';
    }
    last = _zaloRequest(botToken, 'sendMessage', { chat_id: String(chatId).trim(), text: chunk });
    if (!last.ok) return last;
  }
  return last;
}

function _callGemini(apiKey, sysPrompt, userMsg, history) {
  if (!apiKey) return null;
  var url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=' + encodeURIComponent(apiKey);
  var contents = [];
  var h = history || [];
  for (var i = Math.max(0, h.length - 6); i < h.length; i++) {
    contents.push({ role: h[i].role === 'user' ? 'user' : 'model', parts: [{ text: String(h[i].text || '') }] });
  }
  contents.push({ role: 'user', parts: [{ text: userMsg }] });
  try {
    var resp = UrlFetchApp.fetch(url, {
      method: 'post',
      contentType: 'application/json',
      payload: JSON.stringify({
        systemInstruction: { parts: [{ text: sysPrompt }] },
        contents: contents,
        generationConfig: { temperature: 0.7, maxOutputTokens: 900 }
      }),
      muteHttpExceptions: true
    });
    var data = JSON.parse(resp.getContentText() || '{}');
    if (data.candidates && data.candidates[0] && data.candidates[0].content) {
      return data.candidates[0].content.parts.map(function (p) { return p.text || ''; }).join('').trim();
    }
  } catch (e) {}
  return null;
}

// ==================== BỘ NÃO TRỢ LÝ TRÒ CHUYỆN & BẢN TIN HẰNG NGÀY ====================
function _buildDailyBriefText(db) {
  var now = new Date();
  var todayIso = Utilities.formatDate(now, TZ_VN, 'yyyy-MM-dd');
  var todayDisp = Utilities.formatDate(now, TZ_VN, 'dd/MM/yyyy');
  var owner = (db.profile && db.profile.name) || 'Anh Quốc Tú';
  var tasks = db.tasks || [];
  var pending = tasks.filter(function (t) { return !t.completed; });
  var overdue = pending.filter(function (t) { return (t.dueDate || '') < todayIso; });
  var dueToday = pending.filter(function (t) { return (t.dueDate || '') === todayIso; });

  var lines = [
    '☀️ BẢN TIN CÔNG VIỆC & TÂM LINH HẰNG NGÀY (ONLINE 24/7)',
    '👤 Kính chào ' + owner + ' • 📅 Ngày ' + todayDisp,
    '━━━━━━━━━━━━━━━━━━━━'
  ];
  if (db.dailySpiritualSummary) {
    lines.push(db.dailySpiritualSummary);
    lines.push('━━━━━━━━━━━━━━━━━━━━');
  }
  if (overdue.length > 0) {
    lines.push('🚨 VIỆC QUÁ HẠN (' + overdue.length + '):');
    overdue.forEach(function (t, i) { lines.push('  ' + (i + 1) + '. 🔥 ' + t.title + ' (Hạn: ' + _fmtDisplayDate(t.dueDate) + ')'); });
    lines.push('');
  }
  if (dueToday.length > 0) {
    lines.push('📋 CÔNG VIỆC HÔM NAY (' + dueToday.length + '):');
    dueToday.forEach(function (t, i) { lines.push('  ' + (i + 1) + '. [' + (t.dueTime || '08:00') + '] ' + t.title); });
  } else if (overdue.length === 0) {
    lines.push('✅ Hôm nay hiện chưa có công việc quá hạn hay đến hạn gấp.');
  }
  return lines.join('\n');
}

function _generateAssistantReply(userText, db, source, history) {
  var now = new Date();
  var todayIso = Utilities.formatDate(now, TZ_VN, 'yyyy-MM-dd');
  var text = String(userText || '').trim();
  var low = text.toLowerCase();
  var owner = (db.profile && db.profile.name) || 'Anh Quốc Tú';
  var tasks = db.tasks || [];

  // 1. Thêm việc tự nhiên ('+ ...', 'nhắc anh ...')
  if (text.indexOf('+') === 0 || /^(nhắc|nhac|thêm việc|them viec|đặt lịch|dat lich)\b/i.test(text)) {
    var body = text.replace(/^(\+|nhắc\s+anh|nhac\s+anh|nhắc|nhac|thêm\s+việc|them\s+viec|đặt\s+lịch|dat\s+lich)\s*/i, '').trim();
    if (body.length >= 2) {
      var targetDate = new Date(now.getTime());
      if (/\b(ngày mai|ngay mai|mai)\b/i.test(body)) {
        targetDate.setDate(targetDate.getDate() + 1);
        body = body.replace(/\b(ngày mai|ngay mai|mai)\b/gi, '');
      }
      var dueTime = Utilities.formatDate(new Date(now.getTime() + 3600000), TZ_VN, 'HH:mm');
      var mTime = body.match(/\b(\d{1,2})\s*(?:h|:|giờ|gio)\s*(\d{1,2})?\b/i);
      if (mTime) {
        dueTime = ('0' + mTime[1]).slice(-2) + ':' + ('0' + (mTime[2] || '00')).slice(-2);
        body = body.replace(mTime[0], '');
      }
      var dueDate = Utilities.formatDate(targetDate, TZ_VN, 'yyyy-MM-dd');
      var cleanTitle = body.replace(/\s+/g, ' ').trim() || text.slice(1).trim();
      tasks.unshift({
        id: 'gas_task_' + Date.now(),
        title: cleanTitle,
        category: 'Cá nhân & Gia đình',
        priority: 'high',
        dueDate: dueDate,
        dueTime: dueTime,
        recurrence: 'none',
        remindBefore: 15,
        subtasks: [],
        desc: 'Thêm từ Trợ lý 24/7 (' + source + ')',
        completed: false,
        createdAt: Date.now()
      });
      db.tasks = tasks;
      _saveDb(db);
      return {
        reply: 'Dạ em đã lưu ngay vào Google Sheets cho anh ' + owner + ' rồi ạ! ✅\n📌 ' + cleanTitle + '\n⏰ Lịch nhắc: ' + dueTime + ' ngày ' + _fmtDisplayDate(dueDate),
        mutated: true,
        mode: 'action'
      };
    }
  }

  // 2. Hoàn thành việc ('xong 1')
  var mDone = text.match(/^(?:xong|hoàn thành|hoan thanh|done)\s+(?:việc\s+|viec\s+)?(\d+)$/i);
  if (mDone) {
    var idx = Number(mDone[1]) - 1;
    var pending = tasks.filter(function (t) { return !t.completed; });
    if (idx >= 0 && idx < pending.length) {
      pending[idx].completed = true;
      _saveDb(db);
      return { reply: '✅ Em đã đánh dấu hoàn thành việc: ' + pending[idx].title, mutated: true, mode: 'action' };
    }
  }

  // 3. Nếu có Gemini API Key -> Gọi Gemini AI thật!
  var geminiKey = (db.zalo && db.zalo.geminiApiKey) || '';
  if (geminiKey) {
    var pendingStr = tasks.filter(function (t) { return !t.completed; }).slice(0, 12)
      .map(function (t) { return '- [' + t.dueDate + ' ' + t.dueTime + '] ' + t.title; }).join('\n');
    var sysPrompt = 'Bạn là Trợ lý Cá nhân am hiểu Tử Vi – Phong Thủy Việt Nam & Quản trị Công việc, xưng em gọi anh ' + owner +
      '. Hồ sơ: ' + JSON.stringify(db.profile || {}) +
      '\nTóm tắt tâm linh hôm nay:\n' + (db.dailySpiritualSummary || '') +
      '\nCông việc đang cần làm:\n' + pendingStr;
    var aiAns = _callGemini(geminiKey, sysPrompt, text, history);
    if (aiAns) return { reply: aiAns, mutated: false, mode: 'ai' };
  }

  // 4. Trả lời bản địa thông minh
  if (/(văn khấn|van khan|cúng|cung)/.test(low)) {
    return {
      reply: '🙏 VĂN KHẤN MÙNG 1 / NGÀY RẰM (GIA TIÊN & THẦN LINH)\nNam mô A Di Đà Phật! (3 lần)\nCon kính lạy chín phương Trời, mười phương Chư Phật, Hoàng Thiên Hậu Thổ chư vị Tôn thần và Gia tiên nội ngoại.\nTín chủ con là: ' + owner + ' thành tâm sửa biện hương hoa lễ vật dâng lên trước án, cầu xin phù hộ toàn gia sức khỏe dồi dào, bình an, công việc hanh thông, tài lộc vượng tiến.\nNam mô A Di Đà Phật! (3 lần)',
      mutated: false,
      mode: 'local'
    };
  }
  if (/(hôm nay|hom nay|việc|viec|lịch|lich|báo cáo|bao cao)/.test(low)) {
    return { reply: _buildDailyBriefText(db), mutated: false, mode: 'local' };
  }
  return {
    reply: 'Dạ em chào anh ' + owner + '! Trợ lý 24/7 trên Google Drive đang trực sẵn sàng hỗ trợ anh ạ.\n• Nhắn "hôm nay" → Xem báo cáo công việc & tâm linh.\n• Nhắn "nhắc anh 15h ngày mai ..." → Tự động ghi lịch vào Google Sheets.\n• Nhắn "xong 1" → Tích hoàn thành việc số 1.\n• Nhắn "văn khấn" → Đọc bài văn khấn Mùng 1 / Rằm.\n💡 Dán thêm Gemini API Key miễn phí trong mục Cài đặt Zalo để em đàm đạo AI tự do mọi chủ đề sâu rộng hơn nữa ạ!',
    mutated: false,
    mode: 'local'
  };
}

function _fmtDisplayDate(iso) {
  if (!iso || iso.indexOf('-') < 0) return iso || '';
  var p = iso.split('-');
  return p[2] + '/' + p[1] + '/' + p[0];
}

function _parseVnDateTimeMs(isoDate, hhmm) {
  var d = isoDate.split('-').map(Number);
  var t = String(hhmm || '08:00').split(':').map(Number);
  return Date.UTC(d[0], d[1] - 1, d[2], t[0] - 7, t[1], 0);
}

function _addMinutesHHMM(hhmm, addMin) {
  var p = String(hhmm || '07:00').split(':').map(Number);
  var total = p[0] * 60 + p[1] + addMin;
  var hh = Math.floor(total / 60) % 24;
  var mm = total % 60;
  return ('0' + hh).slice(-2) + ':' + ('0' + mm).slice(-2);
}
