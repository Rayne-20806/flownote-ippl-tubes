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
        return self.__idTugas

    def getIdPengguna(self) -> str:
        return self.__idPengguna

    def getIsiTugas(self) -> str:
        return self.__isiTugas

    def setIsiTugas(self, isi: str) -> None:
        self.__isiTugas = isi

    def getStatusTugas(self) -> bool:
        return self.__isSelesai

    def setStatusSelesai(self, status: bool) -> None:
        self.__isSelesai = bool(status)

    def getTglDibuat(self) -> datetime:
        return self.__tglDibuat
