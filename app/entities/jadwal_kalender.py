from datetime import datetime

# Kelas JadwalKalender: Entitas agenda kegiatan dan pengingat tanggal pada kalender pengguna
class JadwalKalender:
    """
    Entitas agenda kegiatan dan pengingat tanggal pada kalender pengguna.
    """
    # Konstruktor: menginisialisasi atribut private entitas JadwalKalender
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

    # Getter: mengambil nilai atribut id pengguna dari entitas JadwalKalender
    def getIdPengguna(self) -> str:
        return self.__idPengguna

    # Getter: mengambil nilai atribut judul kegiatan dari entitas JadwalKalender
    def getJudulKegiatan(self) -> str:
        return self.__judulKegiatan

    # Setter: memperbarui nilai atribut judul kegiatan pada entitas JadwalKalender
    def setJudulKegiatan(self, judul: str) -> None:
        self.__judulKegiatan = judul

    # Getter: mengambil nilai atribut tanggal jadwal dari entitas JadwalKalender
    def getTanggalJadwal(self) -> datetime:
        return self.__tanggalJadwal

    # Setter: memperbarui nilai atribut tanggal jadwal pada entitas JadwalKalender
    def setTanggalJadwal(self, tgl: datetime) -> None:
        self.__tanggalJadwal = tgl

    # Getter: mengambil nilai atribut pengingat aktif dari entitas JadwalKalender
    def getPengingatAktif(self) -> bool:
        return self.__pengingatAktif

    # Setter: memperbarui nilai atribut status pengingat pada entitas JadwalKalender
    def setStatusPengingat(self, status: bool) -> None:
        self.__pengingatAktif = bool(status)
