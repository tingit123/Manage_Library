from flask import Blueprint, request, jsonify
from models.borrow import Borrow

borrow_bp = Blueprint('borrows', __name__)


@borrow_bp.route('/api/borrows', methods=['GET'])
def get_borrows():
    """Lấy tất cả phiếu mượn."""
    try:
        borrows = Borrow.get_all()
        return jsonify({'success': True, 'data': borrows})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@borrow_bp.route('/api/borrows/borrowing', methods=['GET'])
def get_borrowing():
    """Lấy các phiếu đang mượn."""
    try:
        borrows = Borrow.get_borrowing()
        return jsonify({'success': True, 'data': borrows})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@borrow_bp.route('/api/borrows', methods=['POST'])
def create_borrow():
    """Tạo phiếu mượn sách."""
    try:
        data = request.get_json()
        required = ['MaMuon', 'MaDG', 'MaSach', 'NgayMuon', 'HanTra']
        for field in required:
            if field not in data or not str(data[field]).strip():
                return jsonify({'success': False, 'message': f'Thiếu trường {field}!'}), 400

        Borrow.create(data)
        return jsonify({'success': True, 'message': 'Tạo phiếu mượn thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@borrow_bp.route('/api/borrows/return/<int:chi_tiet_id>', methods=['PUT'])
def return_book(chi_tiet_id):
    """Trả sách."""
    try:
        Borrow.return_book(chi_tiet_id)
        return jsonify({'success': True, 'message': 'Trả sách thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@borrow_bp.route('/api/borrows/next-id', methods=['GET'])
def next_borrow_id():
    """Lấy mã phiếu mượn tiếp theo."""
    try:
        next_id = Borrow.generate_id()
        return jsonify({'success': True, 'data': next_id})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@borrow_bp.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Lấy thống kê tổng quan."""
    try:
        stats = Borrow.get_statistics()
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
