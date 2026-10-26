from typing import Dict, Any

class Pengguna:
    """
    Base Class untuk entitas Pengguna.
    Menerapkan enkapsulasi penuh dengan atribut privat dan method akses publik.
    """
    def __init__(
        self,
        idPengguna: str,
        namaLengkap: str,
        email: str,
        passwordHash: str,
        tipeAkun: str
    ) -> None:
        self.__idPengguna: str = idPengguna
        self.__namaLengkap: str = namaLengkap
        self.__email: str = email
        self.__passwordHash: str = passwordHash
        self.__tipeAkun: str = tipeAkun

    # --- GETTER & OPERASI DATA ---
    def getIdPengguna(self) -> str:
        pass

    def getNamaLengkap(self) -> str:
        pass

    def getEmail(self) -> str:
        pass

    def getTipeAkun(self) -> str:
        pass

    def getPasswordHash(self) -> str:
        pass

    def updateProfil(self, nama: str, email: str) -> None:
        pass

    def updatePassword(self, hashBaru: str) -> None:
        pass

    def getDetailAkun(self) -> Dict[str, Any]:
        pass
