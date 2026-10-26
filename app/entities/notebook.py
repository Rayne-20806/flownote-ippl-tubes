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
        pass

    def getIdPengguna(self) -> str:
        pass

    def getNamaNotebook(self) -> str:
        pass

    def setNamaNotebook(self, nama: str) -> None:
        pass

    def incrementJumlahCatatan(self) -> None:
        pass

    def decrementJumlahCatatan(self) -> None:
        pass

    def getDetailNotebook(self) -> Dict[str, Any]:
        pass
