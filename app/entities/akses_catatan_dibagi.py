from datetime import datetime
from typing import Optional, Dict, Any

class AksesCatatanDibagi:
    """
    Entitas Akses Catatan Dibagi untuk pembagian hak akses (READ / WRITE)
    kepada pengguna lain atas suatu Catatan.
    """
    def __init__(
        self,
        idAkses: str,
        idCatatan: str,
        idPenggunaPenerima: str,
        hakAkses: str,
        tglDibagikan: Optional[datetime] = None
    ) -> None:
        self.__idAkses: str = idAkses
        self.__idCatatan: str = idCatatan
        self.__idPenggunaPenerima: str = idPenggunaPenerima
        self.__hakAkses: str = hakAkses
        self.__tglDibagikan: Optional[datetime] = tglDibagikan

    # --- GETTER & SETTER ---
    def getIdAkses(self) -> str:
        return self.__idAkses

    def getIdCatatan(self) -> str:
        return self.__idCatatan

    def getIdPenggunaPenerima(self) -> str:
        return self.__idPenggunaPenerima

    def getHakAkses(self) -> str:
        return self.__hakAkses

    def setTglDibagikan(self, tgl: datetime) -> None:
        self.__tglDibagikan = tgl

    def getDetailAkses(self) -> Dict[str, Any]:
        return {
            "idAkses": self.__idAkses,
            "idCatatan": self.__idCatatan,
            "idPenggunaPenerima": self.__idPenggunaPenerima,
            "hakAkses": self.__hakAkses,
            "tglDibagikan": self.__tglDibagikan,
        }
