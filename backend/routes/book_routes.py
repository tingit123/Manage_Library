from flask import Blueprint, request, jsonify
from models.book import Book

book_bp = Blueprint('books', __name__)


@book_bp.route('/api/books', methods=['GET'])
def get_books():
    """Lấy danh sách tất cả sách."""
    try:
        books = Book.get_all()
        return jsonify({'success': True, 'data': books})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@book_bp.route('/api/books/<ma_sach>', methods=['GET'])
def get_book(ma_sach):
    """Lấy thông tin sách theo mã."""
    try:
        book = Book.get_by_id(ma_sach)
        if book:
            return jsonify({'success': True, 'data': book})
        return jsonify({'success': False, 'message': 'Không tìm thấy sách!'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@book_bp.route('/api/books', methods=['POST'])
def create_book():
    """Thêm sách mới."""
    try:
        data = request.get_json()
        # Validate dữ liệu
        required = ['MaSach', 'TenSach', 'TacGia', 'TheLoai', 'NXB', 'NamXB', 'SoLuong']
        for field in required:
            if field not in data or not str(data[field]).strip():
                return jsonify({'success': False, 'message': f'Thiếu trường {field}!'}), 400

        Book.create(data)
        return jsonify({'success': True, 'message': 'Thêm sách thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@book_bp.route('/api/books/<ma_sach>', methods=['PUT'])
def update_book(ma_sach):
    """Cập nhật thông tin sách."""
    try:
        data = request.get_json()
        Book.update(ma_sach, data)
        return jsonify({'success': True, 'message': 'Cập nhật sách thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@book_bp.route('/api/books/<ma_sach>', methods=['DELETE'])
def delete_book(ma_sach):
    """Xóa sách."""
    try:
        Book.delete(ma_sach)
        return jsonify({'success': True, 'message': 'Xóa sách thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@book_bp.route('/api/books/search/<keyword>', methods=['GET'])
def search_books(keyword):
    """Tìm kiếm sách."""
    try:
        books = Book.search(keyword)
        return jsonify({'success': True, 'data': books})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@book_bp.route('/api/books/next-id', methods=['GET'])
def next_book_id():
    """Lấy mã sách tiếp theo."""
    try:
        next_id = Book.generate_id()
        return jsonify({'success': True, 'data': next_id})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
