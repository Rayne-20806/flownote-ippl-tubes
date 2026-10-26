from datetime import datetime

class LogBackup:
    """
    Entitas pencatatan log riwayat pencadangan dan pemulihan database oleh Administrator.
    """
    def __init__(
        self,
        idLog: str,
        idAdmin: str,
        waktuBackup: datetime,
        lokasiFileBackup: str,
        statusSukses: bool = True
    ) -> None:
        self.__idLog: str = idLog
        self.__idAdmin: str = idAdmin
        self.__waktuBackup: datetime = waktuBackup
        self.__lokasiFileBackup: str = lokasiFileBackup
        self.__statusSukses: bool = statusSukses

    # --- GETTER & SETTER ---
    def getIdLog(self) -> str:
        pass

    def getIdAdmin(self) -> str:
        pass

    def getWaktuBackup(self) -> datetime:
        pass

    def setWaktuBackup(self, waktu: datetime) -> None:
        pass

    def getLokasiFileBackup(self) -> str:
        pass

    def setLokasiFile(self, lokasi: str) -> None:
        pass

    def getStatusSukses(self) -> bool:
        pass

    def setStatusSukses(self, status: bool) -> None:
        pass
