/* ============================================
   API.JS - Hàm gọi API chung
   ============================================ */

const API_BASE = 'http://localhost:5000/api';

/**
 * Gọi API chung
 */
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        },
        credentials: 'include'
    };

    if (data && (method === 'POST' || method === 'PUT')) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const result = await response.json();
        return result;
    } catch (error) {
        console.error('API Error:', error);
        return { success: false, message: 'Lỗi kết nối server!' };
    }
}

/**
 * Hiển thị thông báo
 */
function showAlert(message, type = 'success') {
    // Xóa alert cũ
    const existingAlert = document.querySelector('.alert.active');
    if (existingAlert) {
        existingAlert.classList.remove('active');
    }

    const alertEl = document.getElementById('alert-message');
    if (alertEl) {
        alertEl.textContent = message;
        alertEl.className = `alert alert-${type} active`;

        // Tự ẩn sau 3 giây
        setTimeout(() => {
            alertEl.classList.remove('active');
        }, 3000);
    }
}

/**
 * Kiểm tra đăng nhập
 */
function checkAuth() {
    const isLoggedIn = localStorage.getItem('isLoggedIn');
    const currentPage = window.location.pathname.split('/').pop();

    if (!isLoggedIn && currentPage !== 'index.html' && currentPage !== '') {
        window.location.href = 'index.html';
    }
}

/**
 * Đăng xuất
 */
async function logout() {
    await apiCall('/logout', 'POST');
    localStorage.removeItem('isLoggedIn');
    localStorage.removeItem('username');
    window.location.href = 'index.html';
}

/**
 * Mở modal
 */
function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

/**
 * Đóng modal
 */
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

/**
 * Format ngày từ YYYY-MM-DD sang DD/MM/YYYY
 */
function formatDate(dateStr) {
    if (!dateStr) return '';
    const parts = dateStr.split('-');
    if (parts.length === 3) {
        return `${parts[2]}/${parts[1]}/${parts[0]}`;
    }
    return dateStr;
}

/**
 * Highlight menu item hiện tại
 */
function setActiveMenu() {
    const currentPage = window.location.pathname.split('/').pop();
    const links = document.querySelectorAll('.sidebar-menu a');
    links.forEach(link => {
        const href = link.getAttribute('href');
        if (href === currentPage) {
            link.classList.add('active');
        }
    });
}

// Tự động kiểm tra auth và set menu khi load trang
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    setActiveMenu();
});
