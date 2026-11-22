# ==============================================================================
# FlowNote v2.0 - Configuration & Settings Controller (UC-03 & UC-09)
# Preferensi Akun, Penggantian Tema (Light/Dark), & Pengaturan Sistem
# Ref Desain: Gambar 12.1 (Figma & SKPL Bab 4.1)
# ==============================================================================

from typing import Dict, Any, Optional
from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify

config_bp = Blueprint('config', __name__)

class ConfigController:
    """
    Controller untuk menangani use case UC-03 / UC-09: Pengaturan Preferensi Sistem.
    Mempertahankan baseline arsitektur kelas dari artefak Tugas Pekan 6.
    """
    def __init__(self) -> None:
        pass

    def getPengaturan(self, idPengguna: str) -> Optional[Dict[str, Any]]:
        """Mengambil pengaturan preferensi aktif milik pengguna."""
        pass

    def updateTema(self, idPengguna: str, tema: str) -> bool:
        """Memperbarui tema tampilan (Terang / Gelap)."""
        pass

    def updateBahasa(self, idPengguna: str, bahasa: str) -> bool:
        """Memperbarui preferensi bahasa antarmuka."""
        pass

    def toggleNotifikasi(self, idPengguna: str, aktif: bool) -> bool:
        """Mengaktifkan atau menonaktifkan notifikasi email."""
        pass


# ==============================================================================
# DATA DUMMY CLIENT-SIDE (STANDAR REF GAMBAR 12.1 SKPL)
# ==============================================================================

SETTINGS_PROFILE_DUMMY = {
    "nama_lengkap": "Ryan Muhamad Saputra",
    "email_institusi": "ryan@telkom.ac.id",
    "nim": "103112400109",
    "departemen_fakultas": "Teknik Informatika, Fakultas Informatika",
    "initials": "RS",
    "role_badge": "Akademisi",
    "is_verified": True
}

SETTINGS_PREFERENCES_DUMMY = {
    "theme": "light",
    "autosave_enabled": True,
    "notifications_enabled": True,
    "license_tier": "FlowNote Basic",
    "app_version": "v2.0.4",
    "compliance": "ISO/IEC 27001"
}


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@config_bp.before_request
def require_login():
    """
    Memastikan seluruh rute modul Pengaturan hanya dapat diakses
    oleh pengguna yang memiliki sesi aktif ('user' in session).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER)
# ==============================================================================

@config_bp.route('/settings', methods=['GET'])
def settings_page():
    """Menampilkan halaman utama Pengaturan & Konfigurasi Sistem (UC-03)."""
    return render_template(
        'settings/settings.html',
        profile=SETTINGS_PROFILE_DUMMY,
        pref=SETTINGS_PREFERENCES_DUMMY
    )
