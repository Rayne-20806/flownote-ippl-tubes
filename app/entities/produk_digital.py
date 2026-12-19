from typing import Dict, Any

# Kelas ProdukDigital: Entitas katalog produk template digital dan paket langganan (Digital Store)
class ProdukDigital:
    """
    Entitas katalog produk template digital dan paket langganan (Digital Store).
    """
    # Konstruktor: menginisialisasi atribut private entitas ProdukDigital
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

    # Getter: mengambil nilai atribut nama produk dari entitas ProdukDigital
    def getNamaProduk(self) -> str:
        return self.__namaProduk

    # Getter: mengambil nilai atribut deskripsi dari entitas ProdukDigital
    def getDeskripsi(self) -> str:
        return self.__deskripsi

    # Getter: mengambil nilai atribut harga dari entitas ProdukDigital
    def getHarga(self) -> float:
        return self.__harga

    # Setter: memperbarui nilai atribut harga pada entitas ProdukDigital
    def setHarga(self, harga: float) -> None:
        self.__harga = float(harga)

    # Getter: mengambil nilai atribut status tersedia dari entitas ProdukDigital
    def getStatusTersedia(self) -> bool:
        return self.__statusTersedia

    # Setter: memperbarui nilai atribut status tersedia pada entitas ProdukDigital
    def setStatusTersedia(self, status: bool) -> None:
        self.__statusTersedia = bool(status)

    # Getter: mengambil nilai atribut file template url dari entitas ProdukDigital
    def getFileTemplateUrl(self) -> str:
        return self.__fileTemplateUrl

    # Setter: memperbarui nilai atribut file url pada entitas ProdukDigital
    def setFileUrl(self, url: str) -> None:
        self.__fileTemplateUrl = url

    # Mengembalikan ringkasan lengkap data entitas ProdukDigital dalam bentuk dictionary
    def getDetailProduk(self) -> Dict[str, Any]:
        return {
            "idProduk": self.__idProduk,
            "namaProduk": self.__namaProduk,
            "deskripsi": self.__deskripsi,
            "harga": self.__harga,
            "statusTersedia": self.__statusTersedia,
            "fileTemplateUrl": self.__fileTemplateUrl,
        }
