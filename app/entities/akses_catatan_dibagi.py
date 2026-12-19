from datetime import datetime
from typing import Optional, Dict, Any

# Kelas AksesCatatanDibagi: Entitas Akses Catatan Dibagi untuk pembagian hak akses (READ / WRITE) kepada pengguna lain atas suatu Catatan
class AksesCatatanDibagi:
    """
    Entitas Akses Catatan Dibagi untuk pembagian hak akses (READ / WRITE)
    kepada pengguna lain atas suatu Catatan.
    """
    # Konstruktor: menginisialisasi atribut private entitas AksesCatatanDibagi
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

    # Getter: mengambil nilai atribut id catatan dari entitas AksesCatatanDibagi
    def getIdCatatan(self) -> str:
        return self.__idCatatan

    # Getter: mengambil nilai atribut id pengguna penerima dari entitas AksesCatatanDibagi
    def getIdPenggunaPenerima(self) -> str:
        return self.__idPenggunaPenerima

    # Getter: mengambil nilai atribut hak akses dari entitas AksesCatatanDibagi
    def getHakAkses(self) -> str:
        return self.__hakAkses

    # Setter: memperbarui nilai atribut tgl dibagikan pada entitas AksesCatatanDibagi
    def setTglDibagikan(self, tgl: datetime) -> None:
        self.__tglDibagikan = tgl

    # Mengembalikan ringkasan lengkap data entitas AksesCatatanDibagi dalam bentuk dictionary
    def getDetailAkses(self) -> Dict[str, Any]:
        return {
            "idAkses": self.__idAkses,
            "idCatatan": self.__idCatatan,
            "idPenggunaPenerima": self.__idPenggunaPenerima,
            "hakAkses": self.__hakAkses,
            "tglDibagikan": self.__tglDibagikan,
        }
