from database import get_connection


class Book:
    """Model quản lý sách."""

    @staticmethod
    def get_all():
        """Lấy tất cả sách."""
        conn = get_connection()
        books = conn.execute("SELECT * FROM Sach ORDER BY MaSach").fetchall()
        conn.close()
        return [dict(b) for b in books]

    @staticmethod
    def get_by_id(ma_sach):
        """Lấy sách theo mã."""
        conn = get_connection()
        book = conn.execute(
            "SELECT * FROM Sach WHERE MaSach = ?", (ma_sach,)
        ).fetchone()
        conn.close()
        return dict(book) if book else None

    @staticmethod
    def create(data):
        """Thêm sách mới."""
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO Sach (MaSach, TenSach, TacGia, TheLoai, NXB, NamXB, SoLuong) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (data['MaSach'], data['TenSach'], data['TacGia'],
                 data['TheLoai'], data['NXB'], data['NamXB'], data['SoLuong'])
            )
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def update(ma_sach, data):
        """Cập nhật thông tin sách."""
        conn = get_connection()
        try:
            conn.execute(
                "UPDATE Sach SET TenSach=?, TacGia=?, TheLoai=?, NXB=?, NamXB=?, SoLuong=? "
                "WHERE MaSach=?",
                (data['TenSach'], data['TacGia'], data['TheLoai'],
                 data['NXB'], data['NamXB'], data['SoLuong'], ma_sach)
            )
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def delete(ma_sach):
        """Xóa sách."""
        conn = get_connection()
        try:
            # Kiểm tra sách có đang được mượn không
            borrowed = conn.execute(
                "SELECT COUNT(*) as cnt FROM ChiTietMuon "
                "WHERE MaSach=? AND TrangThai='Đang mượn'",
                (ma_sach,)
            ).fetchone()
            if borrowed['cnt'] > 0:
                raise Exception("Không thể xóa sách đang được mượn!")

            conn.execute("DELETE FROM ChiTietMuon WHERE MaSach=?", (ma_sach,))
            conn.execute("DELETE FROM Sach WHERE MaSach=?", (ma_sach,))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def search(keyword):
        """Tìm kiếm sách theo tên hoặc mã."""
        conn = get_connection()
        books = conn.execute(
            "SELECT * FROM Sach WHERE TenSach LIKE ? OR MaSach LIKE ? OR TacGia LIKE ? OR TheLoai LIKE ?",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        ).fetchall()
        conn.close()
        return [dict(b) for b in books]

    @staticmethod
    def generate_id():
        """Tự động sinh mã sách tiếp theo."""
        conn = get_connection()
        result = conn.execute(
            "SELECT MaSach FROM Sach ORDER BY MaSach DESC LIMIT 1"
        ).fetchone()
        conn.close()
        if result:
            num = int(result['MaSach'][1:]) + 1
            return f"S{num:03d}"
        return "S001"
