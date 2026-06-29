import os

# Đường dẫn thư mục hiện tại
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Đường dẫn CSDL SQLite
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'library.db')

# Secret key cho session
SECRET_KEY = 'thu-vien-secret-key-2025'

# Cấu hình server
HOST = '0.0.0.0'
PORT = 5000
DEBUG = True
