import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAS_DIR = os.path.join(BASE_DIR, "google_apps_script_24_7")
os.makedirs(GAS_DIR, exist_ok=True)

with open(os.path.join(BASE_DIR, "index.html"), "r", encoding="utf-8") as f:
    html = f.read()
with open(os.path.join(BASE_DIR, "css", "styles.css"), "r", encoding="utf-8") as f:
    css = f.read()
with open(os.path.join(BASE_DIR, "js", "lunar_spiritual.js"), "r", encoding="utf-8") as f:
    lunar_js = f.read()
with open(os.path.join(BASE_DIR, "js", "app.js"), "r", encoding="utf-8") as f:
    app_js = f.read()

# Cầu nối tự động chuyển mọi lệnh fetch('/api/...') sang google.script.run khi chạy trên Google Apps Script!
GAS_FETCH_BRIDGE = """
<script>
(function() {
  if (typeof google === 'undefined' || !google.script || !google.script.run) return;
  const origFetch = window.fetch.bind(window);
  function gasCall(fnName, args) {
    return new Promise((resolve) => {
      const runner = google.script.run
        .withSuccessHandler((data) => {
          resolve({
            ok: true,
            status: 200,
            json: async () => data
          });
        })
        .withFailureHandler((err) => {
          resolve({
            ok: false,
            status: 500,
            json: async () => ({ ok: false, error: String(err && err.message || err) })
          });
        });
      runner[fnName].apply(runner, args || []);
    });
  }
  window.fetch = function(url, opts) {
    const u = String(url || '');
    const method = ((opts && opts.method) || 'GET').toUpperCase();
    let body = {};
    try { if (opts && opts.body) body = JSON.parse(opts.body); } catch (e) {}
    if (u.startsWith('/api/info')) return gasCall('gasGetInfo', []);
    if (u.startsWith('/api/data') && method === 'GET') return gasCall('gasLoadData', []);
    if (u.startsWith('/api/data') && method === 'POST') return gasCall('gasSaveData', [body]);
    if (u.startsWith('/api/chat')) return gasCall('gasChat', [body.message || '', body.history || []]);
    if (u.startsWith('/api/zalo/detect-chat')) return gasCall('gasDetectZaloChat', [body.botToken || '']);
    if (u.startsWith('/api/zalo/send')) return gasCall('gasSendZalo', [body.botToken || '', body.chatId || '', body.text || '']);
    if (u.startsWith('/api/backups/create')) return gasCall('gasCreateBackup', []);
    if (u.startsWith('/api/backups/restore')) return gasCall('gasRestoreBackup', [body.filename || '']);
    if (u.startsWith('/api/backups')) return gasCall('gasListBackups', []);
    return origFetch(url, opts);
  };
})();
</script>
"""

# Thay thế link CSS & script ngoài bằng mã gộp 1 file Index.html duy nhất cho Google Apps Script
html = re.sub(r'<link rel="manifest"[^>]*>\s*', '', html)
html = re.sub(r'<link rel="icon"[^>]*>\s*', '', html)
html = re.sub(r'<link rel="apple-touch-icon"[^>]*>\s*', '', html)
html = html.replace('<link rel="stylesheet" href="css/styles.css" />', f'<style>\n{css}\n</style>')
html = html.replace(
    '<script src="js/lunar_spiritual.js"></script>\n  <script src="js/app.js"></script>',
    f'{GAS_FETCH_BRIDGE}\n<script>\n{lunar_js}\n</script>\n<script>\n{app_js}\n</script>'
)

out_index = os.path.join(GAS_DIR, "Index.html")
with open(out_index, "w", encoding="utf-8") as f:
    f.write(html)

print("GAS_INDEX_BUILT:", out_index, "SIZE_KB:", round(os.path.getsize(out_index) / 1024, 1))
