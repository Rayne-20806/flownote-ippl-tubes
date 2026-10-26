from typing import Dict, Any

class LampiranMedia:
    """
    Entitas berkas media lampiran (gambar/video) pada catatan.
    """
    def __init__(
        self,
        idMedia: str,
        idCatatan: str,
        namaFile: str,
        tipeFile: str,
        pathLokasiLokal: str,
        ukuranFile: float
    ) -> None:
        self.__idMedia: str = idMedia
        self.__idCatatan: str = idCatatan
        self.__namaFile: str = namaFile
        self.__tipeFile: str = tipeFile
        self.__pathLokasiLokal: str = pathLokasiLokal
        self.__ukuranFile: float = ukuranFile

    # --- GETTER & SETTER ---
    def getIdMedia(self) -> str:
        pass

    def getIdCatatan(self) -> str:
        pass

    def getNamaFile(self) -> str:
        pass

    def setNamaFile(self, nama: str) -> None:
        pass

    def getTipeFile(self) -> str:
        pass

    def getPathLokasiLokal(self) -> str:
        pass

    def setPathLokasiLokal(self, path: str) -> None:
        pass

    def getUkuranFile(self) -> float:
        pass

    def getDetailMedia(self) -> Dict[str, Any]:
        pass
