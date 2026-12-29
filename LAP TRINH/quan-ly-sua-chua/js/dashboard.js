// ============================================
// DASHBOARD.JS - TRANG TỔNG QUAN
// ============================================

import { db } from './firebase-config.js';
import {
  collection,
  query,
  orderBy,
  limit,
  getDocs,
  where,
  Timestamp
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";
import { showToast, formatDate, formatCurrency, renderStatusBadge, daysSince, STATUS_CONFIG } from './utils.js';

// Biến chart để có thể destroy khi re-render
let chartTrangThai = null;
let chartChiPhi = null;

// ============================================
// KHỞI TẠO MODULE
// ============================================
export async function init() {
  await loadDashboard();
  setupRealTimeUpdates();
}

export async function refresh() {
  await loadDashboard();
}

// ============================================
// LOAD TOÀN BỘ DASHBOARD
// ============================================
async function loadDashboard() {
  try {
    // Load song song để nhanh hơn
    const [kpiData, phieuList] = await Promise.all([
      fetchKPIData(),
      fetchPhieuGanDay()
    ]);

    renderKPICards(kpiData);
    renderChartTrangThai(kpiData.countByStatus);
    renderChartChiPhi(kpiData.chiPhiByMonth);
    renderBangPhieuGanDay(phieuList);
    renderCanhBaoQuaHan(phieuList);

  } catch (error) {
    console.error('Lỗi load dashboard:', error);
    showToast('error', 'Lỗi', 'Không thể tải dữ liệu dashboard.');
  }
}

// ============================================
// LẤY DỮ LIỆU KPI
// ============================================
async function fetchKPIData() {
  // Lấy tất cả phiếu trong tháng này
  const now = new Date();
  const startOfMonth = new Date(now.getFullYear(), now.getMonth(), 1);

  const phieuRef = collection(db, 'phieu');
  const allQuery = query(phieuRef, orderBy('ngayTao', 'desc'));
  const monthQuery = query(
    phieuRef,
    where('ngayTao', '>=', Timestamp.fromDate(startOfMonth))
  );

  const [allSnap, monthSnap] = await Promise.all([
    getDocs(allQuery),
    getDocs(monthQuery)
  ]);

  const allPhieu = allSnap.docs.map(d => ({ id: d.id, ...d.data() }));
  const monthPhieu = monthSnap.docs.map(d => ({ id: d.id, ...d.data() }));

  // Đếm theo trạng thái
  const countByStatus = {};
  Object.keys(STATUS_CONFIG).forEach(s => countByStatus[s] = 0);
  allPhieu.forEach(p => {
    if (countByStatus[p.trangThai] !== undefined) {
      countByStatus[p.trangThai]++;
    }
  });

  // Tổng chi phí tháng này
  const tongChiPhi = monthPhieu.reduce((sum, p) => {
    return sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0);
  }, 0);

  // Tổng chi phí theo 6 tháng gần nhất
  const chiPhiByMonth = await fetchChiPhiByMonth();

  // Đếm phiếu quá hạn (chờ > 7 ngày)
  const quaHan = allPhieu.filter(p =>
    (p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA') &&
    daysSince(p.ngayTao) > 7
  ).length;

  return {
    tongPhieu: allPhieu.length,
    tongThang: monthPhieu.length,
    dangXuLy: (countByStatus['CHO_XU_LY'] || 0) + (countByStatus['DANG_SUA'] || 0),
    hoanThanh: countByStatus['HOAN_THANH'] || 0,
    tongChiPhi,
    quaHan,
    countByStatus,
    chiPhiByMonth
  };
}

// ============================================
// LẤY CHI PHÍ THEO THÁNG (6 THÁNG GẦN NHẤT)
// ============================================
async function fetchChiPhiByMonth() {
  const months = [];
  const labels = [];
  const data = [];

  const now = new Date();
  for (let i = 5; i >= 0; i--) {
    const date = new Date(now.getFullYear(), now.getMonth() - i, 1);
    months.push(date);
    labels.push(date.toLocaleDateString('vi-VN', { month: 'short', year: '2-digit' }));
  }

  for (const monthStart of months) {
    const monthEnd = new Date(monthStart.getFullYear(), monthStart.getMonth() + 1, 0, 23, 59, 59);
    try {
      const q = query(
        collection(db, 'phieu'),
        where('ngayTao', '>=', Timestamp.fromDate(monthStart)),
        where('ngayTao', '<=', Timestamp.fromDate(monthEnd)),
        where('trangThai', '==', 'HOAN_THANH')
      );
      const snap = await getDocs(q);
      const total = snap.docs.reduce((sum, d) => {
        const p = d.data();
        return sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0);
      }, 0);
      data.push(total);
    } catch {
      data.push(0);
    }
  }

  return { labels, data };
}

// ============================================
// LẤY 10 PHIẾU GẦN NHẤT
// ============================================
async function fetchPhieuGanDay() {
  const q = query(
    collection(db, 'phieu'),
    orderBy('ngayTao', 'desc'),
    limit(10)
  );
  const snap = await getDocs(q);
  return snap.docs.map(d => ({ id: d.id, ...d.data() }));
}

// ============================================
// RENDER KPI CARDS
// ============================================
function renderKPICards(data) {
  const container = document.getElementById('kpiGrid');
  if (!container) return;

  container.innerHTML = `
    <div class="kpi-card">
      <div class="kpi-icon blue">📋</div>
      <div class="kpi-info">
        <div class="kpi-value">${data.tongPhieu}</div>
        <div class="kpi-label">Tổng phiếu</div>
        <div class="kpi-change up">↑ ${data.tongThang} phiếu tháng này</div>
      </div>
    </div>
    <div class="kpi-card">
      <div class="kpi-icon amber">⏳</div>
      <div class="kpi-info">
        <div class="kpi-value">${data.dangXuLy}</div>
        <div class="kpi-label">Đang xử lý</div>
        <div class="kpi-change ${data.quaHan > 0 ? 'down' : 'up'}">
          ${data.quaHan > 0 ? `⚠️ ${data.quaHan} phiếu quá hạn` : '✓ Không quá hạn'}
        </div>
      </div>
    </div>
    <div class="kpi-card">
      <div class="kpi-icon green">✅</div>
      <div class="kpi-info">
        <div class="kpi-value">${data.hoanThanh}</div>
        <div class="kpi-label">Hoàn thành</div>
        <div class="kpi-change up">
          ${data.tongPhieu > 0 ? Math.round(data.hoanThanh / data.tongPhieu * 100) : 0}% tỷ lệ hoàn thành
        </div>
      </div>
    </div>
    <div class="kpi-card">
      <div class="kpi-icon orange">📦</div>
      <div class="kpi-info">
        <div class="kpi-value">${data.countByStatus['CHO_PHAN_HOI'] || 0}</div>
        <div class="kpi-label">Chờ phản hồi KH</div>
        <div class="kpi-change">Chờ xác nhận từ khách</div>
      </div>
    </div>
    <div class="kpi-card">
      <div class="kpi-icon purple">💰</div>
      <div class="kpi-info">
        <div class="kpi-value">${formatKpiCurrency(data.tongChiPhi)}</div>
        <div class="kpi-label">Doanh thu tháng này</div>
        <div class="kpi-change up">Từ phiếu hoàn thành</div>
      </div>
    </div>
  `;
}

// Format tiền gọn cho KPI
function formatKpiCurrency(amount) {
  if (!amount) return '0đ';
  if (amount >= 1000000) return (amount / 1000000).toFixed(1) + 'M';
  if (amount >= 1000) return (amount / 1000).toFixed(0) + 'K';
  return amount + '₫';
}

// ============================================
// RENDER BIỂU ĐỒ TRÒN - TRẠNG THÁI
// ============================================
function renderChartTrangThai(countByStatus) {
  const canvas = document.getElementById('chartTrangThai');
  if (!canvas) return;

  // Destroy chart cũ
  if (chartTrangThai) {
    chartTrangThai.destroy();
    chartTrangThai = null;
  }

  const labels = Object.values(STATUS_CONFIG).map(s => s.label);
  const keys = Object.keys(STATUS_CONFIG);
  const dataValues = keys.map(k => countByStatus[k] || 0);
  const colors = ['#f59e0b', '#3b82f6', '#f97316', '#10b981', '#6b7280'];

  chartTrangThai = new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: dataValues,
        backgroundColor: colors,
        borderColor: '#1e293b',
        borderWidth: 3,
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '65%',
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: '#94a3b8',
            font: { size: 11, family: 'Inter' },
            padding: 12,
            usePointStyle: true,
            pointStyleWidth: 8
          }
        },
        tooltip: {
          backgroundColor: '#1e293b',
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          callbacks: {
            label: (ctx) => ` ${ctx.label}: ${ctx.raw} phiếu`
          }
        }
      }
    }
  });
}

// ============================================
// RENDER BIỂU ĐỒ CỘT - CHI PHÍ THÁNG
// ============================================
function renderChartChiPhi(chiPhiByMonth) {
  const canvas = document.getElementById('chartChiPhi');
  if (!canvas) return;

  // Destroy chart cũ
  if (chartChiPhi) {
    chartChiPhi.destroy();
    chartChiPhi = null;
  }

  chartChiPhi = new Chart(canvas, {
    type: 'bar',
    data: {
      labels: chiPhiByMonth.labels,
      datasets: [{
        label: 'Doanh thu',
        data: chiPhiByMonth.data,
        backgroundColor: 'rgba(59, 130, 246, 0.7)',
        borderColor: '#3b82f6',
        borderWidth: 2,
        borderRadius: 6,
        borderSkipped: false,
        hoverBackgroundColor: 'rgba(59, 130, 246, 0.9)'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#1e293b',
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          callbacks: {
            label: (ctx) => ` ${new Intl.NumberFormat('vi-VN').format(ctx.raw)} ₫`
          }
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(255,255,255,0.05)', drawBorder: false },
          ticks: { color: '#64748b', font: { size: 11 } }
        },
        y: {
          grid: { color: 'rgba(255,255,255,0.05)', drawBorder: false },
          ticks: {
            color: '#64748b',
            font: { size: 11 },
            callback: (val) => {
              if (val >= 1000000) return (val / 1000000).toFixed(1) + 'M';
              if (val >= 1000) return (val / 1000).toFixed(0) + 'K';
              return val;
            }
          }
        }
      }
    }
  });
}

// ============================================
// RENDER BẢNG PHIẾU GẦN NHẤT
// ============================================
function renderBangPhieuGanDay(phieuList) {
  const tbody = document.getElementById('bangPhieuGanDay');
  if (!tbody) return;

  if (phieuList.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="6">
          <div class="empty-state">
            <div class="empty-icon">📋</div>
            <h4>Chưa có phiếu nào</h4>
            <p>Tạo phiếu sửa chữa đầu tiên để bắt đầu</p>
          </div>
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = phieuList.map(p => {
    const soNgay = daysSince(p.ngayTao);
    const isQuaHan = (p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA') && soNgay > 7;

    return `
      <tr style="${isQuaHan ? 'background: rgba(245,158,11,0.05);' : ''}">
        <td>
          <span class="font-medium text-accent">${p.maPhieu || p.id.slice(0, 8)}</span>
          ${isQuaHan ? '<span class="text-warning text-xs"> ⚠️</span>' : ''}
        </td>
        <td>
          <div class="font-medium">${escapeHtml(p.tenKhachHang || '—')}</div>
          <div class="td-muted">${p.sdtKhachHang || ''}</div>
        </td>
        <td>${escapeHtml(p.tenThietBi || '—')}</td>
        <td>${renderStatusBadge(p.trangThai)}</td>
        <td>
          <div>${escapeHtml(p.tenTho || 'Chưa phân công')}</div>
          <div class="td-muted">${soNgay} ngày trước</div>
        </td>
        <td class="font-medium">${formatCurrency((p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0))}</td>
      </tr>
    `;
  }).join('');
}

// ============================================
// RENDER CẢNH BÁO QUÁ HẠN
// ============================================
function renderCanhBaoQuaHan(phieuList) {
  const container = document.getElementById('canhBaoQuaHan');
  if (!container) return;

  const quaHanList = phieuList.filter(p =>
    (p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA') &&
    daysSince(p.ngayTao) > 7
  ).sort((a, b) => daysSince(b.ngayTao) - daysSince(a.ngayTao));

  if (quaHanList.length === 0) {
    container.innerHTML = '';
    return;
  }

  container.innerHTML = `
    <div class="alert-card">
      <div class="alert-card-header">
        <span>⚠️</span>
        <h4>Cảnh báo: ${quaHanList.length} phiếu chờ xử lý quá 7 ngày</h4>
      </div>
      <div class="alert-items">
        ${quaHanList.slice(0, 5).map(p => `
          <div class="alert-item">
            <div>
              <span class="alert-item-label">${p.maPhieu || p.id.slice(0, 8)}</span>
              — ${escapeHtml(p.tenKhachHang || '')} — ${escapeHtml(p.tenThietBi || '')}
            </div>
            <div class="alert-item-days">${daysSince(p.ngayTao)} ngày</div>
          </div>
        `).join('')}
        ${quaHanList.length > 5 ? `<div class="text-muted text-sm" style="padding: 6px 12px;">Và ${quaHanList.length - 5} phiếu khác...</div>` : ''}
      </div>
    </div>
  `;
}

// ============================================
// SETUP REAL-TIME UPDATES (LẮT TAI FIRESTORE)
// ============================================
function setupRealTimeUpdates() {
  // Có thể dùng onSnapshot thay getDocs để real-time
  // Tạm thời auto refresh mỗi 5 phút
  setInterval(() => {
    const dashboardPage = document.getElementById('page-dashboard');
    if (dashboardPage?.classList.contains('active')) {
      loadDashboard();
    }
  }, 5 * 60 * 1000);
}

// Helper escapeHtml (import từ utils nếu cần)
function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}
