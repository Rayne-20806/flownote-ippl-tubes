from datetime import datetime
from typing import Dict, Any

class Catatan:
    """
    Entitas inti dokumen pencatatan pengguna.
    Terikat komposisi dengan Notebook serta memiliki relasi ke LampiranMedia, Tag, dan EditorTeks.
    """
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

    def getIdNotebook(self) -> str:
        return self.__idNotebook

    def getIdPengguna(self) -> str:
        return self.__idPengguna

    def getJudulCatatan(self) -> str:
        return self.__judulCatatan

    def setJudul(self, judul: str) -> None:
        self.__judulCatatan = judul

    def getIsiKonten(self) -> str:
        return self.__isiKonten

    def setIsiKonten(self, konten: str) -> None:
        self.__isiKonten = konten

    def setNotebookId(self, idNotebook: str) -> None:
        self.__idNotebook = idNotebook

    def updateTglDiubah(self, tgl: datetime) -> None:
        self.__tglDiubah = tgl

    def getStatusSimpan(self) -> str:
        return self.__statusSimpan

    def setStatusSimpan(self, status: str) -> None:
        self.__statusSimpan = status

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
