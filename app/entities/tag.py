from typing import Dict, Any

class Tag:
    """
    Entitas label pengelompokan silang (Many-to-Many terhadap Catatan).
    """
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

    def getNamaTag(self) -> str:
        return self.__namaTag

    def setNamaTag(self, nama: str) -> None:
        self.__namaTag = nama

    def getWarnaLabel(self) -> str:
        return self.__warnaLabel

    def setWarnaLabel(self, kodeHex: str) -> None:
        self.__warnaLabel = kodeHex

    def getDetailTag(self) -> Dict[str, Any]:
        return {
            "idTag": self.__idTag,
            "namaTag": self.__namaTag,
            "warnaLabel": self.__warnaLabel,
        }
