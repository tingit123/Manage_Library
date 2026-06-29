/* ============================================
   DASHBOARD.JS - Trang thống kê
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
    loadStatistics();
});

/**
 * Tải thống kê
 */
async function loadStatistics() {
    const result = await apiCall('/statistics');
    if (result.success) {
        const stats = result.data;
        document.getElementById('stat-total-books').textContent = stats.tongDauSach || 0;
        document.getElementById('stat-total-copies').textContent = stats.tongSach || 0;
        document.getElementById('stat-total-readers').textContent = stats.tongDocGia || 0;
        document.getElementById('stat-borrowing').textContent = stats.dangMuon || 0;
        document.getElementById('stat-returned').textContent = stats.daTra || 0;
    }
}
