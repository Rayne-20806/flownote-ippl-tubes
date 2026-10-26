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
        pass

    def getNamaTag(self) -> str:
        pass

    def setNamaTag(self, nama: str) -> None:
        pass

    def getWarnaLabel(self) -> str:
        pass

    def setWarnaLabel(self, kodeHex: str) -> None:
        pass

    def getDetailTag(self) -> Dict[str, Any]:
        pass
