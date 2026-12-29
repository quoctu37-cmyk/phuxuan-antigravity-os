// ============================================
// PHIEU.JS - QUẢN LÝ PHIẾU SỬA CHỮA
// ============================================

import { db } from './firebase-config.js';
import {
  collection, query, orderBy, getDocs, doc,
  addDoc, updateDoc, deleteDoc, getDoc,
  where, serverTimestamp, Timestamp, onSnapshot
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";
import {
  showToast, formatDate, formatDateTime, formatCurrency,
  renderStatusBadge, STATUS_CONFIG, generatePhieuId,
  showModal, hideModal, debounce, createPagination,
  sortArray, printPhieu, daysSince, escapeHtml
} from './utils.js';
import { canEdit, isAdmin } from './auth.js';

// ============================================
// BIẾN MODULE
// ============================================
let allPhieu = [];
let filteredPhieu = [];
let thoList = [];
let thietBiList = [];
let currentPage = 1;
const PAGE_SIZE = 15;
let editingId = null;
let unsubscribe = null;

// ============================================
// KHỞI TẠO MODULE
// ============================================
export async function init() {
  // Load danh sách thợ và thiết bị để điền vào dropdown
  await Promise.all([loadThoList(), loadThietBiList()]);

  // Render bộ lọc
  renderFilterOptions();

  // Gán sự kiện
  bindEvents();

  // Load dữ liệu real-time
  startRealtimeListener();

  // Kiểm tra quyền
  updateUIByPermission();
}

export async function refresh() {
  // Real-time đã tự cập nhật, chỉ cần re-render
  applyFilters();
}

// ============================================
// REAL-TIME LISTENER
// ============================================
function startRealtimeListener() {
  if (unsubscribe) unsubscribe(); // Hủy listener cũ

  const q = query(collection(db, 'phieu'), orderBy('ngayTao', 'desc'));

  unsubscribe = onSnapshot(q, (snap) => {
    allPhieu = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    applyFilters();
    updateBadgeCount();
  }, (error) => {
    console.error('Lỗi real-time:', error);
    // Fallback: load 1 lần
    loadPhieuOnce();
  });
}

// ============================================
// LOAD PHIẾU 1 LẦN (FALLBACK)
// ============================================
async function loadPhieuOnce() {
  try {
    const q = query(collection(db, 'phieu'), orderBy('ngayTao', 'desc'));
    const snap = await getDocs(q);
    allPhieu = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    applyFilters();
  } catch (error) {
    console.error('Lỗi load phiếu:', error);
    showToast('error', 'Lỗi', 'Không thể tải danh sách phiếu.');
  }
}

// ============================================
// LOAD DANH SÁCH THỢ
// ============================================
async function loadThoList() {
  try {
    const snap = await getDocs(collection(db, 'tho'));
    thoList = snap.docs.map(d => ({ id: d.id, ...d.data() }));
  } catch (error) {
    console.error('Lỗi load thợ:', error);
  }
}

// ============================================
// LOAD DANH SÁCH THIẾT BỊ
// ============================================
async function loadThietBiList() {
  try {
    const snap = await getDocs(collection(db, 'thiet-bi'));
    thietBiList = snap.docs.map(d => ({ id: d.id, ...d.data() }));
  } catch (error) {
    console.error('Lỗi load thiết bị:', error);
  }
}

// ============================================
// RENDER OPTIONS CHO DROPDOWN LỌC
// ============================================
function renderFilterOptions() {
  // Dropdown lọc theo thợ
  const filterTho = document.getElementById('filterTho');
  if (filterTho) {
    filterTho.innerHTML = `<option value="">Tất cả thợ</option>` +
      thoList.map(t => `<option value="${t.id}">${escapeHtml(t.hoTen)}</option>`).join('');
  }

  // Dropdown chọn thợ trong form
  const formTho = document.getElementById('formThoId');
  if (formTho) {
    formTho.innerHTML = `<option value="">-- Chưa phân công --</option>` +
      thoList.map(t => `<option value="${t.id}">${escapeHtml(t.hoTen)}</option>`).join('');
  }

  // Dropdown chọn thiết bị trong form
  const formThietBi = document.getElementById('formThietBiId');
  if (formThietBi) {
    formThietBi.innerHTML = `<option value="">-- Chọn thiết bị --</option>` +
      thietBiList.map(tb => `<option value="${tb.id}">${escapeHtml(tb.tenThietBi)} (${tb.model || ''})</option>`).join('');
  }
}

// ============================================
// GÁN SỰ KIỆN
// ============================================
function bindEvents() {
  // Nút thêm phiếu
  document.getElementById('btnThemPhieu')?.addEventListener('click', () => {
    openFormModal();
  });

  // Form submit
  document.getElementById('formPhieu')?.addEventListener('submit', handleFormSubmit);

  // Bộ lọc
  const debouncedFilter = debounce(applyFilters, 300);

  document.getElementById('filterTrangThai')?.addEventListener('change', applyFilters);
  document.getElementById('filterTho')?.addEventListener('change', applyFilters);
  document.getElementById('filterTuNgay')?.addEventListener('change', applyFilters);
  document.getElementById('filterDenNgay')?.addEventListener('change', applyFilters);
  document.getElementById('searchPhieu')?.addEventListener('input', debouncedFilter);

  // Nút xóa filter
  document.getElementById('btnXoaFilter')?.addEventListener('click', clearFilters);

  // Auto-fill thông tin thiết bị khi chọn
  document.getElementById('formThietBiId')?.addEventListener('change', (e) => {
    const tbId = e.target.value;
    const tb = thietBiList.find(t => t.id === tbId);
    if (tb) {
      document.getElementById('formTenThietBi').value = tb.tenThietBi || '';
      document.getElementById('formModelThietBi').value = tb.model || '';
    }
  });

  // Lắng nghe tìm kiếm toàn cục từ app.js
  document.addEventListener('globalSearch', (e) => {
    const searchEl = document.getElementById('searchPhieu');
    if (searchEl) searchEl.value = e.detail.query;
    applyFilters();
  });

  // Đóng modal
  document.querySelectorAll('[data-close-modal]').forEach(btn => {
    btn.addEventListener('click', () => {
      const modalId = btn.getAttribute('data-close-modal');
      hideModal(modalId);
    });
  });

  // Click overlay để đóng modal
  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) hideModal(overlay.id);
    });
  });
}

// ============================================
// ÁP DỤNG BỘ LỌC
// ============================================
function applyFilters() {
  const filterTrangThai = document.getElementById('filterTrangThai')?.value || '';
  const filterTho = document.getElementById('filterTho')?.value || '';
  const filterTuNgay = document.getElementById('filterTuNgay')?.value || '';
  const filterDenNgay = document.getElementById('filterDenNgay')?.value || '';
  const search = document.getElementById('searchPhieu')?.value?.toLowerCase() || '';

  filteredPhieu = allPhieu.filter(p => {
    // Lọc trạng thái
    if (filterTrangThai && p.trangThai !== filterTrangThai) return false;

    // Lọc thợ
    if (filterTho && p.thoId !== filterTho) return false;

    // Lọc ngày
    if (filterTuNgay && p.ngayTao) {
      const ngayTao = p.ngayTao.toDate ? p.ngayTao.toDate() : new Date(p.ngayTao);
      if (ngayTao < new Date(filterTuNgay)) return false;
    }

    if (filterDenNgay && p.ngayTao) {
      const ngayTao = p.ngayTao.toDate ? p.ngayTao.toDate() : new Date(p.ngayTao);
      const denNgay = new Date(filterDenNgay);
      denNgay.setHours(23, 59, 59);
      if (ngayTao > denNgay) return false;
    }

    // Tìm kiếm text
    if (search) {
      const searchFields = [
        p.maPhieu, p.tenKhachHang, p.sdtKhachHang,
        p.tenThietBi, p.modelThietBi, p.tenTho, p.moTaLoi
      ].map(s => (s || '').toLowerCase());

      if (!searchFields.some(f => f.includes(search))) return false;
    }

    return true;
  });

  currentPage = 1;
  renderTable();
}

// ============================================
// XÓA BỘ LỌC
// ============================================
function clearFilters() {
  document.getElementById('filterTrangThai').value = '';
  document.getElementById('filterTho').value = '';
  document.getElementById('filterTuNgay').value = '';
  document.getElementById('filterDenNgay').value = '';
  document.getElementById('searchPhieu').value = '';
  applyFilters();
}

// ============================================
// RENDER BẢNG PHIẾU
// ============================================
function renderTable() {
  const tbody = document.getElementById('tbodyPhieu');
  const countEl = document.getElementById('phieuCount');

  if (countEl) countEl.textContent = filteredPhieu.length;

  if (!tbody) return;

  // Phân trang
  const start = (currentPage - 1) * PAGE_SIZE;
  const paginated = filteredPhieu.slice(start, start + PAGE_SIZE);

  if (paginated.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="8">
          <div class="empty-state">
            <div class="empty-icon">📋</div>
            <h4>Không tìm thấy phiếu nào</h4>
            <p>Thay đổi bộ lọc hoặc tạo phiếu mới</p>
          </div>
        </td>
      </tr>
    `;
  } else {
    tbody.innerHTML = paginated.map(p => renderPhieuRow(p)).join('');

    // Gán sự kiện cho các nút action
    bindTableActions();
  }

  // Cập nhật pagination
  const paginationEl = document.getElementById('phieuPagination');
  if (paginationEl) {
    createPagination(paginationEl, filteredPhieu.length, currentPage, PAGE_SIZE, (page) => {
      currentPage = page;
      renderTable();
    });
  }
}

// ============================================
// RENDER HÀNG PHIẾU
// ============================================
function renderPhieuRow(p) {
  const soNgay = daysSince(p.ngayTao);
  const isQuaHan = (p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA') && soNgay > 7;
  const tongChiPhi = (p.chiPhiCong || 0) + (p.chiPhiLinhKien || 0);

  return `
    <tr data-id="${p.id}" class="${isQuaHan ? 'row-qua-han' : ''}">
      <td>
        <span class="font-medium text-accent">${escapeHtml(p.maPhieu || p.id.slice(0, 8))}</span>
        ${isQuaHan ? '<br><span class="text-warning text-xs">⚠️ Quá hạn</span>' : ''}
      </td>
      <td>
        <div class="font-medium">${escapeHtml(p.tenKhachHang || '—')}</div>
        <div class="td-muted">${escapeHtml(p.sdtKhachHang || '')}</div>
      </td>
      <td>
        <div>${escapeHtml(p.tenThietBi || '—')}</div>
        <div class="td-muted">${escapeHtml(p.modelThietBi || '')}</div>
      </td>
      <td>${renderStatusBadge(p.trangThai)}</td>
      <td>${escapeHtml(p.tenTho || 'Chưa phân công')}</td>
      <td>
        <div>${formatDate(p.ngayTao)}</div>
        <div class="td-muted">${soNgay} ngày</div>
      </td>
      <td class="font-medium">${tongChiPhi > 0 ? formatCurrency(tongChiPhi) : '—'}</td>
      <td>
        <div style="display:flex; gap:6px; align-items:center;">
          <button class="btn btn-sm btn-secondary btn-icon" title="Xem chi tiết" onclick="viewPhieu('${p.id}')">👁️</button>
          ${canEdit() ? `
            <button class="btn btn-sm btn-secondary btn-icon" title="Chỉnh sửa" onclick="editPhieu('${p.id}')">✏️</button>
            <button class="btn btn-sm btn-secondary btn-icon" title="In phiếu" onclick="inPhieu('${p.id}')">🖨️</button>
          ` : ''}
          ${isAdmin() ? `
            <button class="btn btn-sm btn-danger btn-icon" title="Xóa" onclick="deletePhieu('${p.id}')">🗑️</button>
          ` : ''}
        </div>
      </td>
    </tr>
  `;
}

// ============================================
// GÁN SỰ KIỆN CHO BẢNG
// ============================================
function bindTableActions() {
  // Gán qua window để dùng inline onclick
  window.viewPhieu = (id) => openDetailModal(id);
  window.editPhieu = (id) => openFormModal(id);
  window.deletePhieu = (id) => confirmDelete(id);
  window.inPhieu = (id) => printPhieuById(id);
}

// ============================================
// MỞ MODAL FORM (THÊM/SỬA)
// ============================================
async function openFormModal(id = null) {
  editingId = id;

  const modalTitle = document.getElementById('modalPhieuTitle');
  const form = document.getElementById('formPhieu');

  if (!form) return;
  form.reset();

  if (id) {
    // Chế độ chỉnh sửa
    if (modalTitle) modalTitle.textContent = 'Chỉnh sửa phiếu sửa chữa';

    // Lấy dữ liệu phiếu
    const phieu = allPhieu.find(p => p.id === id);
    if (!phieu) return;

    // Điền vào form
    fillForm(phieu);
  } else {
    // Chế độ thêm mới
    if (modalTitle) modalTitle.textContent = 'Tạo phiếu sửa chữa mới';

    // Auto-generate mã phiếu
    const maPhieuEl = document.getElementById('formMaPhieu');
    if (maPhieuEl) maPhieuEl.value = generatePhieuId();

    // Set ngày tạo là hôm nay
    const ngayTaoEl = document.getElementById('formNgayTao');
    if (ngayTaoEl) ngayTaoEl.value = new Date().toISOString().split('T')[0];
  }

  // Refresh dropdown options
  renderFilterOptions();
  showModal('modalPhieu');
}

// ============================================
// ĐIỀN DỮ LIỆU VÀO FORM
// ============================================
function fillForm(phieu) {
  const fields = {
    'formMaPhieu': phieu.maPhieu,
    'formTenKhachHang': phieu.tenKhachHang,
    'formSdtKhachHang': phieu.sdtKhachHang,
    'formDiaChiKhachHang': phieu.diaChiKhachHang,
    'formTenThietBi': phieu.tenThietBi,
    'formModelThietBi': phieu.modelThietBi,
    'formMoTaLoi': phieu.moTaLoi,
    'formKetQuaXuLy': phieu.ketQuaXuLy,
    'formTrangThai': phieu.trangThai,
    'formChiPhiCong': phieu.chiPhiCong,
    'formChiPhiLinhKien': phieu.chiPhiLinhKien,
    'formGhiChu': phieu.ghiChu
  };

  Object.entries(fields).forEach(([id, value]) => {
    const el = document.getElementById(id);
    if (el && value !== undefined && value !== null) el.value = value;
  });

  // Xử lý ngày
  if (phieu.ngayTao) {
    const el = document.getElementById('formNgayTao');
    if (el) el.value = formatDateInputLocal(phieu.ngayTao);
  }

  if (phieu.ngayDuKienXong) {
    const el = document.getElementById('formNgayDuKienXong');
    if (el) el.value = formatDateInputLocal(phieu.ngayDuKienXong);
  }

  // Chọn thợ
  if (phieu.thoId) {
    const el = document.getElementById('formThoId');
    if (el) el.value = phieu.thoId;
  }

  // Chọn thiết bị
  if (phieu.thietBiId) {
    const el = document.getElementById('formThietBiId');
    if (el) el.value = phieu.thietBiId;
  }
}

// ============================================
// HANDLE FORM SUBMIT
// ============================================
async function handleFormSubmit(e) {
  e.preventDefault();

  const submitBtn = document.getElementById('btnSubmitPhieu');
  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner"></span> Đang lưu...';
  }

  try {
    // Lấy dữ liệu từ form
    const data = getFormData();

    // Validate
    const errors = validateForm(data);
    if (errors.length > 0) {
      showToast('error', 'Lỗi dữ liệu', errors[0]);
      return;
    }

    if (editingId) {
      // Cập nhật
      await updateDoc(doc(db, 'phieu', editingId), {
        ...data,
        updatedAt: serverTimestamp()
      });

      // Cập nhật lịch sử thiết bị nếu có
      if (data.thietBiId && data.trangThai === 'HOAN_THANH') {
        await updateThietBiHistory(data);
      }

      showToast('success', 'Thành công', 'Đã cập nhật phiếu sửa chữa.');
    } else {
      // Thêm mới
      await addDoc(collection(db, 'phieu'), {
        ...data,
        ngayTao: serverTimestamp(),
        createdAt: serverTimestamp()
      });
      showToast('success', 'Thành công', 'Đã tạo phiếu sửa chữa mới.');
    }

    hideModal('modalPhieu');

  } catch (error) {
    console.error('Lỗi lưu phiếu:', error);
    showToast('error', 'Lỗi', 'Không thể lưu phiếu. Vui lòng thử lại.');
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.textContent = 'Lưu phiếu';
    }
  }
}

// ============================================
// LẤY DỮ LIỆU TỪ FORM
// ============================================
function getFormData() {
  const getValue = (id) => document.getElementById(id)?.value?.trim() || '';
  const getNumber = (id) => parseFloat(document.getElementById(id)?.value) || 0;

  const thoId = getValue('formThoId');
  const tho = thoList.find(t => t.id === thoId);

  const thietBiId = getValue('formThietBiId');

  const ngayTaoStr = getValue('formNgayTao');
  const ngayDuKienStr = getValue('formNgayDuKienXong');

  return {
    maPhieu: getValue('formMaPhieu'),
    tenKhachHang: getValue('formTenKhachHang'),
    sdtKhachHang: getValue('formSdtKhachHang'),
    diaChiKhachHang: getValue('formDiaChiKhachHang'),
    tenThietBi: getValue('formTenThietBi'),
    modelThietBi: getValue('formModelThietBi'),
    thietBiId: thietBiId || null,
    moTaLoi: getValue('formMoTaLoi'),
    ketQuaXuLy: getValue('formKetQuaXuLy'),
    trangThai: getValue('formTrangThai') || 'CHO_XU_LY',
    thoId: thoId || null,
    tenTho: tho ? tho.hoTen : getValue('formThoId'),
    chiPhiCong: getNumber('formChiPhiCong'),
    chiPhiLinhKien: getNumber('formChiPhiLinhKien'),
    ghiChu: getValue('formGhiChu'),
    ngayTao: ngayTaoStr ? Timestamp.fromDate(new Date(ngayTaoStr)) : serverTimestamp(),
    ngayDuKienXong: ngayDuKienStr ? Timestamp.fromDate(new Date(ngayDuKienStr)) : null
  };
}

// ============================================
// VALIDATE FORM
// ============================================
function validateForm(data) {
  const errors = [];
  if (!data.tenKhachHang) errors.push('Vui lòng nhập tên khách hàng.');
  if (!data.tenThietBi) errors.push('Vui lòng nhập tên thiết bị.');
  if (!data.moTaLoi) errors.push('Vui lòng mô tả lỗi thiết bị.');
  return errors;
}

// ============================================
// MỞ MODAL XEM CHI TIẾT
// ============================================
async function openDetailModal(id) {
  const phieu = allPhieu.find(p => p.id === id);
  if (!phieu) return;

  const body = document.getElementById('detailPhieuBody');
  if (!body) return;

  const tongChiPhi = (phieu.chiPhiCong || 0) + (phieu.chiPhiLinhKien || 0);
  const soNgay = daysSince(phieu.ngayTao);

  body.innerHTML = `
    <div class="detail-grid">
      <div class="detail-field">
        <div class="detail-label">Mã phiếu</div>
        <div class="detail-value text-accent font-bold">${escapeHtml(phieu.maPhieu || id)}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Trạng thái</div>
        <div class="detail-value">${renderStatusBadge(phieu.trangThai)}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Ngày tiếp nhận</div>
        <div class="detail-value">${formatDate(phieu.ngayTao)}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Ngày dự kiến xong</div>
        <div class="detail-value">${formatDate(phieu.ngayDuKienXong)}</div>
      </div>
    </div>

    <hr class="section-divider">
    <h4 style="font-size:13px; font-weight:600; color:var(--text-secondary); margin-bottom:12px;">THÔNG TIN KHÁCH HÀNG</h4>

    <div class="detail-grid">
      <div class="detail-field">
        <div class="detail-label">Tên khách hàng</div>
        <div class="detail-value">${escapeHtml(phieu.tenKhachHang || '—')}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Số điện thoại</div>
        <div class="detail-value">${escapeHtml(phieu.sdtKhachHang || '—')}</div>
      </div>
      <div class="detail-field col-full">
        <div class="detail-label">Địa chỉ</div>
        <div class="detail-value">${escapeHtml(phieu.diaChiKhachHang || '—')}</div>
      </div>
    </div>

    <hr class="section-divider">
    <h4 style="font-size:13px; font-weight:600; color:var(--text-secondary); margin-bottom:12px;">THÔNG TIN THIẾT BỊ</h4>

    <div class="detail-grid">
      <div class="detail-field">
        <div class="detail-label">Tên thiết bị</div>
        <div class="detail-value">${escapeHtml(phieu.tenThietBi || '—')}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Model / Serial</div>
        <div class="detail-value">${escapeHtml(phieu.modelThietBi || '—')}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Thợ phụ trách</div>
        <div class="detail-value">${escapeHtml(phieu.tenTho || 'Chưa phân công')}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Thời gian xử lý</div>
        <div class="detail-value">${soNgay} ngày</div>
      </div>
    </div>

    <div class="detail-field" style="margin-top:12px;">
      <div class="detail-label">Mô tả lỗi / Yêu cầu</div>
      <div class="detail-value" style="background:var(--bg-tertiary);padding:12px;border-radius:8px;margin-top:4px;font-size:13px;line-height:1.6;">${escapeHtml(phieu.moTaLoi || '—')}</div>
    </div>

    <div class="detail-field" style="margin-top:12px;">
      <div class="detail-label">Kết quả xử lý / Linh kiện thay</div>
      <div class="detail-value" style="background:var(--bg-tertiary);padding:12px;border-radius:8px;margin-top:4px;font-size:13px;line-height:1.6;">${escapeHtml(phieu.ketQuaXuLy || 'Chưa có')}</div>
    </div>

    <hr class="section-divider">
    <h4 style="font-size:13px; font-weight:600; color:var(--text-secondary); margin-bottom:12px;">CHI PHÍ</h4>

    <div class="detail-grid">
      <div class="detail-field">
        <div class="detail-label">Công sửa chữa</div>
        <div class="detail-value">${formatCurrency(phieu.chiPhiCong || 0)}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Linh kiện / Phụ tùng</div>
        <div class="detail-value">${formatCurrency(phieu.chiPhiLinhKien || 0)}</div>
      </div>
      <div class="detail-field">
        <div class="detail-label">Tổng cộng</div>
        <div class="detail-value font-bold text-success" style="font-size:16px;">${formatCurrency(tongChiPhi)}</div>
      </div>
    </div>

    ${phieu.ghiChu ? `
      <div class="detail-field" style="margin-top:12px;">
        <div class="detail-label">Ghi chú</div>
        <div class="detail-value">${escapeHtml(phieu.ghiChu)}</div>
      </div>
    ` : ''}
  `;

  // Gán nút chỉnh sửa và in trong detail modal
  document.getElementById('btnEditFromDetail')?.addEventListener('click', () => {
    hideModal('modalDetailPhieu');
    openFormModal(id);
  });

  document.getElementById('btnPrintFromDetail')?.addEventListener('click', () => {
    printPhieuById(id);
  });

  showModal('modalDetailPhieu');
}

// ============================================
// XÁC NHẬN XÓA PHIẾU
// ============================================
async function confirmDelete(id) {
  const phieu = allPhieu.find(p => p.id === id);
  if (!phieu) return;

  const confirmed = confirm(`Bạn có chắc muốn xóa phiếu "${phieu.maPhieu || id}"?\nThao tác này không thể hoàn tác!`);
  if (!confirmed) return;

  try {
    await deleteDoc(doc(db, 'phieu', id));
    showToast('success', 'Đã xóa', 'Phiếu sửa chữa đã được xóa.');
  } catch (error) {
    console.error('Lỗi xóa phiếu:', error);
    showToast('error', 'Lỗi', 'Không thể xóa phiếu. Vui lòng thử lại.');
  }
}

// ============================================
// IN PHIẾU
// ============================================
async function printPhieuById(id) {
  const phieu = allPhieu.find(p => p.id === id);
  if (!phieu) return;

  const trangThaiConfig = STATUS_CONFIG[phieu.trangThai];
  printPhieu({
    ...phieu,
    ngayTao: formatDate(phieu.ngayTao),
    ngayDuKienXong: formatDate(phieu.ngayDuKienXong),
    trangThaiLabel: trangThaiConfig?.label || phieu.trangThai
  });
}

// ============================================
// CẬP NHẬT LỊCH SỬ THIẾT BỊ
// ============================================
async function updateThietBiHistory(phieuData) {
  if (!phieuData.thietBiId) return;
  try {
    const tbRef = doc(db, 'thiet-bi', phieuData.thietBiId);
    await updateDoc(tbRef, {
      lastRepairDate: serverTimestamp(),
      updatedAt: serverTimestamp()
    });
  } catch (error) {
    console.warn('Lỗi cập nhật lịch sử thiết bị:', error);
  }
}

// ============================================
// CẬP NHẬT BADGE SỐ PHIẾU ĐANG XỬ LÝ
// ============================================
function updateBadgeCount() {
  const dangXuLy = allPhieu.filter(p =>
    p.trangThai === 'CHO_XU_LY' || p.trangThai === 'DANG_SUA'
  ).length;

  const badge = document.getElementById('phieuBadge');
  if (badge) {
    badge.textContent = dangXuLy > 0 ? dangXuLy : '';
    badge.style.display = dangXuLy > 0 ? '' : 'none';
  }
}

// ============================================
// KIỂM TRA QUYỀN VÀ ẨN/HIỆN UI
// ============================================
function updateUIByPermission() {
  const btnThem = document.getElementById('btnThemPhieu');
  if (btnThem && !canEdit()) {
    btnThem.style.display = 'none';
  }
}

// ============================================
// HELPER: FORMAT DATE INPUT
// ============================================
function formatDateInputLocal(timestamp) {
  if (!timestamp) return '';
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp);
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}
