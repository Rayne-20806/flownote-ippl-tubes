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
        return self.__idPengguna

    def getNamaLengkap(self) -> str:
        return self.__namaLengkap

    def getEmail(self) -> str:
        return self.__email

    def getTipeAkun(self) -> str:
        return self.__tipeAkun

    def getPasswordHash(self) -> str:
        return self.__passwordHash

    def updateProfil(self, nama: str, email: str) -> None:
        self.__namaLengkap = nama
        self.__email = email

    def updatePassword(self, hashBaru: str) -> None:
        self.__passwordHash = hashBaru

    def getDetailAkun(self) -> Dict[str, Any]:
        return {
            "idPengguna": self.__idPengguna,
            "namaLengkap": self.__namaLengkap,
            "email": self.__email,
            "tipeAkun": self.__tipeAkun,
        }
