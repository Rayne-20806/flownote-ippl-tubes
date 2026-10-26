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
        pass

    def getIdPengguna(self) -> str:
        pass

    def getIdKeranjang(self) -> str:
        pass

    def getTglTransaksi(self) -> datetime:
        pass

    def getTotalBiaya(self) -> float:
        pass

    def setTotalBiaya(self, total: float) -> None:
        pass

    def getMetodePembayaran(self) -> str:
        pass

    def setMetodePembayaran(self, metode: str) -> None:
        pass

    def getStatusPembayaran(self) -> str:
        pass

    def setStatusPembayaran(self, status: str) -> None:
        pass

    def getDetailTransaksi(self) -> Dict[str, Any]:
        pass

    def kirimEReceiptEmail(self) -> None:
        pass

# Alias for naming consistency
TransaksiPoS = TransaksiPOS
