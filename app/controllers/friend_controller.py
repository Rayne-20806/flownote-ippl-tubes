# ==============================================================================
# FlowNote v2.0 - Friend & Community Controller (UC-12)
# Manajemen Relasi Pertemanan Akademik, Permintaan Masuk, & Kolaborasi Riset
# Ref Desain: Gambar 10.1 (Figma & SKPL Bab 4.1)
# ==============================================================================

from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify

friend_bp = Blueprint('friend', __name__)

class FriendController:
    """
    Controller untuk menangani use case UC-12: Manajemen Relasi Pertemanan Antar Pengguna.
    Mempertahankan baseline arsitektur kelas dari artefak Tugas Pekan 6.
    """
    def __init__(self) -> None:
        pass

    def kirimPermintaan(self, idPengirim: str, idPenerima: str) -> bool:
        """Mengirimkan permintaan pertemanan ke pengguna lain."""
        pass

    def responPermintaan(self, idPertemanan: str, terima: bool) -> bool:
        """Menerima atau menolak permintaan pertemanan."""
        pass

    def hapusPertemanan(self, idPertemanan: str) -> bool:
        """Menghapus hubungan pertemanan."""
        pass

    def getDaftarTeman(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar teman aktif pengguna."""
        pass

    def getPermintaanMasuk(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar permintaan pertemanan yang menunggu persetujuan."""
        pass


# ==============================================================================
# DATA DUMMY CLIENT-SIDE (STANDAR REF GAMBAR 10.1 SKPL)
# ==============================================================================

PENDING_REQUESTS_DUMMY: List[Dict[str, Any]] = [
    {
        "id": "REQ-001",
        "name": "Dwi Rahayu",
        "username": "@dwirhy",
        "initials": "DR",
        "prodi": "Teknik Informatika",
        "semester_lab": "Semester 6 • Lab Komputasi Awan",
        "time": "Hari ini"
    }
]

FRIENDS_LIST_DUMMY: List[Dict[str, Any]] = [
    {
        "id": "FR-001",
        "name": "Rizky Al Kahfi",
        "username": "@rizkyalkahfi",
        "initials": "RK",
        "role": "Mahasiswa Informatika",
        "status": "Online",
        "is_online": True,
        "avatar_bg": "#F5EBEB",
        "avatar_color": "#7B3F4B"
    },
    {
        "id": "FR-002",
        "name": "Hafidh Nuruddin",
        "username": "@hafidh_n",
        "initials": "HN",
        "role": "Mahasiswa Informatika",
        "status": "Aktif 1 jam lalu",
        "is_online": False,
        "avatar_bg": "#EFECE8",
        "avatar_color": "#4A3E42"
    },
    {
        "id": "FR-003",
        "name": "Rafael Aditya Nugroho",
        "username": "@rafael_aditya",
        "initials": "RA",
        "role": "Mahasiswa Informatika",
        "status": "Aktif 1 jam lalu",
        "is_online": False,
        "avatar_bg": "#F0EAE1",
        "avatar_color": "#7A5E3F"
    }
]

COMMUNITY_STATS_DUMMY = {
    "shared_notes": 14,
    "active_labs": 3,
    "shared_access": 2
}


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@friend_bp.before_request
def require_login():
    """
    Memastikan seluruh rute modul Komunitas hanya dapat diakses
    oleh pengguna yang memiliki sesi aktif ('user' in session).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER)
# ==============================================================================

@friend_bp.route('/community', methods=['GET'])
def community_page():
    """Menampilkan halaman utama Komunitas & Teman (UC-12)."""
    return render_template(
        'community/friends.html',
        pending_requests=PENDING_REQUESTS_DUMMY,
        friends=FRIENDS_LIST_DUMMY,
        stats=COMMUNITY_STATS_DUMMY
    )
