# ==============================================================================
# FlowNote v2.0 - MySQL Database Connection Manager
# Modul ini mengelola koneksi langsung ke DBMS MySQL untuk Entity Layer
# ==============================================================================

import pymysql
from pymysql.cursors import DictCursor
from config.settings import Config

def get_db_connection():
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
        autocommit=True
    )
