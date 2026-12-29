'use strict';
/* ============================================================
   XSMB Analytics Pro – giao diện (SPA, không cần build)
   ============================================================ */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const DEFAULT_CFG = { lo_price: 23000, lo_payout: 80000, lo_points: 1, de_stake: 10000, de_rate: 80 };
const S = {
  years: +localStorage.getItem('years') || 5,
  cfg: Object.assign({}, DEFAULT_CFG, JSON.parse(localStorage.getItem('cfg') || '{}')),
  charts: [], timers: [], status: null,
  stat: { tab: 'freq', period: 30, market: 'lo', ganMarket: 'lo', ganSort: ['gan', -1] },
  today: { k_lo: 5, k_de: 5, N: 30 },
  lab: { tab: 'bt', market: 'lo', k: 5, N: 30, fixed: '', simMarket: 'lo', simK: 5, simStake: 1, simDays: 365, simBank: 5000000 },
  resOffset: 0,
};

const ICON = {
  home: '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  list: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h10M7 17h6"/>',
  chart: '<path d="M3 3v18h18"/><rect x="7" y="11" width="3" height="6"/><rect x="12" y="7" width="3" height="10"/><rect x="17" y="13" width="3" height="4"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
  flask: '<path d="M9 3h6M10 3v6l-5.5 9.5A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-2.5L14 9V3"/><path d="M7.5 15h9"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 8h.01M11 12h1v5h1"/>',
  alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
  check: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
  dice: '<rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="8.5" cy="8.5" r="1.2"/><circle cx="15.5" cy="15.5" r="1.2"/><circle cx="15.5" cy="8.5" r="1.2"/><circle cx="8.5" cy="15.5" r="1.2"/>',
  coin: '<circle cx="12" cy="12" r="9"/><path d="M14.5 9.5c-.5-1-1.5-1.5-2.5-1.5-1.4 0-2.5.8-2.5 2s1.1 1.6 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2c-1 0-2-.5-2.5-1.5M12 6.5v11"/>',
  pulse: '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
  db: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
  phone: '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/>',
};
const ic = (k, extra = '') => `<svg viewBox="0 0 24 24" ${extra}>${ICON[k]}</svg>`;

const ROUTES = [
  { id: 'tong-quan', title: 'Tổng quan', short: 'Tổng quan', icon: 'home', render: viewOverview },
  { id: 'ket-qua', title: 'Kết quả XSMB', short: 'Kết quả', icon: 'list', render: viewResults },
  { id: 'thong-ke', title: 'Thống kê chuyên sâu', short: 'Thống kê', icon: 'chart', render: viewStats },
  { id: 'goi-y', title: 'Gợi ý số hôm nay', short: 'Gợi ý', icon: 'target', render: viewToday },
  { id: 'kiem-chung', title: 'Phòng thí nghiệm', short: 'Kiểm chứng', icon: 'flask', render: viewLab },
];

/* ---------------- helpers ---------------- */
const nf = new Intl.NumberFormat('vi-VN');
const fmtInt = n => nf.format(Math.round(n));
const pct = (x, d = 1) => x == null ? '–' : (x * 100).toFixed(d).replace('.', ',') + '%';
const sgnPct = (x, d = 1) => x == null ? '–' : (x > 0 ? '+' : '') + pct(x, d);
const dec = (x, d = 2) => x == null ? '–' : Number(x).toFixed(d).replace('.', ',');
const pv = p => p == null ? '–' : p < 0.001 ? '< 0,001' : dec(p, 3);
const dmy = s => s ? s.split('-').reverse().join('/') : '–';
function money(n, sign = false) {
  const a = Math.abs(n), s = n < 0 ? '−' : (sign && n > 0 ? '+' : '');
  if (a >= 1e9) return s + dec(a / 1e9, 2) + ' tỷ';
  if (a >= 1e6) return s + dec(a / 1e6, a >= 1e8 ? 0 : 1) + ' tr';
  if (a >= 1e3) return s + fmtInt(a / 1e3) + 'k';
  return s + fmtInt(a) + 'đ';
}
const cls = n => n > 0 ? 'pos' : n < 0 ? 'neg' : '';
const ball = (n, c = '') => `<span class="ball ${c}" data-n="${n}">${n}</span>`;
function pBadge(p, okText = 'Ngẫu nhiên') {
  if (p == null) return '';
  return p >= 0.05 ? `<span class="badge b-ok">${okText} · p=${pv(p)}</span>` : `<span class="badge b-warn">Lệch · p=${pv(p)}</span>`;
}
const bandBadge = b => b == null ? '' : b ? '<span class="badge b-mute">Trong vùng may rủi</span>' : '<span class="badge b-warn">Ngoài vùng may rủi</span>';
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

async function api(path, params = {}, opts = {}) {
  const q = new URLSearchParams({ years: S.years, ...S.cfg, ...params });
  const r = await fetch(`/api/${path}?${q}`, opts);
  if (!r.ok) throw new Error(`Lỗi máy chủ (${r.status})`);
  return r.json();
}
function toast(msg, ms = 2600) {
  const t = $('#toast'); t.textContent = msg; t.classList.add('show');
  clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), ms);
}
function clearView() {
  S.charts.forEach(c => c.destroy()); S.charts = [];
  S.timers.forEach(clearInterval); S.timers = [];
}
function chart(el, cfg) { if (!el) return; const c = new Chart(el, cfg); S.charts.push(c); return c; }
const loading = (t = 'Đang phân tích dữ liệu…') => `<div class="loading-center"><div class="spinner"></div><div>${t}</div></div>`;
function seg(id, items, cur) {
  return `<div class="seg" id="${id}">${items.map(([v, l]) => `<button data-v="${v}" class="${String(v) === String(cur) ? 'on' : ''}">${l}</button>`).join('')}</div>`;
}
function bindSeg(id, fn) {
  const el = document.getElementById(id); if (!el) return;
  el.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    $$('button', el).forEach(x => x.classList.toggle('on', x === b)); fn(b.dataset.v);
  });
}
function heatColor(r) {
  const st = [[0, [30, 64, 160]], [0.55, [37, 52, 110]], [1, [58, 50, 98]], [1.45, [196, 72, 22]], [2, [245, 179, 1]]];
  r = Math.max(0, Math.min(2, r));
  for (let i = 1; i < st.length; i++) if (r <= st[i][0]) {
    const [a, ca] = st[i - 1], [b, cb] = st[i], t = (r - a) / (b - a);
    return `rgb(${ca.map((v, j) => Math.round(v + (cb[j] - v) * t)).join(',')})`;
  }
  return 'rgb(245,179,1)';
}
function heatmap(values, exp, showVal = true) {
  let h = '<div class="heat"><div></div>' + [...Array(10).keys()].map(i => `<div class="h">${i}</div>`).join('');
  for (let r = 0; r < 10; r++) {
    h += `<div class="h">${r}</div>`;
    for (let c = 0; c < 10; c++) {
      const n = r * 10 + c, v = values[n];
      h += `<div class="c" data-n="${String(n).padStart(2, '0')}" style="background:${heatColor(exp ? v / exp : 1)}" title="Số ${String(n).padStart(2, '0')}: ${v}">${String(n).padStart(2, '0')}${showVal ? `<small>${v}</small>` : ''}</div>`;
    }
  }
  return h + '</div><div class="legend"><span>Ít</span><div class="bar"></div><span>Nhiều</span></div>';
}
const NUMS = [...Array(100).keys()].map(i => String(i).padStart(2, '0'));

/* Chart.js mặc định */
Chart.defaults.color = '#8a94b8';
Chart.defaults.borderColor = 'rgba(148,163,209,.09)';
Chart.defaults.font.family = '"Be Vietnam Pro", system-ui, sans-serif';
Chart.defaults.font.size = 11.5;
Chart.defaults.maintainAspectRatio = false;
Chart.defaults.plugins.legend.labels.boxWidth = 12;
Chart.defaults.plugins.legend.labels.boxHeight = 12;
Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15,23,48,.96)';
Chart.defaults.plugins.tooltip.borderColor = 'rgba(148,163,209,.25)';
Chart.defaults.plugins.tooltip.borderWidth = 1;
Chart.defaults.plugins.tooltip.padding = 10;
Chart.defaults.elements.point.radius = 0;
const moneyTick = { callback: v => money(v) };

/* ---------------- shell ---------------- */
function buildNav() {
  const item = r => `<a href="#/${r.id}" data-r="${r.id}">${ic(r.icon)}<span>${r.title}</span></a>`;
  $('#sideNav').innerHTML = ROUTES.map(item).join('');
  $('#bottomNav').innerHTML = ROUTES.map(r => `<a href="#/${r.id}" data-r="${r.id}">${ic(r.icon)}<span>${r.short}</span></a>`).join('');
  $$('#yearSeg button').forEach(b => b.classList.toggle('on', +b.dataset.y === S.years));
  $('#yearSeg').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    S.years = +b.dataset.y; localStorage.setItem('years', S.years);
    $$('#yearSeg button').forEach(x => x.classList.toggle('on', x === b));
    toast(`Phân tích trên ${S.years} năm dữ liệu`); route();
  });
  $('#btnRefresh').addEventListener('click', doRefresh);
  $('#btnSettings').addEventListener('click', openSettings);
  $('#sheetClose').addEventListener('click', closeSheet);
  $('#sheetBackdrop').addEventListener('click', closeSheet);
  document.addEventListener('keydown', e => e.key === 'Escape' && closeSheet());
  document.addEventListener('click', e => {
    const n = e.target.closest('[data-n]'); if (n) openNumber(n.dataset.n);
  });
}
async function doRefresh() {
  const b = $('#btnRefresh'); b.classList.add('spin');
  try {
    const r = await api('update', {}, { method: 'POST' });
    toast(`✓ Dữ liệu đến ngày ${dmy(r.data_to)} (${fmtInt(r.total_days)} kỳ)`); await loadStatus(); route();
  } catch (e) { toast('Không cập nhật được: ' + e.message); }
  b.classList.remove('spin');
}
async function loadStatus() {
  try {
    S.status = await api('status');
    $('#sideFoot').innerHTML = `${ic('db', 'style="width:14px;height:14px;vertical-align:-2px"')} Dữ liệu: <b>${fmtInt(S.status.total_days)}</b> kỳ<br>Từ ${dmy(S.status.first)} → <b>${dmy(S.status.data_to)}</b><br>Cập nhật: ${S.status.last_update || '–'}
      <div class="mt-s"><a href="#" id="sfPhone">${ic('phone', 'style="width:14px;height:14px;vertical-align:-2px"')} Mở trên điện thoại</a></div>`;
    $('#sfPhone').onclick = e => { e.preventDefault(); openSettings(); };
  } catch (e) { /* ignore */ }
}
function openSheet(html) {
  $('#sheetBody').innerHTML = html; $('#sheet').scrollTop = 0;
  $('#sheet').classList.add('open'); $('#sheetBackdrop').classList.add('open');
}
function closeSheet() {
  $('#sheet').classList.remove('open'); $('#sheetBackdrop').classList.remove('open');
  (S.sheetCharts || []).forEach(c => c.destroy()); S.sheetCharts = [];
}
function route() {
  const id = (location.hash.match(/#\/([\w-]+)/) || [])[1] || 'tong-quan';
  const r = ROUTES.find(x => x.id === id) || ROUTES[0];
  $$('[data-r]').forEach(a => a.classList.toggle('active', a.dataset.r === r.id));
  $('#pageTitle').textContent = window.innerWidth <= 560 ? r.short : r.title; document.title = `${r.title} · XSMB Analytics Pro`;
  clearView();
  const v = $('#view'); v.innerHTML = loading();
  window.scrollTo({ top: 0 });
  r.render(v).catch(err => { v.innerHTML = `<div class="alert alert-warn">${ic('alert')}<div><b>Có lỗi:</b> ${esc(err.message)}<br>Kiểm tra máy tính đang chạy ứng dụng và cùng mạng Wi-Fi.</div></div>`; });
}

/* ============================================================ TỔNG QUAN */
async function viewOverview(v) {
  const o = await api('overview');
  const L = o.latest, db = L.prizes[0].nums[0];
  const ev = 0.27 * S.cfg.lo_payout / S.cfg.lo_price - 1;
  const evDe = 0.01 * S.cfg.de_rate - 1;
  const maxHot = Math.max(...o.hot30.map(x => x.c));
  const maxGan = Math.max(...o.top_gan.map(x => x.gan));
  v.innerHTML = `
  <div class="grid g-hero fade-in">
    <div class="card hero">
      <div class="hd"><span class="badge b-bad">KẾT QUẢ MỚI NHẤT</span><span class="date">${L.weekday}, ${L.dmy}</span><span class="spacer"></span><a href="#/ket-qua" class="small">Bảng đầy đủ →</a></div>
      <div class="db">${db.slice(0, 3)}<span class="tail">${db.slice(3)}</span></div>
      <div class="muted small">Giải đặc biệt · 2 số cuối (đề): <b class="gold">${L.de}</b></div>
      <div class="section-title" style="margin:16px 0 10px">27 số lô đã về</div>
      <div class="balls tight">${L.lo.map(n => ball(n, n === L.de ? 'red sm' : 'sm')).join('')}</div>
    </div>
    <div class="card">
      <h3>${ic('pulse')} Kỳ quay tiếp theo</h3>
      <div style="font-size:17px;font-weight:700">${o.next_draw.weekday}, ${o.next_draw.dmy}</div>
      <div class="muted small">Quay trực tiếp lúc 18:15 · ứng dụng tự cập nhật sau 18:40</div>
      <div class="countdown" id="cd"></div>
      <div class="alert alert-info mt">${ic('info')}<div>Kiểm định trên <b>${fmtInt(o.window.days)} kỳ</b> (${dmy(o.window.from)} → ${dmy(o.window.to)}) cho thấy kết quả XSMB <b>${o.chi_lo.p >= 0.05 ? 'phù hợp với ngẫu nhiên đều' : 'có độ lệch cần theo dõi'}</b>. Mỗi số có cùng xác suất mỗi ngày.</div></div>
    </div>
  </div>

  <div class="grid g4 mt">
    <div class="card kpi"><div class="ico">${ic('dice')}</div><div class="label">Xác suất 1 số lô về / ngày</div><div class="value">${pct(o.prob.lo, 2)}</div><div class="hint">Như nhau với cả 100 số</div></div>
    <div class="card kpi"><div class="ico">${ic('target')}</div><div class="label">Xác suất trúng đề / số</div><div class="value">${pct(o.prob.de, 0)}</div><div class="hint">1 trên 100</div></div>
    <div class="card kpi"><div class="ico">${ic('coin')}</div><div class="label">Kỳ vọng tiền: Lô / Đề</div><div class="value"><span class="${cls(ev)}">${sgnPct(ev)}</span> <span class="dim" style="font-size:16px">/</span> <span class="${cls(evDe)}">${sgnPct(evDe, 0)}</span></div><div class="hint">Trên mỗi đồng bỏ ra, dài hạn</div></div>
    <div class="card kpi"><div class="ico">${ic('check')}</div><div class="label">Kiểm định χ² (lô, ${S.years} năm)</div><div class="value">p = ${pv(o.chi_lo.p)}</div><div class="hint">${pBadge(o.chi_lo.p, 'Ngẫu nhiên')}</div></div>
  </div>

  <div class="grid g2 mt">
    <div class="card">
      <h3>Bản đồ nhiệt 30 ngày <span class="sub">Kỳ vọng ≈ ${dec(o.heat30_exp, 1)} nháy/số</span></h3>
      <p class="desc">Chạm vào ô bất kỳ để xem phân tích chi tiết số đó.</p>
      ${heatmap(o.heat30, o.heat30_exp)}
    </div>
    <div class="grid">
      <div class="card">
        <h3>Lô gan dài nhất hiện tại <span class="sub"><a href="#/thong-ke" onclick="S.stat.tab='gan'">Xem tất cả →</a></span></h3>
        ${o.top_gan.slice(0, 6).map(x => `<div class="list-row">${ball(x.n, 'sm')}<div class="meter"><i style="width:${x.gan / maxGan * 100}%"></i></div><b class="mono" style="width:62px;text-align:right">${x.gan} ngày</b></div>`).join('')}
        <p class="small dim mt-s">Số gan về ngày mai vẫn chỉ có xác suất ${pct(o.prob.lo, 2)} – "gan lâu" không làm tăng cơ hội.</p>
      </div>
      <div class="card">
        <h3>Về nhiều nhất 30 ngày</h3>
        ${o.hot30.slice(0, 6).map(x => `<div class="list-row">${ball(x.n, 'gold sm')}<div class="meter hot"><i style="width:${x.c / maxHot * 100}%"></i></div><b class="mono" style="width:62px;text-align:right">${x.c} nháy</b></div>`).join('')}
      </div>
    </div>
  </div>

  <div class="card mt">
    <h3>${ic('db')} Trạng thái dữ liệu</h3>
    <div class="grid g4">
      <div><div class="small muted">Tổng số kỳ lưu trữ</div><b>${fmtInt(o.total_days)} kỳ</b></div>
      <div><div class="small muted">Khoảng phân tích</div><b>${dmy(o.window.from)} → ${dmy(o.window.to)}</b></div>
      <div><div class="small muted">Nguồn</div><b class="small">${esc(S.status?.source || '–')}</b></div>
      <div><div class="small muted">Cập nhật lúc</div><b>${S.status?.last_update || '–'}</b></div>
    </div>
  </div>`;
  const target = new Date(o.next_draw.date + 'T18:15:00');
  const tick = () => {
    let d = Math.max(0, (target - new Date()) / 1000);
    const hh = Math.floor(d / 3600), mm = Math.floor(d % 3600 / 60), ss = Math.floor(d % 60);
    const el = $('#cd'); if (!el) return;
    el.innerHTML = d > 0 ? [[hh, 'giờ'], [mm, 'phút'], [ss, 'giây']].map(([x, l]) => `<div><b>${String(x).padStart(2, '0')}</b><span>${l}</span></div>`).join('')
      : '<span class="badge b-warn">Đang quay / chờ cập nhật kết quả…</span>';
  };
  tick(); S.timers.push(setInterval(tick, 1000));
}

/* ============================================================ KẾT QUẢ */
function resultCard(d) {
  const tail = s => `${s.slice(0, -2)}<b>${s.slice(-2)}</b>`;
  const rows = d.prizes.map((p, i) => `<tr class="${i === 0 ? 'db-row' : ''} ${p.name === 'G7' ? 'g7' : ''}"><td>${p.name}</td><td><div class="nums">${p.nums.map(x => `<span>${i === 0 ? x : tail(x)}</span>`).join('')}</div></td></tr>`).join('');
  const dau = Object.entries(d.dau).map(([k, arr]) => `<tr><td>${k}</td><td>${arr.map(n => `<span data-n="${n}" class="${n === d.de ? 'de' : ''}">${n}</span>`).join('') || '<span class="dim">–</span>'}</td></tr>`).join('');
  return `<div class="card fade-in">
    <h3>${d.weekday}, ${d.dmy} <span class="sub">Đề: <b class="neg mono" data-n="${d.de}" style="cursor:pointer">${d.de}</b></span></h3>
    <div class="result-card">
      <table class="kq">${rows}</table>
      <div><div class="small muted mb" style="margin-bottom:6px">Bảng lô theo đầu</div><table class="dau-table">${dau}</table></div>
    </div></div>`;
}
async function viewResults(v) {
  S.resOffset = 0;
  const maxD = S.status?.data_to || '';
  v.innerHTML = `<div class="card mb"><div class="form-grid">
      <div class="field"><label>Tra cứu theo ngày</label><input type="date" id="resDate" max="${maxD}" min="${S.status?.first || ''}"></div>
      <button class="btn btn-primary" id="resGo">Tra cứu</button>
      <button class="btn" id="resLatest">Mới nhất</button></div></div>
    <div class="grid" id="resList"></div>
    <div class="mt" style="text-align:center"><button class="btn" id="resMore">Xem thêm kết quả cũ hơn</button></div>`;
  const list = $('#resList');
  const load = async (reset) => {
    if (reset) { S.resOffset = 0; list.innerHTML = loading('Đang tải kết quả…'); }
    const r = await api('results', { offset: S.resOffset, limit: 7 });
    if (reset) list.innerHTML = '';
    list.insertAdjacentHTML('beforeend', r.items.map(resultCard).join(''));
    S.resOffset += r.items.length; $('#resMore').style.display = r.has_more ? '' : 'none';
  };
  $('#resMore').onclick = () => load(false);
  $('#resLatest').onclick = () => load(true);
  $('#resGo').onclick = async () => {
    const d = $('#resDate').value; if (!d) return toast('Chọn ngày cần tra cứu');
    const r = await api('results', { date: d });
    list.innerHTML = r.items.length ? r.items.map(resultCard).join('') : `<div class="alert alert-info">${ic('info')}<div>Không có kết quả ngày ${dmy(d)} (có thể nghỉ Tết hoặc chưa quay).</div></div>`;
    $('#resMore').style.display = 'none';
  };
  await load(true);
}

/* ============================================================ THỐNG KÊ */
async function viewStats(v) {
  const tabs = [['freq', 'Tần suất'], ['gan', 'Lô gan'], ['dd', 'Đầu – Đuôi'], ['gap', 'Chu kỳ & lô rơi'], ['bn', 'Bạc nhớ']];
  v.innerHTML = `<div class="tabs" id="statTabs">${tabs.map(([k, l]) => `<button data-v="${k}" class="${S.stat.tab === k ? 'on' : ''}">${l}</button>`).join('')}</div><div id="statBody"></div>`;
  $('#statTabs').onclick = e => {
    const b = e.target.closest('button'); if (!b) return;
    S.stat.tab = b.dataset.v; $$('#statTabs button').forEach(x => x.classList.toggle('on', x === b)); renderStat();
  };
  await renderStat();
}
async function renderStat() {
  clearView();
  const body = $('#statBody'); body.innerHTML = loading();
  const fn = { freq: statFreq, gan: statGan, dd: statDD, gap: statGap, bn: statBN }[S.stat.tab];
  try { await fn(body); } catch (e) { body.innerHTML = `<div class="alert alert-warn">${ic('alert')}<div>${esc(e.message)}</div></div>`; }
}
const periodItems = () => [[30, '30 ngày'], [100, '100 ngày'], [365, '1 năm'], [0, `${S.years} năm`]];
async function statFreq(body) {
  const f = await api('frequency', { period: S.stat.period });
  const de = S.stat.market === 'de';
  const vals = de ? f.de : f.lo, z = de ? f.z_de : f.z_lo, exp = de ? f.exp_de : f.exp_lo, sd = de ? f.sd_de : f.sd_lo;
  const chi = de ? f.chi_de : f.chi_lo, out2 = de ? f.n_out2_de : f.n_out2_lo;
  const order = [...NUMS.keys()].sort((a, b) => vals[b] - vals[a]);
  const row = i => `<tr><td><span class="num-link" data-n="${NUMS[i]}">${NUMS[i]}</span></td><td class="r">${vals[i]}</td><td class="r">${dec(exp, 1)}</td><td class="r ${cls(z[i])}">${z[i] > 0 ? '+' : ''}${dec(z[i], 2)}</td></tr>`;
  body.innerHTML = `
    <div class="row mb">${seg('fPer', periodItems(), S.stat.period)}${seg('fMkt', [['lo', 'Lô (27 giải)'], ['de', 'Đề (giải ĐB)']], S.stat.market)}</div>
    <div class="grid g4">
      <div class="card kpi"><div class="label">Khoảng thống kê</div><div class="value">${fmtInt(f.period_days)} kỳ</div><div class="hint">${dmy(f.from)} → ${dmy(f.to)}</div></div>
      <div class="card kpi"><div class="label">Kỳ vọng mỗi số</div><div class="value">${dec(exp, 1)}</div><div class="hint">Độ lệch chuẩn σ ≈ ${dec(sd, 1)}</div></div>
      <div class="card kpi"><div class="label">Số lệch quá ±2σ</div><div class="value">${out2} / 100</div><div class="hint">Ngẫu nhiên thuần cũng tạo ra ~4–5 số</div></div>
      <div class="card kpi"><div class="label">Kiểm định χ² đồng đều</div><div class="value">p = ${pv(chi.p)}</div><div class="hint">${pBadge(chi.p)}</div></div>
    </div>
    <div class="card mt"><h3>Tần suất ${de ? 'đề' : 'lô (số nháy)'} từng số 00–99 <span class="sub">Vạch vàng: kỳ vọng · nét đứt: ±2σ</span></h3><div class="chart-box tall"><canvas id="cFreq"></canvas></div></div>
    <div class="grid g2 mt">
      <div class="card"><h3>Bản đồ nhiệt</h3>${heatmap(vals, exp)}</div>
      <div class="grid g2" style="gap:12px">
        <div class="card"><h3>Về nhiều nhất</h3><div class="table-wrap"><table class="t"><tr><th>Số</th><th class="r">Lần</th><th class="r">KV</th><th class="r">z</th></tr>${order.slice(0, 10).map(row).join('')}</table></div></div>
        <div class="card"><h3>Về ít nhất</h3><div class="table-wrap"><table class="t"><tr><th>Số</th><th class="r">Lần</th><th class="r">KV</th><th class="r">z</th></tr>${order.slice(-10).reverse().map(row).join('')}</table></div></div>
      </div>
    </div>
    <div class="alert alert-info mt">${ic('info')}<div class="explain"><b>Cách đọc:</b> z-score cho biết một số lệch khỏi kỳ vọng bao nhiêu độ lệch chuẩn. Trong 100 số, việc có vài số |z| &gt; 2 là <b>hoàn toàn bình thường do ngẫu nhiên</b>. Chỉ khi kiểm định χ² cho p &lt; 0,05 lặp lại ổn định qua nhiều giai đoạn mới đáng nghi ngờ. Số "nóng" hôm nay không có xu hướng tiếp tục nóng (xem tab <b>Kiểm chứng</b>).</div></div>`;
  bindSeg('fPer', x => { S.stat.period = +x; renderStat(); });
  bindSeg('fMkt', x => { S.stat.market = x; renderStat(); });
  chart($('#cFreq'), {
    data: {
      labels: NUMS, datasets: [
        { type: 'bar', label: 'Số lần', data: vals, backgroundColor: vals.map((x, i) => z[i] > 2 ? '#f5b301' : z[i] < -2 ? '#5b9dff' : 'rgba(139,152,200,.45)'), borderRadius: 3 },
        { type: 'line', label: 'Kỳ vọng', data: NUMS.map(() => exp), borderColor: '#ffd35a', borderWidth: 2 },
        { type: 'line', label: '+2σ', data: NUMS.map(() => exp + 2 * sd), borderColor: 'rgba(255,107,107,.7)', borderDash: [5, 4], borderWidth: 1.2 },
        { type: 'line', label: '−2σ', data: NUMS.map(() => Math.max(0, exp - 2 * sd)), borderColor: 'rgba(91,157,255,.7)', borderDash: [5, 4], borderWidth: 1.2 },
      ]
    },
    options: { onClick: (e, els) => els.length && openNumber(NUMS[els[0].index]), plugins: { legend: { position: 'bottom' } }, scales: { x: { ticks: { autoSkip: true, maxRotation: 0 } } } }
  });
}
async function statGan(body) {
  const g = await api('gan');
  const de = S.stat.ganMarket === 'de';
  const keyG = de ? 'gan_de' : 'gan', keyM = de ? 'max_de' : 'max', keyP = de ? 'p_de' : 'p', keyL = de ? 'last_de' : 'last';
  const [sk, sd] = S.stat.ganSort;
  const map = { n: 'n', gan: keyG, max: keyM, p: keyP };
  const items = [...g.items].sort((a, b) => (a[map[sk]] > b[map[sk]] ? 1 : -1) * sd * (sk === 'p' ? -1 : 1));
  const th = (k, l) => `<th class="sort ${k !== 'n' ? 'r' : ''}" data-k="${k}">${l}${sk === k ? (sd < 0 ? ' ▼' : ' ▲') : ''}</th>`;
  const theory = de ? g.theory_de : g.theory;
  body.innerHTML = `
    <div class="row mb">${seg('gMkt', [['lo', 'Lô gan'], ['de', 'Đề gan']], S.stat.ganMarket)}</div>
    <div class="grid g-hero">
      <div class="card"><h3>Bảng gan 100 số <span class="sub">Gan dài nhất tính trong ${S.years} năm</span></h3>
        <div class="table-wrap" style="max-height:560px"><table class="t" id="ganT"><thead><tr>${th('n', 'Số')}${th('gan', 'Gan hiện tại')}${th('max', 'Gan kỷ lục')}${th('p', 'Xác suất gan ≥ hiện tại')}<th>Lần về cuối</th></tr></thead>
        <tbody>${items.map(x => `<tr class="${x[keyG] >= x[keyM] ? 'hl' : ''}"><td><span class="num-link" data-n="${x.n}">${x.n}</span></td><td class="r"><b>${x[keyG]}</b></td><td class="r">${x[keyM]}</td><td class="r">${pct(x[keyP], 2)}</td><td>${dmy(x[keyL])}</td></tr>`).join('')}</tbody></table></div>
      </div>
      <div class="grid" style="align-content:start">
        <div class="card"><h3>Xác suất lý thuyết một số gan ≥ g kỳ</h3>
          <div class="table-wrap"><table class="t"><tr><th>g (kỳ)</th><th class="r">Xác suất</th></tr>${theory.map(t => `<tr><td>${t.g}</td><td class="r">${pct(t.p, 3)}</td></tr>`).join('')}</table></div></div>
        <div class="alert alert-warn">${ic('alert')}<div class="explain"><b>Ngộ nhận "lô gan sắp về":</b> mỗi kỳ quay độc lập. Một số đã gan 20 ngày thì xác suất về ngày mai vẫn là <b>${de ? '1%' : '23,77%'}</b>, không hơn. Với 100 số cùng lúc, luôn có vài số gan rất lâu – đó là đặc tính tự nhiên của dãy ngẫu nhiên. Dòng tô vàng là số đang ở mức gan kỷ lục của giai đoạn.</div></div>
      </div>
    </div>`;
  bindSeg('gMkt', x => { S.stat.ganMarket = x; renderStat(); });
  $$('#ganT th.sort').forEach(t => t.onclick = () => {
    const k = t.dataset.k; S.stat.ganSort = [k, S.stat.ganSort[0] === k ? -S.stat.ganSort[1] : -1]; renderStat();
  });
}
async function statDD(body) {
  const f = await api('frequency', { period: S.stat.period });
  const de = S.stat.market === 'de';
  const dau = de ? f.dau_de : f.dau, duoi = de ? f.duoi_de : f.duoi, e = de ? f.exp_dau_de : f.exp_dau;
  body.innerHTML = `<div class="row mb">${seg('dPer', periodItems(), S.stat.period)}${seg('dMkt', [['lo', 'Lô'], ['de', 'Đề']], S.stat.market)}</div>
    <div class="grid g2">
      <div class="card"><h3>Thống kê ĐẦU (chữ số hàng chục)</h3><div class="chart-box"><canvas id="cDau"></canvas></div></div>
      <div class="card"><h3>Thống kê ĐUÔI (chữ số hàng đơn vị)</h3><div class="chart-box"><canvas id="cDuoi"></canvas></div></div>
    </div>
    <div class="alert alert-info mt">${ic('info')}<div class="explain">Mỗi đầu/đuôi kỳ vọng <b>${dec(e, 1)}</b> lần trong ${fmtInt(f.period_days)} kỳ. Chênh lệch ±${dec(2 * Math.sqrt(e * 0.9), 0)} lần là dao động ngẫu nhiên bình thường (±2σ).</div></div>`;
  bindSeg('dPer', x => { S.stat.period = +x; renderStat(); });
  bindSeg('dMkt', x => { S.stat.market = x; renderStat(); });
  const mk = (el, arr, color) => chart(el, {
    data: { labels: [...Array(10).keys()].map(String), datasets: [
      { type: 'bar', label: 'Số lần', data: arr, backgroundColor: color, borderRadius: 6 },
      { type: 'line', label: 'Kỳ vọng', data: arr.map(() => e), borderColor: '#ffd35a', borderWidth: 2 }] },
    options: { plugins: { legend: { position: 'bottom' } }, scales: { y: { beginAtZero: false } } }
  });
  mk($('#cDau'), dau, 'rgba(91,157,255,.7)'); mk($('#cDuoi'), duoi, 'rgba(167,139,250,.7)');
}
async function statGap(body) {
  const g = await api('gaps');
  body.innerHTML = `
    <div class="grid g4">
      <div class="card kpi"><div class="label">Số khoảng cách quan sát</div><div class="value">${fmtInt(g.n)}</div><div class="hint">Giữa 2 lần về liên tiếp của mỗi số</div></div>
      <div class="card kpi"><div class="label">Khoảng cách TB thực tế</div><div class="value">${dec(g.mean_obs, 2)} kỳ</div><div class="hint">Lý thuyết ngẫu nhiên: ${dec(g.mean_exp, 2)} kỳ</div></div>
      <div class="card kpi"><div class="label">Khớp phân phối hình học</div><div class="value">p = ${pv(g.chi.p)}</div><div class="hint">${pBadge(g.chi.p, 'Khớp ngẫu nhiên')}</div></div>
      <div class="card kpi"><div class="label">Lô rơi (về lại hôm sau)</div><div class="value">${pct(g.roi.rate, 2)}</div><div class="hint">So với nền ${pct(g.roi.base, 2)} · ${pBadge(g.roi.p, 'Không khác')}</div></div>
    </div>
    <div class="card mt"><h3>Phân phối số kỳ giữa 2 lần về (lô) <span class="sub">Cột: thực tế · Đường: lý thuyết ngẫu nhiên</span></h3><div class="chart-box tall"><canvas id="cGap"></canvas></div></div>
    <div class="alert alert-ok mt">${ic('check')}<div class="explain"><b>Kết luận:</b> nếu XSMB có "chu kỳ" hay "nhịp", cột thực tế sẽ lệch khỏi đường lý thuyết của quá trình ngẫu nhiên không nhớ (phân phối hình học). Dữ liệu ${S.years} năm cho thấy hai đường <b>${g.chi.p >= 0.05 ? 'trùng khớp' : 'có lệch nhẹ'}</b>. Tỷ lệ "lô rơi" ${pct(g.roi.rate, 2)} so với nền ${pct(g.roi.base, 2)}: ${g.roi.p >= 0.05 ? '<b>không có hiệu ứng rơi lại</b>' : 'có khác biệt cần theo dõi thêm'}.</div></div>`;
  chart($('#cGap'), {
    data: { labels: g.obs.map((_, i) => i === g.obs.length - 1 ? `${i}+` : String(i)), datasets: [
      { type: 'bar', label: 'Thực tế', data: g.obs, backgroundColor: 'rgba(91,157,255,.65)', borderRadius: 4 },
      { type: 'line', label: 'Lý thuyết ngẫu nhiên', data: g.exp, borderColor: '#f5b301', borderWidth: 2.5, pointRadius: 2 }] },
    options: { plugins: { legend: { position: 'bottom' } }, scales: { x: { title: { display: true, text: 'Số kỳ không về giữa 2 lần về' } } } }
  });
}
async function statBN(body) {
  const b = await api('bacnho');
  body.innerHTML = `
    <div class="grid g4">
      <div class="card kpi"><div class="label">Số cặp (X hôm nay → Y ngày mai)</div><div class="value">${fmtInt(b.n_pairs)}</div><div class="hint">${fmtInt(b.days)} kỳ dữ liệu</div></div>
      <div class="card kpi"><div class="label">Cặp "có vẻ" mạnh (p &lt; 0,05)</div><div class="value">${fmtInt(b.sig_raw)}</div><div class="hint">Chỉ do may rủi đã sinh ra ≈ ${fmtInt(b.sig_expected)}</div></div>
      <div class="card kpi"><div class="label">Sau hiệu chỉnh Bonferroni</div><div class="value ${b.sig_bonf ? 'gold' : ''}">${b.sig_bonf}</div><div class="hint">Cặp có ý nghĩa thống kê thật</div></div>
      <div class="card kpi"><div class="label">Top cặp nửa đầu → nửa sau</div><div class="value">${pct(b.oos_avg_rate2, 1)}</div><div class="hint">Nền ngẫu nhiên: ${pct(b.oos_base2, 1)}</div></div>
    </div>
    <div class="grid g2 mt">
      <div class="card"><h3>25 cặp bạc nhớ "mạnh nhất" ${S.years} năm</h3><p class="desc">Hôm nay về X → ngày mai về Y với tỷ lệ cao hơn nền</p>
        <div class="table-wrap" style="max-height:480px"><table class="t"><tr><th>X → Y</th><th class="r">Tỷ lệ</th><th class="r">Nền</th><th class="r">p thô</th><th class="r">p hiệu chỉnh</th></tr>
        ${b.top.map(x => `<tr><td><span class="num-link" data-n="${x.x}">${x.x}</span> → <span class="num-link" data-n="${x.y}">${x.y}</span></td><td class="r">${pct(x.rate)}</td><td class="r">${pct(x.base)}</td><td class="r">${pv(x.p)}</td><td class="r ${x.p_adj < 0.05 ? 'gold' : 'dim'}">${pv(x.p_adj)}</td></tr>`).join('')}</table></div></div>
      <div class="card"><h3>Kiểm chứng ngoài mẫu</h3><p class="desc">20 cặp mạnh nhất tìm ở nửa đầu – còn đúng ở nửa sau không?</p>
        <div class="table-wrap" style="max-height:480px"><table class="t"><tr><th>X → Y</th><th class="r">Nửa đầu</th><th class="r">Nửa sau</th></tr>
        ${b.oos.map(x => `<tr><td><span class="num-link" data-n="${x.x}">${x.x}</span> → <span class="num-link" data-n="${x.y}">${x.y}</span></td><td class="r gold">${pct(x.rate1)}</td><td class="r ${x.rate2 > b.oos_base2 ? 'pos' : 'neg'}">${pct(x.rate2)}</td></tr>`).join('')}</table></div></div>
    </div>
    <div class="alert alert-warn mt">${ic('alert')}<div class="explain"><b>Vì sao bạc nhớ "trông có vẻ đúng":</b> khi dò ${fmtInt(b.n_pairs)} cặp số, chắc chắn sẽ có hàng trăm cặp trùng hợp tỷ lệ cao (đây là <b>lỗi so sánh bội</b>). Sau khi hiệu chỉnh Bonferroni còn <b>${b.sig_bonf}</b> cặp có ý nghĩa, và các cặp mạnh nhất nửa đầu chỉ đạt <b>${pct(b.oos_avg_rate2)}</b> ở nửa sau – ${b.oos_avg_rate2 <= b.oos_base2 + 0.01 ? 'ngang hoặc thấp hơn mức ngẫu nhiên' : 'chênh không đáng kể'}.</div></div>`;
}

/* ============================================================ GỢI Ý HÔM NAY */
async function viewToday(v) {
  const T = S.today;
  const t = await api('today', T);
  const costLo = T.k_lo * S.cfg.lo_points * S.cfg.lo_price, costDe = T.k_de * S.cfg.de_stake;
  v.innerHTML = `
    <div class="card hero fade-in">
      <div class="hd"><span class="badge b-info">KỲ QUAY</span><b style="font-size:18px">${t.target.weekday}, ${t.target.dmy}</b><span class="spacer"></span><span class="small muted">Dữ liệu đến ${dmy(t.data_to)}</span></div>
      <div class="form-grid mt">
        <div class="field"><label>Số lượng số lô</label>${seg('tKlo', [[1, '1'], [3, '3'], [5, '5'], [10, '10']], T.k_lo)}</div>
        <div class="field"><label>Số lượng số đề</label>${seg('tKde', [[1, '1'], [3, '3'], [5, '5'], [10, '10']], T.k_de)}</div>
        <div class="field"><label>Cửa sổ "nóng/lạnh"</label>${seg('tN', [[7, '7N'], [14, '14N'], [30, '30N'], [60, '60N'], [100, '100N']], T.N)}</div>
      </div>
    </div>
    <div class="alert alert-warn mt">${ic('alert')}<div class="explain"><b>Sự thật toán học:</b> với kỳ quay ${t.target.dmy}, <b>mọi số 00–99 đều có cùng xác suất</b>: lô ${pct(t.prob.lo, 2)}, đề 1%. Mỗi thẻ dưới đây là bộ số do <b>một phương pháp soi cầu phổ biến</b> chọn ra, kèm <b>thành tích kiểm chứng thật</b> của phương pháp đó trên ${S.years} năm. Không phương pháp nào vượt khỏi "vùng may rủi" một cách bền vững – hãy xem đây là tham khảo/giải trí, không phải bí quyết.</div></div>

    <div class="grid g4 mt">
      <div class="card kpi"><div class="label">≥1 trong ${T.k_lo} số lô về</div><div class="value">${pct(t.prob.lo_k, 1)}</div><div class="hint">Chi phí ${money(costLo)}/ngày</div></div>
      <div class="card kpi"><div class="label">Trúng đề với ${T.k_de} số</div><div class="value">${pct(t.prob.de_k, 0)}</div><div class="hint">Chi phí ${money(costDe)}/ngày</div></div>
      <div class="card kpi"><div class="label">Kỳ vọng mất / ngày (lô)</div><div class="value neg">${money(costLo * t.ev.lo)}</div><div class="hint">≈ ${money(costLo * t.ev.lo * 365)} / năm</div></div>
      <div class="card kpi"><div class="label">Kỳ vọng mất / ngày (đề)</div><div class="value neg">${money(costDe * t.ev.de)}</div><div class="hint">≈ ${money(costDe * t.ev.de * 365)} / năm</div></div>
    </div>

    ${t.consensus.length ? `<div class="card mt"><h3>${ic('target')} Số được nhiều phương pháp cùng chọn (lô)</h3><p class="desc">Trùng hợp giữa các phương pháp – xác suất vẫn là ${pct(t.prob.lo, 2)} mỗi số.</p>
      <div class="balls">${t.consensus.map(c => `<div style="text-align:center">${ball(c.n, 'gold')}<div class="small muted">${c.votes} PP</div></div>`).join('')}</div></div>` : ''}

    <div class="section-title">Bộ số theo từng phương pháp</div>
    <div class="grid g3">${t.cards.map(c => stratCard(c, t)).join('')}</div>
    <div class="alert alert-info mt">${ic('info')}<div class="explain"><b>Cách đọc chỉ số:</b> "Thực tế" = tỷ lệ số được chọn có về trong ${S.years} năm (lô lý thuyết ${pct(t.prob.lo, 2)}, đề 1%). "Lãi/lỗ" = ROI nếu đánh đều mỗi ngày theo phương pháp đó. "Vùng may rủi" = khoảng ROI 95% của 300 người chọn số ngẫu nhiên (lô: ${sgnPct(t.band_lo.roi_lo)} đến ${sgnPct(t.band_lo.roi_hi)}). Phương pháp nằm trong vùng này nghĩa là <b>không giỏi hơn chọn bừa</b>.</div></div>`;
  bindSeg('tKlo', x => { T.k_lo = +x; route(); });
  bindSeg('tKde', x => { T.k_de = +x; route(); });
  bindSeg('tN', x => { T.N = +x; route(); });
}
function stratCard(c, t) {
  const st = (b, theory) => `<div class="stats-mini">
      <div><span>Thực tế</span><b>${pct(b.rate, 2)}</b><span class="dim">LT ${theory}</span></div>
      <div><span>Lãi/lỗ (ROI)</span><b class="${cls(b.roi)}">${sgnPct(b.roi)}</b><span class="dim">${fmtInt(b.days)} kỳ</span></div>
      <div><span>Trượt dài nhất</span><b>${b.longest_miss}</b><span class="dim">ngày</span></div></div>`;
  return `<div class="card strat fade-in">
    <div class="top"><div><h4>${c.name}</h4><p>${c.desc}</p></div></div>
    <div><div class="lbl">Lô</div><div class="balls tight">${c.lo.map(n => ball(n, c.strategy === 'random' ? 'sm' : 'gold sm')).join('')}</div></div>
    ${st(c.bt_lo, pct(t.prob.lo, 1))}
    <div class="row">${pBadge(c.bt_lo.p_value, 'Như ngẫu nhiên')}${bandBadge(c.bt_lo.in_band)}</div>
    <div><div class="lbl">Đề</div><div class="balls tight">${c.de.map(n => ball(n, 'red sm')).join('')}</div></div>
    <div class="row small muted">Đề: thực tế ${pct(c.bt_de.rate, 2)} · ROI <span class="${cls(c.bt_de.roi)}">${sgnPct(c.bt_de.roi)}</span> ${bandBadge(c.bt_de.in_band)}</div>
  </div>`;
}

/* ============================================================ PHÒNG THÍ NGHIỆM */
async function viewLab(v) {
  const tabs = [['bt', 'Backtest chiến lược'], ['wf', 'Tối ưu & kiểm tra chéo'], ['mc', 'Mô phỏng vốn']];
  v.innerHTML = `<div class="tabs" id="labTabs">${tabs.map(([k, l]) => `<button data-v="${k}" class="${S.lab.tab === k ? 'on' : ''}">${l}</button>`).join('')}</div><div id="labBody"></div>`;
  $('#labTabs').onclick = e => {
    const b = e.target.closest('button'); if (!b) return;
    S.lab.tab = b.dataset.v; $$('#labTabs button').forEach(x => x.classList.toggle('on', x === b)); renderLab();
  };
  renderLab();
}
function renderLab() {
  clearView();
  const body = $('#labBody');
  ({ bt: labBacktest, wf: labWF, mc: labMC })[S.lab.tab](body);
}
const priceForm = () => `<details class="adv mt"><summary>Tỷ lệ trả thưởng (chỉnh theo thực tế)</summary>
  <div class="form-grid mt">
    <div class="field"><label>Giá 1 điểm lô (đ)</label><input type="number" id="pLoPrice" value="${S.cfg.lo_price}"></div>
    <div class="field"><label>Trúng 1 điểm/nháy (đ)</label><input type="number" id="pLoPay" value="${S.cfg.lo_payout}"></div>
    <div class="field"><label>Điểm mỗi số lô</label><input type="number" id="pLoPts" value="${S.cfg.lo_points}"></div>
    <div class="field"><label>Tiền đề mỗi số (đ)</label><input type="number" id="pDeStake" value="${S.cfg.de_stake}"></div>
    <div class="field"><label>Đề ăn (lần)</label><input type="number" id="pDeRate" value="${S.cfg.de_rate}"></div>
  </div></details>`;
function readPrice() {
  const g = (id, d) => { const el = document.getElementById(id); const x = el ? +el.value : NaN; return x > 0 ? x : d; };
  S.cfg = { lo_price: g('pLoPrice', S.cfg.lo_price), lo_payout: g('pLoPay', S.cfg.lo_payout), lo_points: g('pLoPts', S.cfg.lo_points), de_stake: g('pDeStake', S.cfg.de_stake), de_rate: g('pDeRate', S.cfg.de_rate) };
  localStorage.setItem('cfg', JSON.stringify(S.cfg));
}
const COLORS = ['#f5b301', '#5b9dff', '#a78bfa', '#22d3ee', '#ff6b6b', '#94a3b8', '#22c55e'];

function labBacktest(body) {
  const L = S.lab;
  body.innerHTML = `<div class="card"><h3>${ic('flask')} Chạy lại lịch sử ${S.years} năm – không nhìn trước tương lai</h3>
    <p class="desc">Mỗi ngày, chiến lược chỉ dùng dữ liệu các ngày trước đó để chọn số, rồi so với kết quả thật.</p>
    <div class="form-grid">
      <div class="field"><label>Loại</label><select id="bMkt"><option value="lo">Lô</option><option value="de">Đề</option></select></div>
      <div class="field"><label>Số lượng số / ngày</label><input type="number" id="bK" min="1" max="20" value="${L.k}"></div>
      <div class="field"><label>Cửa sổ N ngày (nóng/lạnh)</label><input type="number" id="bN" min="2" max="365" value="${L.N}"></div>
      <div class="field span2"><label>Số cố định của anh (tùy chọn)</label><input id="bFixed" placeholder="vd: 27, 68, 86" value="${esc(L.fixed)}"></div>
      <button class="btn btn-primary" id="bRun">Chạy backtest</button>
    </div>${priceForm()}</div>
    <div id="bOut" class="mt"></div>`;
  $('#bMkt').value = L.market;
  const run = async () => {
    readPrice();
    L.market = $('#bMkt').value; L.k = Math.max(1, Math.min(20, +$('#bK').value || 5)); L.N = Math.max(2, +$('#bN').value || 30); L.fixed = $('#bFixed').value;
    const out = $('#bOut'); out.innerHTML = loading('Đang chạy lại ' + S.years + ' năm lịch sử…');
    clearView();
    const r = await api('backtest', { market: L.market, k: L.k, N: L.N, fixed: L.fixed });
    const bestRow = [...r.rows].sort((a, b) => b.roi - a.roi)[0];
    const allIn = r.rows.every(x => x.in_band !== false);
    out.innerHTML = `
      <div class="alert ${allIn ? 'alert-ok' : 'alert-warn'}">${ic(allIn ? 'check' : 'alert')}<div class="explain">
        Kỳ vọng toán học: <b class="${cls(r.ev_theory)}">${sgnPct(r.ev_theory)}</b> mỗi đồng. Vùng may rủi 95% (300 người chọn bừa): <b>${sgnPct(r.band.roi_lo)} → ${sgnPct(r.band.roi_hi)}</b>.
        ${allIn ? 'Tất cả chiến lược đều <b>nằm trong vùng may rủi</b> → không chiến lược nào giỏi hơn chọn ngẫu nhiên.' : `Có chiến lược ra ngoài vùng 95% – với ${r.rows.length} chiến lược, xác suất 1 cái "lọt" ra ngoài do may rủi là đáng kể; hãy kiểm tra ở tab <b>Tối ưu & kiểm tra chéo</b>.`}
        Tốt nhất giai đoạn này: <b>${bestRow.name}</b> (${sgnPct(bestRow.roi)}).</div></div>
      <div class="card mt"><h3>Đường vốn tích lũy <span class="sub">Vùng xám: 95% kết quả của người chọn ngẫu nhiên</span></h3><div class="chart-box tall"><canvas id="cEq"></canvas></div></div>
      <div class="card mt"><h3>Bảng kết quả</h3><div class="table-wrap"><table class="t">
        <tr><th>Chiến lược</th><th class="r">Tỷ lệ trúng</th><th class="r">Lý thuyết</th><th class="r">Tổng chi</th><th class="r">Lãi/lỗ</th><th class="r">ROI</th><th class="r">Sụt vốn max</th><th class="r">Trượt dài nhất</th><th>Kiểm định</th></tr>
        ${r.rows.map(x => `<tr><td><b>${x.name}</b>${x.strategy === 'fixed' ? ` <span class="small muted">(${x.k} số)</span>` : ''}</td><td class="r">${pct(x.rate, 2)}</td><td class="r dim">${pct(x.rate_theory, 2)}</td><td class="r">${money(x.cost)}</td><td class="r ${cls(x.profit)}">${money(x.profit, true)}</td><td class="r ${cls(x.roi)}"><b>${sgnPct(x.roi)}</b></td><td class="r">${money(x.max_dd)}</td><td class="r">${x.longest_miss} ngày</td><td>${pBadge(x.p_value, 'Như ngẫu nhiên')} ${bandBadge(x.in_band)}</td></tr>`).join('')}
      </table></div></div>`;
    const band = r.band;
    chart($('#cEq'), {
      type: 'line',
      data: { labels: band.x.map(dmy), datasets: [
        { label: 'May rủi 97,5%', data: band.q_hi, borderWidth: 0, backgroundColor: 'rgba(148,163,209,.13)', fill: '+1', order: 10 },
        { label: 'May rủi 2,5%', data: band.q_lo, borderWidth: 0, fill: false, order: 10 },
        ...r.rows.map((x, i) => ({ label: x.name, data: x.curve.y, borderColor: COLORS[i % COLORS.length], borderWidth: x.strategy === 'random' ? 1.2 : 2, borderDash: x.strategy === 'random' ? [4, 3] : [], tension: .15 }))] },
      options: { interaction: { mode: 'index', intersect: false }, plugins: { legend: { position: 'bottom', labels: { filter: i => !i.text.startsWith('May rủi') } }, tooltip: { callbacks: { label: c => `${c.dataset.label}: ${money(c.parsed.y, true)}` } } },
        scales: { x: { ticks: { maxTicksLimit: 8, maxRotation: 0 } }, y: { ticks: moneyTick } } }
    });
  };
  $('#bRun').onclick = () => run().catch(e => { $('#bOut').innerHTML = `<div class="alert alert-warn">${esc(e.message)}</div>`; });
  run().catch(e => { $('#bOut').innerHTML = `<div class="alert alert-warn">${esc(e.message)}</div>`; });
}

function labWF(body) {
  const L = S.lab;
  body.innerHTML = `<div class="card"><h3>${ic('pulse')} Tối ưu hóa & kiểm tra chéo (walk-forward)</h3>
    <p class="desc">Phương án "tối ưu nhất" đúng chuẩn khoa học: dò mọi biến thể chiến lược trên <b>nửa đầu</b> dữ liệu, chọn cái lãi nhất, rồi áp dụng nguyên xi cho <b>nửa sau</b> (dữ liệu nó chưa từng thấy).</p>
    <div class="form-grid"><div class="field"><label>Loại</label><select id="wMkt"><option value="lo">Lô</option><option value="de">Đề</option></select></div>
      <div class="field"><label>Số lượng số / ngày</label><input type="number" id="wK" min="1" max="20" value="${L.k}"></div>
      <button class="btn btn-primary" id="wRun">Chạy tối ưu</button></div></div><div id="wOut" class="mt"></div>`;
  $('#wMkt').value = L.market;
  const run = async () => {
    L.market = $('#wMkt').value; L.k = Math.max(1, Math.min(20, +$('#wK').value || 5));
    const out = $('#wOut'); out.innerHTML = loading('Đang dò ' + (5 * 7) + ' biến thể chiến lược…'); clearView();
    const w = await api('walkforward', { market: L.market, k: L.k });
    const b = w.best;
    out.innerHTML = `
      <div class="grid g3">
        <div class="card kpi"><div class="label">Biến thể tốt nhất (nửa đầu)</div><div class="value" style="font-size:19px">${b.name}${b.N ? ` · N=${b.N}` : ''}</div><div class="hint">${dmy(w.in_from)} → ${dmy(w.in_to)}</div></div>
        <div class="card kpi"><div class="label">ROI trong mẫu (đã tối ưu)</div><div class="value ${cls(b.roi_in)}">${sgnPct(b.roi_in)}</div><div class="hint">Tỷ lệ trúng ${pct(b.rate_in, 2)}</div></div>
        <div class="card kpi"><div class="label">ROI ngoài mẫu (thực chiến)</div><div class="value ${cls(b.roi_out)}">${sgnPct(b.roi_out)}</div><div class="hint">${dmy(w.out_from)} → ${dmy(w.out_to)} · trúng ${pct(b.rate_out, 2)}</div></div>
      </div>
      <div class="grid g2 mt">
        <div class="card"><h3>ROI nửa đầu vs nửa sau <span class="sub">Tương quan: ${dec(w.corr, 2)}</span></h3><div class="chart-box"><canvas id="cWF"></canvas></div>
          <p class="small muted mt-s">Nếu có chiến lược thật sự hiệu quả, các điểm sẽ nằm dọc đường chéo (tương quan cao, dương). Đám mây rời rạc = thành tích quá khứ không dự báo được tương lai.</p></div>
        <div class="card"><h3>Toàn bộ biến thể</h3><div class="table-wrap" style="max-height:330px"><table class="t"><tr><th>Chiến lược</th><th class="r">N</th><th class="r">ROI nửa đầu</th><th class="r">ROI nửa sau</th></tr>
          ${w.combos.map((c, i) => `<tr class="${i === 0 ? 'hl' : ''}"><td>${c.name}</td><td class="r">${c.N || '–'}</td><td class="r ${cls(c.roi_in)}">${sgnPct(c.roi_in)}</td><td class="r ${cls(c.roi_out)}">${sgnPct(c.roi_out)}</td></tr>`).join('')}</table></div></div>
      </div>
      <div class="alert alert-info mt">${ic('info')}<div class="explain"><b>Diễn giải:</b> "tối ưu" trên dữ liệu cũ luôn cho ra một chiến lược trông rất đẹp (đây là hiện tượng <b>quá khớp – overfitting</b>). Thước đo thật là ROI ngoài mẫu: ${sgnPct(b.roi_out)} so với kỳ vọng ngẫu nhiên ${sgnPct(L.market === 'lo' ? 0.27 * S.cfg.lo_payout / S.cfg.lo_price - 1 : 0.01 * S.cfg.de_rate - 1)}. ${Math.abs(w.corr) < 0.5 ? 'Tương quan thấp cho thấy <b>không có lợi thế bền vững</b>.' : 'Tương quan đáng chú ý – nhưng số biến thể ít nên cần thận trọng.'}</div></div>`;
    const pts = w.combos.map(c => ({ x: c.roi_in * 100, y: c.roi_out * 100, n: c.name + (c.N ? ` N=${c.N}` : '') }));
    const all = pts.flatMap(p => [p.x, p.y]); const lo = Math.floor(Math.min(...all)) - 2, hi = Math.ceil(Math.max(...all)) + 2;
    chart($('#cWF'), {
      type: 'scatter',
      data: { datasets: [
        { label: 'Biến thể', data: pts, backgroundColor: pts.map((_, i) => i === 0 ? '#f5b301' : 'rgba(91,157,255,.8)'), pointRadius: pts.map((_, i) => i === 0 ? 7 : 4.5) },
        { type: 'line', label: 'Đường chéo', data: [{ x: lo, y: lo }, { x: hi, y: hi }], borderColor: 'rgba(255,255,255,.25)', borderDash: [5, 5], borderWidth: 1 }] },
      options: { plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => c.raw.n ? `${c.raw.n}: ${dec(c.raw.x, 1)}% → ${dec(c.raw.y, 1)}%` : '' } } },
        scales: { x: { min: lo, max: hi, title: { display: true, text: 'ROI nửa đầu (%)' } }, y: { min: lo, max: hi, title: { display: true, text: 'ROI nửa sau (%)' } } } }
    });
  };
  $('#wRun').onclick = () => run().catch(e => { $('#wOut').innerHTML = `<div class="alert alert-warn">${esc(e.message)}</div>`; });
  run().catch(e => { $('#wOut').innerHTML = `<div class="alert alert-warn">${esc(e.message)}</div>`; });
}

function labMC(body) {
  const L = S.lab;
  body.innerHTML = `<div class="card"><h3>${ic('coin')} Mô phỏng Monte Carlo 5.000 người chơi</h3>
    <p class="desc">Nếu anh chơi đều đặn theo cách dưới đây, sau một thời gian tiền sẽ ra sao? (mô phỏng theo xác suất thật của XSMB)</p>
    <div class="form-grid">
      <div class="field"><label>Loại</label><select id="mMkt"><option value="lo">Lô</option><option value="de">Đề</option></select></div>
      <div class="field"><label>Số lượng số / ngày</label><input type="number" id="mK" min="1" max="100" value="${L.simK}"></div>
      <div class="field"><label id="mStakeLbl">Điểm mỗi số (lô)</label><input type="number" id="mStake" value="${L.simStake}"></div>
      <div class="field"><label>Số ngày chơi</label><input type="number" id="mDays" min="7" max="3650" value="${L.simDays}"></div>
      <div class="field"><label>Vốn ban đầu (đ)</label><input type="number" id="mBank" value="${L.simBank}"></div>
      <button class="btn btn-primary" id="mRun">Mô phỏng</button>
    </div>${priceForm()}</div><div id="mOut" class="mt"></div>`;
  $('#mMkt').value = L.simMarket;
  const lbl = () => { $('#mStakeLbl').textContent = $('#mMkt').value === 'lo' ? 'Điểm mỗi số (lô)' : 'Tiền mỗi số đề (đ)'; };
  $('#mMkt').onchange = () => { lbl(); $('#mStake').value = $('#mMkt').value === 'lo' ? 1 : 10000; };
  lbl();
  const run = async () => {
    readPrice();
    L.simMarket = $('#mMkt').value; L.simK = Math.max(1, +$('#mK').value || 5); L.simStake = Math.max(0.1, +$('#mStake').value || 1);
    L.simDays = Math.max(7, Math.min(3650, +$('#mDays').value || 365)); L.simBank = Math.max(0, +$('#mBank').value || 0);
    const p = { market: L.simMarket, k: L.simK, days: L.simDays, bankroll: L.simBank };
    if (L.simMarket === 'lo') p.lo_points = L.simStake; else p.de_stake = L.simStake;
    const out = $('#mOut'); out.innerHTML = loading('Đang mô phỏng 5.000 người chơi…'); clearView();
    const m = await api('simulate', p);
    out.innerHTML = `
      <div class="grid g4">
        <div class="card kpi"><div class="label">Tổng tiền đã đánh</div><div class="value">${money(m.total_stake)}</div><div class="hint">${money(m.stake_day)}/ngày × ${m.days} ngày</div></div>
        <div class="card kpi"><div class="label">Xác suất có lãi cuối kỳ</div><div class="value ${m.p_profit < 0.5 ? 'neg' : 'pos'}">${pct(m.p_profit, 1)}</div><div class="hint">${fmtInt(m.runs)} người mô phỏng</div></div>
        <div class="card kpi"><div class="label">Kết quả trung vị</div><div class="value ${cls(m.median)}">${money(m.median, true)}</div><div class="hint">Trung bình ${money(m.mean, true)}</div></div>
        <div class="card kpi"><div class="label">Xác suất "cháy" vốn ${money(L.simBank)}</div><div class="value ${m.ruin > 0.2 ? 'neg' : ''}">${m.ruin == null ? '–' : pct(m.ruin, 1)}</div><div class="hint">Lỗ chạm mức vốn ban đầu</div></div>
      </div>
      <div class="card mt"><h3>Biên độ lãi/lỗ theo thời gian <span class="sub">Dải đậm: 50% người chơi · dải nhạt: 90%</span></h3><div class="chart-box tall"><canvas id="cFan"></canvas></div></div>
      <div class="grid g2 mt">
        <div class="card"><h3>Phân bố kết quả cuối kỳ</h3><div class="chart-box"><canvas id="cHist"></canvas></div></div>
        <div class="card"><h3>Tóm tắt</h3><div class="explain">
          • 5% may mắn nhất: lãi từ <b class="pos">${money(m.p95, true)}</b> trở lên (cao nhất ${money(m.best, true)}).<br>
          • 5% kém nhất: <b class="neg">${money(m.p5, true)}</b> trở xuống (tệ nhất ${money(m.worst, true)}).<br>
          • Kỳ vọng mỗi ngày: <b class="${cls(m.ev_day)}">${money(m.ev_day, true)}</b> → càng chơi lâu, kết quả càng hội tụ về mức lỗ ${money(m.ev_day * m.days, true)}.<br><br>
          <span class="muted">Đây là quy luật số lớn: nhà cái luôn có lợi thế cố định trên mỗi lượt chơi, nên thời gian chơi càng dài thì xác suất có lãi càng giảm.</span></div></div>
      </div>`;
    const X = m.x;
    chart($('#cFan'), {
      type: 'line',
      data: { labels: X, datasets: [
        { label: '95%', data: m.q[4], borderWidth: 0, backgroundColor: 'rgba(91,157,255,.12)', fill: '+4' },
        { label: '75%', data: m.q[3], borderWidth: 0, backgroundColor: 'rgba(91,157,255,.25)', fill: '+2' },
        { label: 'Trung vị', data: m.q[2], borderColor: '#f5b301', borderWidth: 2.5 },
        { label: '25%', data: m.q[1], borderWidth: 0, fill: false },
        { label: '5%', data: m.q[0], borderWidth: 0, fill: false },
        { label: 'Hòa vốn', data: X.map(() => 0), borderColor: 'rgba(255,255,255,.35)', borderDash: [6, 4], borderWidth: 1 }] },
      options: { interaction: { mode: 'index', intersect: false }, plugins: { legend: { display: false }, tooltip: { callbacks: { title: c => `Ngày ${c[0].label}`, label: c => `${c.dataset.label}: ${money(c.parsed.y, true)}` } } },
        scales: { x: { title: { display: true, text: 'Số ngày chơi' }, ticks: { maxTicksLimit: 10 } }, y: { ticks: moneyTick } } }
    });
    const mids = m.hist.map((_, i) => (m.edges[i] + m.edges[i + 1]) / 2);
    chart($('#cHist'), {
      type: 'bar',
      data: { labels: mids.map(x => money(x, true)), datasets: [{ label: 'Số người', data: m.hist, backgroundColor: mids.map(x => x > 0 ? 'rgba(34,197,94,.7)' : 'rgba(239,68,68,.65)'), borderRadius: 3 }] },
      options: { plugins: { legend: { display: false } }, scales: { x: { ticks: { maxTicksLimit: 6, maxRotation: 0 } } } }
    });
  };
  $('#mRun').onclick = () => run().catch(e => { $('#mOut').innerHTML = `<div class="alert alert-warn">${esc(e.message)}</div>`; });
  run().catch(e => { $('#mOut').innerHTML = `<div class="alert alert-warn">${esc(e.message)}</div>`; });
}

/* ============================================================ CHI TIẾT SỐ */
async function openNumber(n) {
  openSheet(loading(`Đang phân tích số ${n}…`));
  let d;
  try { d = await api(`number/${+n}`); } catch (e) { $('#sheetBody').innerHTML = `<div class="alert alert-warn">${esc(e.message)}</div>`; return; }
  const strip = d.last60.map(x => `<i class="${x.de ? 'de' : x.c >= 2 ? 'two' : x.c ? 'on' : ''}" title="${dmy(x.d)}: ${x.c} nháy${x.de ? ' (đề)' : ''}"></i>`).join('');
  $('#sheetBody').innerHTML = `
    <div class="row" style="gap:16px">${ball(d.n, 'gold lg').replace('data-n', 'data-x')}
      <div><div style="font-size:22px;font-weight:800">Số ${d.n}</div>
      <div class="row mt-s"><span class="badge b-info">Gan ${d.gan} ngày</span><span class="badge b-mute">Kỷ lục ${d.max_gan} ngày</span><span class="badge b-bad">Đề gan ${d.gan_de} ngày</span></div></div></div>
    <div class="alert alert-info mt">${ic('info')}<div>Xác suất số <b>${d.n}</b> về lô ở kỳ tới: <b>23,77%</b> · về đề: <b>1%</b> – bằng mọi số khác, bất kể lịch sử bên dưới.</div></div>
    <div class="stats-mini num-stats mt">
      <div><span>Số nháy (${S.years} năm)</span><b>${fmtInt(d.nhay)}</b><span class="dim">KV ${fmtInt(d.exp_nhay)}</span></div>
      <div><span>Số ngày có về</span><b>${fmtInt(d.days_present)}</b><span class="dim">KV ${fmtInt(d.exp_days)}</span></div>
      <div><span>Tỷ lệ về / ngày</span><b>${pct(d.rate, 2)}</b><span class="dim">LT 23,77%</span></div>
      <div><span>Khoảng cách TB</span><b>${dec(d.gap_mean, 2)}</b><span class="dim">LT ${dec(d.gap_mean_exp, 2)}</span></div>
      <div><span>Xác suất gan ≥ ${d.gan}</span><b>${pct(d.p_gan, 2)}</b><span class="dim">nếu ngẫu nhiên</span></div>
      <div><span>Về đề (${S.years} năm)</span><b>${d.de_count}</b><span class="dim">KV ${dec(d.de_exp, 1)}</span></div>
    </div>
    <div class="section-title">60 kỳ gần nhất</div>
    <div class="strip">${strip}</div>
    <div class="legend"><i style="width:10px;height:10px;border-radius:3px;background:var(--gold)"></i>1 nháy <i style="width:10px;height:10px;border-radius:3px;background:#ff8a00"></i>≥2 nháy <i style="width:10px;height:10px;border-radius:3px;background:var(--red)"></i>Về đề</div>
    <div class="grid g2 mt">
      <div class="card"><h3>Số nháy theo năm</h3><div class="chart-box short"><canvas id="nYear"></canvas></div></div>
      <div class="card"><h3>Khoảng cách giữa các lần về</h3><div class="chart-box short"><canvas id="nGap"></canvas></div></div>
    </div>
    <div class="grid g2 mt">
      <div class="card"><h3>Các lần về gần nhất</h3><div class="table-wrap" style="max-height:260px"><table class="t"><tr><th>Ngày</th><th class="r">Nháy</th><th>Giải</th></tr>
        ${d.recent.map(r => `<tr><td>${r.dmy}</td><td class="r">${r.c}</td><td>${r.where.join(', ')}</td></tr>`).join('')}</table></div>
        ${d.de_dates.length ? `<p class="small muted mt-s">Về đề: ${d.de_dates.map(dmy).join(', ')}</p>` : ''}</div>
      <div class="card"><h3>Bạc nhớ: hôm sau khi ${d.n} về</h3><p class="desc">${d.follow_n} lần quan sát · p hiệu chỉnh cho 100 phép thử</p>
        <div class="table-wrap"><table class="t"><tr><th>Số</th><th class="r">Tỷ lệ</th><th class="r">Nền</th><th class="r">p hiệu chỉnh</th></tr>
        ${d.follow.map(f => `<tr><td><span class="num-link" data-n="${f.y}">${f.y}</span></td><td class="r">${pct(f.rate)}</td><td class="r dim">${pct(f.base)}</td><td class="r ${f.p_adj < 0.05 ? 'gold' : 'dim'}">${pv(f.p_adj)}</td></tr>`).join('')}</table></div>
        <p class="small dim mt-s">p hiệu chỉnh ≥ 0,05 nghĩa là chênh lệch có thể hoàn toàn do ngẫu nhiên.</p></div>
    </div>`;
  S.sheetCharts = S.sheetCharts || [];
  S.sheetCharts.push(new Chart($('#nYear'), { type: 'bar', data: { labels: d.yearly.map(y => y.y), datasets: [{ label: 'Nháy', data: d.yearly.map(y => y.c), backgroundColor: 'rgba(245,179,1,.75)', borderRadius: 5 }] }, options: { plugins: { legend: { display: false } } } }));
  const tot = d.gap_hist.reduce((a, b) => a + b, 0), p = 0.2377;
  const expG = d.gap_hist.map((_, g) => g === 20 ? tot * Math.pow(1 - p, 20) : tot * Math.pow(1 - p, g) * p);
  S.sheetCharts.push(new Chart($('#nGap'), { data: { labels: d.gap_hist.map((_, i) => i === 20 ? '20+' : i), datasets: [
    { type: 'bar', label: 'Thực tế', data: d.gap_hist, backgroundColor: 'rgba(91,157,255,.7)', borderRadius: 3 },
    { type: 'line', label: 'Lý thuyết', data: expG, borderColor: '#f5b301', borderWidth: 2 }] }, options: { plugins: { legend: { position: 'bottom' } } } }));
}

/* ============================================================ CÀI ĐẶT */
async function openSettings() {
  const st = S.status || await api('status');
  openSheet(`
    <h2 style="font-size:20px;margin-bottom:14px">Cài đặt & kết nối điện thoại</h2>
    <div class="grid g2">
      <div class="card"><h3>${ic('phone')} Mở trên điện thoại</h3>
        <div class="row" style="align-items:flex-start;gap:16px">
          <img src="/api/qr.svg" alt="QR" style="width:150px;height:150px;background:#fff;border-radius:12px;padding:8px" onerror="this.style.display='none'">
          <div class="explain small">1. Điện thoại kết nối <b>cùng Wi-Fi</b> với máy tính.<br>2. Quét mã QR bằng camera, hoặc mở trình duyệt gõ:<br><b class="mono gold" style="font-size:14px;user-select:all">${esc(st.lan || location.origin)}</b><br>3. Cài như ứng dụng:<br>• iPhone (Safari): Chia sẻ → <b>Thêm vào MH chính</b><br>• Android (Chrome): ⋮ → <b>Thêm vào màn hình chính</b></div>
        </div></div>
      <div class="card"><h3>${ic('db')} Dữ liệu</h3><div class="explain small">
        Tổng: <b>${fmtInt(st.total_days)}</b> kỳ (${dmy(st.first)} → ${dmy(st.data_to)})<br>Nguồn: ${esc(st.source || '–')}<br>Cập nhật: ${st.last_update || '–'}<br>${esc(st.message || '')}<br><br>
        Ứng dụng tự cập nhật kết quả mới mỗi tối sau 18:40 khi máy tính đang bật.</div>
        <button class="btn mt" id="sForce">Tải lại toàn bộ dữ liệu</button></div>
    </div>
    <div class="card mt"><h3>${ic('coin')} Tỷ lệ trả thưởng dùng để tính lãi/lỗ</h3>
      <div class="form-grid">
        <div class="field"><label>Giá 1 điểm lô (đ)</label><input type="number" id="pLoPrice" value="${S.cfg.lo_price}"></div>
        <div class="field"><label>Trúng 1 điểm/nháy (đ)</label><input type="number" id="pLoPay" value="${S.cfg.lo_payout}"></div>
        <div class="field"><label>Điểm mỗi số lô</label><input type="number" id="pLoPts" value="${S.cfg.lo_points}"></div>
        <div class="field"><label>Tiền đề mỗi số (đ)</label><input type="number" id="pDeStake" value="${S.cfg.de_stake}"></div>
        <div class="field"><label>Đề ăn (lần)</label><input type="number" id="pDeRate" value="${S.cfg.de_rate}"></div>
        <button class="btn btn-primary" id="sSave">Lưu</button>
      </div></div>
    <div class="alert alert-warn mt">${ic('alert')}<div class="explain small">Ứng dụng phục vụ <b>nghiên cứu thống kê & giải trí</b>. Kết quả xổ số là ngẫu nhiên; không công cụ nào dự đoán được. Lô đề tư nhân là hình thức đánh bạc trái phép tại Việt Nam. Hãy chỉ mua vé số hợp pháp và trong khả năng tài chính.</div></div>`);
  $('#sSave').onclick = () => { readPrice(); toast('✓ Đã lưu tỷ lệ trả thưởng'); closeSheet(); route(); };
  $('#sForce').onclick = async () => {
    $('#sForce').disabled = true; $('#sForce').textContent = 'Đang tải…';
    try { const r = await api('update', { force: 1 }, { method: 'POST' }); toast(`✓ Đã tải ${fmtInt(r.total_days)} kỳ`); await loadStatus(); closeSheet(); route(); }
    catch (e) { toast('Lỗi: ' + e.message); $('#sForce').disabled = false; }
  };
}

/* ============================================================ KHỞI ĐỘNG */
(async function init() {
  buildNav();
  window.addEventListener('hashchange', route);
  await loadStatus();
  route();
  if ('serviceWorker' in navigator && window.isSecureContext) navigator.serviceWorker.register('/sw.js').catch(() => {});
})();
