from datetime import datetime
from typing import Dict, Any

# Kelas TransaksiPOS: Entitas transaksi kasir digital (Point of Sale) dan status pembayaran
class TransaksiPOS:
    """
    Entitas transaksi kasir digital (Point of Sale) dan status pembayaran.
    """
    # Konstruktor: menginisialisasi atribut private entitas TransaksiPOS
    def __init__(
        self,
        idTransaksi: str,
        idPengguna: str,
        idKeranjang: str,
        tglTransaksi: datetime,
        totalBiaya: float = 0.0,
        metodePembayaran: str = "",
        statusPembayaran: str = "Menunggu Pembayaran"
    ) -> None:
        self.__idTransaksi: str = idTransaksi
        self.__idPengguna: str = idPengguna
        self.__idKeranjang: str = idKeranjang
        self.__tglTransaksi: datetime = tglTransaksi
        self.__totalBiaya: float = totalBiaya
        self.__metodePembayaran: str = metodePembayaran
        self.__statusPembayaran: str = statusPembayaran

    # --- GETTER & SETTER ---
    def getIdTransaksi(self) -> str:
        return self.__idTransaksi

    # Getter: mengambil nilai atribut id pengguna dari entitas TransaksiPOS
    def getIdPengguna(self) -> str:
        return self.__idPengguna

    # Getter: mengambil nilai atribut id keranjang dari entitas TransaksiPOS
    def getIdKeranjang(self) -> str:
        return self.__idKeranjang

    # Getter: mengambil nilai atribut tgl transaksi dari entitas TransaksiPOS
    def getTglTransaksi(self) -> datetime:
        return self.__tglTransaksi

    # Getter: mengambil nilai atribut total biaya dari entitas TransaksiPOS
    def getTotalBiaya(self) -> float:
        return self.__totalBiaya

    # Setter: memperbarui nilai atribut total biaya pada entitas TransaksiPOS
    def setTotalBiaya(self, total: float) -> None:
        self.__totalBiaya = float(total)

    # Getter: mengambil nilai atribut metode pembayaran dari entitas TransaksiPOS
    def getMetodePembayaran(self) -> str:
        return self.__metodePembayaran

    # Setter: memperbarui nilai atribut metode pembayaran pada entitas TransaksiPOS
    def setMetodePembayaran(self, metode: str) -> None:
        self.__metodePembayaran = metode

    # Getter: mengambil nilai atribut status pembayaran dari entitas TransaksiPOS
    def getStatusPembayaran(self) -> str:
        return self.__statusPembayaran

    # Setter: memperbarui nilai atribut status pembayaran pada entitas TransaksiPOS
    def setStatusPembayaran(self, status: str) -> None:
        self.__statusPembayaran = status

    # Mengembalikan ringkasan lengkap data entitas TransaksiPOS dalam bentuk dictionary
    def getDetailTransaksi(self) -> Dict[str, Any]:
        return {
            "idTransaksi": self.__idTransaksi,
            "idPengguna": self.__idPengguna,
            "idKeranjang": self.__idKeranjang,
            "tglTransaksi": self.__tglTransaksi,
            "totalBiaya": self.__totalBiaya,
            "metodePembayaran": self.__metodePembayaran,
            "statusPembayaran": self.__statusPembayaran,
        }

    # Mempersiapkan ringkasan data bukti pembayaran digital (E-Receipt) untuk pengiriman email
    def kirimEReceiptEmail(self) -> None:
        pass

# Alias for naming consistency
TransaksiPoS = TransaksiPOS
