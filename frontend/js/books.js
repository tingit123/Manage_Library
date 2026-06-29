/* ============================================
   BOOKS.JS - Quản lý sách
   ============================================ */

let allBooks = [];

document.addEventListener('DOMContentLoaded', () => {
    loadBooks();
});

/**
 * Tải danh sách sách
 */
async function loadBooks() {
    const result = await apiCall('/books');
    if (result.success) {
        allBooks = result.data;
        renderBooks(allBooks);
    }
}

/**
 * Hiển thị bảng sách
 */
function renderBooks(books) {
    const tbody = document.getElementById('books-table-body');

    if (books.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="text-center">
                    <div class="empty-state">
                        <div class="empty-icon">📚</div>
                        <p>Chưa có sách nào</p>
                    </div>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = books.map(book => `
        <tr>
            <td><strong>${book.MaSach}</strong></td>
            <td>${book.TenSach}</td>
            <td>${book.TacGia}</td>
            <td>${book.TheLoai}</td>
            <td>${book.NXB}</td>
            <td>${book.NamXB}</td>
            <td><strong>${book.SoLuong}</strong></td>
            <td>
                <div class="actions">
                    <button class="btn btn-warning btn-sm" onclick="editBook('${book.MaSach}')">✏️ Sửa</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteBook('${book.MaSach}')">🗑️ Xóa</button>
                </div>
            </td>
        </tr>
    `).join('');
}

/**
 * Tìm kiếm sách
 */
async function searchBooks() {
    const keyword = document.getElementById('search-input').value.trim();
    if (!keyword) {
        renderBooks(allBooks);
        return;
    }

    const result = await apiCall(`/books/search/${encodeURIComponent(keyword)}`);
    if (result.success) {
        renderBooks(result.data);
    }
}

/**
 * Mở form thêm sách
 */
async function openAddBook() {
    document.getElementById('modal-title').textContent = 'Thêm sách mới';
    document.getElementById('book-form').reset();

    // Lấy mã sách tự động
    const result = await apiCall('/books/next-id');
    if (result.success) {
        document.getElementById('MaSach').value = result.data;
    }
    document.getElementById('MaSach').readOnly = false;

    document.getElementById('book-form').dataset.mode = 'add';
    openModal('book-modal');
}

/**
 * Mở form sửa sách
 */
async function editBook(maSach) {
    const result = await apiCall(`/books/${maSach}`);
    if (!result.success) {
        showAlert(result.message, 'error');
        return;
    }

    const book = result.data;
    document.getElementById('modal-title').textContent = 'Sửa thông tin sách';
    document.getElementById('MaSach').value = book.MaSach;
    document.getElementById('MaSach').readOnly = true;
    document.getElementById('TenSach').value = book.TenSach;
    document.getElementById('TacGia').value = book.TacGia;
    document.getElementById('TheLoai').value = book.TheLoai;
    document.getElementById('NXB').value = book.NXB;
    document.getElementById('NamXB').value = book.NamXB;
    document.getElementById('SoLuong').value = book.SoLuong;

    document.getElementById('book-form').dataset.mode = 'edit';
    openModal('book-modal');
}

/**
 * Lưu sách (thêm hoặc sửa)
 */
async function saveBook() {
    const form = document.getElementById('book-form');
    const mode = form.dataset.mode;

    const data = {
        MaSach: document.getElementById('MaSach').value.trim(),
        TenSach: document.getElementById('TenSach').value.trim(),
        TacGia: document.getElementById('TacGia').value.trim(),
        TheLoai: document.getElementById('TheLoai').value.trim(),
        NXB: document.getElementById('NXB').value.trim(),
        NamXB: parseInt(document.getElementById('NamXB').value),
        SoLuong: parseInt(document.getElementById('SoLuong').value)
    };

    // Validate
    if (!data.MaSach || !data.TenSach || !data.TacGia || !data.TheLoai || !data.NXB) {
        showAlert('Vui lòng điền đầy đủ thông tin!', 'error');
        return;
    }

    let result;
    if (mode === 'add') {
        result = await apiCall('/books', 'POST', data);
    } else {
        result = await apiCall(`/books/${data.MaSach}`, 'PUT', data);
    }

    if (result.success) {
        showAlert(result.message, 'success');
        closeModal('book-modal');
        loadBooks();
    } else {
        showAlert(result.message, 'error');
    }
}

/**
 * Xóa sách
 */
async function deleteBook(maSach) {
    if (!confirm(`Bạn có chắc chắn muốn xóa sách ${maSach}?`)) {
        return;
    }

    const result = await apiCall(`/books/${maSach}`, 'DELETE');
    if (result.success) {
        showAlert(result.message, 'success');
        loadBooks();
    } else {
        showAlert(result.message, 'error');
    }
}

// Tìm kiếm khi nhấn Enter
document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') searchBooks();
        });
        // Tìm kiếm realtime
        searchInput.addEventListener('input', () => {
            const keyword = searchInput.value.trim().toLowerCase();
            if (!keyword) {
                renderBooks(allBooks);
                return;
            }
            const filtered = allBooks.filter(b =>
                b.TenSach.toLowerCase().includes(keyword) ||
                b.MaSach.toLowerCase().includes(keyword) ||
                b.TacGia.toLowerCase().includes(keyword) ||
                b.TheLoai.toLowerCase().includes(keyword)
            );
            renderBooks(filtered);
        });
    }
});
