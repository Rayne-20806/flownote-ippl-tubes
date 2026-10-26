from typing import Dict, Any

class EditorTeks:
    """
    Entitas konfigurasi font dan tampilan lembar editor catatan (Relasi 1:1 terhadap Catatan).
    """
    def __init__(
        self,
        idEditor: str,
        idCatatan: str,
        jenisFont: str = "Inter",
        ukuranFont: int = 14
    ) -> None:
        self.__idEditor: str = idEditor
        self.__idCatatan: str = idCatatan
        self.__jenisFont: str = jenisFont
        self.__ukuranFont: int = ukuranFont

    # --- GETTER & SETTER ---
    def getIdEditor(self) -> str:
        pass

    def getIdCatatan(self) -> str:
        pass

    def getJenisFont(self) -> str:
        pass

    def setJenisFont(self, fontName: str) -> None:
        pass

    def getUkuranFont(self) -> int:
        pass

    def setUkuranFont(self, size: int) -> None:
        pass

    def getPengaturanEditor(self) -> Dict[str, Any]:
        pass
