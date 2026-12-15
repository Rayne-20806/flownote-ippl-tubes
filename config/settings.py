# ==============================================================================
# FlowNote v2.0 - Application & Database Configuration
# Modul ini memuat variabel environment (.env) dan menyediakan class konfigurasi
# ==============================================================================

import os
from pathlib import Path
from dotenv import load_dotenv

# Muat environment variable dari file .env di root proyek (aman untuk WSGI/Linux)
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Config:
    """Konfigurasi dasar aplikasi web FlowNote v2.0."""
    SECRET_KEY = os.getenv("SECRET_KEY", "default-fallback-secret-key-change-me")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"

    # Konfigurasi Koneksi MySQL (Database Entity Layer)
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "flownote_db")

    # Konfigurasi Email / SMTP (E-Receipt)
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
