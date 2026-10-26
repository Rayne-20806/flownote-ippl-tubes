from typing import List, Dict, Any, Optional

class TransactionPoSController:
    """
    Controller untuk menangani use case UC-10 & UC-11: Transaksi PoS & Checkout Pembayaran.
    """
    def __init__(self) -> None:
        pass

    def tambahKeKeranjang(self, idPengguna: str, idProduk: str) -> bool:
        """Menambahkan produk template digital ke dalam keranjang pengguna."""
        pass

    def hapusDariKeranjang(self, idPengguna: str, idProduk: str) -> bool:
        """Menghapus item dari keranjang dan mengkalkulasi ulang subtotal."""
        pass

    def getKeranjang(self, idPengguna: str) -> Dict[str, Any]:
        """Mengambil isi keranjang belanja pengguna saat ini."""
        pass

    def validasiVoucher(self, kodeVoucher: str, totalBelanja: float) -> Optional[float]:
        """Memeriksa keaktifan voucher dan mengembalikan nilai potongan harga."""
        pass

    def checkoutPesanan(self, idPengguna: str, metodeBayar: str, kodeVoucher: Optional[str] = None) -> Dict[str, Any]:
        """Membuat transaksi pembayaran baru dari isi keranjang belanja."""
        pass

    def verifikasiPembayaran(self, idTransaksi: str) -> bool:
        """Mengonfirmasi status pelunasan transaksi dan membuka akses template."""
        pass

    def cetakReceiptPDF(self, idTransaksi: str) -> str:
        """Menghasilkan berkas PDF nota bukti pembayaran (E-Receipt)."""
        pass
