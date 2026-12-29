// ============================================
// BAO-CAO.JS - BÁO CÁO & XUẤT FILE
// ============================================

import { db } from './firebase-config.js';
import {
  collection, query, orderBy, getDocs, where, Timestamp
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";
import {
  showToast, formatDate, formatCurrency, showLoading, hideLoading, escapeHtml
} from './utils.js';

// ============================================
// BIẾN MODULE
// ============================================
let allPhieu = [];
let allTho = [];
let chartDoanhThu = null;
let chartTho = null;

// ============================================
// KHỞI TẠO MODULE
// ============================================
export async function init() {
  bindEvents();
  await loadData();
  renderReport();
}

export async function refresh() {
  await loadData();
  renderReport();
}

// ============================================
// LOAD DỮ LIỆU
// ============================================
async function loadData() {
  try {
    showLoading('Đang tải dữ liệu báo cáo...');

    const [phieuSnap, thoSnap] = await Promise.all([
      getDocs(query(collection(db, 'phieu'), orderBy('ngayTao', 'desc'))),
      getDocs(collection(db, 'tho'))
    ]);

    allPhieu = phieuSnap.docs.map(d => ({ id: d.id, ...d.data() }));
    allTho = thoSnap.docs.map(d => ({ id: d.id, ...d.data() }));

  } catch (error) {
    console.error('Lỗi load dữ liệu báo cáo:', error);
    showToast('error', 'Lỗi', 'Không thể tải dữ liệu báo cáo.');
  } finally {
    hideLoading();
  }
}

// ============================================
// GÁN SỰ KIỆN
// ============================================
function bindEvents() {
  // Thay đổi khoảng thời gian
  document.getElementById('baoCaoKyBaoCao')?.addEventListener('change', () => renderReport());
  document.getElementById('baoCaoTuNgay')?.addEventListener('change', () => renderReport());
  document.getElementById('baoCaoDenNgay')?.addEventListener('change', () => renderReport());

  // Xuất file
  document.getElementById('btnXuatExcel')?.addEventListener('click', exportExcel);
  document.getElementById('btnXuatPDF')?.addEventListener('click', exportPDF);

  // Khi chọn kỳ, ẩn/hiện input ngày tùy chỉnh
  document.getElementById('baoCaoKyBaoCao')?.addEventListener('change', (e) => {
    const customRange = document.getElementById('customDateRange');
    if (customRange) {
      customRange.style.display = e.target.value === 'custom' ? 'flex' : 'none';
    }
  });
}

// ============================================
// LẤY PHIẾU THEO KỲ BÁO CÁO
// ============================================
function getPhieuByPeriod() {
  const ky = document.getElementById('baoCaoKyBaoCao')?.value || 'month';
  const now = new Date();

  let startDate, endDate;

  switch (ky) {
    case 'today':
      startDate = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      endDate = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 23, 59, 59);
      break;
    case 'week':
      const dayOfWeek = now.getDay() || 7;
      startDate = new Date(now);
      startDate.setDate(now.getDate() - dayOfWeek + 1);
      startDate.setHours(0, 0, 0, 0);
      endDate = new Date(startDate);
      endDate.setDate(startDate.getDate() + 6);
      endDate.setHours(23, 59, 59, 999);
      break;
    case 'month':
      startDate = new Date(now.getFullYear(), now.getMonth(), 1);
      endDate = new Date(now.getFullYear(), now.getMonth() + 1, 0, 23, 59, 59);
      break;
    case 'quarter':
      const quarter = Math.floor(now.getMonth() / 3);
      startDate = new Date(now.getFullYear(), quarter * 3, 1);
      endDate = new Date(now.getFullYear(), quarter * 3 + 3, 0, 23, 59, 59);
      break;
    case 'year':
      startDate = new Date(now.getFullYear(), 0, 1);
      endDate = new Date(now.getFullYear(), 11, 31, 23, 59, 59);
      break;
    case 'custom':
      const tuNgayVal = document.getElementById('baoCaoTuNgay')?.value;
      const denNgayVal = document.getElementById('baoCaoDenNgay')?.value;
      startDate = tuNgayVal ? new Date(tuNgayVal) : new Date(now.getFullYear(), now.getMonth(), 1);
      endDate = denNgayVal ? new Date(denNgayVal + 'T23:59:59') : now;
      break;
    default:
      startDate = new Date(now.getFullYear(), now.getMonth(), 1);
      endDate = now;
  }

  return allPhieu.filter(p => {
    if (!p.ngayTao) return false;
    const ngayTao = p.ngayTao.toDate ? p.ngayTao.toDate() : new Date(p.ngayTao);
    return ngayTao >= startDate && ngayTao <= endDate;
  });
}

// ============================================
// RENDER TOÀN BỘ BÁO CÁO
// ============================================
function renderReport() {
  const phieuKy = getPhieuByPeriod();

  renderKPIBaoCao(phieuKy);
  renderBangChiTiet(phieuKy);
  renderChartDoanhThu(phieuKy);
  renderBangTho(phieuKy);
}

// ============================================
// RENDER KPI BÁO CÁO
// ============================================
function renderKPIBaoCao(phieuList) {
  const tongPhieu = phieuList.length;
  const hoanThanh = phieuList.filter(p => p.trangThai === 'HOAN_THANH').length;
  const tiLeHoanThanh = tongPhieu > 0 ? Math.round(hoanThanh / tongPhieu * 100) : 0;

  const tongDoanhThu = phieuList
    .filter(p => p.trangThai === 'HOAN_THANH')
    .reduce((sum, p) => sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0), 0);

  const chiPhiTrungBinh = hoanThanh > 0 ? tongDoanhThu / hoanThanh : 0;

  const updates = {
    'bcTongPhieu': tongPhieu,
    'bcHoanThanh': hoanThanh,
    'bcTiLeHoanThanh': tiLeHoanThanh + '%',
    'bcDoanhThu': formatCurrency(tongDoanhThu),
    'bcChiPhiTB': formatCurrency(chiPhiTrungBinh)
  };

  Object.entries(updates).forEach(([id, value]) => {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  });
}

// ============================================
// RENDER BẢNG CHI TIẾT THEO TRẠNG THÁI
// ============================================
function renderBangChiTiet(phieuList) {
  const statusOrder = ['CHO_XU_LY', 'DANG_SUA', 'CHO_PHAN_HOI', 'HOAN_THANH', 'HUY'];
  const labels = {
    'CHO_XU_LY': 'Chờ xử lý',
    'DANG_SUA': 'Đang sửa',
    'CHO_PHAN_HOI': 'Chờ phản hồi',
    'HOAN_THANH': 'Hoàn thành',
    'HUY': 'Đã hủy'
  };
  const colors = {
    'CHO_XU_LY': 'wait',
    'DANG_SUA': 'processing',
    'CHO_PHAN_HOI': 'waiting-part',
    'HOAN_THANH': 'done',
    'HUY': 'cancel'
  };

  const tbody = document.getElementById('tbodyBaoCao');
  if (!tbody) return;

  const rows = statusOrder.map(status => {
    const phieuNhom = phieuList.filter(p => p.trangThai === status);
    const chiPhi = phieuNhom.reduce((sum, p) => sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0), 0);
    const pct = phieuList.length > 0 ? Math.round(phieuNhom.length / phieuList.length * 100) : 0;

    return `
      <tr>
        <td><span class="badge-status ${colors[status]}">${labels[status]}</span></td>
        <td class="font-bold text-lg">${phieuNhom.length}</td>
        <td>
          <div style="display:flex;align-items:center;gap:8px;">
            <div style="flex:1;height:6px;background:var(--bg-tertiary);border-radius:3px;overflow:hidden;">
              <div style="width:${pct}%;height:100%;background:var(--accent-primary);border-radius:3px;"></div>
            </div>
            <span style="font-size:12px;color:var(--text-muted);min-width:32px;">${pct}%</span>
          </div>
        </td>
        <td class="font-medium">${chiPhi > 0 ? formatCurrency(chiPhi) : '—'}</td>
      </tr>
    `;
  });

  tbody.innerHTML = rows.join('');
}

// ============================================
// RENDER BIỂU ĐỒ DOANH THU THEO NGÀY
// ============================================
function renderChartDoanhThu(phieuList) {
  const canvas = document.getElementById('chartDoanhThuBaoCao');
  if (!canvas) return;

  // Nhóm theo ngày trong tháng
  const groupByDay = {};
  phieuList.filter(p => p.trangThai === 'HOAN_THANH').forEach(p => {
    if (!p.ngayTao) return;
    const date = p.ngayTao.toDate ? p.ngayTao.toDate() : new Date(p.ngayTao);
    const key = date.toLocaleDateString('vi-VN');
    if (!groupByDay[key]) groupByDay[key] = 0;
    groupByDay[key] += (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0);
  });

  const labels = Object.keys(groupByDay).slice(-30); // Tối đa 30 ngày
  const data = labels.map(k => groupByDay[k]);

  if (chartDoanhThu) {
    chartDoanhThu.destroy();
    chartDoanhThu = null;
  }

  chartDoanhThu = new Chart(canvas, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Doanh thu',
        data,
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59,130,246,0.1)',
        borderWidth: 2,
        pointRadius: 4,
        pointBackgroundColor: '#3b82f6',
        fill: true,
        tension: 0.4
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
          grid: { color: 'rgba(255,255,255,0.05)' },
          ticks: { color: '#64748b', font: { size: 10 }, maxRotation: 45 }
        },
        y: {
          grid: { color: 'rgba(255,255,255,0.05)' },
          ticks: {
            color: '#64748b', font: { size: 10 },
            callback: (val) => val >= 1000000 ? (val/1000000).toFixed(1)+'M' : val >= 1000 ? (val/1000).toFixed(0)+'K' : val
          }
        }
      }
    }
  });
}

// ============================================
// RENDER BẢNG THỐNG KÊ THEO THỢ
// ============================================
function renderBangTho(phieuList) {
  const tbody = document.getElementById('tbodyBaoCaoTho');
  if (!tbody) return;

  const thoStats = allTho.map(tho => {
    const phieuCuaTho = phieuList.filter(p => p.thoId === tho.id);
    const hoanThanh = phieuCuaTho.filter(p => p.trangThai === 'HOAN_THANH').length;
    const doanhThu = phieuCuaTho
      .filter(p => p.trangThai === 'HOAN_THANH')
      .reduce((sum, p) => sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0), 0);
    const tiLe = phieuCuaTho.length > 0 ? Math.round(hoanThanh / phieuCuaTho.length * 100) : 0;

    return { tho, tongPhieu: phieuCuaTho.length, hoanThanh, doanhThu, tiLe };
  }).filter(s => s.tongPhieu > 0)
    .sort((a, b) => b.doanhThu - a.doanhThu);

  if (thoStats.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5"><div class="empty-state"><div class="empty-icon">👷</div><h4>Chưa có dữ liệu</h4></div></td></tr>`;
    return;
  }

  tbody.innerHTML = thoStats.map((s, index) => `
    <tr>
      <td>
        <div style="display:flex;align-items:center;gap:8px;">
          <span style="width:24px;height:24px;background:var(--bg-tertiary);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;">${index + 1}</span>
          ${escapeHtml(s.tho.hoTen)}
        </div>
      </td>
      <td class="font-medium">${s.tongPhieu}</td>
      <td style="color:var(--success);font-weight:600;">${s.hoanThanh}</td>
      <td>
        <div style="display:flex;align-items:center;gap:6px;">
          <div style="flex:1;height:5px;background:var(--bg-tertiary);border-radius:3px;">
            <div style="width:${s.tiLe}%;height:100%;background:var(--success);border-radius:3px;"></div>
          </div>
          <span class="text-xs text-muted">${s.tiLe}%</span>
        </div>
      </td>
      <td class="font-medium text-success">${formatCurrency(s.doanhThu)}</td>
    </tr>
  `).join('');
}

// ============================================
// XUẤT EXCEL (SHEETJS)
// ============================================
async function exportExcel() {
  // Kiểm tra thư viện XLSX
  if (typeof XLSX === 'undefined') {
    showToast('error', 'Lỗi', 'Thư viện xuất Excel chưa được tải. Kiểm tra kết nối internet.');
    return;
  }

  showLoading('Đang xuất Excel...');

  try {
    const phieuKy = getPhieuByPeriod();
    const ky = document.getElementById('baoCaoKyBaoCao')?.value || 'month';

    // Chuẩn bị dữ liệu
    const data = [
      ['MÃ PHIẾU', 'NGÀY TẠO', 'KHÁCH HÀNG', 'SĐT', 'THIẾT BỊ', 'MODEL', 'MÔ TẢ LỖI', 'TRẠNG THÁI', 'THỢ PHỤ TRÁCH', 'CÔNG SỬA (VNĐ)', 'LINH KIỆN (VNĐ)', 'TỔNG CHI PHÍ (VNĐ)', 'GHI CHÚ']
    ];

    const statusLabels = {
      'CHO_XU_LY': 'Chờ xử lý', 'DANG_SUA': 'Đang sửa',
      'CHO_PHAN_HOI': 'Chờ phản hồi', 'HOAN_THANH': 'Hoàn thành', 'HUY': 'Đã hủy'
    };

    phieuKy.forEach(p => {
      data.push([
        p.maPhieu || p.id.slice(0, 8),
        formatDate(p.ngayTao),
        p.tenKhachHang || '',
        p.sdtKhachHang || '',
        p.tenThietBi || '',
        p.modelThietBi || '',
        p.moTaLoi || '',
        statusLabels[p.trangThai] || p.trangThai,
        p.tenTho || 'Chưa phân công',
        p.chiPhiCong || 0,
        p.chiPhiLinhKien || 0,
        (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0),
        p.ghiChu || ''
      ]);
    });

    // Thêm dòng tổng
    const tongDoanhThu = phieuKy
      .filter(p => p.trangThai === 'HOAN_THANH')
      .reduce((sum, p) => sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0), 0);

    data.push([]);
    data.push(['TỔNG DOANH THU (PHIẾU HOÀN THÀNH)', '', '', '', '', '', '', '', '', '', '', tongDoanhThu, '']);

    // Tạo workbook
    const wb = XLSX.utils.book_new();
    const ws = XLSX.utils.aoa_to_sheet(data);

    // Set column widths
    ws['!cols'] = [
      { width: 16 }, { width: 12 }, { width: 20 }, { width: 14 },
      { width: 20 }, { width: 14 }, { width: 30 }, { width: 14 },
      { width: 18 }, { width: 16 }, { width: 16 }, { width: 18 }, { width: 20 }
    ];

    XLSX.utils.book_append_sheet(wb, ws, 'Phiếu sửa chữa');

    // Tên file
    const now = new Date();
    const fileName = `bao-cao-sua-chua-${now.getFullYear()}${String(now.getMonth()+1).padStart(2,'0')}.xlsx`;
    XLSX.writeFile(wb, fileName);

    showToast('success', 'Xuất thành công', `Đã tải file ${fileName}`);

  } catch (error) {
    console.error('Lỗi xuất Excel:', error);
    showToast('error', 'Lỗi', 'Không thể xuất Excel. Vui lòng thử lại.');
  } finally {
    hideLoading();
  }
}

// ============================================
// XUẤT PDF (JSPDF)
// ============================================
async function exportPDF() {
  // Kiểm tra thư viện jsPDF
  if (typeof window.jspdf === 'undefined' && typeof jsPDF === 'undefined') {
    showToast('error', 'Lỗi', 'Thư viện xuất PDF chưa được tải. Kiểm tra kết nối internet.');
    return;
  }

  showLoading('Đang tạo PDF...');

  try {
    const { jsPDF } = window.jspdf || { jsPDF };
    const doc = new jsPDF({ orientation: 'landscape', unit: 'mm', format: 'a4' });

    const phieuKy = getPhieuByPeriod();
    const now = new Date();

    // Tiêu đề
    doc.setFontSize(16);
    doc.setFont('helvetica', 'bold');
    doc.text('BAO CAO SUA CHUA THIET BI', doc.internal.pageSize.width / 2, 20, { align: 'center' });

    doc.setFontSize(11);
    doc.setFont('helvetica', 'normal');
    doc.text(`Ngay xuat: ${now.toLocaleDateString('vi-VN')}   Tong so phieu: ${phieuKy.length}`, doc.internal.pageSize.width / 2, 28, { align: 'center' });

    // Bảng dữ liệu (dùng autoTable nếu có, nếu không thì manual)
    const statusLabels = {
      'CHO_XU_LY': 'Cho xu ly', 'DANG_SUA': 'Dang sua',
      'CHO_PHAN_HOI': 'Cho phan hoi', 'HOAN_THANH': 'Hoan thanh', 'HUY': 'Da huy'
    };

    if (doc.autoTable) {
      doc.autoTable({
        startY: 35,
        head: [['Ma phieu', 'Ngay tao', 'Khach hang', 'Thiet bi', 'Trang thai', 'Tho phu trach', 'Tong chi phi']],
        body: phieuKy.map(p => [
          p.maPhieu || p.id.slice(0, 8),
          formatDate(p.ngayTao),
          p.tenKhachHang || '',
          p.tenThietBi || '',
          statusLabels[p.trangThai] || p.trangThai,
          p.tenTho || 'Chua phan cong',
          new Intl.NumberFormat('vi-VN').format((p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0)) + ' d'
        ]),
        styles: { fontSize: 8, cellPadding: 2 },
        headStyles: { fillColor: [59, 130, 246], textColor: [255, 255, 255], fontStyle: 'bold' },
        alternateRowStyles: { fillColor: [240, 245, 255] }
      });
    } else {
      // Fallback manual rendering nếu không có autoTable
      let y = 40;
      doc.setFontSize(8);
      phieuKy.forEach((p, i) => {
        if (y > 180) {
          doc.addPage();
          y = 20;
        }
        doc.text(`${i+1}. ${p.maPhieu || ''} | ${p.tenKhachHang || ''} | ${p.tenThietBi || ''} | ${statusLabels[p.trangThai] || ''}`, 10, y);
        y += 5;
      });
    }

    const fileName = `bao-cao-sua-chua-${now.getFullYear()}${String(now.getMonth()+1).padStart(2,'0')}.pdf`;
    doc.save(fileName);

    showToast('success', 'Xuất thành công', `Đã tải file ${fileName}`);

  } catch (error) {
    console.error('Lỗi xuất PDF:', error);
    showToast('error', 'Lỗi', 'Không thể xuất PDF. Vui lòng thử lại.');
  } finally {
    hideLoading();
  }
}
