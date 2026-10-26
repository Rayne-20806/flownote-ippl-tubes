from typing import List, Dict, Any

class ShareNotesController:
    """
    Controller untuk menangani use case UC-13: Berbagi Catatan & Manajemen Hak Akses.
    """
    def __init__(self) -> None:
        pass

    def bagikanCatatan(self, idCatatan: str, idPenggunaPenerima: str, hakAkses: str = "READ") -> bool:
        """Memberikan hak akses (READ / WRITE) suatu catatan kepada pengguna lain."""
        pass

    def cabutAkses(self, idAkses: str) -> bool:
        """Mencabut izin akses kolaborasi dari catatan."""
        pass

    def updateHakAkses(self, idAkses: str, hakAksesBaru: str) -> bool:
        """Mengubah izin akses kolaborator (misal dari READ menjadi WRITE)."""
        pass

    def getCatatanDibagikanKeSaya(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar catatan milik pengguna lain yang dibagikan ke pengguna ini."""
        pass
