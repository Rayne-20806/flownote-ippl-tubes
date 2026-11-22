# ==============================================================================
# FlowNote v2.0 - Calendar & Agenda Controller (UC-07)
# Sinkronisasi Kalender Akademik, Penjadwalan Sesi, & Batas Tenggat
# Ref Desain: Gambar 5.1 (Figma & SKPL Bab 4.1)
# ==============================================================================

from datetime import date, time
from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify

calendar_bp = Blueprint('calendar', __name__)

class CalendarController:
    """
    Controller untuk menangani use case UC-07: Sinkronisasi Kalender & Agenda Perkuliahan.
    Mempertahankan baseline arsitektur kelas dari artefak Tugas Pekan 6.
    """
    def __init__(self) -> None:
        pass

    def tambahJadwal(self, idPengguna: str, judul: str, tgl: date, jam: Optional[time] = None, deskripsi: str = "") -> bool:
        """Menambahkan jadwal acara/agenda baru ke kalender."""
        pass

    def ubahJadwal(self, idKalender: str, judul: str, tgl: date, jam: Optional[time], deskripsi: str) -> bool:
        """Memperbarui informasi agenda kalender."""
        pass

    def hapusJadwal(self, idKalender: str) -> bool:
        """Menghapus agenda dari kalender."""
        pass

    def getAgendaBulan(self, idPengguna: str, bulan: int, tahun: int) -> List[Dict[str, Any]]:
        """Mengambil seluruh jadwal pengguna pada bulan dan tahun tertentu."""
        pass


# ==============================================================================
# DATA DUMMY CLIENT-SIDE (STANDAR REF GAMBAR 5.1 SKPL)
# ==============================================================================

# Data Kalender Bulan Oktober 2026 (Grid Kalender 35 hari)
CALENDAR_OCTOBER_DAYS = [
    # Baris 1: Transisi September - Oktober
    {"day": 28, "in_month": False, "dots": []},
    {"day": 29, "in_month": False, "dots": []},
    {"day": 30, "in_month": False, "dots": []},
    {"day": 1,  "in_month": True,  "dots": []},
    {"day": 2,  "in_month": True,  "dots": []},
    {"day": 3,  "in_month": True,  "dots": []},
    {"day": 4,  "in_month": True,  "dots": []},
    # Baris 2
    {"day": 5,  "in_month": True,  "dots": ["regular"]},
    {"day": 6,  "in_month": True,  "dots": []},
    {"day": 7,  "in_month": True,  "dots": []},
    {"day": 8,  "in_month": True,  "dots": []},
    {"day": 9,  "in_month": True,  "dots": []},
    {"day": 10, "in_month": True,  "dots": []},
    {"day": 11, "in_month": True,  "dots": []},
    # Baris 3
    {"day": 12, "in_month": True,  "dots": ["regular"]},
    {"day": 13, "in_month": True,  "dots": []},
    {"day": 14, "in_month": True,  "dots": []},
    {"day": 15, "in_month": True,  "dots": ["regular"]},
    {"day": 16, "in_month": True,  "dots": []},
    {"day": 17, "in_month": True,  "dots": []},
    {"day": 18, "in_month": True,  "dots": []},
    # Baris 4 (Hari ini: 20 Oktober dengan 3 titik penanda)
    {"day": 19, "in_month": True,  "dots": []},
    {"day": 20, "in_month": True,  "dots": ["regular", "discussion", "deadline"], "is_selected": True},
    {"day": 21, "in_month": True,  "dots": []},
    {"day": 22, "in_month": True,  "dots": ["regular"]},
    {"day": 23, "in_month": True,  "dots": []},
    {"day": 24, "in_month": True,  "dots": ["deadline"]},
    {"day": 25, "in_month": True,  "dots": []},
    # Baris 5
    {"day": 26, "in_month": True,  "dots": []},
    {"day": 27, "in_month": True,  "dots": []},
    {"day": 28, "in_month": True,  "dots": ["regular"]},
    {"day": 29, "in_month": True,  "dots": []},
    {"day": 30, "in_month": True,  "dots": ["regular"]},
    {"day": 31, "in_month": True,  "dots": []},
    {"day": 1,  "in_month": False, "dots": []},
    # Baris 6 (Bulan Depan / November)
    {"day": 2,  "in_month": False, "dots": []},
    {"day": 3,  "in_month": False, "dots": []},
    {"day": 4,  "in_month": False, "dots": []},
    {"day": 5,  "in_month": False, "dots": []},
    {"day": 6,  "in_month": False, "dots": []},
    {"day": 7,  "in_month": False, "dots": []},
    {"day": 8,  "in_month": False, "dots": []}
]

# Agenda Hari Ini (20 Okt 2026)
AGENDA_TODAY_DUMMY = [
    {
        "id": "EVT-001",
        "time": "08:00 – 10:00",
        "title": "Kuliah IPPL",
        "desc": "Implementasi Pola Perancangan Perangkat Lunak • Lab 302",
        "status_badge": "Selesai",
        "badge_class": "badge-done",
        "category_dot": "#7B3F4B"
    },
    {
        "id": "EVT-002",
        "time": "14:00 – 15:30",
        "title": "Meeting Kelompok 5",
        "desc": "Diskusi Finalisasi Diagram ERD & Arsitektur Cloud",
        "status_badge": "Akan Datang",
        "badge_class": "badge-upcoming",
        "category_dot": "#8E7260"
    },
    {
        "id": "EVT-003",
        "time": "23:59",
        "title": "Deadline Laporan SRS",
        "desc": "Unggah berkas PDF v1.2 ke portal LMS Kampus",
        "status_badge": "Tenggat",
        "badge_class": "badge-deadline",
        "category_dot": "#C53030"
    }
]

# Rangkuman Metrik & Kategori Bulan Oktober 2026
MONTHLY_SUMMARY_DUMMY = {
    "total_agenda": 24,
    "agenda_subtitle": "Tersebar dalam 4 minggu aktif",
    "selesai": 14,
    "mendatang": 10,
    "progres_pct": 58,
    "tenggat_kritis": 3,
    "tenggat_subtitle": "Terdekat: Hari ini 23:59 (SRS)"
}

CATEGORY_BREAKDOWN_DUMMY = [
    {
        "title": "Perkuliahan Reguler",
        "count_badge": "14 Sesi",
        "dot_color": "#7B3F4B",
        "badge_bg": "#F5EFEB",
        "desc": "Perkuliahan tatap muka & teori kelas mingguan sesuai kurikulum program studi."
    },
    {
        "title": "Praktikum & Riset",
        "count_badge": "5 Sesi",
        "dot_color": "#4A5568",
        "badge_bg": "#EDF2F7",
        "desc": "Praktikum laboratorium komputer dan forum diskusi kelompok proyek tugas akhir."
    },
    {
        "title": "Tenggat & Evaluasi",
        "count_badge": "3 Jadwal",
        "dot_color": "#C53030",
        "badge_bg": "#FFF5F5",
        "desc": "Pengunggahan laporan berkas (SRS), kuis daring, dan batas pengumpulan revisi."
    },
    {
        "title": "Konsultasi Dosen",
        "count_badge": "2 Sesi",
        "dot_color": "#D8C7B8",
        "badge_bg": "#F7F3ED",
        "desc": "Bimbingan berkala akademik dengan Dosen PA dan koordinasi proposal riset mandiri."
    }
]


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@calendar_bp.before_request
def require_login():
    """
    Memastikan seluruh rute modul Kalender hanya dapat diakses
    oleh pengguna yang memiliki sesi aktif ('user' in session).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER)
# ==============================================================================

@calendar_bp.route('/calendar', methods=['GET'])
def calendar_page():
    """Menampilkan halaman utama Kalender & Agenda (UC-07)."""
    return render_template(
        'planner/calendar.html',
        month_name="Oktober 2026",
        days=CALENDAR_OCTOBER_DAYS,
        selected_date_label="20 Okt",
        today_agenda=AGENDA_TODAY_DUMMY,
        summary=MONTHLY_SUMMARY_DUMMY,
        categories=CATEGORY_BREAKDOWN_DUMMY
    )
