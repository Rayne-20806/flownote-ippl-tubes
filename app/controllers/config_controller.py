from typing import Dict, Any, Optional

class ConfigController:
    """
    Controller untuk menangani use case UC-09: Pengaturan Preferensi Sistem (Tema, Bahasa, Notifikasi).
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
