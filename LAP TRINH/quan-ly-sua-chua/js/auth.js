// ============================================
// AUTH.JS - XỬ LÝ ĐĂNG NHẬP VÀ PHÂN QUYỀN
// ============================================

import { auth, db } from './firebase-config.js';
import {
  signInWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
  updatePassword,
  EmailAuthProvider,
  reauthenticateWithCredential
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-auth.js";
import {
  doc,
  getDoc,
  setDoc,
  serverTimestamp
} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";

// ============================================
// BIẾN TOÀN CỤC
// ============================================
let currentUser = null;
let currentUserData = null;

// Roles được phép
export const ROLES = {
  ADMIN: 'ADMIN',
  KY_THUAT: 'KY_THUAT',
  XEM_BAOCAO: 'XEM_BAOCAO'
};

// Tên hiển thị của role
export const ROLE_LABELS = {
  ADMIN: 'Quản trị viên',
  KY_THUAT: 'Kỹ thuật viên',
  XEM_BAOCAO: 'Xem báo cáo'
};

// ============================================
// ĐĂNG NHẬP
// ============================================
export async function loginWithEmail(email, password) {
  try {
    const userCredential = await signInWithEmailAndPassword(auth, email, password);
    const user = userCredential.user;

    // Lấy thông tin user từ Firestore
    const userData = await getUserData(user.uid);

    if (!userData) {
      // Tạo user data mặc định nếu chưa có
      await createUserData(user.uid, {
        email: user.email,
        displayName: user.displayName || email.split('@')[0],
        role: ROLES.ADMIN, // Mặc định là ADMIN cho tài khoản đầu tiên
        createdAt: serverTimestamp()
      });
    }

    return { success: true, user };
  } catch (error) {
    return { success: false, error: getAuthErrorMessage(error.code) };
  }
}

// ============================================
// ĐĂNG XUẤT
// ============================================
export async function logout() {
  try {
    await signOut(auth);
    currentUser = null;
    currentUserData = null;
    // Chuyển về trang login
    window.location.href = 'index.html';
  } catch (error) {
    console.error('Lỗi đăng xuất:', error);
  }
}

// ============================================
// LẮT TAI TRẠNG THÁI AUTH
// ============================================
export function onAuthChange(callback) {
  return onAuthStateChanged(auth, async (user) => {
    if (user) {
      currentUser = user;
      currentUserData = await getUserData(user.uid);
      callback(user, currentUserData);
    } else {
      currentUser = null;
      currentUserData = null;
      callback(null, null);
    }
  });
}

// ============================================
// LẤY DỮ LIỆU USER TỪ FIRESTORE
// ============================================
export async function getUserData(uid) {
  try {
    const docRef = doc(db, 'users', uid);
    const docSnap = await getDoc(docRef);
    if (docSnap.exists()) {
      return { id: docSnap.id, ...docSnap.data() };
    }
    return null;
  } catch (error) {
    console.error('Lỗi lấy user data:', error);
    return null;
  }
}

// ============================================
// TẠO USER DATA TRONG FIRESTORE
// ============================================
export async function createUserData(uid, data) {
  try {
    await setDoc(doc(db, 'users', uid), {
      ...data,
      updatedAt: serverTimestamp()
    });
    return true;
  } catch (error) {
    console.error('Lỗi tạo user data:', error);
    return false;
  }
}

// ============================================
// CẬP NHẬT USER DATA
// ============================================
export async function updateUserData(uid, data) {
  try {
    await setDoc(doc(db, 'users', uid), {
      ...data,
      updatedAt: serverTimestamp()
    }, { merge: true });
    return true;
  } catch (error) {
    console.error('Lỗi cập nhật user data:', error);
    return false;
  }
}

// ============================================
// ĐỔI MẬT KHẨU
// ============================================
export async function changePassword(currentPass, newPass) {
  try {
    const user = auth.currentUser;
    const credential = EmailAuthProvider.credential(user.email, currentPass);

    // Xác thực lại trước khi đổi mật khẩu
    await reauthenticateWithCredential(user, credential);
    await updatePassword(user, newPass);
    return { success: true };
  } catch (error) {
    return { success: false, error: getAuthErrorMessage(error.code) };
  }
}

// ============================================
// KIỂM TRA QUYỀN
// ============================================
export function getCurrentUser() {
  return currentUser;
}

export function getCurrentUserData() {
  return currentUserData;
}

export function hasPermission(requiredRole) {
  if (!currentUserData) return false;

  // ADMIN có tất cả quyền
  if (currentUserData.role === ROLES.ADMIN) return true;

  // Kiểm tra theo role cụ thể
  return currentUserData.role === requiredRole;
}

export function canEdit() {
  return hasPermission(ROLES.KY_THUAT) || hasPermission(ROLES.ADMIN);
}

export function canViewReport() {
  return true; // Tất cả role đều xem được báo cáo
}

export function isAdmin() {
  return currentUserData?.role === ROLES.ADMIN;
}

// ============================================
// CHUYỂN ĐỔI MÃ LỖI SANG TIẾNG VIỆT
// ============================================
function getAuthErrorMessage(code) {
  const messages = {
    'auth/user-not-found': 'Tài khoản không tồn tại.',
    'auth/wrong-password': 'Mật khẩu không đúng.',
    'auth/invalid-email': 'Email không hợp lệ.',
    'auth/user-disabled': 'Tài khoản đã bị vô hiệu hóa.',
    'auth/too-many-requests': 'Quá nhiều lần thử. Vui lòng thử lại sau.',
    'auth/network-request-failed': 'Lỗi kết nối mạng. Kiểm tra internet.',
    'auth/invalid-credential': 'Email hoặc mật khẩu không đúng.',
    'auth/requires-recent-login': 'Cần đăng nhập lại để thực hiện thao tác này.',
    'auth/weak-password': 'Mật khẩu quá yếu. Tối thiểu 6 ký tự.'
  };
  return messages[code] || `Đã xảy ra lỗi (${code}). Vui lòng thử lại.`;
}
