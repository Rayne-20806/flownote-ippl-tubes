class Pertemanan:
    """
    Entitas Pertemanan untuk relasi sosial kolaborasi antar Pengguna.
    """
    def __init__(
        self,
        idPertemanan: str,
        idPengirim: str,
        idPenerima: str,
        status: str = 'PENDING'
    ) -> None:
        self.__idPertemanan: str = idPertemanan
        self.__idPengirim: str = idPengirim
        self.__idPenerima: str = idPenerima
        self.__status: str = status

    # --- GETTER & SETTER ---
    def getIdPertemanan(self) -> str:
        pass

    def getIdPengirim(self) -> str:
        pass

    def getIdPenerima(self) -> str:
        pass

    def getStatusPertemanan(self) -> str:
        pass

    def setStatusPertemanan(self, status: str) -> None:
        pass
