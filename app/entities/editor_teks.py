from typing import Dict, Any

# Kelas EditorTeks: Entitas konfigurasi font dan tampilan lembar editor catatan (Relasi 1:1 terhadap Catatan)
class EditorTeks:
    """
    Entitas konfigurasi font dan tampilan lembar editor catatan (Relasi 1:1 terhadap Catatan).
    """
    # Konstruktor: menginisialisasi atribut private entitas EditorTeks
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

    # Getter: mengambil nilai atribut id catatan dari entitas EditorTeks
    def getIdCatatan(self) -> str:
        return self.__idCatatan

    # Getter: mengambil nilai atribut jenis font dari entitas EditorTeks
    def getJenisFont(self) -> str:
        return self.__jenisFont

    # Setter: memperbarui nilai atribut jenis font pada entitas EditorTeks
    def setJenisFont(self, fontName: str) -> None:
        self.__jenisFont = fontName

    # Getter: mengambil nilai atribut ukuran font dari entitas EditorTeks
    def getUkuranFont(self) -> int:
        return self.__ukuranFont

    # Setter: memperbarui nilai atribut ukuran font pada entitas EditorTeks
    def setUkuranFont(self, size: int) -> None:
        self.__ukuranFont = int(size)

    # Getter: mengambil nilai atribut pengaturan editor dari entitas EditorTeks
    def getPengaturanEditor(self) -> Dict[str, Any]:
        return {
            "idEditor": self.__idEditor,
            "idCatatan": self.__idCatatan,
            "jenisFont": self.__jenisFont,
            "ukuranFont": self.__ukuranFont,
        }
