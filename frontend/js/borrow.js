/* ============================================
   BORROW.JS - Quản lý mượn/trả sách
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
    const currentPage = window.location.pathname.split('/').pop();
    if (currentPage === 'borrow.html') {
        loadBorrowPage();
    }
});

/**
 * Tải trang mượn sách
 */
async function loadBorrowPage() {
    // Tải danh sách phiếu mượn
    await loadBorrows();
    // Tải danh sách độc giả và sách cho form
    await loadBorrowFormData();
}

/**
 * Tải danh sách phiếu mượn
 */
async function loadBorrows() {
    const result = await apiCall('/borrows');
    if (result.success) {
        renderBorrows(result.data);
    }
}

/**
 * Hiển thị bảng phiếu mượn
 */
function renderBorrows(borrows) {
    const tbody = document.getElementById('borrows-table-body');

    if (borrows.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="text-center">
                    <div class="empty-state">
                        <div class="empty-icon">📖</div>
                        <p>Chưa có phiếu mượn nào</p>
                    </div>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = borrows.map(b => {
        const statusClass = b.TrangThai === 'Đang mượn' ? 'badge-borrowing' : 'badge-returned';
        const returnBtn = b.TrangThai === 'Đang mượn'
            ? `<button class="btn btn-success btn-sm" onclick="returnBook(${b.ChiTietID})">✅ Trả sách</button>`
            : '';

        return `
            <tr>
                <td><strong>${b.MaMuon}</strong></td>
                <td>${b.HoTen}</td>
                <td>${b.TenSach}</td>
                <td>${formatDate(b.NgayMuon)}</td>
                <td>${formatDate(b.HanTra)}</td>
                <td>${b.NgayTra ? formatDate(b.NgayTra) : '—'}</td>
                <td><span class="badge ${statusClass}">${b.TrangThai}</span></td>
                <td>${returnBtn}</td>
            </tr>
        `;
    }).join('');
}

/**
 * Tải dữ liệu cho form mượn sách
 */
async function loadBorrowFormData() {
    // Tải danh sách độc giả
    const readersResult = await apiCall('/readers');
    if (readersResult.success) {
        const select = document.getElementById('borrow-MaDG');
        if (select) {
            select.innerHTML = '<option value="">-- Chọn độc giả --</option>' +
                readersResult.data.map(r =>
                    `<option value="${r.MaDG}">${r.MaDG} - ${r.HoTen}</option>`
                ).join('');
        }
    }

    // Tải danh sách sách (còn số lượng > 0)
    const booksResult = await apiCall('/books');
    if (booksResult.success) {
        const select = document.getElementById('borrow-MaSach');
        if (select) {
            select.innerHTML = '<option value="">-- Chọn sách --</option>' +
                booksResult.data
                    .filter(b => b.SoLuong > 0)
                    .map(b =>
                        `<option value="${b.MaSach}">${b.MaSach} - ${b.TenSach} (Còn: ${b.SoLuong})</option>`
                    ).join('');
        }
    }
}

/**
 * Mở form mượn sách
 */
async function openBorrowForm() {
    document.getElementById('borrow-form').reset();

    // Lấy mã phiếu mượn tự động
    const result = await apiCall('/borrows/next-id');
    if (result.success) {
        document.getElementById('borrow-MaMuon').value = result.data;
    }

    // Set ngày mượn = hôm nay
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('borrow-NgayMuon').value = today;

    // Set hạn trả = 7 ngày sau
    const hanTra = new Date();
    hanTra.setDate(hanTra.getDate() + 7);
    document.getElementById('borrow-HanTra').value = hanTra.toISOString().split('T')[0];

    // Tải lại form data
    await loadBorrowFormData();

    openModal('borrow-modal');
}

/**
 * Lưu phiếu mượn
 */
async function saveBorrow() {
    const data = {
        MaMuon: document.getElementById('borrow-MaMuon').value.trim(),
        MaDG: document.getElementById('borrow-MaDG').value,
        MaSach: document.getElementById('borrow-MaSach').value,
        NgayMuon: document.getElementById('borrow-NgayMuon').value,
        HanTra: document.getElementById('borrow-HanTra').value
    };

    if (!data.MaMuon || !data.MaDG || !data.MaSach || !data.NgayMuon || !data.HanTra) {
        showAlert('Vui lòng điền đầy đủ thông tin!', 'error');
        return;
    }

    const result = await apiCall('/borrows', 'POST', data);
    if (result.success) {
        showAlert(result.message, 'success');
        closeModal('borrow-modal');
        loadBorrows();
        loadBorrowFormData(); // Cập nhật lại số lượng sách
    } else {
        showAlert(result.message, 'error');
    }
}

/**
 * Trả sách
 */
async function returnBook(chiTietId) {
    if (!confirm('Xác nhận trả sách?')) return;

    const result = await apiCall(`/borrows/return/${chiTietId}`, 'PUT');
    if (result.success) {
        showAlert(result.message, 'success');
        loadBorrows();
    } else {
        showAlert(result.message, 'error');
    }
}
