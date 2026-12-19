from datetime import date
from typing import Optional

# Kelas Voucher: Entitas Voucher diskon belanja untuk produk digital FlowNote Store
class Voucher:
    """
    Entitas Voucher diskon belanja untuk produk digital FlowNote Store.
    """
    # Konstruktor: menginisialisasi atribut private entitas Voucher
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

    # Getter: mengambil nilai atribut kode voucher dari entitas Voucher
    def getKodeVoucher(self) -> str:
        return self.__kodeVoucher

    # Getter: mengambil nilai atribut persentase diskon dari entitas Voucher
    def getPersentaseDiskon(self) -> float:
        return self.__persentaseDiskon

    # Getter: mengambil nilai atribut tgl kadaluarsa dari entitas Voucher
    def getTglKadaluarsa(self) -> date:
        return self.__tglKadaluarsa

    # Getter: mengambil nilai atribut is aktif dari entitas Voucher
    def getIsAktif(self) -> bool:
        return self.__isAktif

    # Menghitung nominal potongan diskon (Rp) berdasarkan persentase diskon voucher dan total belanja
    def hitungPotonganHarga(self, totalBelanja: float) -> float:
        if not self.getIsAktif() or self.cekKadaluarsa():
            return 0.0
        return round(float(totalBelanja) * (float(self.__persentaseDiskon) / 100.0), 2)

    # Memeriksa apakah tanggal kadaluarsa voucher sudah melewati waktu saat ini
    def cekKadaluarsa(self) -> bool:
        from datetime import datetime, timedelta, timezone
        now_dt = datetime.now(timezone(timedelta(hours=7))).replace(tzinfo=None)
        exp = self.__tglKadaluarsa
        if isinstance(exp, datetime):
            return exp < now_dt
        if isinstance(exp, date):
            return exp < now_dt.date()
        return True

    # Setter: memperbarui nilai atribut status aktif pada entitas Voucher
    def setStatusAktif(self, status: bool) -> None:
        self.__isAktif = bool(status)
