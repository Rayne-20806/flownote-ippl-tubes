# ==============================================================================
# FlowNote v2.0 - Catatan Controller (UC-04 & UC-02)
# Controller untuk menangani Halaman Semua Catatan dan Text Editor Catatan
# ==============================================================================

from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify

catatan_bp = Blueprint('catatan', __name__)

class CatatanController:
    """
    Controller untuk menangani use case UC-04: Pembuatan, Pengubahan, dan Pengelolaan Catatan.
    """
    def __init__(self) -> None:
        pass

    def buatCatatan(self, idNotebook: str, idPengguna: str, judul: str, isi: str = "") -> Optional[Dict[str, Any]]:
        """Membuat catatan baru di dalam notebook tertentu."""
        pass

    def simpanCatatan(self, idCatatan: str, judul: str, isiKonten: str) -> bool:
        """Menyimpan pembaruan judul dan isi teks catatan (dukungan auto-save)."""
        pass

    def hapusCatatan(self, idCatatan: str) -> bool:
        """Menghapus catatan dan relasi dependensinya."""
        pass

    def getCatatanDetail(self, idCatatan: str) -> Optional[Dict[str, Any]]:
        """Mengambil data lengkap sebuah catatan berserta lampiran dan tag-nya."""
        pass

    def getDaftarCatatanByNotebook(self, idNotebook: str) -> List[Dict[str, Any]]:
        """Mengambil seluruh ringkasan catatan di dalam suatu notebook."""
        pass

    def unggahLampiran(self, idCatatan: str, berkasNama: str, tipe: str, ukuran: int, pathFile: str) -> bool:
        """Mengunggah dan mengaitkan berkas media ke dalam catatan."""
        pass


# ==============================================================================
# DATA DUMMY CLIENT-SIDE (STANDAR REF GAMBAR 3.1 & 3.2 SKPL)
# ==============================================================================

ALL_NOTES_DUMMY: List[Dict[str, Any]] = [
    {
        "id": "NOT-001",
        "slug": "tugas-implementasi-ppl",
        "folder": "Tugas",
        "folder_slug": "tugas",
        "is_pinned": True,
        "is_starred": False,
        "judul": "Tugas Algoritma...",
        "cuplikan": "Implementasi pendekatan memoization vs tabulation untuk memecahkan masalah overlapping subproblems pada graf berarah.",
        "tags": ["#Semester5", "#Algoritma", "#TenggatBesok"],
        "waktu": "Hari ini, 10:00 AM",
        "kata": "842 kata",
        "char_count": 5240
    },
    {
        "id": "NOT-002",
        "slug": "arsitektur-microservices",
        "folder": "Kuliah",
        "folder_slug": "kuliah",
        "is_pinned": False,
        "is_starred": True,
        "judul": "Arsitektur Microservices &...",
        "cuplikan": "Penerapan Apache Kafka untuk decoupled microservices orchestration. Evaluasi konsistensi data eventual vs synchronous gRPC.",
        "tags": ["#Backend", "#SistemTerdistribusi"],
        "waktu": "Kemarin, 16:45",
        "kata": "1.250 kata",
        "char_count": 8100
    },
    {
        "id": "NOT-003",
        "slug": "rangkuman-metodologi-riset",
        "folder": "Riset Skripsi",
        "folder_slug": "riset-skripsi",
        "is_pinned": False,
        "is_starred": True,
        "judul": "Rangkuman Metodologi...",
        "cuplikan": "Catatan komparasi teknik triangulasi sumber vs triangulasi metode dalam studi etnografi digital. Ringkasan protokol wawancara terstruktur.",
        "tags": ["#Skripsi", "#Metopen", "#Kualitatif"],
        "waktu": "12 Okt 2024",
        "kata": "2.100 kata",
        "char_count": 14200
    },
    {
        "id": "NOT-004",
        "slug": "spesifikasi-kebutuhan-sso",
        "folder": "Project",
        "folder_slug": "project",
        "is_pinned": False,
        "is_starred": False,
        "judul": "Spesifikasi Kebutuhan...",
        "cuplikan": "Dokumentasi spesifikasi fungsional modul otentikasi SSO multi-tenant berbasis OpenID Connect, pemetaan token JWT, dan RBAC policy.",
        "tags": ["#Sprint4", "#Dokumentasi", "#Capstone"],
        "waktu": "10 Okt 2024",
        "kata": "3.400 kata",
        "char_count": 22100
    },
    {
        "id": "NOT-005",
        "slug": "catatan-kuliah-basis-data",
        "folder": "Kuliah",
        "folder_slug": "kuliah",
        "is_pinned": False,
        "is_starred": False,
        "judul": "Catatan Kuliah Basis Data...",
        "cuplikan": "Diskusi kompromi Teorema CAP pada CockroachDB vs Cassandra. Mekanisme Raft consensus engine dan trade-off linearizable reads.",
        "tags": ["#Database", "#UjianUTS"],
        "waktu": "08 Okt 2024",
        "kata": "980 kata",
        "char_count": 6450
    },
    {
        "id": "NOT-006",
        "slug": "eksplorasi-fine-tuning-llm",
        "folder": "Riset Skripsi",
        "folder_slug": "riset-skripsi",
        "is_pinned": False,
        "is_starred": False,
        "judul": "Eksplorasi Fine-Tuning LLM",
        "cuplikan": "Pengujian komparasi LoRA vs QLoRA 4-bit quantisation pada model Llama 3 8B. Evaluasi penurunan VRAM utilization saat instruksi fine-tuning.",
        "tags": ["#AI", "#DeepLearning", "#Eksperimen"],
        "waktu": "05 Okt 2024",
        "kata": "1.820 kata",
        "char_count": 11900
    },
    {
        "id": "NOT-007",
        "slug": "review-jurnal-attention-mechanism",
        "folder": "Kuliah",
        "folder_slug": "kuliah",
        "is_pinned": False,
        "is_starred": False,
        "judul": "Review Jurnal: Attention Is All",
        "cuplikan": "Dekomposisi rumus Scaled Dot-Product Attention dan Multi-Head Attention mekanik. Catatan mengenai posisi matriks query, key, dan value.",
        "tags": ["#PaperReview", "#NLP"],
        "waktu": "02 Okt 2024",
        "kata": "1.460 kata",
        "char_count": 9780
    },
    {
        "id": "NOT-008",
        "slug": "weekly-sprint-retrospective",
        "folder": "Project",
        "folder_slug": "project",
        "is_pinned": False,
        "is_starred": False,
        "judul": "Weekly Sprint Retrospective...",
        "cuplikan": "Hasil evaluasi tim developer: bottleneck migrasi skema database relasional telah teratasi. Action item untuk deployment testing staging.",
        "tags": ["#Sprint4", "#Agile", "#TeamSync"],
        "waktu": "28 Sep 2024",
        "kata": "710 kata",
        "char_count": 4800
    },
    {
        "id": "NOT-009",
        "slug": "daily-journal-academic",
        "folder": "Pribadi",
        "folder_slug": "pribadi",
        "is_pinned": False,
        "is_starred": False,
        "judul": "Daily Journal & Academic...",
        "cuplikan": "Refleksi mingguan: menyelesaikan bab 4 buku Designing Data-Intensive Applications. Catatan penting mengenai replikasi multi-leader.",
        "tags": ["#ReadingLog", "#Refleksi"],
        "waktu": "25 Sep 2024",
        "kata": "520 kata",
        "char_count": 3400
    }
]

# Catatan Lengkap untuk Editor Catatan (Ref Gambar 3.2)
ACTIVE_EDITOR_NOTE = {
    "id": "NOT-001",
    "slug": "tugas-implementasi-ppl",
    "folder_name": "Kuliah / Semester 5",
    "sub_section": "Sprint & Tugas PPL",
    "kategori": "DOKUMENTASI ARSITEKTUR PERANGKAT LUNAK",
    "judul": "Tugas Implementasi PPL - Refactoring Arsitektur Bersih",
    "tags": ["#IPPL", "#Semester5", "#CleanArchitecture", "#TugasKelompok"],
    "penulis": "Rahmadi (NIM 1921008)",
    "terakhir_diedit": "Hari ini, 10:45 WIB",
    "estimasi_baca": "3 min baca",
    "status_versi": "Versi Final Mahasiswa",
    "status_simpan": "Tersimpan",
    "total_kata": 450,
    "total_karakter": 3240
}


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@catatan_bp.before_request
def require_login():
    """
    Memastikan seluruh rute modul Catatan hanya dapat diakses
    oleh pengguna yang memiliki sesi aktif ('user' in session).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER)
# ==============================================================================

@catatan_bp.route('/notes', methods=['GET'])
def all_notes():
    """Menampilkan halaman utama Semua Catatan (UC-04)."""
    return render_template(
        'notes/all_notes.html',
        notes=ALL_NOTES_DUMMY,
        total_notes=45
    )

@catatan_bp.route('/notes/<slug>', methods=['GET'])
def editor(slug: str):
    """Menampilkan halaman Text Editor Catatan (UC-02)."""
    # Cari catatan yang sesuai atau fallback ke default aktif
    matching_note = next((n for n in ALL_NOTES_DUMMY if n["slug"] == slug.lower()), None)
    note_data = ACTIVE_EDITOR_NOTE.copy()
    if matching_note:
        note_data["id"] = matching_note["id"]
        note_data["slug"] = matching_note["slug"]
        note_data["judul"] = matching_note["judul"].replace("...", "") if "..." in matching_note["judul"] else matching_note["judul"]
        if matching_note["slug"] == "tugas-implementasi-ppl":
            note_data["judul"] = "Tugas Implementasi PPL - Refactoring Arsitektur Bersih"

    return render_template(
        'notes/editor.html',
        note=note_data
    )
