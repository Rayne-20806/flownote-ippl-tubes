# ==============================================================================
# FlowNote v2.0 - MySQL Database Connection Manager
# Modul ini mengelola koneksi langsung ke DBMS MySQL untuk Entity Layer
# ==============================================================================

from contextlib import contextmanager
import pymysql
from pymysql.cursors import DictCursor
from config.settings import Config


# Membuka dan mengembalikan objek koneksi database MySQL baru
def get_db_connection(autocommit: bool = True):
    """
    Membuka dan mengembalikan objek koneksi database MySQL baru.
    Koneksi menggunakan cursor dictionary (DictCursor) agar baris data dibaca sebagai dictionary.
    """
    return pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        cursorclass=DictCursor,
        autocommit=autocommit,
        charset="utf8mb4",
        connect_timeout=10,
        # Sinkronkan zona waktu sesi MySQL (NOW()/CURRENT_TIMESTAMP) ke WIB (+07:00)
        init_command="SET time_zone = '+07:00'",
    )


# Context manager transaksi atomik (autocommit=False)
@contextmanager
def db_transaction():
    """
    Context manager transaksi atomik (autocommit=False).
    Otomatis commit saat blok sukses dan rollback saat terjadi exception.
    """
    conn = get_db_connection(autocommit=False)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
