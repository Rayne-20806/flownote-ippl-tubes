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
        pass

    def getIdCatatan(self) -> str:
        pass

    def getIdPenggunaPenerima(self) -> str:
        pass

    def getHakAkses(self) -> str:
        pass

    def setTglDibagikan(self, tgl: datetime) -> None:
        pass

    def getDetailAkses(self) -> Dict[str, Any]:
        pass
