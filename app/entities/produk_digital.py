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
        return self.__idProduk

    def getNamaProduk(self) -> str:
        return self.__namaProduk

    def getDeskripsi(self) -> str:
        return self.__deskripsi

    def getHarga(self) -> float:
        return self.__harga

    def setHarga(self, harga: float) -> None:
        self.__harga = float(harga)

    def getStatusTersedia(self) -> bool:
        return self.__statusTersedia

    def setStatusTersedia(self, status: bool) -> None:
        self.__statusTersedia = bool(status)

    def getFileTemplateUrl(self) -> str:
        return self.__fileTemplateUrl

    def setFileUrl(self, url: str) -> None:
        self.__fileTemplateUrl = url

    def getDetailProduk(self) -> Dict[str, Any]:
        return {
            "idProduk": self.__idProduk,
            "namaProduk": self.__namaProduk,
            "deskripsi": self.__deskripsi,
            "harga": self.__harga,
            "statusTersedia": self.__statusTersedia,
            "fileTemplateUrl": self.__fileTemplateUrl,
        }
