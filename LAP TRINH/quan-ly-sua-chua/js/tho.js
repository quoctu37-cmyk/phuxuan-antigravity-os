// ============================================
// THO.JS - QUẢN LÝ THỢ / NHÂN VIÊN
// ============================================

import { db } from './firebase-config.js';
import {
  collection, query, orderBy, getDocs, doc,
  addDoc, updateDoc, deleteDoc, where,
  serverTimestamp, onSnapshot
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";
import {
  showToast, formatDate, formatCurrency,
  showModal, hideModal, escapeHtml, debounce
} from './utils.js';
import { isAdmin } from './auth.js';

// ============================================
// BIẾN MODULE
// ============================================
let allTho = [];
let filteredTho = [];
let allPhieu = [];
let editingId = null;
let unsubscribe = null;

// ============================================
// KHỞI TẠO MODULE
// ============================================
export async function init() {
  bindEvents();
  startRealtimeListener();
  await loadPhieuForStats();
  updateUIByPermission();
}

export async function refresh() {
  await loadPhieuForStats();
  applyFilters();
}

// ============================================
// REAL-TIME LISTENER
// ============================================
function startRealtimeListener() {
  if (unsubscribe) unsubscribe();

  const q = query(collection(db, 'tho'), orderBy('hoTen'));
  unsubscribe = onSnapshot(q, (snap) => {
    allTho = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    applyFilters();
  }, () => loadOnce());
}

async function loadOnce() {
  try {
    const snap = await getDocs(query(collection(db, 'tho'), orderBy('hoTen')));
    allTho = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    applyFilters();
  } catch (e) {
    showToast('error', 'Lỗi', 'Không thể tải danh sách thợ.');
  }
}

// ============================================
// LOAD PHIẾU ĐỂ TÍNH THỐNG KÊ
// ============================================
async function loadPhieuForStats() {
  try {
    const snap = await getDocs(collection(db, 'phieu'));
    allPhieu = snap.docs.map(d => ({ id: d.id, ...d.data() }));
  } catch (e) {
    console.warn('Lỗi load phiếu cho stats:', e);
  }
}

// ============================================
// GÁN SỰ KIỆN
// ============================================
function bindEvents() {
  document.getElementById('btnThemTho')?.addEventListener('click', () => openFormModal());
  document.getElementById('formTho')?.addEventListener('submit', handleFormSubmit);

  const debouncedFilter = debounce(applyFilters, 300);
  document.getElementById('filterTrangThaiTho')?.addEventListener('change', applyFilters);
  document.getElementById('searchTho')?.addEventListener('input', debouncedFilter);

  document.querySelectorAll('[data-close-modal]').forEach(btn => {
    btn.addEventListener('click', () => hideModal(btn.getAttribute('data-close-modal')));
  });

  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) hideModal(overlay.id);
    });
  });

  // Gán action cho bảng
  window.editTho = (id) => openFormModal(id);
  window.deleteTho = (id) => confirmDelete(id);
  window.viewPhieuCuaTho = (id) => openPhieuModal(id);
}

// ============================================
// ÁP DỤNG BỘ LỌC
// ============================================
function applyFilters() {
  const filterTrangThai = document.getElementById('filterTrangThaiTho')?.value || '';
  const search = document.getElementById('searchTho')?.value?.toLowerCase() || '';

  filteredTho = allTho.filter(t => {
    if (filterTrangThai && t.trangThai !== filterTrangThai) return false;
    if (search) {
      const fields = [t.hoTen, t.soDienThoai, t.email, t.chuyenMon]
        .map(s => (s || '').toLowerCase());
      if (!fields.some(f => f.includes(search))) return false;
    }
    return true;
  });

  renderTable();
}

// ============================================
// RENDER BẢNG THỢ
// ============================================
function renderTable() {
  const tbody = document.getElementById('tbodyTho');
  const countEl = document.getElementById('thoCount');

  if (countEl) countEl.textContent = filteredTho.length;
  if (!tbody) return;

  if (filteredTho.length === 0) {
    tbody.innerHTML = `
      <tr><td colspan="7">
        <div class="empty-state">
          <div class="empty-icon">👷</div>
          <h4>Chưa có thợ nào</h4>
          <p>Thêm thợ để phân công công việc</p>
        </div>
      </td></tr>
    `;
    return;
  }

  tbody.innerHTML = filteredTho.map(tho => {
    // Tính số phiếu đang xử lý
    const phieuDangXuLy = allPhieu.filter(p =>
      p.thoId === tho.id &&
      (p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA')
    ).length;

    // Tổng số phiếu đã hoàn thành
    const phieuHoanThanh = allPhieu.filter(p =>
      p.thoId === tho.id && p.trangThai === 'HOAN_THANH'
    ).length;

    // Tổng doanh thu
    const doanhThu = allPhieu
      .filter(p => p.thoId === tho.id && p.trangThai === 'HOAN_THANH')
      .reduce((sum, p) => sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0), 0);

    const trangThaiLabel = tho.trangThai === 'DANG_LUAN' ? 'Đang luân chuyển' :
      tho.trangThai === 'NGHI_PHEP' ? 'Nghỉ phép' : 'Đang làm việc';
    const trangThaiClass = tho.trangThai === 'NGHI_PHEP' ? 'cancel' :
      tho.trangThai === 'DANG_LUAN' ? 'waiting-part' : 'done';

    return `
      <tr>
        <td>
          <div style="display:flex; align-items:center; gap:10px;">
            <div style="width:36px;height:36px;border-radius:50%;background:linear-gradient(135deg,#3b82f6,#8b5cf6);display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700;flex-shrink:0;">
              ${(tho.hoTen || 'T')[0].toUpperCase()}
            </div>
            <div>
              <div class="font-medium">${escapeHtml(tho.hoTen)}</div>
              <div class="td-muted">${escapeHtml(tho.chuyenMon || 'Đa năng')}</div>
            </div>
          </div>
        </td>
        <td>
          <div>${escapeHtml(tho.soDienThoai || '—')}</div>
          <div class="td-muted">${escapeHtml(tho.email || '')}</div>
        </td>
        <td><span class="badge-status ${trangThaiClass}">${trangThaiLabel}</span></td>
        <td>
          <span style="font-size:18px;font-weight:700;color:${phieuDangXuLy > 0 ? 'var(--warning)' : 'var(--text-muted)'}">
            ${phieuDangXuLy}
          </span>
          ${phieuDangXuLy > 0 ? '<span class="td-muted"> phiếu</span>' : ''}
        </td>
        <td>
          <span style="font-size:16px;font-weight:600;color:var(--success)">${phieuHoanThanh}</span>
        </td>
        <td class="font-medium">${doanhThu > 0 ? formatCurrency(doanhThu) : '—'}</td>
        <td>
          <div style="display:flex; gap:6px;">
            <button class="btn btn-sm btn-secondary btn-icon" title="Xem phiếu" onclick="viewPhieuCuaTho('${tho.id}')">📋</button>
            ${isAdmin() ? `
              <button class="btn btn-sm btn-secondary btn-icon" title="Chỉnh sửa" onclick="editTho('${tho.id}')">✏️</button>
              <button class="btn btn-sm btn-danger btn-icon" title="Xóa" onclick="deleteTho('${tho.id}')">🗑️</button>
            ` : ''}
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

// ============================================
// MỞ MODAL FORM THÊM/SỬA THỢ
// ============================================
async function openFormModal(id = null) {
  editingId = id;

  const modalTitle = document.getElementById('modalThoTitle');
  const form = document.getElementById('formTho');
  if (!form) return;

  form.reset();

  if (id) {
    if (modalTitle) modalTitle.textContent = 'Chỉnh sửa thông tin thợ';
    const tho = allTho.find(t => t.id === id);
    if (!tho) return;

    const fields = {
      'formHoTen': tho.hoTen,
      'formSoDienThoai': tho.soDienThoai,
      'formEmailTho': tho.email,
      'formChuyenMon': tho.chuyenMon,
      'formTrangThaiTho': tho.trangThai,
      'formLuongCoBan': tho.luongCoBan,
      'formGhiChuTho': tho.ghiChu
    };

    Object.entries(fields).forEach(([elId, value]) => {
      const el = document.getElementById(elId);
      if (el && value !== undefined && value !== null) el.value = value;
    });
  } else {
    if (modalTitle) modalTitle.textContent = 'Thêm thợ / nhân viên mới';
  }

  showModal('modalTho');
}

// ============================================
// HANDLE FORM SUBMIT
// ============================================
async function handleFormSubmit(e) {
  e.preventDefault();

  const btn = document.getElementById('btnSubmitTho');
  if (btn) { btn.disabled = true; btn.textContent = 'Đang lưu...'; }

  try {
    const getValue = (id) => document.getElementById(id)?.value?.trim() || '';
    const getNumber = (id) => parseFloat(document.getElementById(id)?.value) || 0;

    const data = {
      hoTen: getValue('formHoTen'),
      soDienThoai: getValue('formSoDienThoai'),
      email: getValue('formEmailTho'),
      chuyenMon: getValue('formChuyenMon'),
      trangThai: getValue('formTrangThaiTho') || 'DANG_LAM',
      luongCoBan: getNumber('formLuongCoBan'),
      ghiChu: getValue('formGhiChuTho'),
      updatedAt: serverTimestamp()
    };

    if (!data.hoTen) {
      showToast('error', 'Lỗi', 'Vui lòng nhập họ tên thợ.');
      return;
    }

    if (editingId) {
      await updateDoc(doc(db, 'tho', editingId), data);
      showToast('success', 'Thành công', 'Đã cập nhật thông tin thợ.');
    } else {
      await addDoc(collection(db, 'tho'), { ...data, createdAt: serverTimestamp() });
      showToast('success', 'Thành công', 'Đã thêm thợ mới.');
    }

    hideModal('modalTho');

  } catch (error) {
    console.error('Lỗi lưu thợ:', error);
    showToast('error', 'Lỗi', 'Không thể lưu. Vui lòng thử lại.');
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = 'Lưu'; }
  }
}

// ============================================
// XEM PHIẾU CỦA THỢ
// ============================================
async function openPhieuModal(thoId) {
  const tho = allTho.find(t => t.id === thoId);
  if (!tho) return;

  const phieuCuaTho = allPhieu
    .filter(p => p.thoId === thoId)
    .sort((a, b) => {
      const da = a.ngayTao?.toDate ? a.ngayTao.toDate() : new Date(0);
      const db2 = b.ngayTao?.toDate ? b.ngayTao.toDate() : new Date(0);
      return db2 - da;
    });

  const title = document.getElementById('modalPhieuThoTitle');
  const body = document.getElementById('phieuThoBody');

  if (title) title.textContent = `Phiếu của ${tho.hoTen}`;

  if (body) {
    const dangXuLy = phieuCuaTho.filter(p => p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA').length;
    const hoanThanh = phieuCuaTho.filter(p => p.trangThai === 'HOAN_THANH').length;
    const doanhThu = phieuCuaTho
      .filter(p => p.trangThai === 'HOAN_THANH')
      .reduce((sum, p) => sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0), 0);

    body.innerHTML = `
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:20px;">
        <div style="background:var(--bg-tertiary);padding:12px 16px;border-radius:8px;text-align:center;">
          <div class="td-muted text-sm">Tổng phiếu</div>
          <div style="font-size:22px;font-weight:700;color:var(--accent-primary);">${phieuCuaTho.length}</div>
        </div>
        <div style="background:var(--bg-tertiary);padding:12px 16px;border-radius:8px;text-align:center;">
          <div class="td-muted text-sm">Đang xử lý</div>
          <div style="font-size:22px;font-weight:700;color:var(--warning);">${dangXuLy}</div>
        </div>
        <div style="background:var(--bg-tertiary);padding:12px 16px;border-radius:8px;text-align:center;">
          <div class="td-muted text-sm">Hoàn thành</div>
          <div style="font-size:22px;font-weight:700;color:var(--success);">${hoanThanh}</div>
        </div>
      </div>

      ${phieuCuaTho.length === 0 ?
        '<div class="empty-state"><div class="empty-icon">📋</div><h4>Chưa có phiếu nào</h4></div>' :
        `<div class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Mã phiếu</th>
                <th>Khách hàng</th>
                <th>Thiết bị</th>
                <th>Trạng thái</th>
                <th>Ngày tạo</th>
                <th>Chi phí</th>
              </tr>
            </thead>
            <tbody>
              ${phieuCuaTho.map(p => `
                <tr>
                  <td class="text-accent font-medium">${escapeHtml(p.maPhieu || p.id.slice(0,8))}</td>
                  <td>${escapeHtml(p.tenKhachHang || '—')}</td>
                  <td>${escapeHtml(p.tenThietBi || '—')}</td>
                  <td>${renderStatusBadge(p.trangThai)}</td>
                  <td>${formatDate(p.ngayTao)}</td>
                  <td>${formatCurrency((p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0))}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
        <div style="text-align:right;margin-top:12px;font-size:15px;font-weight:700;color:var(--success);">
          Tổng doanh thu: ${formatCurrency(doanhThu)}
        </div>`
      }
    `;
  }

  showModal('modalPhieuTho');
}

// ============================================
// XÁC NHẬN XÓA
// ============================================
async function confirmDelete(id) {
  const tho = allTho.find(t => t.id === id);
  const phieuDangXuLy = allPhieu.filter(p =>
    p.thoId === id && (p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA')
  ).length;

  if (phieuDangXuLy > 0) {
    showToast('warning', 'Không thể xóa', `Thợ này đang có ${phieuDangXuLy} phiếu chưa xử lý xong.`);
    return;
  }

  const confirmed = confirm(`Bạn có chắc muốn xóa thợ "${tho?.hoTen}"?`);
  if (!confirmed) return;

  try {
    await deleteDoc(doc(db, 'tho', id));
    showToast('success', 'Đã xóa', 'Đã xóa thông tin thợ.');
  } catch (error) {
    showToast('error', 'Lỗi', 'Không thể xóa. Vui lòng thử lại.');
  }
}

// ============================================
// KIỂM TRA QUYỀN
// ============================================
function updateUIByPermission() {
  const btnThem = document.getElementById('btnThemTho');
  if (btnThem && !isAdmin()) btnThem.style.display = 'none';
}

// Helper
function renderStatusBadge(status) {
  const config = {
    'CHO_XU_LY': { label: 'Chờ xử lý', class: 'wait' },
    'DANG_SUA': { label: 'Đang sửa', class: 'processing' },
    'CHO_PHAN_HOI': { label: 'Chờ phản hồi', class: 'waiting-part' },
    'HOAN_THANH': { label: 'Hoàn thành', class: 'done' },
    'HUY': { label: 'Đã hủy', class: 'cancel' }
  }[status] || { label: status, class: 'cancel' };
  return `<span class="badge-status ${config.class}">${config.label}</span>`;
}
