import sqlite3
import os
from config import DATABASE_PATH


def get_connection():
    """Tạo và trả về kết nối đến CSDL SQLite."""
    # Đảm bảo thư mục database tồn tại
    db_dir = os.path.dirname(DATABASE_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Trả về dict thay vì tuple
    conn.execute("PRAGMA foreign_keys = ON")  # Bật khóa ngoại
    return conn


def init_db():
    """Khởi tạo CSDL: tạo bảng và dữ liệu mẫu."""
    conn = get_connection()
    cursor = conn.cursor()

    # ============ TẠO BẢNG ============

    # Bảng TaiKhoan
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS TaiKhoan (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username TEXT NOT NULL UNIQUE,
            Password TEXT NOT NULL
        )
    ''')

    # Bảng Sach
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Sach (
            MaSach TEXT PRIMARY KEY,
            TenSach TEXT NOT NULL,
            TacGia TEXT NOT NULL,
            TheLoai TEXT NOT NULL,
            NXB TEXT NOT NULL,
            NamXB INTEGER NOT NULL,
            SoLuong INTEGER NOT NULL DEFAULT 0
        )
    ''')

    # Bảng DocGia
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DocGia (
            MaDG TEXT PRIMARY KEY,
            HoTen TEXT NOT NULL,
            NgaySinh TEXT,
            GioiTinh TEXT,
            DiaChi TEXT,
            SDT TEXT
        )
    ''')

    # Bảng MuonSach
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS MuonSach (
            MaMuon TEXT PRIMARY KEY,
            MaDG TEXT NOT NULL,
            NgayMuon TEXT NOT NULL,
            HanTra TEXT NOT NULL,
            FOREIGN KEY (MaDG) REFERENCES DocGia(MaDG)
        )
    ''')

    # Bảng ChiTietMuon
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ChiTietMuon (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            MaMuon TEXT NOT NULL,
            MaSach TEXT NOT NULL,
            SoLuong INTEGER NOT NULL DEFAULT 1,
            NgayTra TEXT,
            TrangThai TEXT NOT NULL DEFAULT 'Đang mượn',
            FOREIGN KEY (MaMuon) REFERENCES MuonSach(MaMuon),
            FOREIGN KEY (MaSach) REFERENCES Sach(MaSach)
        )
    ''')

    # ============ DỮ LIỆU MẪU ============

    # Tài khoản admin mặc định
    cursor.execute("SELECT COUNT(*) FROM TaiKhoan")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO TaiKhoan (Username, Password) VALUES (?, ?)",
            ('admin', 'admin123')
        )

    # Sách mẫu
    cursor.execute("SELECT COUNT(*) FROM Sach")
    if cursor.fetchone()[0] == 0:
        sample_books = [
            ('S001', 'Lập trình C#', 'Nguyễn Văn A', 'CNTT', 'Giáo dục', 2025, 20),
            ('S002', 'Cấu trúc dữ liệu', 'Trần Văn B', 'CNTT', 'ĐHQG', 2024, 15),
            ('S003', 'Toán cao cấp', 'Lê Thị C', 'Toán học', 'Giáo dục', 2023, 10),
            ('S004', 'Vật lý đại cương', 'Phạm Văn D', 'Vật lý', 'Khoa học', 2024, 12),
            ('S005', 'Tiếng Anh giao tiếp', 'Hoàng Thị E', 'Ngoại ngữ', 'Ngoại ngữ', 2025, 25),
            ('S006', 'Lập trình Python', 'Nguyễn Văn F', 'CNTT', 'Giáo dục', 2025, 18),
            ('S007', 'Mạng máy tính', 'Trần Văn G', 'CNTT', 'ĐHQG', 2023, 8),
            ('S008', 'Triết học Mác-Lênin', 'Lê Văn H', 'Chính trị', 'Chính trị', 2024, 30),
            ('S009', 'Kinh tế vi mô', 'Phạm Thị I', 'Kinh tế', 'Kinh tế', 2024, 14),
            ('S010', 'Lập trình Java', 'Hoàng Văn K', 'CNTT', 'Giáo dục', 2025, 22),
        ]
        cursor.executemany(
            "INSERT INTO Sach VALUES (?, ?, ?, ?, ?, ?, ?)",
            sample_books
        )

    # Độc giả mẫu
    cursor.execute("SELECT COUNT(*) FROM DocGia")
    if cursor.fetchone()[0] == 0:
        sample_readers = [
            ('DG001', 'Nguyễn Văn B', '2000-05-15', 'Nam', 'Hà Nội', '0901234567'),
            ('DG002', 'Trần Thị D', '2001-03-20', 'Nữ', 'TP.HCM', '0912345678'),
            ('DG003', 'Lê Minh E', '1999-11-08', 'Nam', 'Đà Nẵng', '0923456789'),
            ('DG004', 'Phạm Thị F', '2002-07-12', 'Nữ', 'Huế', '0934567890'),
            ('DG005', 'Hoàng Văn G', '2000-01-25', 'Nam', 'Hải Phòng', '0945678901'),
        ]
        cursor.executemany(
            "INSERT INTO DocGia VALUES (?, ?, ?, ?, ?, ?)",
            sample_readers
        )

    conn.commit()
    conn.close()
    print("[OK] Khoi tao CSDL thanh cong!")


if __name__ == '__main__':
    init_db()
