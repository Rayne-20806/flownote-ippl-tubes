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
        pass

    def getIdNotebook(self) -> str:
        pass

    def getIdPengguna(self) -> str:
        pass

    def getJudulCatatan(self) -> str:
        pass

    def setJudul(self, judul: str) -> None:
        pass

    def getIsiKonten(self) -> str:
        pass

    def setIsiKonten(self, konten: str) -> None:
        pass

    def setNotebookId(self, idNotebook: str) -> None:
        pass

    def updateTglDiubah(self, tgl: datetime) -> None:
        pass

    def getStatusSimpan(self) -> str:
        pass

    def setStatusSimpan(self, status: str) -> None:
        pass

    def getDetailCatatan(self) -> Dict[str, Any]:
        pass
