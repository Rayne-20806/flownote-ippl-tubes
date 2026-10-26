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
        pass

    def getIdPengguna(self) -> str:
        pass

    def getJudulKegiatan(self) -> str:
        pass

    def setJudulKegiatan(self, judul: str) -> None:
        pass

    def getTanggalJadwal(self) -> datetime:
        pass

    def setTanggalJadwal(self, tgl: datetime) -> None:
        pass

    def getPengingatAktif(self) -> bool:
        pass

    def setStatusPengingat(self, status: bool) -> None:
        pass
