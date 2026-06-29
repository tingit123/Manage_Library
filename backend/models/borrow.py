from database import get_connection


class Borrow:
    """Model quản lý mượn/trả sách."""

    @staticmethod
    def get_all():
        """Lấy tất cả phiếu mượn kèm thông tin chi tiết."""
        conn = get_connection()
        borrows = conn.execute('''
            SELECT m.MaMuon, m.MaDG, dg.HoTen, m.NgayMuon, m.HanTra,
                   ct.MaSach, s.TenSach, ct.SoLuong, ct.NgayTra, ct.TrangThai, ct.ID as ChiTietID
            FROM MuonSach m
            JOIN DocGia dg ON m.MaDG = dg.MaDG
            JOIN ChiTietMuon ct ON m.MaMuon = ct.MaMuon
            JOIN Sach s ON ct.MaSach = s.MaSach
            ORDER BY m.NgayMuon DESC
        ''').fetchall()
        conn.close()
        return [dict(b) for b in borrows]

    @staticmethod
    def get_borrowing():
        """Lấy các phiếu đang mượn (chưa trả)."""
        conn = get_connection()
        borrows = conn.execute('''
            SELECT m.MaMuon, m.MaDG, dg.HoTen, m.NgayMuon, m.HanTra,
                   ct.MaSach, s.TenSach, ct.SoLuong, ct.TrangThai, ct.ID as ChiTietID
            FROM MuonSach m
            JOIN DocGia dg ON m.MaDG = dg.MaDG
            JOIN ChiTietMuon ct ON m.MaMuon = ct.MaMuon
            JOIN Sach s ON ct.MaSach = s.MaSach
            WHERE ct.TrangThai = 'Đang mượn'
            ORDER BY m.NgayMuon DESC
        ''').fetchall()
        conn.close()
        return [dict(b) for b in borrows]

    @staticmethod
    def create(data):
        """Tạo phiếu mượn sách mới."""
        conn = get_connection()
        try:
            # Kiểm tra số lượng sách còn
            book = conn.execute(
                "SELECT SoLuong FROM Sach WHERE MaSach=?",
                (data['MaSach'],)
            ).fetchone()
            if not book or book['SoLuong'] < 1:
                raise Exception("Sách không còn trong kho!")

            # Tạo phiếu mượn
            conn.execute(
                "INSERT OR IGNORE INTO MuonSach (MaMuon, MaDG, NgayMuon, HanTra) "
                "VALUES (?, ?, ?, ?)",
                (data['MaMuon'], data['MaDG'], data['NgayMuon'], data['HanTra'])
            )

            # Thêm chi tiết mượn
            conn.execute(
                "INSERT INTO ChiTietMuon (MaMuon, MaSach, SoLuong, TrangThai) "
                "VALUES (?, ?, ?, 'Đang mượn')",
                (data['MaMuon'], data['MaSach'], 1)
            )

            # Giảm số lượng sách
            conn.execute(
                "UPDATE Sach SET SoLuong = SoLuong - 1 WHERE MaSach=?",
                (data['MaSach'],)
            )

            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def return_book(chi_tiet_id):
        """Trả sách: cập nhật trạng thái và tăng số lượng sách."""
        conn = get_connection()
        try:
            # Lấy thông tin chi tiết mượn
            detail = conn.execute(
                "SELECT * FROM ChiTietMuon WHERE ID=?", (chi_tiet_id,)
            ).fetchone()

            if not detail:
                raise Exception("Không tìm thấy phiếu mượn!")
            if detail['TrangThai'] == 'Đã trả':
                raise Exception("Sách này đã được trả!")

            # Cập nhật trạng thái và ngày trả
            import datetime
            today = datetime.date.today().strftime('%Y-%m-%d')
            conn.execute(
                "UPDATE ChiTietMuon SET TrangThai='Đã trả', NgayTra=? WHERE ID=?",
                (today, chi_tiet_id)
            )

            # Tăng số lượng sách
            conn.execute(
                "UPDATE Sach SET SoLuong = SoLuong + ? WHERE MaSach=?",
                (detail['SoLuong'], detail['MaSach'])
            )

            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def generate_id():
        """Tự động sinh mã phiếu mượn tiếp theo."""
        conn = get_connection()
        result = conn.execute(
            "SELECT MaMuon FROM MuonSach ORDER BY MaMuon DESC LIMIT 1"
        ).fetchone()
        conn.close()
        if result:
            num = int(result['MaMuon'][2:]) + 1
            return f"PM{num:03d}"
        return "PM001"

    @staticmethod
    def get_statistics():
        """Lấy thống kê tổng quan."""
        conn = get_connection()
        stats = {}

        # Tổng số sách (tổng số lượng)
        result = conn.execute("SELECT COUNT(*) as cnt, COALESCE(SUM(SoLuong), 0) as total FROM Sach").fetchone()
        stats['tongDauSach'] = result['cnt']
        stats['tongSach'] = result['total']

        # Tổng độc giả
        result = conn.execute("SELECT COUNT(*) as cnt FROM DocGia").fetchone()
        stats['tongDocGia'] = result['cnt']

        # Số sách đang mượn
        result = conn.execute(
            "SELECT COALESCE(SUM(SoLuong), 0) as cnt FROM ChiTietMuon WHERE TrangThai='Đang mượn'"
        ).fetchone()
        stats['dangMuon'] = result['cnt']

        # Số sách đã trả
        result = conn.execute(
            "SELECT COALESCE(SUM(SoLuong), 0) as cnt FROM ChiTietMuon WHERE TrangThai='Đã trả'"
        ).fetchone()
        stats['daTra'] = result['cnt']

        conn.close()
        return stats
