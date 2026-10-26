from datetime import date
from typing import Optional

class Voucher:
    """
    Entitas Voucher diskon belanja untuk produk digital FlowNote Store.
    """
    def __init__(
        self,
        idVoucher: str,
        kodeVoucher: str,
        persentaseDiskon: float,
        tglKadaluarsa: date,
        isAktif: bool = True
    ) -> None:
        self.__idVoucher: str = idVoucher
        self.__kodeVoucher: str = kodeVoucher
        self.__persentaseDiskon: float = persentaseDiskon
        self.__tglKadaluarsa: date = tglKadaluarsa
        self.__isAktif: bool = isAktif

    # --- GETTER & SETTER ---
    def getIdVoucher(self) -> str:
        pass

    def getKodeVoucher(self) -> str:
        pass

    def getPersentaseDiskon(self) -> float:
        pass

    def getTglKadaluarsa(self) -> date:
        pass

    def getIsAktif(self) -> bool:
        pass

    def hitungPotonganHarga(self, totalBelanja: float) -> float:
        pass

    def cekKadaluarsa(self) -> bool:
        pass

    def setStatusAktif(self, status: bool) -> None:
        pass
