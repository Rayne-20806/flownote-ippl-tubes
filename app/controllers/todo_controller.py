# ==============================================================================
# FlowNote v2.0 - To-Do List Controller (UC-06)
# Pengelolaan Daftar Tugas Terstruktur, Checklist, & Progres Akademik
# Ref Desain: Gambar 4.1 (Figma & SKPL Bab 4.1)
# ==============================================================================

from datetime import date
from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify

todo_bp = Blueprint('todo', __name__)

class TodoController:
    """
    Controller untuk menangani use case UC-06: Pengelolaan Daftar Tugas (To-Do List).
    Mempertahankan baseline arsitektur kelas dari artefak Tugas Pekan 6.
    """
    def __init__(self) -> None:
        pass

    def tambahTugas(self, idPengguna: str, deskripsi: str, tenggatWaktu: Optional[date] = None) -> bool:
        """Membuat item tugas to-do baru."""
        pass

    def ubahStatusTugas(self, idTodo: str, status: str) -> bool:
        """Mengubah status tugas (Belum Selesai / Selesai)."""
        pass

    def hapusTugas(self, idTodo: str) -> bool:
        """Menghapus tugas dari daftar to-do."""
        pass

    def getDaftarTugas(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar seluruh to-do pengguna."""
        pass


# ==============================================================================
# DATA DUMMY CLIENT-SIDE (STANDAR REF GAMBAR 4.1 SKPL)
# ==============================================================================

TODO_PROGRESS_DUMMY = {
    "percentage": 60,
    "completed_topics": 3,
    "total_topics": 5,
    "active_count": 2,
    "done_count": 3
}

ACTIVE_TASKS_DUMMY = [
    {
        "id": "TODO-001",
        "title": "1. Komputasi Awan Terdistribusi",
        "subtitle": "Kuliah Semester Ganjil • Modul 1",
        "due_date": "Besok, 23:59",
        "steps_completed": 3,
        "steps_total": 6,
        "tag": "#Kuliah",
        "is_starred": True,
        "is_selected": True,
        "priority_high": False,
        "sub_steps": [
            {"id": "STEP-1", "title": "Review Ulang materi-1", "is_done": True},
            {"id": "STEP-2", "title": "Kerjakan Kuis-1", "is_done": True},
            {"id": "STEP-3", "title": "Kerjakan Tugas-1", "is_done": True},
            {"id": "STEP-4", "title": "Review Materi Pekan-2", "is_done": False},
            {"id": "STEP-5", "title": "Kerjakan Kuis-2", "is_done": False},
            {"id": "STEP-6", "title": "Submit Laporan Lab Praktikum", "is_done": False}
        ],
        "tenggat_waktu": "Besok, 23:59 WIB",
        "ingatkan_saya": "Besok pukul 09:00 WIB",
        "ulangi": "Jangan ulangi",
        "catatan_tambahan": "Repository tugas: github.com/flownote/distributed-cloud-lab. Batas upload di LMS sebelum tengah malam.",
        "dibuat_pada": "Selasa, 15 Okt"
    },
    {
        "id": "TODO-002",
        "title": "2. Finalisasi Bab 3 Metodologi Penelitian",
        "subtitle": "Tugas Akhir Skripsi • Bab 3",
        "due_date": "28 Des",
        "steps_completed": 1,
        "steps_total": 3,
        "tag": "#Skripsi",
        "is_starred": False,
        "is_selected": False,
        "priority_high": True,
        "sub_steps": [
            {"id": "STEP-21", "title": "Penyusunan instrumen kuesioner", "is_done": True},
            {"id": "STEP-22", "title": "Uji validitas dan reliabilitas instrumen", "is_done": False},
            {"id": "STEP-23", "title": "Konsultasi BAB 3 ke Dosen Pembimbing", "is_done": False}
        ],
        "tenggat_waktu": "28 Des 2026, 17:00 WIB",
        "ingatkan_saya": "27 Des pukul 08:00 WIB",
        "ulangi": "Jangan ulangi",
        "catatan_tambahan": "Pastikan format sitasi IEEE dan cek similarity Turnitin di bawah 20%.",
        "dibuat_pada": "Kamis, 17 Okt"
    },
    {
        "id": "TODO-003",
        "title": "3. Beli buku referensi APPL & Software Design",
        "subtitle": "Pengembangan Akademik Mandiri",
        "due_date": "30 Des",
        "steps_completed": 0,
        "steps_total": 2,
        "tag": "#APPL",
        "is_starred": True,
        "is_selected": False,
        "priority_high": False,
        "sub_steps": [
            {"id": "STEP-31", "title": "Cek ketersediaan di Tokopedia/Gramedia", "is_done": False},
            {"id": "STEP-32", "title": "Bandingkan harga e-book vs cetak", "is_done": False}
        ],
        "tenggat_waktu": "30 Des 2026, 21:00 WIB",
        "ingatkan_saya": "29 Des pukul 10:00 WIB",
        "ulangi": "Jangan ulangi",
        "catatan_tambahan": "Judul: Clean Architecture oleh Robert C. Martin edisi terbaru.",
        "dibuat_pada": "Senin, 19 Okt"
    }
]

COMPLETED_TASKS_DUMMY = [
    {
        "id": "TODO-DONE-1",
        "title": "Merapikan catatan kuliah pekan 1–4",
        "time": "Kemarin"
    },
    {
        "id": "TODO-DONE-2",
        "title": "Review pull request modul autentikasi JWT",
        "time": "24 Des"
    },
    {
        "id": "TODO-DONE-3",
        "title": "Konsultasi draft artikel jurnal riset",
        "time": "22 Des"
    }
]


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@todo_bp.before_request
def require_login():
    """
    Memastikan seluruh rute modul To-Do List hanya dapat diakses
    oleh pengguna yang memiliki sesi aktif ('user' in session).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER)
# ==============================================================================

@todo_bp.route('/todo', methods=['GET'])
def todo_page():
    """Menampilkan halaman utama To-Do List (UC-06)."""
    return render_template(
        'planner/todo.html',
        progress=TODO_PROGRESS_DUMMY,
        tasks=ACTIVE_TASKS_DUMMY,
        completed_tasks=COMPLETED_TASKS_DUMMY,
        selected_task=ACTIVE_TASKS_DUMMY[0]
    )
