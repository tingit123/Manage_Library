/* ============================================
   READERS.JS - Quản lý độc giả
   ============================================ */

let allReaders = [];

document.addEventListener('DOMContentLoaded', () => {
    loadReaders();
});

/**
 * Tải danh sách độc giả
 */
async function loadReaders() {
    const result = await apiCall('/readers');
    if (result.success) {
        allReaders = result.data;
        renderReaders(allReaders);
    }
}

/**
 * Hiển thị bảng độc giả
 */
function renderReaders(readers) {
    const tbody = document.getElementById('readers-table-body');

    if (readers.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center">
                    <div class="empty-state">
                        <div class="empty-icon">👤</div>
                        <p>Chưa có độc giả nào</p>
                    </div>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = readers.map(reader => `
        <tr>
            <td><strong>${reader.MaDG}</strong></td>
            <td>${reader.HoTen}</td>
            <td>${formatDate(reader.NgaySinh)}</td>
            <td>${reader.GioiTinh || ''}</td>
            <td>${reader.DiaChi || ''}</td>
            <td>${reader.SDT || ''}</td>
            <td>
                <div class="actions">
                    <button class="btn btn-warning btn-sm" onclick="editReader('${reader.MaDG}')">✏️ Sửa</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteReader('${reader.MaDG}')">🗑️ Xóa</button>
                </div>
            </td>
        </tr>
    `).join('');
}

/**
 * Tìm kiếm độc giả
 */
async function searchReaders() {
    const keyword = document.getElementById('search-input').value.trim();
    if (!keyword) {
        renderReaders(allReaders);
        return;
    }

    const result = await apiCall(`/readers/search/${encodeURIComponent(keyword)}`);
    if (result.success) {
        renderReaders(result.data);
    }
}

/**
 * Mở form thêm độc giả
 */
async function openAddReader() {
    document.getElementById('modal-title').textContent = 'Thêm độc giả mới';
    document.getElementById('reader-form').reset();

    const result = await apiCall('/readers/next-id');
    if (result.success) {
        document.getElementById('MaDG').value = result.data;
    }
    document.getElementById('MaDG').readOnly = false;

    document.getElementById('reader-form').dataset.mode = 'add';
    openModal('reader-modal');
}

/**
 * Mở form sửa độc giả
 */
async function editReader(maDG) {
    const result = await apiCall(`/readers/${maDG}`);
    if (!result.success) {
        showAlert(result.message, 'error');
        return;
    }

    const reader = result.data;
    document.getElementById('modal-title').textContent = 'Sửa thông tin độc giả';
    document.getElementById('MaDG').value = reader.MaDG;
    document.getElementById('MaDG').readOnly = true;
    document.getElementById('HoTen').value = reader.HoTen;
    document.getElementById('NgaySinh').value = reader.NgaySinh || '';
    document.getElementById('GioiTinh').value = reader.GioiTinh || '';
    document.getElementById('DiaChi').value = reader.DiaChi || '';
    document.getElementById('SDT').value = reader.SDT || '';

    document.getElementById('reader-form').dataset.mode = 'edit';
    openModal('reader-modal');
}

/**
 * Lưu độc giả
 */
async function saveReader() {
    const form = document.getElementById('reader-form');
    const mode = form.dataset.mode;

    const data = {
        MaDG: document.getElementById('MaDG').value.trim(),
        HoTen: document.getElementById('HoTen').value.trim(),
        NgaySinh: document.getElementById('NgaySinh').value,
        GioiTinh: document.getElementById('GioiTinh').value,
        DiaChi: document.getElementById('DiaChi').value.trim(),
        SDT: document.getElementById('SDT').value.trim()
    };

    if (!data.MaDG || !data.HoTen) {
        showAlert('Vui lòng điền mã và họ tên!', 'error');
        return;
    }

    let result;
    if (mode === 'add') {
        result = await apiCall('/readers', 'POST', data);
    } else {
        result = await apiCall(`/readers/${data.MaDG}`, 'PUT', data);
    }

    if (result.success) {
        showAlert(result.message, 'success');
        closeModal('reader-modal');
        loadReaders();
    } else {
        showAlert(result.message, 'error');
    }
}

/**
 * Xóa độc giả
 */
async function deleteReader(maDG) {
    if (!confirm(`Bạn có chắc chắn muốn xóa độc giả ${maDG}?`)) {
        return;
    }

    const result = await apiCall(`/readers/${maDG}`, 'DELETE');
    if (result.success) {
        showAlert(result.message, 'success');
        loadReaders();
    } else {
        showAlert(result.message, 'error');
    }
}

// Tìm kiếm realtime
document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') searchReaders();
        });
        searchInput.addEventListener('input', () => {
            const keyword = searchInput.value.trim().toLowerCase();
            if (!keyword) {
                renderReaders(allReaders);
                return;
            }
            const filtered = allReaders.filter(r =>
                r.HoTen.toLowerCase().includes(keyword) ||
                r.MaDG.toLowerCase().includes(keyword) ||
                (r.SDT && r.SDT.includes(keyword))
            );
            renderReaders(filtered);
        });
    }
});
