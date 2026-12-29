// ============================================
// UTILS.JS - CÁC HÀM TIỆN ÍCH DÙNG CHUNG
// ============================================

// ============================================
// TOAST NOTIFICATION
// ============================================

/**
 * Hiển thị thông báo toast
 * @param {string} type - 'success' | 'error' | 'warning' | 'info'
 * @param {string} title - Tiêu đề
 * @param {string} message - Nội dung
 * @param {number} duration - Thời gian hiển thị (ms)
 */
export function showToast(type, title, message, duration = 4000) {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const icons = {
    success: '✅',
    error: '❌',
    warning: '⚠️',
    info: 'ℹ️'
  };

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `
    <span class="toast-icon">${icons[type] || 'ℹ️'}</span>
    <div class="toast-content">
      <div class="toast-title">${escapeHtml(title)}</div>
      <div class="toast-message">${escapeHtml(message)}</div>
    </div>
    <button class="toast-close" onclick="this.parentElement.remove()">✕</button>
  `;

  container.appendChild(toast);

  // Tự động xóa sau duration ms
  setTimeout(() => {
    toast.classList.add('removing');
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// ============================================
// FORMAT NGÀY GIỜ
// ============================================

/**
 * Format timestamp Firestore thành chuỗi ngày
 */
export function formatDate(timestamp) {
  if (!timestamp) return '—';
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp);
  return date.toLocaleDateString('vi-VN', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric'
  });
}

/**
 * Format timestamp thành ngày giờ
 */
export function formatDateTime(timestamp) {
  if (!timestamp) return '—';
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp);
  return date.toLocaleString('vi-VN', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

/**
 * Format timestamp thành input date value (YYYY-MM-DD)
 */
export function formatDateInput(timestamp) {
  if (!timestamp) return '';
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp);
  return date.toISOString().split('T')[0];
}

/**
 * Tính số ngày từ ngày đến nay
 */
export function daysSince(timestamp) {
  if (!timestamp) return 0;
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp);
  const now = new Date();
  const diff = now - date;
  return Math.floor(diff / (1000 * 60 * 60 * 24));
}

/**
 * Format tiền tệ VNĐ
 */
export function formatCurrency(amount) {
  if (amount === null || amount === undefined) return '0 ₫';
  return new Intl.NumberFormat('vi-VN', {
    style: 'currency',
    currency: 'VND'
  }).format(amount);
}

// ============================================
// TRẠNG THÁI PHIẾU
// ============================================
export const STATUS_CONFIG = {
  'CHO_XU_LY': { label: 'Chờ xử lý', class: 'wait', icon: '⏳' },
  'DANG_SUA': { label: 'Đang sửa', class: 'processing', icon: '🔧' },
  'CHO_PHAN_HOI': { label: 'Chờ phản hồi', class: 'waiting-part', icon: '📦' },
  'HOAN_THANH': { label: 'Hoàn thành', class: 'done', icon: '✅' },
  'HUY': { label: 'Đã hủy', class: 'cancel', icon: '🚫' }
};

/**
 * Tạo HTML badge trạng thái
 */
export function renderStatusBadge(status) {
  const config = STATUS_CONFIG[status] || { label: status, class: 'cancel', icon: '?' };
  return `<span class="badge-status ${config.class}">${config.label}</span>`;
}

// ============================================
// ESCAPSE HTML (NGĂN XSS)
// ============================================
export function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// ============================================
// TẠO ID PHIẾU
// ============================================
export function generatePhieuId() {
  const now = new Date();
  const year = now.getFullYear().toString().slice(-2);
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const rand = Math.floor(Math.random() * 9000) + 1000;
  return `SC${year}${month}${day}-${rand}`;
}

// ============================================
// DEBOUNCE
// ============================================
export function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

// ============================================
// LOADING OVERLAY
// ============================================
export function showLoading(message = 'Đang tải...') {
  const overlay = document.getElementById('loadingOverlay');
  const text = document.getElementById('loadingText');
  if (overlay) overlay.classList.add('show');
  if (text) text.textContent = message;
}

export function hideLoading() {
  const overlay = document.getElementById('loadingOverlay');
  if (overlay) overlay.classList.remove('show');
}

// ============================================
// MODAL HELPERS
// ============================================
export function showModal(id) {
  const modal = document.getElementById(id);
  if (modal) {
    modal.classList.add('show');
    document.body.style.overflow = 'hidden';
  }
}

export function hideModal(id) {
  const modal = document.getElementById(id);
  if (modal) {
    modal.classList.remove('show');
    document.body.style.overflow = '';
  }
}

// Đóng modal khi click overlay
export function initModalClose() {
  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) {
        overlay.classList.remove('show');
        document.body.style.overflow = '';
      }
    });
  });

  document.querySelectorAll('.modal-close').forEach(btn => {
    btn.addEventListener('click', () => {
      const overlay = btn.closest('.modal-overlay');
      if (overlay) {
        overlay.classList.remove('show');
        document.body.style.overflow = '';
      }
    });
  });
}

// ============================================
// PAGINATION HELPER
// ============================================
export function createPagination(container, totalItems, currentPage, perPage, onPageChange) {
  const totalPages = Math.ceil(totalItems / perPage);
  const start = (currentPage - 1) * perPage + 1;
  const end = Math.min(currentPage * perPage, totalItems);

  const infoEl = container.querySelector('.pagination-info');
  const controlsEl = container.querySelector('.pagination-controls');

  if (infoEl) {
    infoEl.textContent = `Hiển thị ${start}–${end} / ${totalItems} mục`;
  }

  if (!controlsEl) return;
  controlsEl.innerHTML = '';

  // Nút prev
  const prevBtn = createPageBtn('‹', currentPage === 1, () => onPageChange(currentPage - 1));
  controlsEl.appendChild(prevBtn);

  // Số trang
  const range = getPageRange(currentPage, totalPages);
  range.forEach(page => {
    if (page === '...') {
      const dots = document.createElement('span');
      dots.className = 'page-btn';
      dots.textContent = '...';
      dots.style.cursor = 'default';
      controlsEl.appendChild(dots);
    } else {
      const btn = createPageBtn(page, false, () => onPageChange(page));
      if (page === currentPage) btn.classList.add('active');
      controlsEl.appendChild(btn);
    }
  });

  // Nút next
  const nextBtn = createPageBtn('›', currentPage === totalPages, () => onPageChange(currentPage + 1));
  controlsEl.appendChild(nextBtn);
}

function createPageBtn(label, disabled, onClick) {
  const btn = document.createElement('button');
  btn.className = 'page-btn';
  btn.textContent = label;
  btn.disabled = disabled;
  if (!disabled) btn.addEventListener('click', onClick);
  return btn;
}

function getPageRange(current, total) {
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1);

  if (current <= 4) return [1, 2, 3, 4, 5, '...', total];
  if (current >= total - 3) return [1, '...', total - 4, total - 3, total - 2, total - 1, total];

  return [1, '...', current - 1, current, current + 1, '...', total];
}

// ============================================
// SORT TABLE
// ============================================
export function sortArray(arr, key, direction = 'asc') {
  return [...arr].sort((a, b) => {
    let valA = a[key];
    let valB = b[key];

    // Xử lý timestamp Firestore
    if (valA?.toDate) valA = valA.toDate();
    if (valB?.toDate) valB = valB.toDate();

    if (valA < valB) return direction === 'asc' ? -1 : 1;
    if (valA > valB) return direction === 'asc' ? 1 : -1;
    return 0;
  });
}

// ============================================
// IN PHIẾU
// ============================================
export function printPhieu(phieuData) {
  const printWindow = window.open('', '_blank');
  const html = generatePhieuHTML(phieuData);
  printWindow.document.write(html);
  printWindow.document.close();
  printWindow.print();
}

function generatePhieuHTML(data) {
  return `
    <!DOCTYPE html>
    <html lang="vi">
    <head>
      <meta charset="UTF-8">
      <title>Phiếu Sửa Chữa - ${data.maPhieu}</title>
      <style>
        body { font-family: Arial, sans-serif; font-size: 13px; color: #000; margin: 0; padding: 20px; }
        .header { text-align: center; margin-bottom: 20px; }
        .company-name { font-size: 18px; font-weight: bold; text-transform: uppercase; }
        .phieu-title { font-size: 22px; font-weight: bold; margin: 10px 0; }
        .phieu-code { font-size: 13px; color: #666; }
        .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 20px 0; border: 1px solid #ddd; }
        .info-cell { padding: 8px 12px; border-bottom: 1px solid #eee; }
        .info-label { font-size: 11px; color: #666; margin-bottom: 2px; }
        .info-value { font-weight: 600; }
        .section-title { font-size: 14px; font-weight: bold; margin: 16px 0 8px; padding-bottom: 4px; border-bottom: 2px solid #333; }
        .desc-box { border: 1px solid #ddd; border-radius: 4px; padding: 12px; min-height: 60px; margin-bottom: 12px; }
        .cost-total { font-size: 16px; font-weight: bold; text-align: right; margin-top: 10px; }
        .signatures { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; margin-top: 40px; text-align: center; }
        .sign-box { border-top: 1px solid #333; padding-top: 8px; }
        .sign-title { font-weight: bold; margin-bottom: 60px; }
        @media print { body { margin: 0; } }
      </style>
    </head>
    <body>
      <div class="header">
        <div class="company-name">Trung tâm sửa chữa thiết bị</div>
        <div class="phieu-title">PHIẾU SỬA CHỮA</div>
        <div class="phieu-code">Mã phiếu: ${data.maPhieu || '—'}</div>
      </div>

      <div class="info-grid">
        <div class="info-cell">
          <div class="info-label">Ngày tiếp nhận</div>
          <div class="info-value">${data.ngayTao || '—'}</div>
        </div>
        <div class="info-cell">
          <div class="info-label">Ngày hoàn thành dự kiến</div>
          <div class="info-value">${data.ngayDuKienXong || '—'}</div>
        </div>
        <div class="info-cell">
          <div class="info-label">Tên khách hàng</div>
          <div class="info-value">${data.tenKhachHang || '—'}</div>
        </div>
        <div class="info-cell">
          <div class="info-label">Số điện thoại</div>
          <div class="info-value">${data.sdtKhachHang || '—'}</div>
        </div>
        <div class="info-cell">
          <div class="info-label">Thiết bị</div>
          <div class="info-value">${data.tenThietBi || '—'}</div>
        </div>
        <div class="info-cell">
          <div class="info-label">Model / Serial</div>
          <div class="info-value">${data.modelThietBi || '—'}</div>
        </div>
        <div class="info-cell">
          <div class="info-label">Thợ phụ trách</div>
          <div class="info-value">${data.tenTho || '—'}</div>
        </div>
        <div class="info-cell">
          <div class="info-label">Trạng thái</div>
          <div class="info-value">${data.trangThaiLabel || '—'}</div>
        </div>
      </div>

      <div class="section-title">Mô tả lỗi / Yêu cầu sửa chữa</div>
      <div class="desc-box">${data.moTaLoi || '—'}</div>

      <div class="section-title">Kết quả xử lý / Linh kiện thay thế</div>
      <div class="desc-box">${data.ketQuaXuLy || '—'}</div>

      <div class="section-title">Chi phí</div>
      <table style="width:100%; border-collapse:collapse;">
        <tr style="background:#f5f5f5;">
          <th style="text-align:left; padding:8px; border:1px solid #ddd;">Hạng mục</th>
          <th style="text-align:right; padding:8px; border:1px solid #ddd;">Số tiền</th>
        </tr>
        <tr>
          <td style="padding:8px; border:1px solid #ddd;">Công sửa chữa</td>
          <td style="text-align:right; padding:8px; border:1px solid #ddd;">${formatCurrencyPrint(data.chiPhiCong)}</td>
        </tr>
        <tr>
          <td style="padding:8px; border:1px solid #ddd;">Linh kiện / Phụ tùng</td>
          <td style="text-align:right; padding:8px; border:1px solid #ddd;">${formatCurrencyPrint(data.chiPhiLinhKien)}</td>
        </tr>
        <tr style="background:#f5f5f5; font-weight:bold;">
          <td style="padding:8px; border:1px solid #ddd;">Tổng cộng</td>
          <td style="text-align:right; padding:8px; border:1px solid #ddd;">${formatCurrencyPrint((data.chiPhiCong || 0) + (data.chiPhiLinhKien || 0))}</td>
        </tr>
      </table>

      <div class="signatures">
        <div class="sign-box">
          <div class="sign-title">Khách hàng</div>
          <div>(Ký và ghi rõ họ tên)</div>
        </div>
        <div class="sign-box">
          <div class="sign-title">Thợ sửa chữa</div>
          <div>(Ký và ghi rõ họ tên)</div>
        </div>
        <div class="sign-box">
          <div class="sign-title">Quản lý</div>
          <div>(Ký và ghi rõ họ tên)</div>
        </div>
      </div>
    </body>
    </html>
  `;
}

function formatCurrencyPrint(amount) {
  if (!amount) return '0 ₫';
  return new Intl.NumberFormat('vi-VN').format(amount) + ' ₫';
}
