from typing import List

# Kelas Keranjang: Entitas keranjang belanja (Cart) pengguna pada modul Digital Store
class Keranjang:
    """
    Entitas keranjang belanja (Cart) pengguna pada modul Digital Store.
    """
    # Konstruktor: menginisialisasi atribut private entitas Keranjang
    def __init__(
        self,
        idKeranjang: str,
        idPengguna: str,
        totalItem: int = 0,
        subtotalHarga: float = 0.0,
        listIdProduk: List[str] = None
    ) -> None:
        self.__idKeranjang: str = idKeranjang
        self.__idPengguna: str = idPengguna
        self.__totalItem: int = totalItem
        self.__subtotalHarga: float = subtotalHarga
        self.__listIdProduk: List[str] = listIdProduk if listIdProduk is not None else []

    # --- GETTER & SETTER ---
    def getIdKeranjang(self) -> str:
        return self.__idKeranjang

    # Getter: mengambil nilai atribut id pengguna dari entitas Keranjang
    def getIdPengguna(self) -> str:
        return self.__idPengguna

    # Getter: mengambil nilai atribut total item dari entitas Keranjang
    def getTotalItem(self) -> int:
        return self.__totalItem

    # Getter: mengambil nilai atribut subtotal harga dari entitas Keranjang
    def getSubtotalHarga(self) -> float:
        return self.__subtotalHarga

    # Getter: mengambil nilai atribut list id produk dari entitas Keranjang
    def getListIdProduk(self) -> List[str]:
        return list(self.__listIdProduk)

    # Menambahkan ID produk digital ke dalam daftar keranjang bila belum terdaftar
    def tambahIdProduk(self, idProduk: str) -> None:
        if idProduk and idProduk not in self.__listIdProduk:
            self.__listIdProduk.append(idProduk)
            self.__totalItem = len(self.__listIdProduk)

    # Menghapus ID produk tertentu dari daftar keranjang dan memperbarui jumlah item
    def hapusIdProduk(self, idProduk: str) -> None:
        self.__listIdProduk = [x for x in self.__listIdProduk if x != idProduk]
        self.__totalItem = len(self.__listIdProduk)

    # Menghitung ulang total subtotal harga seluruh produk di dalam objek keranjang
    def hitungSubtotalInternal(self, hargaList: List[float]) -> None:
        self.__subtotalHarga = float(sum(float(h or 0.0) for h in hargaList))

    # Mengosongkan seluruh daftar item dan mereset subtotal keranjang setelah pembayaran lunas
    def clearKeranjang(self) -> None:
        self.__listIdProduk = []
        self.__totalItem = 0
        self.__subtotalHarga = 0.0
