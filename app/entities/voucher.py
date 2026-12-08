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
        return self.__idVoucher

    def getKodeVoucher(self) -> str:
        return self.__kodeVoucher

    def getPersentaseDiskon(self) -> float:
        return self.__persentaseDiskon

    def getTglKadaluarsa(self) -> date:
        return self.__tglKadaluarsa

    def getIsAktif(self) -> bool:
        return self.__isAktif

    def hitungPotonganHarga(self, totalBelanja: float) -> float:
        if not self.getIsAktif() or self.cekKadaluarsa():
            return 0.0
        return round(float(totalBelanja) * (float(self.__persentaseDiskon) / 100.0), 2)

    def cekKadaluarsa(self) -> bool:
        from datetime import datetime
        exp = self.__tglKadaluarsa
        if isinstance(exp, datetime):
            return exp < datetime.now()
        if isinstance(exp, date):
            return exp < datetime.now().date()
        return True

    def setStatusAktif(self, status: bool) -> None:
        self.__isAktif = bool(status)
