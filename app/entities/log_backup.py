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
        return self.__idLog

    def getIdAdmin(self) -> str:
        return self.__idAdmin

    def getWaktuBackup(self) -> datetime:
        return self.__waktuBackup

    def setWaktuBackup(self, waktu: datetime) -> None:
        self.__waktuBackup = waktu

    def getLokasiFileBackup(self) -> str:
        return self.__lokasiFileBackup

    def setLokasiFile(self, lokasi: str) -> None:
        self.__lokasiFileBackup = lokasi

    def getStatusSukses(self) -> bool:
        return self.__statusSukses

    def setStatusSukses(self, status: bool) -> None:
        self.__statusSukses = bool(status)
