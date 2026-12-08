from app.entities.pengguna import Pengguna

class MahasiswaDosen(Pengguna):
    """
    Subclass turunan dari Pengguna khusus profil Mahasiswa dan Dosen.
    Menerapkan inheritance serta atribut privat khusus identitas akademik.
    """
    def __init__(
        self,
        idPengguna: str,
        namaLengkap: str,
        email: str,
        passwordHash: str,
        tipeAkun: str,
        nomorInduk: str,
        prodi: str
    ) -> None:
        super().__init__(idPengguna, namaLengkap, email, passwordHash, tipeAkun)
        self.__nomorInduk: str = nomorInduk
        self.__prodi: str = prodi

    # --- GETTER & SETTER ---
    def getNomorInduk(self) -> str:
        return self.__nomorInduk

    def getProdi(self) -> str:
        return self.__prodi

    def setProdi(self, prodiBaru: str) -> None:
        self.__prodi = prodiBaru

    # --- BOUNDARY INTERACTION METHODS (Sesuai Class Diagram) ---
    def buatCatatanBaru(self) -> None:
        pass

    def buatNotebookBaru(self) -> None:
        pass

    def cariCatatan(self, keyword: str) -> None:
        pass

    def bukaMenuSettings(self) -> None:
        pass

    def aksesDigitalStore(self) -> None:
        pass

    def tambahTeman(self, idPengguna: str) -> None:
        pass
