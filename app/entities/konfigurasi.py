# Kelas Konfigurasi: Entitas preferensi tampilan dan pengaturan akun pengguna (Dark/Light mode, autosave)
class Konfigurasi:
    """
    Entitas preferensi tampilan dan pengaturan akun pengguna (Dark/Light mode, autosave).
    """
    # Konstruktor: menginisialisasi atribut private entitas Konfigurasi
    def __init__(
        self,
        idConfig: str,
        idPengguna: str,
        modeTema: str = "Light",
        bahasa: str = "Indonesia",
        autoSaveAktif: bool = True
    ) -> None:
        self.__idConfig: str = idConfig
        self.__idPengguna: str = idPengguna
        self.__modeTema: str = modeTema
        self.__bahasa: str = bahasa
        self.__autoSaveAktif: bool = autoSaveAktif

    # --- GETTER & SETTER ---
    def getIdConfig(self) -> str:
        return self.__idConfig

    # Getter: mengambil nilai atribut id pengguna dari entitas Konfigurasi
    def getIdPengguna(self) -> str:
        return self.__idPengguna

    # Getter: mengambil nilai atribut mode tema dari entitas Konfigurasi
    def getModeTema(self) -> str:
        return self.__modeTema

    # Setter: memperbarui nilai atribut mode tema pada entitas Konfigurasi
    def setModeTema(self, mode: str) -> None:
        self.__modeTema = "Dark" if str(mode).strip().lower() == "dark" else "Light"

    # Getter: mengambil nilai atribut bahasa dari entitas Konfigurasi
    def getBahasa(self) -> str:
        return self.__bahasa

    # Setter: memperbarui nilai atribut bahasa pada entitas Konfigurasi
    def setBahasa(self, bahasa: str) -> None:
        self.__bahasa = bahasa

    # Getter: mengambil nilai atribut auto save aktif dari entitas Konfigurasi
    def getAutoSaveAktif(self) -> bool:
        return self.__autoSaveAktif

    # Setter: memperbarui nilai atribut auto save pada entitas Konfigurasi
    def setAutoSave(self, status: bool) -> None:
        self.__autoSaveAktif = bool(status)

    # Mengembalikan pengaturan tema (Light), bahasa (Indonesia), dan Auto-Save ke nilai bawaan
    def resetKeDefault(self) -> None:
        self.__modeTema = "Light"
        self.__bahasa = "Indonesia"
        self.__autoSaveAktif = True
