from typing import List

class Keranjang:
    """
    Entitas keranjang belanja (Cart) pengguna pada modul Digital Store.
    """
    def __init__(
        self,
        idKeranjang: str,
        idPengguna: str,
        totalItem: int = 0,
        subtotalHarga: float = 0.0,
        listIdProduk: List[str] = None
    ) -> None:
        self.__idKeranjang: str = idKeranjang
        self.__idPengguna: str = idPengguna
        self.__totalItem: int = totalItem
        self.__subtotalHarga: float = subtotalHarga
        self.__listIdProduk: List[str] = listIdProduk if listIdProduk is not None else []

    # --- GETTER & SETTER ---
    def getIdKeranjang(self) -> str:
        pass

    def getIdPengguna(self) -> str:
        pass

    def getTotalItem(self) -> int:
        pass

    def getSubtotalHarga(self) -> float:
        pass

    def getListIdProduk(self) -> List[str]:
        pass

    def tambahIdProduk(self, idProduk: str) -> None:
        pass

    def hapusIdProduk(self, idProduk: str) -> None:
        pass

    def hitungSubtotalInternal(self, hargaList: List[float]) -> None:
        pass

    def clearKeranjang(self) -> None:
        pass
