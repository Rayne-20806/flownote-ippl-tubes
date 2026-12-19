from typing import Dict, Any

# Kelas LampiranMedia: Entitas berkas media lampiran (gambar/video) pada catatan
class LampiranMedia:
    """
    Entitas berkas media lampiran (gambar/video) pada catatan.
    """
    # Konstruktor: menginisialisasi atribut private entitas LampiranMedia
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

    # Getter: mengambil nilai atribut id catatan dari entitas LampiranMedia
    def getIdCatatan(self) -> str:
        return self.__idCatatan

    # Getter: mengambil nilai atribut nama file dari entitas LampiranMedia
    def getNamaFile(self) -> str:
        return self.__namaFile

    # Setter: memperbarui nilai atribut nama file pada entitas LampiranMedia
    def setNamaFile(self, nama: str) -> None:
        self.__namaFile = nama

    # Getter: mengambil nilai atribut tipe file dari entitas LampiranMedia
    def getTipeFile(self) -> str:
        return self.__tipeFile

    # Getter: mengambil nilai atribut path lokasi lokal dari entitas LampiranMedia
    def getPathLokasiLokal(self) -> str:
        return self.__pathLokasiLokal

    # Setter: memperbarui nilai atribut path lokasi lokal pada entitas LampiranMedia
    def setPathLokasiLokal(self, path: str) -> None:
        self.__pathLokasiLokal = path

    # Getter: mengambil nilai atribut ukuran file dari entitas LampiranMedia
    def getUkuranFile(self) -> float:
        return self.__ukuranFile

    # Mengembalikan ringkasan lengkap data entitas LampiranMedia dalam bentuk dictionary
    def getDetailMedia(self) -> Dict[str, Any]:
        return {
            "idMedia": self.__idMedia,
            "idCatatan": self.__idCatatan,
            "NamaFile": self.__namaFile,
            "TipeFile": self.__tipeFile,
            "PathLokasi": self.__pathLokasiLokal,
            "ukuranFile": self.__ukuranFile,
        }
