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
        return self.__idKeranjang

    def getIdPengguna(self) -> str:
        return self.__idPengguna

    def getTotalItem(self) -> int:
        return self.__totalItem

    def getSubtotalHarga(self) -> float:
        return self.__subtotalHarga

    def getListIdProduk(self) -> List[str]:
        return list(self.__listIdProduk)

    def tambahIdProduk(self, idProduk: str) -> None:
        if idProduk and idProduk not in self.__listIdProduk:
            self.__listIdProduk.append(idProduk)
            self.__totalItem = len(self.__listIdProduk)

    def hapusIdProduk(self, idProduk: str) -> None:
        self.__listIdProduk = [x for x in self.__listIdProduk if x != idProduk]
        self.__totalItem = len(self.__listIdProduk)

    def hitungSubtotalInternal(self, hargaList: List[float]) -> None:
        self.__subtotalHarga = float(sum(float(h or 0.0) for h in hargaList))

    def clearKeranjang(self) -> None:
        self.__listIdProduk = []
        self.__totalItem = 0
        self.__subtotalHarga = 0.0
