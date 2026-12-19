# ==============================================================================
# FlowNote v2.0 - Application & Database Configuration
# Modul ini memuat variabel environment (.env) dan menyediakan class konfigurasi
# ==============================================================================

import os
from pathlib import Path
from urllib.parse import urlparse
from dotenv import load_dotenv

# Muat environment variable dari file .env di root proyek (aman untuk WSGI/Linux)
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

_mysql_url = os.getenv("MYSQL_URL", "").strip()
_parsed_mysql = urlparse(_mysql_url) if _mysql_url else None


# Membaca konfigurasi database dengan urutan prioritas: variabel lokal DB_*, variabel Railway MYSQL*, lalu parsing MYSQL_URL
def _db_env(primary: str, railway_key: str, url_attr: str, default: str) -> str:
    val = os.getenv(primary)
    if val not in (None, ""):
        return val
    val = os.getenv(railway_key)
    if val not in (None, ""):
        return val
    if _parsed_mysql is not None:
        extracted = getattr(_parsed_mysql, url_attr, None)
        if url_attr == "path" and extracted:
            extracted = extracted.lstrip("/")
        if extracted not in (None, ""):
            return str(extracted)
    return default


# Kelas Config: Konfigurasi dasar aplikasi web FlowNote v2.0
class Config:
    """Konfigurasi dasar aplikasi web FlowNote v2.0."""
    SECRET_KEY = os.getenv("SECRET_KEY", "default-fallback-secret-key-change-me")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"

    # Konfigurasi Koneksi MySQL (prioritas DB_* lokal, otomatis fallback ke variabel Railway MYSQL*)
    DB_HOST = _db_env("DB_HOST", "MYSQLHOST", "hostname", "localhost")
    DB_PORT = int(_db_env("DB_PORT", "MYSQLPORT", "port", "3306"))
    DB_USER = _db_env("DB_USER", "MYSQLUSER", "username", "root")
    DB_PASSWORD = _db_env("DB_PASSWORD", "MYSQLPASSWORD", "password", "")
    DB_NAME = _db_env("DB_NAME", "MYSQLDATABASE", "path", "flownote_db")

    # Konfigurasi Email / SMTP (E-Receipt)
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
