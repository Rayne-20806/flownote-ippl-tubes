# ==============================================================================
# FlowNote v2.0 - General Helper Functions
# Modul fungsi bantuan umum untuk standarisasi format response JSON, RBAC & ID
# ==============================================================================

import re
import uuid
from functools import wraps
from typing import Optional, Dict, Any
from flask import jsonify, session, redirect, url_for


# Standarisasi format JSON response untuk RESTful API Controller
def api_response(success: bool, message: str, data=None, status_code: int = 200):
    """Standarisasi format JSON response untuk RESTful API Controller."""
    payload = {
        "success": success,
        "message": message,
        "data": data,
    }
    return jsonify(payload), status_code


# Membuat ID entitas unik <= 36 karakter sesuai kolom PK MySQL
def generate_id(prefix: str, length: int = 8) -> str:
    """Membuat ID entitas unik <= 36 karakter sesuai kolom PK MySQL."""
    return f"{prefix}{uuid.uuid4().hex[:length].upper()}"


# Mengubah teks menjadi slug URL-aman (misal 'Riset Skripsi' -> 'riset-skripsi')
def slugify_text(text: str) -> str:
    """Mengubah teks menjadi slug URL-aman (misal 'Riset Skripsi' -> 'riset-skripsi')."""
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", str(text or "").strip().lower())
    return re.sub(r"[-\s]+", "-", cleaned).strip("-") or "notebook"


# Mengambil objek pengguna dari sesi Flask aktif jika valid
def get_current_user() -> Optional[Dict[str, Any]]:
    """Mengambil objek pengguna dari sesi Flask aktif jika valid."""
    user = session.get("user")
    if isinstance(user, dict) and user.get("idPengguna"):
        return user
    return None


# Mengambil idPengguna milik user yang sedang login
def get_current_user_id() -> Optional[str]:
    """Mengambil idPengguna milik user yang sedang login."""
    user = get_current_user()
    return user.get("idPengguna") if user else None


# Memeriksa apakah user login bertipe Admin
def is_admin_user() -> bool:
    """Memeriksa apakah user login bertipe Admin."""
    user = get_current_user()
    return bool(user and str(user.get("tipeAkun", "")).lower() == "admin")


# Decorator pengaman halaman HTML: redirect ke /login bila belum login
def login_required_page(fn):
    """Decorator pengaman halaman HTML: redirect ke /login bila belum login."""
    # Fungsi pembungkus (wrapper) decorator untuk memvalidasi sesi/hak akses sebelum menjalankan rute
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not get_current_user():
            return redirect(url_for("auth.login"))
        return fn(*args, **kwargs)
    return wrapper


# Decorator pengaman endpoint REST JSON: balas 401 bila belum login
def login_required_api(fn):
    """Decorator pengaman endpoint REST JSON: balas 401 bila belum login."""
    # Fungsi pembungkus (wrapper) decorator untuk memvalidasi sesi/hak akses sebelum menjalankan rute
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not get_current_user():
            return api_response(False, "Sesi login diperlukan. Silakan login terlebih dahulu.", status_code=401)
        return fn(*args, **kwargs)
    return wrapper


# Decorator RBAC halaman Admin: tolak pengguna non-Admin
def admin_required_page(fn):
    """Decorator RBAC halaman Admin: tolak pengguna non-Admin."""
    # Fungsi pembungkus (wrapper) decorator untuk memvalidasi sesi/hak akses sebelum menjalankan rute
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            return redirect(url_for("auth.login"))
        if str(user.get("tipeAkun", "")).lower() != "admin":
            return redirect("/dashboard")
        return fn(*args, **kwargs)
    return wrapper


# Decorator RBAC endpoint REST Admin: balas 403 bila bukan Admin
def admin_required_api(fn):
    """Decorator RBAC endpoint REST Admin: balas 403 bila bukan Admin."""
    # Fungsi pembungkus (wrapper) decorator untuk memvalidasi sesi/hak akses sebelum menjalankan rute
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        if str(user.get("tipeAkun", "")).lower() != "admin":
            return api_response(False, "Akses ditolak: Khusus Administrator.", status_code=403)
        return fn(*args, **kwargs)
    return wrapper
