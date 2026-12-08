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
        return self.__idPertemanan

    def getIdPengirim(self) -> str:
        return self.__idPengirim

    def getIdPenerima(self) -> str:
        return self.__idPenerima

    def getStatusPertemanan(self) -> str:
        return self.__status

    def setStatusPertemanan(self, status: str) -> None:
        self.__status = status
