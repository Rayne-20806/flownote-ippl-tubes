from app.entities.pengguna import Pengguna

# Kelas MahasiswaDosen: Subclass turunan dari Pengguna khusus profil Mahasiswa dan Dosen
class MahasiswaDosen(Pengguna):
    """
    Subclass turunan dari Pengguna khusus profil Mahasiswa dan Dosen.
    Menerapkan inheritance serta atribut privat khusus identitas akademik.
    """
    # Konstruktor: menginisialisasi atribut private entitas MahasiswaDosen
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

    # Getter: mengambil nilai atribut prodi dari entitas MahasiswaDosen
    def getProdi(self) -> str:
        return self.__prodi

    # Setter: memperbarui nilai atribut prodi pada entitas MahasiswaDosen
    def setProdi(self, prodiBaru: str) -> None:
        self.__prodi = prodiBaru

    # --- BOUNDARY INTERACTION METHODS (Sesuai Class Diagram) ---
    def buatCatatanBaru(self) -> None:
        pass

    # Membuat representasi aksi pembuatan folder notebook baru oleh aktor Mahasiswa/Dosen
    def buatNotebookBaru(self) -> None:
        pass

    # Membuat representasi aksi pencarian catatan oleh aktor Mahasiswa/Dosen
    def cariCatatan(self, keyword: str) -> None:
        pass

    # Membuat representasi aksi membuka halaman pengaturan profil & tema
    def bukaMenuSettings(self) -> None:
        pass

    # Membuat representasi aksi mengakses etalase katalog Digital Store
    def aksesDigitalStore(self) -> None:
        pass

    # Membuat representasi aksi pengiriman permintaan pertemanan di Komunitas
    def tambahTeman(self, idPengguna: str) -> None:
        pass
