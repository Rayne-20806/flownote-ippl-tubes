from datetime import datetime

class TugasTodo:
    """
    Entitas daftar tugas harian dan checklist to-do pengguna.
    """
    def __init__(
        self,
        idTugas: str,
        idPengguna: str,
        isiTugas: str,
        isSelesai: bool = False,
        tglDibuat: datetime = None
    ) -> None:
        self.__idTugas: str = idTugas
        self.__idPengguna: str = idPengguna
        self.__isiTugas: str = isiTugas
        self.__isSelesai: bool = isSelesai
        self.__tglDibuat: datetime = tglDibuat

    # --- GETTER & SETTER ---
    def getIdTugas(self) -> str:
        pass

    def getIdPengguna(self) -> str:
        pass

    def getIsiTugas(self) -> str:
        pass

    def setIsiTugas(self, isi: str) -> None:
        pass

    def getStatusTugas(self) -> bool:
        pass

    def setStatusSelesai(self, status: bool) -> None:
        pass

    def getTglDibuat(self) -> datetime:
        pass
