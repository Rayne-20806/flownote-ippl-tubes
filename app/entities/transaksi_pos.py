from datetime import datetime
from typing import Dict, Any

class TransaksiPOS:
    """
    Entitas transaksi kasir digital (Point of Sale) dan status pembayaran.
    """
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

    def getIdPengguna(self) -> str:
        return self.__idPengguna

    def getIdKeranjang(self) -> str:
        return self.__idKeranjang

    def getTglTransaksi(self) -> datetime:
        return self.__tglTransaksi

    def getTotalBiaya(self) -> float:
        return self.__totalBiaya

    def setTotalBiaya(self, total: float) -> None:
        self.__totalBiaya = float(total)

    def getMetodePembayaran(self) -> str:
        return self.__metodePembayaran

    def setMetodePembayaran(self, metode: str) -> None:
        self.__metodePembayaran = metode

    def getStatusPembayaran(self) -> str:
        return self.__statusPembayaran

    def setStatusPembayaran(self, status: str) -> None:
        self.__statusPembayaran = status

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

    def kirimEReceiptEmail(self) -> None:
        pass

# Alias for naming consistency
TransaksiPoS = TransaksiPOS
