from datetime import datetime

# Kelas LogBackup: Entitas pencatatan log riwayat pencadangan dan pemulihan database oleh Administrator
class LogBackup:
    """
    Entitas pencatatan log riwayat pencadangan dan pemulihan database oleh Administrator.
    """
    # Konstruktor: menginisialisasi atribut private entitas LogBackup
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

    # Getter: mengambil nilai atribut id admin dari entitas LogBackup
    def getIdAdmin(self) -> str:
        return self.__idAdmin

    # Getter: mengambil nilai atribut waktu backup dari entitas LogBackup
    def getWaktuBackup(self) -> datetime:
        return self.__waktuBackup

    # Setter: memperbarui nilai atribut waktu backup pada entitas LogBackup
    def setWaktuBackup(self, waktu: datetime) -> None:
        self.__waktuBackup = waktu

    # Getter: mengambil nilai atribut lokasi file backup dari entitas LogBackup
    def getLokasiFileBackup(self) -> str:
        return self.__lokasiFileBackup

    # Setter: memperbarui nilai atribut lokasi file pada entitas LogBackup
    def setLokasiFile(self, lokasi: str) -> None:
        self.__lokasiFileBackup = lokasi

    # Getter: mengambil nilai atribut status sukses dari entitas LogBackup
    def getStatusSukses(self) -> bool:
        return self.__statusSukses

    # Setter: memperbarui nilai atribut status sukses pada entitas LogBackup
    def setStatusSukses(self, status: bool) -> None:
        self.__statusSukses = bool(status)
