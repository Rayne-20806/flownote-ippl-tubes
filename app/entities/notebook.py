from datetime import datetime
from typing import Dict, Any

class Notebook:
    """
    Entitas pengelompokan catatan pengguna.
    Memiliki relasi komposisi 1:N terhadap Catatan.
    """
    def __init__(
        self,
        idNotebook: str,
        idPengguna: str,
        namaNotebook: str,
        tanggalDibuat: datetime,
        jumlahCatatan: int = 0
    ) -> None:
        self.__idNotebook: str = idNotebook
        self.__idPengguna: str = idPengguna
        self.__namaNotebook: str = namaNotebook
        self.__tanggalDibuat: datetime = tanggalDibuat
        self.__jumlahCatatan: int = jumlahCatatan

    # --- GETTER & SETTER ---
    def getIdNotebook(self) -> str:
        return self.__idNotebook

    def getIdPengguna(self) -> str:
        return self.__idPengguna

    def getNamaNotebook(self) -> str:
        return self.__namaNotebook

    def setNamaNotebook(self, nama: str) -> None:
        self.__namaNotebook = nama

    def incrementJumlahCatatan(self) -> None:
        self.__jumlahCatatan += 1

    def decrementJumlahCatatan(self) -> None:
        self.__jumlahCatatan = max(0, self.__jumlahCatatan - 1)

    def getDetailNotebook(self) -> Dict[str, Any]:
        return {
            "idNotebook": self.__idNotebook,
            "idPengguna": self.__idPengguna,
            "NamaNotebook": self.__namaNotebook,
            "tanggalDibuat": self.__tanggalDibuat,
            "jumlahCatatan": self.__jumlahCatatan,
        }
