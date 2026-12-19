from datetime import datetime
from typing import Dict, Any

# Kelas Catatan: Entitas inti dokumen pencatatan pengguna
class Catatan:
    """
    Entitas inti dokumen pencatatan pengguna.
    Terikat komposisi dengan Notebook serta memiliki relasi ke LampiranMedia, Tag, dan EditorTeks.
    """
    # Konstruktor: menginisialisasi atribut private entitas Catatan
    def __init__(
        self,
        idCatatan: str,
        idNotebook: str,
        idPengguna: str,
        judulCatatan: str,
        isiKonten: str,
        tglDibuat: datetime,
        tglDiubah: datetime,
        statusSimpan: str = "Tersimpan"
    ) -> None:
        self.__idCatatan: str = idCatatan
        self.__idNotebook: str = idNotebook
        self.__idPengguna: str = idPengguna
        self.__judulCatatan: str = judulCatatan
        self.__isiKonten: str = isiKonten
        self.__tglDibuat: datetime = tglDibuat
        self.__tglDiubah: datetime = tglDiubah
        self.__statusSimpan: str = statusSimpan

    # --- GETTER & SETTER ---
    def getIdCatatan(self) -> str:
        return self.__idCatatan

    # Getter: mengambil nilai atribut id notebook dari entitas Catatan
    def getIdNotebook(self) -> str:
        return self.__idNotebook

    # Getter: mengambil nilai atribut id pengguna dari entitas Catatan
    def getIdPengguna(self) -> str:
        return self.__idPengguna

    # Getter: mengambil nilai atribut judul catatan dari entitas Catatan
    def getJudulCatatan(self) -> str:
        return self.__judulCatatan

    # Setter: memperbarui nilai atribut judul pada entitas Catatan
    def setJudul(self, judul: str) -> None:
        self.__judulCatatan = judul

    # Getter: mengambil nilai atribut isi konten dari entitas Catatan
    def getIsiKonten(self) -> str:
        return self.__isiKonten

    # Setter: memperbarui nilai atribut isi konten pada entitas Catatan
    def setIsiKonten(self, konten: str) -> None:
        self.__isiKonten = konten

    # Setter: memperbarui nilai atribut notebook id pada entitas Catatan
    def setNotebookId(self, idNotebook: str) -> None:
        self.__idNotebook = idNotebook

    # Memperbarui timestamp perubahan terakhir (tglDiubah) saat isi catatan disunting
    def updateTglDiubah(self, tgl: datetime) -> None:
        self.__tglDiubah = tgl

    # Getter: mengambil nilai atribut status simpan dari entitas Catatan
    def getStatusSimpan(self) -> str:
        return self.__statusSimpan

    # Setter: memperbarui nilai atribut status simpan pada entitas Catatan
    def setStatusSimpan(self, status: str) -> None:
        self.__statusSimpan = status

    # Mengembalikan ringkasan lengkap data entitas Catatan dalam bentuk dictionary
    def getDetailCatatan(self) -> Dict[str, Any]:
        return {
            "idCatatan": self.__idCatatan,
            "idNotebook": self.__idNotebook,
            "idPengguna": self.__idPengguna,
            "judulCatatan": self.__judulCatatan,
            "isiKonten": self.__isiKonten,
            "tglDibuat": self.__tglDibuat,
            "tglDiubah": self.__tglDiubah,
            "statusSimpan": self.__statusSimpan,
        }
