# Kelas Pertemanan: Entitas Pertemanan untuk relasi sosial kolaborasi antar Pengguna
class Pertemanan:
    """
    Entitas Pertemanan untuk relasi sosial kolaborasi antar Pengguna.
    """
    # Konstruktor: menginisialisasi atribut private entitas Pertemanan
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

    # Getter: mengambil nilai atribut id pengirim dari entitas Pertemanan
    def getIdPengirim(self) -> str:
        return self.__idPengirim

    # Getter: mengambil nilai atribut id penerima dari entitas Pertemanan
    def getIdPenerima(self) -> str:
        return self.__idPenerima

    # Getter: mengambil nilai atribut status pertemanan dari entitas Pertemanan
    def getStatusPertemanan(self) -> str:
        return self.__status

    # Setter: memperbarui nilai atribut status pertemanan pada entitas Pertemanan
    def setStatusPertemanan(self, status: str) -> None:
        self.__status = status
