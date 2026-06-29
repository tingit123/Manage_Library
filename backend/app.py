from flask import Flask, request, jsonify, session
from flask_cors import CORS
from config import SECRET_KEY, HOST, PORT, DEBUG
from database import init_db, get_connection
from routes.book_routes import book_bp
from routes.reader_routes import reader_bp
from routes.borrow_routes import borrow_bp

# Khởi tạo Flask app
app = Flask(__name__)
app.secret_key = SECRET_KEY

# Cho phép CORS (frontend gọi API từ domain khác)
CORS(app, supports_credentials=True)


# ============ ĐĂNG NHẬP ============

@app.route('/api/login', methods=['POST'])
def login():
    """Đăng nhập tài khoản admin."""
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')

    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM TaiKhoan WHERE Username=? AND Password=?",
        (username, password)
    ).fetchone()
    conn.close()

    if user:
        session['user_id'] = user['ID']
        session['username'] = user['Username']
        return jsonify({
            'success': True,
            'message': 'Đăng nhập thành công!',
            'data': {'username': user['Username']}
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Sai tên đăng nhập hoặc mật khẩu!'
        }), 401


@app.route('/api/logout', methods=['POST'])
def logout():
    """Đăng xuất."""
    session.clear()
    return jsonify({'success': True, 'message': 'Đăng xuất thành công!'})


@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    """Kiểm tra trạng thái đăng nhập."""
    if 'user_id' in session:
        return jsonify({
            'success': True,
            'data': {'username': session['username']}
        })
    return jsonify({'success': False}), 401


# ============ ĐĂNG KÝ BLUEPRINT ============

app.register_blueprint(book_bp)
app.register_blueprint(reader_bp)
app.register_blueprint(borrow_bp)


# ============ CHẠY SERVER ============

if __name__ == '__main__':
    # Khởi tạo CSDL khi chạy lần đầu
    init_db()
    print(f"Server dang chay tai http://{HOST}:{PORT}")
    app.run(host=HOST, port=PORT, debug=DEBUG)
