from datetime import datetime
from typing import Optional
from app.entities.pengguna import Pengguna

class Admin(Pengguna):
    """
    Subclass turunan dari Pengguna khusus profil Administrator.
    Memiliki akses manajemen basis data dan verifikasi maintenance.
    """
    def __init__(
        self,
        idPengguna: str,
        namaLengkap: str,
        email: str,
        passwordHash: str,
        tipeAkun: str,
        kodeAkses: str,
        terakhirLogin: Optional[datetime] = None
    ) -> None:
        super().__init__(idPengguna, namaLengkap, email, passwordHash, tipeAkun)
        self.__kodeAkses: str = kodeAkses
        self.__terakhirLogin: Optional[datetime] = terakhirLogin

    # --- GETTER & SETTER ---
    def getKodeAkses(self) -> str:
        return self.__kodeAkses

    def getTerakhirLogin(self) -> Optional[datetime]:
        return self.__terakhirLogin

    def updateTerakhirLogin(self, tgl: datetime) -> None:
        self.__terakhirLogin = tgl
