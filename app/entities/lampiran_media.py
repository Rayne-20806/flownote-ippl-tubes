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
        return self.__idMedia

    def getIdCatatan(self) -> str:
        return self.__idCatatan

    def getNamaFile(self) -> str:
        return self.__namaFile

    def setNamaFile(self, nama: str) -> None:
        self.__namaFile = nama

    def getTipeFile(self) -> str:
        return self.__tipeFile

    def getPathLokasiLokal(self) -> str:
        return self.__pathLokasiLokal

    def setPathLokasiLokal(self, path: str) -> None:
        self.__pathLokasiLokal = path

    def getUkuranFile(self) -> float:
        return self.__ukuranFile

    def getDetailMedia(self) -> Dict[str, Any]:
        return {
            "idMedia": self.__idMedia,
            "idCatatan": self.__idCatatan,
            "NamaFile": self.__namaFile,
            "TipeFile": self.__tipeFile,
            "PathLokasi": self.__pathLokasiLokal,
            "ukuranFile": self.__ukuranFile,
        }
