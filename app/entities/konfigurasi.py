class Konfigurasi:
    """
    Entitas preferensi tampilan dan pengaturan akun pengguna (Dark/Light mode, autosave).
    """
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

    def getIdPengguna(self) -> str:
        return self.__idPengguna

    def getModeTema(self) -> str:
        return self.__modeTema

    def setModeTema(self, mode: str) -> None:
        self.__modeTema = "Dark" if str(mode).strip().lower() == "dark" else "Light"

    def getBahasa(self) -> str:
        return self.__bahasa

    def setBahasa(self, bahasa: str) -> None:
        self.__bahasa = bahasa

    def getAutoSaveAktif(self) -> bool:
        return self.__autoSaveAktif

    def setAutoSave(self, status: bool) -> None:
        self.__autoSaveAktif = bool(status)

    def resetKeDefault(self) -> None:
        self.__modeTema = "Light"
        self.__bahasa = "Indonesia"
        self.__autoSaveAktif = True
