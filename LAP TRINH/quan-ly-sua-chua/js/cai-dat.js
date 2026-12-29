// ============================================
// CAI-DAT.JS - QUẢN LÝ CÀI ĐẶT & NGƯỜI DÙNG
// ============================================

import { db, auth } from './firebase-config.js';
import {
  collection, getDocs, doc, setDoc, updateDoc, deleteDoc, serverTimestamp
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";
import {
  createUserWithEmailAndPassword
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-auth.js";
import {
  showToast, showModal, hideModal, escapeHtml
} from './utils.js';
import {
  getCurrentUserData, updateUserData, changePassword, ROLES, ROLE_LABELS, isAdmin
} from './auth.js';

// ============================================
// BIẾN MODULE
// ============================================
let allUsers = [];
let currentSettingsTab = 'users';

// ============================================
// KHỞI TẠO MODULE
// ============================================
export async function init() {
  if (!isAdmin()) {
    document.getElementById('page-cai-dat').innerHTML = `
      <div class="empty-state" style="padding:80px 20px;">
        <div class="empty-icon">🔒</div>
        <h4>Không có quyền truy cập</h4>
        <p>Chỉ Admin mới có thể vào trang Cài đặt</p>
      </div>
    `;
    return;
  }

  bindEvents();
  await loadUsers();
  loadProfileInfo();
}

export async function refresh() {
  await loadUsers();
}

// ============================================
// GÁN SỰ KIỆN
// ============================================
function bindEvents() {
  // Tab settings navigation
  document.querySelectorAll('.settings-nav-item[data-tab]').forEach(item => {
    item.addEventListener('click', () => {
      const tab = item.getAttribute('data-tab');
      switchSettingsTab(tab);
    });
  });

  // Form thêm user
  document.getElementById('formThemUser')?.addEventListener('submit', handleThemUser);

  // Form đổi mật khẩu
  document.getElementById('formDoiMatKhau')?.addEventListener('submit', handleDoiMatKhau);

  // Đóng modal
  document.querySelectorAll('[data-close-modal]').forEach(btn => {
    btn.addEventListener('click', () => hideModal(btn.getAttribute('data-close-modal')));
  });

  // Gán action cho bảng users
  window.editUserRole = (uid) => openEditRoleModal(uid);
  window.disableUser = (uid) => toggleUserStatus(uid);
}

// ============================================
// CHUYỂN TAB SETTINGS
// ============================================
function switchSettingsTab(tab) {
  currentSettingsTab = tab;

  document.querySelectorAll('.settings-nav-item').forEach(item => {
    item.classList.toggle('active', item.getAttribute('data-tab') === tab);
  });

  document.querySelectorAll('.settings-tab-content').forEach(content => {
    content.style.display = content.getAttribute('data-tab') === tab ? 'block' : 'none';
  });
}

// ============================================
// LOAD DANH SÁCH USERS
// ============================================
async function loadUsers() {
  try {
    const snap = await getDocs(collection(db, 'users'));
    allUsers = snap.docs.map(d => ({ uid: d.id, ...d.data() }));
    renderUsersTable();
  } catch (error) {
    console.error('Lỗi load users:', error);
    showToast('error', 'Lỗi', 'Không thể tải danh sách người dùng.');
  }
}

// ============================================
// RENDER BẢNG USERS
// ============================================
function renderUsersTable() {
  const tbody = document.getElementById('tbodyUsers');
  if (!tbody) return;

  if (allUsers.length === 0) {
    tbody.innerHTML = `
      <tr><td colspan="5">
        <div class="empty-state">
          <div class="empty-icon">👤</div>
          <h4>Chưa có người dùng nào</h4>
        </div>
      </td></tr>
    `;
    return;
  }

  tbody.innerHTML = allUsers.map(user => {
    const roleClass = {
      'ADMIN': 'admin',
      'KY_THUAT': 'ky-thuat',
      'XEM_BAOCAO': 'xem-baocao'
    }[user.role] || 'xem-baocao';

    const trangThai = user.disabled ? 'cancel' : 'done';
    const trangThaiLabel = user.disabled ? 'Đã vô hiệu' : 'Hoạt động';

    return `
      <tr>
        <td>
          <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:36px;height:36px;background:linear-gradient(135deg,#3b82f6,#8b5cf6);border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;">
              ${(user.displayName || user.email || 'U')[0].toUpperCase()}
            </div>
            <div>
              <div class="font-medium">${escapeHtml(user.displayName || 'Chưa đặt tên')}</div>
              <div class="td-muted">${escapeHtml(user.email || '')}</div>
            </div>
          </div>
        </td>
        <td><span class="role-badge ${roleClass}">${ROLE_LABELS[user.role] || user.role}</span></td>
        <td><span class="badge-status ${trangThai}">${trangThaiLabel}</span></td>
        <td class="td-muted">${user.updatedAt ? new Date(user.updatedAt.seconds * 1000).toLocaleDateString('vi-VN') : '—'}</td>
        <td>
          <div style="display:flex;gap:6px;">
            <button class="btn btn-sm btn-secondary" onclick="editUserRole('${user.uid}')">✏️ Phân quyền</button>
            ${user.uid !== auth.currentUser?.uid ?
              `<button class="btn btn-sm ${user.disabled ? 'btn-success' : 'btn-danger'}" onclick="disableUser('${user.uid}')">
                ${user.disabled ? '✅ Kích hoạt' : '🚫 Vô hiệu'}
              </button>` : ''
            }
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

// ============================================
// MỞ MODAL CHỈNH SỬA ROLE
// ============================================
function openEditRoleModal(uid) {
  const user = allUsers.find(u => u.uid === uid);
  if (!user) return;

  const roleSelect = document.getElementById('editUserRole');
  const userLabel = document.getElementById('editUserLabel');

  if (userLabel) userLabel.textContent = `${user.displayName || user.email}`;
  if (roleSelect) roleSelect.value = user.role || 'XEM_BAOCAO';

  // Gán sự kiện lưu
  const saveBtn = document.getElementById('btnSaveRole');
  if (saveBtn) {
    saveBtn.onclick = async () => {
      await saveUserRole(uid, roleSelect.value);
      hideModal('modalEditRole');
    };
  }

  showModal('modalEditRole');
}

// ============================================
// LƯU ROLE MỚI
// ============================================
async function saveUserRole(uid, newRole) {
  try {
    await updateDoc(doc(db, 'users', uid), {
      role: newRole,
      updatedAt: serverTimestamp()
    });

    showToast('success', 'Thành công', `Đã cập nhật quyền thành "${ROLE_LABELS[newRole]}".`);
    await loadUsers();
  } catch (error) {
    console.error('Lỗi cập nhật role:', error);
    showToast('error', 'Lỗi', 'Không thể cập nhật quyền.');
  }
}

// ============================================
// TOGGLE TRẠNG THÁI USER
// ============================================
async function toggleUserStatus(uid) {
  const user = allUsers.find(u => u.uid === uid);
  if (!user) return;

  const action = user.disabled ? 'kích hoạt' : 'vô hiệu hóa';
  const confirmed = confirm(`Bạn có chắc muốn ${action} tài khoản "${user.displayName || user.email}"?`);
  if (!confirmed) return;

  try {
    await updateDoc(doc(db, 'users', uid), {
      disabled: !user.disabled,
      updatedAt: serverTimestamp()
    });

    showToast('success', 'Thành công', `Đã ${action} tài khoản.`);
    await loadUsers();
  } catch (error) {
    showToast('error', 'Lỗi', `Không thể ${action} tài khoản.`);
  }
}

// ============================================
// HANDLE THÊM USER MỚI
// ============================================
async function handleThemUser(e) {
  e.preventDefault();

  const btn = document.getElementById('btnThemUserSubmit');
  if (btn) { btn.disabled = true; btn.textContent = 'Đang tạo...'; }

  try {
    const email = document.getElementById('newUserEmail')?.value?.trim();
    const password = document.getElementById('newUserPassword')?.value;
    const displayName = document.getElementById('newUserName')?.value?.trim();
    const role = document.getElementById('newUserRole')?.value || 'XEM_BAOCAO';

    if (!email || !password || !displayName) {
      showToast('error', 'Lỗi', 'Vui lòng điền đầy đủ thông tin.');
      return;
    }

    if (password.length < 6) {
      showToast('error', 'Lỗi', 'Mật khẩu phải có ít nhất 6 ký tự.');
      return;
    }

    // Tạo account Firebase Auth
    const userCredential = await createUserWithEmailAndPassword(auth, email, password);
    const newUid = userCredential.user.uid;

    // Lưu thông tin user vào Firestore
    await setDoc(doc(db, 'users', newUid), {
      email,
      displayName,
      role,
      disabled: false,
      createdAt: serverTimestamp(),
      updatedAt: serverTimestamp()
    });

    showToast('success', 'Thành công', `Đã tạo tài khoản cho ${displayName}.`);
    hideModal('modalThemUser');
    e.target.reset();
    await loadUsers();

  } catch (error) {
    console.error('Lỗi tạo user:', error);
    const msg = error.code === 'auth/email-already-in-use'
      ? 'Email này đã được sử dụng.'
      : 'Không thể tạo tài khoản. Vui lòng thử lại.';
    showToast('error', 'Lỗi', msg);
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = 'Tạo tài khoản'; }
  }
}

// ============================================
// LOAD THÔNG TIN PROFILE HIỆN TẠI
// ============================================
function loadProfileInfo() {
  const userData = getCurrentUserData();
  if (!userData) return;

  const fields = {
    'profileEmail': userData.email,
    'profileName': userData.displayName,
    'profileRole': ROLE_LABELS[userData.role] || userData.role
  };

  Object.entries(fields).forEach(([id, value]) => {
    const el = document.getElementById(id);
    if (el) el.textContent = value || '—';
  });
}

// ============================================
// HANDLE ĐỔI MẬT KHẨU
// ============================================
async function handleDoiMatKhau(e) {
  e.preventDefault();

  const currentPass = document.getElementById('currentPassword')?.value;
  const newPass = document.getElementById('newPassword')?.value;
  const confirmPass = document.getElementById('confirmPassword')?.value;

  if (newPass !== confirmPass) {
    showToast('error', 'Lỗi', 'Mật khẩu xác nhận không khớp.');
    return;
  }

  if (newPass.length < 6) {
    showToast('error', 'Lỗi', 'Mật khẩu mới phải có ít nhất 6 ký tự.');
    return;
  }

  const btn = document.getElementById('btnDoiMatKhau');
  if (btn) { btn.disabled = true; btn.textContent = 'Đang xử lý...'; }

  try {
    const result = await changePassword(currentPass, newPass);
    if (result.success) {
      showToast('success', 'Thành công', 'Mật khẩu đã được thay đổi.');
      e.target.reset();
    } else {
      showToast('error', 'Lỗi', result.error);
    }
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = 'Đổi mật khẩu'; }
  }
}
