// ============================================
// APP.JS - ROUTING, SIDEBAR, LAYOUT CHÍNH
// ============================================

import { onAuthChange, logout, getCurrentUserData, ROLE_LABELS, isAdmin, canEdit } from './auth.js';
import { showToast } from './utils.js';

// ============================================
// BIẾN TOÀN CỤC
// ============================================
let currentPage = 'dashboard';
let sidebarCollapsed = false;

// Cấu hình các trang
const PAGES = {
  dashboard: {
    label: 'Dashboard',
    icon: '📊',
    module: () => import('./dashboard.js')
  },
  phieu: {
    label: 'Phiếu sửa chữa',
    icon: '🔧',
    module: () => import('./phieu.js')
  },
  'thiet-bi': {
    label: 'Thiết bị',
    icon: '🖥️',
    module: () => import('./thiet-bi.js')
  },
  tho: {
    label: 'Thợ / Nhân viên',
    icon: '👷',
    module: () => import('./tho.js')
  },
  'bao-cao': {
    label: 'Báo cáo',
    icon: '📈',
    module: () => import('./bao-cao.js')
  },
  'cai-dat': {
    label: 'Cài đặt',
    icon: '⚙️',
    module: () => import('./cai-dat.js')
  }
};

// Cache các module đã load
const loadedModules = {};

// ============================================
// KHỞI TẠO APP
// ============================================
document.addEventListener('DOMContentLoaded', () => {
  // Lắng nghe trạng thái Auth
  onAuthChange(async (user, userData) => {
    if (!user) {
      // Chưa đăng nhập -> về trang login
      window.location.href = 'index.html';
      return;
    }

    // Đã đăng nhập -> khởi tạo giao diện
    initApp(userData);
  });
});

// ============================================
// KHỞI TẠO GIAO DIỆN SAU KHI ĐĂNG NHẬP
// ============================================
async function initApp(userData) {
  // Cập nhật thông tin user trên sidebar
  renderUserProfile(userData);

  // Khởi tạo sidebar
  initSidebar(userData);

  // Khởi tạo topbar
  initTopbar();

  // Xử lý route từ URL hash
  const hash = window.location.hash.replace('#', '') || 'dashboard';
  await navigateTo(hash);

  // Ẩn loading overlay
  document.getElementById('loadingOverlay')?.classList.remove('show');
}

// ============================================
// RENDER USER PROFILE TRÊN SIDEBAR
// ============================================
function renderUserProfile(userData) {
  if (!userData) return;

  const nameEl = document.getElementById('userName');
  const roleEl = document.getElementById('userRole');
  const avatarEl = document.getElementById('userAvatar');

  if (nameEl) nameEl.textContent = userData.displayName || 'Người dùng';
  if (roleEl) roleEl.textContent = ROLE_LABELS[userData.role] || userData.role;
  if (avatarEl) avatarEl.textContent = (userData.displayName || 'U')[0].toUpperCase();
}

// ============================================
// KHỞI TẠO SIDEBAR
// ============================================
function initSidebar(userData) {
  const sidebar = document.getElementById('sidebar');
  const mainContent = document.getElementById('mainContent');
  const toggleBtn = document.getElementById('sidebarToggle');
  const mobileToggle = document.getElementById('mobileMenuBtn');
  const sidebarOverlay = document.getElementById('sidebarOverlay');

  // Toggle sidebar (desktop)
  toggleBtn?.addEventListener('click', () => {
    sidebarCollapsed = !sidebarCollapsed;
    sidebar.classList.toggle('collapsed', sidebarCollapsed);
    mainContent.classList.toggle('expanded', sidebarCollapsed);

    // Lưu trạng thái
    localStorage.setItem('sidebarCollapsed', sidebarCollapsed);
  });

  // Toggle sidebar (mobile)
  mobileToggle?.addEventListener('click', () => {
    sidebar.classList.toggle('mobile-open');
    sidebarOverlay.classList.toggle('show');
  });

  // Click overlay để đóng sidebar mobile
  sidebarOverlay?.addEventListener('click', () => {
    sidebar.classList.remove('mobile-open');
    sidebarOverlay.classList.remove('show');
  });

  // Khôi phục trạng thái đã lưu
  const savedCollapsed = localStorage.getItem('sidebarCollapsed') === 'true';
  if (savedCollapsed) {
    sidebarCollapsed = true;
    sidebar.classList.add('collapsed');
    mainContent.classList.add('expanded');
  }

  // Gán sự kiện cho các nav items
  const navItems = document.querySelectorAll('.nav-item[data-page]');
  navItems.forEach(item => {
    item.addEventListener('click', async () => {
      const page = item.getAttribute('data-page');
      await navigateTo(page);

      // Đóng sidebar mobile sau khi chọn
      sidebar.classList.remove('mobile-open');
      sidebarOverlay.classList.remove('show');
    });
  });

  // Gán nút đăng xuất
  document.getElementById('btnLogout')?.addEventListener('click', () => {
    showConfirmLogout();
  });

  // Hiện/ẩn menu Cài đặt theo role
  const settingsItem = document.querySelector('[data-page="cai-dat"]');
  if (settingsItem && !isAdmin()) {
    settingsItem.style.display = 'none';
  }
}

// ============================================
// KHỞI TẠO TOPBAR
// ============================================
function initTopbar() {
  // Xử lý tìm kiếm toàn cục
  const searchInput = document.getElementById('globalSearch');
  searchInput?.addEventListener('input', (e) => {
    const query = e.target.value.trim();
    if (query.length > 2) {
      handleGlobalSearch(query);
    }
  });

  // Nút thêm phiếu nhanh
  document.getElementById('btnQuickAdd')?.addEventListener('click', () => {
    navigateTo('phieu').then(() => {
      // Trigger mở modal thêm phiếu
      setTimeout(() => {
        document.getElementById('btnThemPhieu')?.click();
      }, 300);
    });
  });
}

// ============================================
// ĐIỀU HƯỚNG TỚI TRANG
// ============================================
export async function navigateTo(page) {
  // Kiểm tra page có tồn tại không
  if (!PAGES[page]) {
    console.warn('Trang không tồn tại:', page);
    page = 'dashboard';
  }

  // Ẩn tất cả pages
  document.querySelectorAll('.page').forEach(p => {
    p.classList.remove('active');
  });

  // Cập nhật nav active
  document.querySelectorAll('.nav-item').forEach(item => {
    item.classList.toggle('active', item.getAttribute('data-page') === page);
  });

  // Cập nhật topbar title
  updateTopbarTitle(page);

  // Cập nhật URL hash
  window.location.hash = page;
  currentPage = page;

  // Hiện trang tương ứng
  const pageEl = document.getElementById(`page-${page}`);
  if (pageEl) {
    pageEl.classList.add('active');
  }

  // Load module nếu chưa load
  try {
    if (!loadedModules[page]) {
      showPageLoading(true);
      const module = await PAGES[page].module();
      loadedModules[page] = module;
      if (module.init) await module.init();
      showPageLoading(false);
    } else {
      // Đã load rồi, chỉ refresh data
      if (loadedModules[page].refresh) {
        await loadedModules[page].refresh();
      }
    }
  } catch (error) {
    showPageLoading(false);
    console.error(`Lỗi load trang ${page}:`, error);
    showToast('error', 'Lỗi', `Không thể tải trang. Vui lòng thử lại.`);
  }
}

// ============================================
// CẬP NHẬT TIÊU ĐỀ TOPBAR
// ============================================
function updateTopbarTitle(page) {
  const config = PAGES[page];
  if (!config) return;

  const titleEl = document.getElementById('pageTitle');
  const subtitleEl = document.getElementById('pageSubtitle');

  const subtitles = {
    dashboard: 'Tổng quan hệ thống',
    phieu: 'Quản lý phiếu sửa chữa',
    'thiet-bi': 'Danh mục thiết bị',
    tho: 'Danh sách thợ & nhân viên',
    'bao-cao': 'Thống kê & xuất báo cáo',
    'cai-dat': 'Cài đặt hệ thống'
  };

  if (titleEl) titleEl.textContent = config.label;
  if (subtitleEl) subtitleEl.textContent = subtitles[page] || '';
}

// ============================================
// HIỆN/ẨN PAGE LOADING
// ============================================
function showPageLoading(show) {
  const overlay = document.getElementById('loadingOverlay');
  if (overlay) {
    overlay.classList.toggle('show', show);
  }
}

// ============================================
// TÌM KIẾM TOÀN CỤC
// ============================================
async function handleGlobalSearch(query) {
  // Chuyển sang trang phiếu và filter
  await navigateTo('phieu');
  const searchEvent = new CustomEvent('globalSearch', { detail: { query } });
  document.dispatchEvent(searchEvent);
}

// ============================================
// CONFIRM ĐĂNG XUẤT
// ============================================
function showConfirmLogout() {
  const confirmed = confirm('Bạn có chắc muốn đăng xuất?');
  if (confirmed) {
    logout();
  }
}

// ============================================
// EXPORT NAVIGATOR ĐỂ DÙNG Ở MODULE KHÁC
// ============================================
export function getCurrentPage() {
  return currentPage;
}

export function refreshCurrentPage() {
  const module = loadedModules[currentPage];
  if (module?.refresh) module.refresh();
}
