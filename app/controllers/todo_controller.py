from datetime import date
from typing import List, Dict, Any, Optional

class TodoController:
    """
    Controller untuk menangani use case UC-07: Pengelolaan Daftar Tugas (To-Do List).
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
