from typing import List, Dict, Any

class TagController:
    """
    Controller untuk menangani use case UC-05: Pelabelan Tag pada Catatan.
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
