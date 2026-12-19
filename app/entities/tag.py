from typing import Dict, Any

# Kelas Tag: Entitas label pengelompokan silang (Many-to-Many terhadap Catatan)
class Tag:
    """
    Entitas label pengelompokan silang (Many-to-Many terhadap Catatan).
    """
    # Konstruktor: menginisialisasi atribut private entitas Tag
    def __init__(
        self,
        idTag: str,
        namaTag: str,
        warnaLabel: str = "#7B3F4B"
    ) -> None:
        self.__idTag: str = idTag
        self.__namaTag: str = namaTag
        self.__warnaLabel: str = warnaLabel

    # --- GETTER & SETTER ---
    def getIdTag(self) -> str:
        return self.__idTag

    # Getter: mengambil nilai atribut nama tag dari entitas Tag
    def getNamaTag(self) -> str:
        return self.__namaTag

    # Setter: memperbarui nilai atribut nama tag pada entitas Tag
    def setNamaTag(self, nama: str) -> None:
        self.__namaTag = nama

    # Getter: mengambil nilai atribut warna label dari entitas Tag
    def getWarnaLabel(self) -> str:
        return self.__warnaLabel

    # Setter: memperbarui nilai atribut warna label pada entitas Tag
    def setWarnaLabel(self, kodeHex: str) -> None:
        self.__warnaLabel = kodeHex

    # Mengembalikan ringkasan lengkap data entitas Tag dalam bentuk dictionary
    def getDetailTag(self) -> Dict[str, Any]:
        return {
            "idTag": self.__idTag,
            "namaTag": self.__namaTag,
            "warnaLabel": self.__warnaLabel,
        }
