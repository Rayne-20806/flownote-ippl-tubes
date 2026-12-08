from datetime import datetime

class JadwalKalender:
    """
    Entitas agenda kegiatan dan pengingat tanggal pada kalender pengguna.
    """
    def __init__(
        self,
        idJadwal: str,
        idPengguna: str,
        judulKegiatan: str,
        tanggalJadwal: datetime,
        pengingatAktif: bool = True
    ) -> None:
        self.__idJadwal: str = idJadwal
        self.__idPengguna: str = idPengguna
        self.__judulKegiatan: str = judulKegiatan
        self.__tanggalJadwal: datetime = tanggalJadwal
        self.__pengingatAktif: bool = pengingatAktif

    # --- GETTER & SETTER ---
    def getIdJadwal(self) -> str:
        return self.__idJadwal

    def getIdPengguna(self) -> str:
        return self.__idPengguna

    def getJudulKegiatan(self) -> str:
        return self.__judulKegiatan

    def setJudulKegiatan(self, judul: str) -> None:
        self.__judulKegiatan = judul

    def getTanggalJadwal(self) -> datetime:
        return self.__tanggalJadwal

    def setTanggalJadwal(self, tgl: datetime) -> None:
        self.__tanggalJadwal = tgl

    def getPengingatAktif(self) -> bool:
        return self.__pengingatAktif

    def setStatusPengingat(self, status: bool) -> None:
        self.__pengingatAktif = bool(status)
