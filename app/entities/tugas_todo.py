from datetime import datetime

# Kelas TugasTodo: Entitas daftar tugas harian dan checklist to-do pengguna
class TugasTodo:
    """
    Entitas daftar tugas harian dan checklist to-do pengguna.
    """
    # Konstruktor: menginisialisasi atribut private entitas TugasTodo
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

    # Getter: mengambil nilai atribut id pengguna dari entitas TugasTodo
    def getIdPengguna(self) -> str:
        return self.__idPengguna

    # Getter: mengambil nilai atribut isi tugas dari entitas TugasTodo
    def getIsiTugas(self) -> str:
        return self.__isiTugas

    # Setter: memperbarui nilai atribut isi tugas pada entitas TugasTodo
    def setIsiTugas(self, isi: str) -> None:
        self.__isiTugas = isi

    # Getter: mengambil nilai atribut status tugas dari entitas TugasTodo
    def getStatusTugas(self) -> bool:
        return self.__isSelesai

    # Setter: memperbarui nilai atribut status selesai pada entitas TugasTodo
    def setStatusSelesai(self, status: bool) -> None:
        self.__isSelesai = bool(status)

    # Getter: mengambil nilai atribut tgl dibuat dari entitas TugasTodo
    def getTglDibuat(self) -> datetime:
        return self.__tglDibuat
