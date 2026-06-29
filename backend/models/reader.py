from database import get_connection


class Reader:
    """Model quản lý độc giả."""

    @staticmethod
    def get_all():
        """Lấy tất cả độc giả."""
        conn = get_connection()
        readers = conn.execute("SELECT * FROM DocGia ORDER BY MaDG").fetchall()
        conn.close()
        return [dict(r) for r in readers]

    @staticmethod
    def get_by_id(ma_dg):
        """Lấy độc giả theo mã."""
        conn = get_connection()
        reader = conn.execute(
            "SELECT * FROM DocGia WHERE MaDG = ?", (ma_dg,)
        ).fetchone()
        conn.close()
        return dict(reader) if reader else None

    @staticmethod
    def create(data):
        """Thêm độc giả mới."""
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO DocGia (MaDG, HoTen, NgaySinh, GioiTinh, DiaChi, SDT) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (data['MaDG'], data['HoTen'], data['NgaySinh'],
                 data['GioiTinh'], data['DiaChi'], data['SDT'])
            )
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def update(ma_dg, data):
        """Cập nhật thông tin độc giả."""
        conn = get_connection()
        try:
            conn.execute(
                "UPDATE DocGia SET HoTen=?, NgaySinh=?, GioiTinh=?, DiaChi=?, SDT=? "
                "WHERE MaDG=?",
                (data['HoTen'], data['NgaySinh'], data['GioiTinh'],
                 data['DiaChi'], data['SDT'], ma_dg)
            )
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def delete(ma_dg):
        """Xóa độc giả."""
        conn = get_connection()
        try:
            # Kiểm tra độc giả có đang mượn sách không
            borrowed = conn.execute(
                "SELECT COUNT(*) as cnt FROM MuonSach m "
                "JOIN ChiTietMuon ct ON m.MaMuon = ct.MaMuon "
                "WHERE m.MaDG=? AND ct.TrangThai='Đang mượn'",
                (ma_dg,)
            ).fetchone()
            if borrowed['cnt'] > 0:
                raise Exception("Không thể xóa độc giả đang mượn sách!")

            # Xóa các phiếu mượn liên quan
            muon_list = conn.execute(
                "SELECT MaMuon FROM MuonSach WHERE MaDG=?", (ma_dg,)
            ).fetchall()
            for m in muon_list:
                conn.execute("DELETE FROM ChiTietMuon WHERE MaMuon=?", (m['MaMuon'],))
            conn.execute("DELETE FROM MuonSach WHERE MaDG=?", (ma_dg,))
            conn.execute("DELETE FROM DocGia WHERE MaDG=?", (ma_dg,))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def search(keyword):
        """Tìm kiếm độc giả theo tên hoặc mã."""
        conn = get_connection()
        readers = conn.execute(
            "SELECT * FROM DocGia WHERE HoTen LIKE ? OR MaDG LIKE ? OR SDT LIKE ?",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        ).fetchall()
        conn.close()
        return [dict(r) for r in readers]

    @staticmethod
    def generate_id():
        """Tự động sinh mã độc giả tiếp theo."""
        conn = get_connection()
        result = conn.execute(
            "SELECT MaDG FROM DocGia ORDER BY MaDG DESC LIMIT 1"
        ).fetchone()
        conn.close()
        if result:
            num = int(result['MaDG'][2:]) + 1
            return f"DG{num:03d}"
        return "DG001"
