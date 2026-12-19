from datetime import datetime
from typing import Dict, Any

# Kelas Notebook: Entitas pengelompokan catatan pengguna
class Notebook:
    """
    Entitas pengelompokan catatan pengguna.
    Memiliki relasi komposisi 1:N terhadap Catatan.
    """
    # Konstruktor: menginisialisasi atribut private entitas Notebook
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
        return self.__idNotebook

    # Getter: mengambil nilai atribut id pengguna dari entitas Notebook
    def getIdPengguna(self) -> str:
        return self.__idPengguna

    # Getter: mengambil nilai atribut nama notebook dari entitas Notebook
    def getNamaNotebook(self) -> str:
        return self.__namaNotebook

    # Setter: memperbarui nilai atribut nama notebook pada entitas Notebook
    def setNamaNotebook(self, nama: str) -> None:
        self.__namaNotebook = nama

    # Menambah penghitung jumlah catatan (+1) di dalam folder Notebook
    def incrementJumlahCatatan(self) -> None:
        self.__jumlahCatatan += 1

    # Mengurangi penghitung jumlah catatan (-1, minimum 0) saat catatan dihapus atau dipindahkan
    def decrementJumlahCatatan(self) -> None:
        self.__jumlahCatatan = max(0, self.__jumlahCatatan - 1)

    # Mengembalikan ringkasan lengkap data entitas Notebook dalam bentuk dictionary
    def getDetailNotebook(self) -> Dict[str, Any]:
        return {
            "idNotebook": self.__idNotebook,
            "idPengguna": self.__idPengguna,
            "NamaNotebook": self.__namaNotebook,
            "tanggalDibuat": self.__tanggalDibuat,
            "jumlahCatatan": self.__jumlahCatatan,
        }
