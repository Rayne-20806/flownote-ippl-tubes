# ==============================================================================
# FlowNote v2.0 - Tag & Label Controller (UC-05)
# Manajemen Taksonomi Tag, Frekuensi Penggunaan, & Konsolidasi Label Catatan
# Ref Desain: Gambar 6.1 (Figma & SKPL Bab 4.1)
# ==============================================================================

from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify

tag_bp = Blueprint('tag', __name__)

class TagController:
    """
    Controller untuk menangani use case UC-05: Pelabelan Tag pada Catatan.
    Mempertahankan baseline arsitektur kelas dari artefak Tugas Pekan 6.
    """
    def __init__(self) -> None:
        pass

    def pasangTag(self, idCatatan: str, idPengguna: str, namaTag: str) -> bool:
        """Menautkan tag baru ke dalam catatan."""
        pass

    def hapusTag(self, idTag: str) -> bool:
        """Menghapus tag dari catatan."""
        pass

    def getTagByCatatan(self, idCatatan: str) -> List[Dict[str, Any]]:
        """Mengambil daftar tag aktif pada suatu catatan."""
        pass


# ==============================================================================
# DATA DUMMY CLIENT-SIDE (STANDAR REF GAMBAR 6.1 SKPL)
# ==============================================================================

TAGS_REGISTERED_DUMMY: List[Dict[str, Any]] = [
    {
        "id": "TAG-001",
        "name": "#Algoritma",
        "color": "#7B3F4B",
        "notebook": "Notebook: Kuliah Semester 5",
        "count": 15,
        "last_used": "2 jam yang lalu",
        "category": "populer"
    },
    {
        "id": "TAG-002",
        "name": "#Tugas_Akhir",
        "color": "#4B6B94",
        "notebook": "Notebook: Riset & Publikasi",
        "count": 8,
        "last_used": "Kemarin, 16:45",
        "category": "medium"
    },
    {
        "id": "TAG-003",
        "name": "#Referensi_Buku",
        "color": "#5E8256",
        "notebook": "Notebook: Literatur Ilmiah",
        "count": 4,
        "last_used": "18 Okt 2026",
        "category": "medium"
    },
    {
        "id": "TAG-004",
        "name": "#Seminar_Proposal",
        "color": "#D98236",
        "notebook": "Notebook: Kuliah",
        "count": 11,
        "last_used": "3 hari yang lalu",
        "category": "populer"
    },
    {
        "id": "TAG-005",
        "name": "#Machine_Learning",
        "color": "#7A4B94",
        "notebook": "Notebook: Komputasi Cerdas",
        "count": 19,
        "last_used": "Hari ini, 09:12",
        "category": "populer"
    },
    {
        "id": "TAG-006",
        "name": "#Sistem_Terdistribusi",
        "color": "#B8860B",
        "notebook": "Notebook: Kuliah",
        "count": 6,
        "last_used": "14 Okt 2026",
        "category": "medium"
    }
]

TAGS_STATISTICS_DUMMY = {
    "most_popular": {
        "name": "#Machine_Learning",
        "count": 19
    },
    "avg_per_note": 2.4,
    "unused_tags_count": 0,
    "rankings": [
        {"name": "#Machine_Learning", "count": 19, "pct": 95, "color": "#7A4B94"},
        {"name": "#Algoritma", "count": 15, "pct": 75, "color": "#7B3F4B"},
        {"name": "#Seminar_Proposal", "count": 11, "pct": 55, "color": "#D98236"},
        {"name": "#Tugas_Akhir", "count": 8, "pct": 40, "color": "#4B6B94"},
        {"name": "#Sistem_Terdistribusi", "count": 6, "pct": 30, "color": "#B8860B"},
        {"name": "#Referensi_Buku", "count": 4, "pct": 20, "color": "#5E8256"}
    ]
}


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@tag_bp.before_request
def require_login():
    """
    Memastikan seluruh rute modul Tag & Label hanya dapat diakses
    oleh pengguna yang memiliki sesi aktif ('user' in session).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER)
# ==============================================================================

@tag_bp.route('/tags', methods=['GET'])
def tags_page():
    """Menampilkan halaman utama Kelola Tag & Label (UC-05)."""
    return render_template(
        'notes/tags.html',
        tags=TAGS_REGISTERED_DUMMY,
        stats=TAGS_STATISTICS_DUMMY,
        total_tags=18,
        page=1,
        total_pages=3
    )
