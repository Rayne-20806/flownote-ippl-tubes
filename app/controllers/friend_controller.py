from typing import List, Dict, Any

class FriendController:
    """
    Controller untuk menangani use case UC-12: Manajemen Relasi Pertemanan Antar Pengguna.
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
