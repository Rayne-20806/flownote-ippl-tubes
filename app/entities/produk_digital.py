from typing import Dict, Any

class ProdukDigital:
    """
    Entitas katalog produk template digital dan paket langganan (Digital Store).
    """
    def __init__(
        self,
        idProduk: str,
        namaProduk: str,
        deskripsi: str,
        harga: float,
        statusTersedia: bool = True,
        fileTemplateUrl: str = ""
    ) -> None:
        self.__idProduk: str = idProduk
        self.__namaProduk: str = namaProduk
        self.__deskripsi: str = deskripsi
        self.__harga: float = harga
        self.__statusTersedia: bool = statusTersedia
        self.__fileTemplateUrl: str = fileTemplateUrl

    # --- GETTER & SETTER ---
    def getIdProduk(self) -> str:
        pass

    def getNamaProduk(self) -> str:
        pass

    def getDeskripsi(self) -> str:
        pass

    def getHarga(self) -> float:
        pass

    def setHarga(self, harga: float) -> None:
        pass

    def getStatusTersedia(self) -> bool:
        pass

    def setStatusTersedia(self, status: bool) -> None:
        pass

    def getFileTemplateUrl(self) -> str:
        pass

    def setFileUrl(self, url: str) -> None:
        pass

    def getDetailProduk(self) -> Dict[str, Any]:
        pass
