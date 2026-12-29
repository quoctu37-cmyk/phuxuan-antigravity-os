// ============================================
// THIET-BI.JS - QUẢN LÝ THIẾT BỊ
// ============================================

import { db } from './firebase-config.js';
import {
  collection, query, orderBy, getDocs, doc,
  addDoc, updateDoc, deleteDoc, where,
  serverTimestamp, onSnapshot
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";
import {
  showToast, formatDate, formatCurrency, debounce,
  showModal, hideModal, escapeHtml
} from './utils.js';
import { canEdit, isAdmin } from './auth.js';

// ============================================
// BIẾN MODULE
// ============================================
let allThietBi = [];
let filteredThietBi = [];
let allPhieu = [];
let unsubscribe = null;
let editingId = null;

// Danh mục loại thiết bị
const LOAI_THIET_BI = [
  'Máy tính xách tay',
  'Máy tính để bàn',
  'Điện thoại',
  'Máy in',
  'Máy chiếu',
  'Máy scan',
  'Thiết bị mạng',
  'Tivi / Màn hình',
  'Điều hòa',
  'Tủ lạnh',
  'Máy giặt',
  'Thiết bị khác'
];

// ============================================
// KHỞI TẠO MODULE
// ============================================
export async function init() {
  renderLoaiOptions();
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
// RENDER OPTIONS LOẠI THIẾT BỊ
// ============================================
function renderLoaiOptions() {
  const selects = ['filterLoai', 'formLoaiThietBi'];
  selects.forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    const isFilter = id === 'filterLoai';
    el.innerHTML = (isFilter ? '<option value="">Tất cả loại</option>' : '<option value="">-- Chọn loại --</option>') +
      LOAI_THIET_BI.map(l => `<option value="${l}">${l}</option>`).join('');
  });
}

// ============================================
// REAL-TIME LISTENER
// ============================================
function startRealtimeListener() {
  if (unsubscribe) unsubscribe();

  const q = query(collection(db, 'thiet-bi'), orderBy('tenThietBi'));
  unsubscribe = onSnapshot(q, (snap) => {
    allThietBi = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    applyFilters();
  }, () => loadOnce());
}

async function loadOnce() {
  try {
    const q = query(collection(db, 'thiet-bi'), orderBy('tenThietBi'));
    const snap = await getDocs(q);
    allThietBi = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    applyFilters();
  } catch (error) {
    showToast('error', 'Lỗi', 'Không thể tải danh sách thiết bị.');
  }
}

// ============================================
// LOAD PHIẾU ĐỂ TÍNH THỐNG KÊ
// ============================================
async function loadPhieuForStats() {
  try {
    const snap = await getDocs(collection(db, 'phieu'));
    allPhieu = snap.docs.map(d => ({ id: d.id, ...d.data() }));
  } catch (error) {
    console.warn('Không thể load phiếu:', error);
  }
}

// ============================================
// GÁN SỰ KIỆN
// ============================================
function bindEvents() {
  document.getElementById('btnThemThietBi')?.addEventListener('click', () => openFormModal());
  document.getElementById('formThietBi')?.addEventListener('submit', handleFormSubmit);

  const debouncedFilter = debounce(applyFilters, 300);
  document.getElementById('filterLoai')?.addEventListener('change', applyFilters);
  document.getElementById('filterTrangThaiTB')?.addEventListener('change', applyFilters);
  document.getElementById('searchThietBi')?.addEventListener('input', debouncedFilter);

  // Đóng modal
  document.querySelectorAll('[data-close-modal]').forEach(btn => {
    btn.addEventListener('click', () => hideModal(btn.getAttribute('data-close-modal')));
  });

  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) hideModal(overlay.id);
    });
  });

  // Gán action cho bảng
  window.editThietBi = (id) => openFormModal(id);
  window.deleteThietBi = (id) => confirmDelete(id);
  window.viewLichSuThietBi = (id) => openLichSuModal(id);
}

// ============================================
// ÁP DỤNG BỘ LỌC
// ============================================
function applyFilters() {
  const filterLoai = document.getElementById('filterLoai')?.value || '';
  const filterTrangThai = document.getElementById('filterTrangThaiTB')?.value || '';
  const search = document.getElementById('searchThietBi')?.value?.toLowerCase() || '';

  filteredThietBi = allThietBi.filter(tb => {
    if (filterLoai && tb.loaiThietBi !== filterLoai) return false;
    if (filterTrangThai && tb.trangThai !== filterTrangThai) return false;
    if (search) {
      const fields = [tb.tenThietBi, tb.model, tb.serialNumber, tb.vitriLuuTru, tb.ghiChu]
        .map(s => (s || '').toLowerCase());
      if (!fields.some(f => f.includes(search))) return false;
    }
    return true;
  });

  renderTable();
}

// ============================================
// RENDER BẢNG THIẾT BỊ
// ============================================
function renderTable() {
  const tbody = document.getElementById('tbodyThietBi');
  const countEl = document.getElementById('thietBiCount');

  if (countEl) countEl.textContent = filteredThietBi.length;
  if (!tbody) return;

  if (filteredThietBi.length === 0) {
    tbody.innerHTML = `
      <tr><td colspan="8">
        <div class="empty-state">
          <div class="empty-icon">🖥️</div>
          <h4>Chưa có thiết bị nào</h4>
          <p>Thêm thiết bị để quản lý lịch sử sửa chữa</p>
        </div>
      </td></tr>
    `;
    return;
  }

  tbody.innerHTML = filteredThietBi.map(tb => {
    // Đếm số lần sửa chữa
    const soLanSua = allPhieu.filter(p => p.thietBiId === tb.id).length;
    const dangSua = allPhieu.find(p =>
      p.thietBiId === tb.id &&
      (p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA')
    );

    const trangThaiClass = {
      'HOAT_DONG': 'done',
      'DANG_SUA': 'processing',
      'HU_HONG': 'cancel',
      'DA_THANH_LY': 'cancel'
    }[tb.trangThai] || 'wait';

    const trangThaiLabel = {
      'HOAT_DONG': 'Hoạt động',
      'DANG_SUA': 'Đang sửa',
      'HU_HONG': 'Hư hỏng',
      'DA_THANH_LY': 'Đã thanh lý'
    }[tb.trangThai] || tb.trangThai;

    return `
      <tr>
        <td>
          <div class="font-medium">${escapeHtml(tb.tenThietBi)}</div>
          <div class="td-muted">${escapeHtml(tb.loaiThietBi || '')}</div>
        </td>
        <td>
          <div>${escapeHtml(tb.model || '—')}</div>
          <div class="td-muted">${escapeHtml(tb.serialNumber || '')}</div>
        </td>
        <td>${escapeHtml(tb.vitriLuuTru || '—')}</td>
        <td><span class="badge-status ${trangThaiClass}">${trangThaiLabel}</span></td>
        <td>
          <div class="font-medium">${soLanSua}</div>
          ${dangSua ? '<div class="td-muted text-warning">⚠️ Đang sửa</div>' : ''}
        </td>
        <td>${formatDate(tb.lastRepairDate) || '—'}</td>
        <td>${formatDate(tb.ngayBaoDuongTiepTheo) || '—'}</td>
        <td>
          <div style="display:flex; gap:6px;">
            <button class="btn btn-sm btn-secondary btn-icon" title="Lịch sử" onclick="viewLichSuThietBi('${tb.id}')">📜</button>
            ${canEdit() ? `<button class="btn btn-sm btn-secondary btn-icon" title="Chỉnh sửa" onclick="editThietBi('${tb.id}')">✏️</button>` : ''}
            ${isAdmin() ? `<button class="btn btn-sm btn-danger btn-icon" title="Xóa" onclick="deleteThietBi('${tb.id}')">🗑️</button>` : ''}
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

// ============================================
// MỞ MODAL FORM THÊM/SỬA
// ============================================
async function openFormModal(id = null) {
  editingId = id;

  const modalTitle = document.getElementById('modalThietBiTitle');
  const form = document.getElementById('formThietBi');
  if (!form) return;

  form.reset();

  if (id) {
    if (modalTitle) modalTitle.textContent = 'Chỉnh sửa thiết bị';
    const tb = allThietBi.find(t => t.id === id);
    if (!tb) return;

    const fields = {
      'formTenThietBi': tb.tenThietBi,
      'formLoaiThietBi': tb.loaiThietBi,
      'formModelTB': tb.model,
      'formSerialNumber': tb.serialNumber,
      'formVitriLuuTru': tb.vitriLuuTru,
      'formTrangThaiTB': tb.trangThai,
      'formGhiChuTB': tb.ghiChu,
      'formNgayMua': formatDateInput(tb.ngayMua),
      'formBaoDuongTiepTheo': formatDateInput(tb.ngayBaoDuongTiepTheo)
    };

    Object.entries(fields).forEach(([elId, value]) => {
      const el = document.getElementById(elId);
      if (el && value !== undefined && value !== null) el.value = value;
    });
  } else {
    if (modalTitle) modalTitle.textContent = 'Thêm thiết bị mới';
  }

  showModal('modalThietBi');
}

// ============================================
// HANDLE FORM SUBMIT
// ============================================
async function handleFormSubmit(e) {
  e.preventDefault();

  const btn = document.getElementById('btnSubmitThietBi');
  if (btn) { btn.disabled = true; btn.textContent = 'Đang lưu...'; }

  try {
    const getValue = (id) => document.getElementById(id)?.value?.trim() || '';
    const getDate = (id) => {
      const val = getValue(id);
      return val ? { seconds: new Date(val).getTime() / 1000 } : null;
    };

    const data = {
      tenThietBi: getValue('formTenThietBi'),
      loaiThietBi: getValue('formLoaiThietBi'),
      model: getValue('formModelTB'),
      serialNumber: getValue('formSerialNumber'),
      vitriLuuTru: getValue('formVitriLuuTru'),
      trangThai: getValue('formTrangThaiTB') || 'HOAT_DONG',
      ghiChu: getValue('formGhiChuTB'),
      ngayMua: getValue('formNgayMua') ? serverTimestamp() : null,
      ngayBaoDuongTiepTheo: getValue('formBaoDuongTiepTheo') ? serverTimestamp() : null,
      updatedAt: serverTimestamp()
    };

    // Lấy đúng timestamp từ input date
    const ngayMuaVal = document.getElementById('formNgayMua')?.value;
    if (ngayMuaVal) {
      const { Timestamp } = await import("https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js");
      data.ngayMua = Timestamp.fromDate(new Date(ngayMuaVal));
    }

    const ngayBDVal = document.getElementById('formBaoDuongTiepTheo')?.value;
    if (ngayBDVal) {
      const { Timestamp } = await import("https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js");
      data.ngayBaoDuongTiepTheo = Timestamp.fromDate(new Date(ngayBDVal));
    }

    if (!data.tenThietBi) {
      showToast('error', 'Lỗi', 'Vui lòng nhập tên thiết bị.');
      return;
    }

    if (editingId) {
      await updateDoc(doc(db, 'thiet-bi', editingId), data);
      showToast('success', 'Thành công', 'Đã cập nhật thiết bị.');
    } else {
      await addDoc(collection(db, 'thiet-bi'), { ...data, createdAt: serverTimestamp() });
      showToast('success', 'Thành công', 'Đã thêm thiết bị mới.');
    }

    hideModal('modalThietBi');

  } catch (error) {
    console.error('Lỗi lưu thiết bị:', error);
    showToast('error', 'Lỗi', 'Không thể lưu. Vui lòng thử lại.');
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = 'Lưu'; }
  }
}

// ============================================
// XEM LỊCH SỬ THIẾT BỊ
// ============================================
async function openLichSuModal(id) {
  const tb = allThietBi.find(t => t.id === id);
  if (!tb) return;

  // Lấy tất cả phiếu liên quan
  const phieuLienQuan = allPhieu
    .filter(p => p.thietBiId === id)
    .sort((a, b) => {
      const da = a.ngayTao?.toDate ? a.ngayTao.toDate() : new Date(0);
      const db2 = b.ngayTao?.toDate ? b.ngayTao.toDate() : new Date(0);
      return db2 - da;
    });

  const tongChiPhi = phieuLienQuan.reduce((sum, p) =>
    sum + (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0), 0
  );

  const title = document.getElementById('modalLichSuTitle');
  const body = document.getElementById('lichSuBody');

  if (title) title.textContent = `Lịch sử: ${tb.tenThietBi}`;

  if (body) {
    body.innerHTML = `
      <div style="display:flex; gap:16px; margin-bottom:20px; flex-wrap:wrap;">
        <div style="background:var(--bg-tertiary);padding:12px 16px;border-radius:8px;flex:1;min-width:120px;">
          <div class="td-muted text-sm">Số lần sửa</div>
          <div style="font-size:20px;font-weight:700;color:var(--accent-primary);">${phieuLienQuan.length}</div>
        </div>
        <div style="background:var(--bg-tertiary);padding:12px 16px;border-radius:8px;flex:1;min-width:120px;">
          <div class="td-muted text-sm">Tổng chi phí</div>
          <div style="font-size:18px;font-weight:700;color:var(--success);">${formatCurrency(tongChiPhi)}</div>
        </div>
        <div style="background:var(--bg-tertiary);padding:12px 16px;border-radius:8px;flex:1;min-width:120px;">
          <div class="td-muted text-sm">Lần cuối sửa</div>
          <div style="font-size:14px;font-weight:600;">${formatDate(tb.lastRepairDate) || 'Chưa có'}</div>
        </div>
      </div>

      ${phieuLienQuan.length === 0 ?
        '<div class="empty-state"><div class="empty-icon">📋</div><h4>Chưa có lịch sử sửa chữa</h4></div>' :
        `<div class="timeline">
          ${phieuLienQuan.map(p => `
            <div class="timeline-item">
              <div class="timeline-dot">${p.trangThai === 'HOAN_THANH' ? '✅' : '🔧'}</div>
              <div class="timeline-content">
                <div class="timeline-date">${formatDate(p.ngayTao)}</div>
                <div class="timeline-title">${escapeHtml(p.maPhieu || p.id.slice(0,8))} — ${escapeHtml(p.moTaLoi || '')}</div>
                <div class="timeline-desc">
                  Thợ: ${escapeHtml(p.tenTho || 'Chưa phân công')} •
                  Chi phí: ${formatCurrency((p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0))} •
                  ${renderStatusBadge(p.trangThai)}
                </div>
              </div>
            </div>
          `).join('')}
        </div>`
      }
    `;
  }

  showModal('modalLichSuThietBi');
}

// ============================================
// XÁC NHẬN XÓA THIẾT BỊ
// ============================================
async function confirmDelete(id) {
  const tb = allThietBi.find(t => t.id === id);
  const confirmed = confirm(`Bạn có chắc muốn xóa thiết bị "${tb?.tenThietBi}"?`);
  if (!confirmed) return;

  try {
    await deleteDoc(doc(db, 'thiet-bi', id));
    showToast('success', 'Đã xóa', 'Thiết bị đã được xóa.');
  } catch (error) {
    showToast('error', 'Lỗi', 'Không thể xóa thiết bị.');
  }
}

// ============================================
// KIỂM TRA QUYỀN
// ============================================
function updateUIByPermission() {
  const btnThem = document.getElementById('btnThemThietBi');
  if (btnThem && !canEdit()) btnThem.style.display = 'none';
}

// Helper
function formatDateInput(timestamp) {
  if (!timestamp) return '';
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp);
  return date.toISOString().split('T')[0];
}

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
