from flask import Blueprint, request, jsonify
from models.reader import Reader

reader_bp = Blueprint('readers', __name__)


@reader_bp.route('/api/readers', methods=['GET'])
def get_readers():
    """Lấy danh sách tất cả độc giả."""
    try:
        readers = Reader.get_all()
        return jsonify({'success': True, 'data': readers})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@reader_bp.route('/api/readers/<ma_dg>', methods=['GET'])
def get_reader(ma_dg):
    """Lấy thông tin độc giả theo mã."""
    try:
        reader = Reader.get_by_id(ma_dg)
        if reader:
            return jsonify({'success': True, 'data': reader})
        return jsonify({'success': False, 'message': 'Không tìm thấy độc giả!'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@reader_bp.route('/api/readers', methods=['POST'])
def create_reader():
    """Thêm độc giả mới."""
    try:
        data = request.get_json()
        required = ['MaDG', 'HoTen']
        for field in required:
            if field not in data or not str(data[field]).strip():
                return jsonify({'success': False, 'message': f'Thiếu trường {field}!'}), 400

        Reader.create(data)
        return jsonify({'success': True, 'message': 'Thêm độc giả thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@reader_bp.route('/api/readers/<ma_dg>', methods=['PUT'])
def update_reader(ma_dg):
    """Cập nhật thông tin độc giả."""
    try:
        data = request.get_json()
        Reader.update(ma_dg, data)
        return jsonify({'success': True, 'message': 'Cập nhật độc giả thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@reader_bp.route('/api/readers/<ma_dg>', methods=['DELETE'])
def delete_reader(ma_dg):
    """Xóa độc giả."""
    try:
        Reader.delete(ma_dg)
        return jsonify({'success': True, 'message': 'Xóa độc giả thành công!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@reader_bp.route('/api/readers/search/<keyword>', methods=['GET'])
def search_readers(keyword):
    """Tìm kiếm độc giả."""
    try:
        readers = Reader.search(keyword)
        return jsonify({'success': True, 'data': readers})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@reader_bp.route('/api/readers/next-id', methods=['GET'])
def next_reader_id():
    """Lấy mã độc giả tiếp theo."""
    try:
        next_id = Reader.generate_id()
        return jsonify({'success': True, 'data': next_id})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
