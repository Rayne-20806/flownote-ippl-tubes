from typing import Dict, Any

# Kelas Pengguna: Base Class untuk entitas Pengguna
class Pengguna:
    """
    Base Class untuk entitas Pengguna.
    Menerapkan enkapsulasi penuh dengan atribut privat dan method akses publik.
    """
    # Konstruktor: menginisialisasi atribut private entitas Pengguna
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

    # Getter: mengambil nilai atribut nama lengkap dari entitas Pengguna
    def getNamaLengkap(self) -> str:
        return self.__namaLengkap

    # Getter: mengambil nilai atribut email dari entitas Pengguna
    def getEmail(self) -> str:
        return self.__email

    # Getter: mengambil nilai atribut tipe akun dari entitas Pengguna
    def getTipeAkun(self) -> str:
        return self.__tipeAkun

    # Getter: mengambil nilai atribut password hash dari entitas Pengguna
    def getPasswordHash(self) -> str:
        return self.__passwordHash

    # Memperbarui atribut nama lengkap dan/atau email pada objek entitas Pengguna
    def updateProfil(self, nama: str, email: str) -> None:
        self.__namaLengkap = nama
        self.__email = email

    # Memperbarui nilai hash kata sandi terenkripsi milik entitas Pengguna
    def updatePassword(self, hashBaru: str) -> None:
        self.__passwordHash = hashBaru

    # Mengembalikan ringkasan lengkap data entitas Pengguna dalam bentuk dictionary
    def getDetailAkun(self) -> Dict[str, Any]:
        return {
            "idPengguna": self.__idPengguna,
            "namaLengkap": self.__namaLengkap,
            "email": self.__email,
            "tipeAkun": self.__tipeAkun,
        }
