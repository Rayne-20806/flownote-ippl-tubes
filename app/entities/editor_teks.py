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
        return self.__idEditor

    def getIdCatatan(self) -> str:
        return self.__idCatatan

    def getJenisFont(self) -> str:
        return self.__jenisFont

    def setJenisFont(self, fontName: str) -> None:
        self.__jenisFont = fontName

    def getUkuranFont(self) -> int:
        return self.__ukuranFont

    def setUkuranFont(self, size: int) -> None:
        self.__ukuranFont = int(size)

    def getPengaturanEditor(self) -> Dict[str, Any]:
        return {
            "idEditor": self.__idEditor,
            "idCatatan": self.__idCatatan,
            "jenisFont": self.__jenisFont,
            "ukuranFont": self.__ukuranFont,
        }
