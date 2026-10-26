from typing import List, Dict, Any, Optional

class StoreController:
    """
    Controller untuk menangani use case UC-10: Katalog Marketplace Template Digital.
    """
    def __init__(self) -> None:
        pass

    def getKatalogProduk(self, kategori: Optional[str] = None) -> List[Dict[str, Any]]:
        """Mengambil daftar seluruh template digital yang tersedia di store."""
        pass

    def getDetailProduk(self, idProduk: str) -> Optional[Dict[str, Any]]:
        """Mengambil rincian spesifikasi dan harga suatu template digital."""
        pass

    def cariProduk(self, keyword: str) -> List[Dict[str, Any]]:
        """Mencari template catatan berdasarkan judul atau kategori."""
        pass
