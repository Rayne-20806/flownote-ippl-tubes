from typing import List, Dict, Any

class SearchController:
    """
    Controller untuk menangani use case UC-06: Pencarian Global Catatan dan Filter Tag.
    """
    def __init__(self) -> None:
        pass

    def cariCatatan(self, idPengguna: str, kataKunci: str) -> List[Dict[str, Any]]:
        """Mencari catatan berdasarkan kecocokan judul dan teks konten."""
        pass

    def filterByTag(self, idPengguna: str, namaTag: str) -> List[Dict[str, Any]]:
        """Menampilkan daftar catatan yang memiliki tag tertentu."""
        pass
