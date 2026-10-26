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
        pass

    def getIdPengguna(self) -> str:
        pass

    def getModeTema(self) -> str:
        pass

    def setModeTema(self, mode: str) -> None:
        pass

    def getBahasa(self) -> str:
        pass

    def setBahasa(self, bahasa: str) -> None:
        pass

    def getAutoSaveAktif(self) -> bool:
        pass

    def setAutoSave(self, status: bool) -> None:
        pass

    def resetKeDefault(self) -> None:
        pass
