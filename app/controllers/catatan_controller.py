from typing import List, Dict, Any, Optional

class CatatanController:
    """
    Controller untuk menangani use case UC-04: Pembuatan, Pengubahan, dan Pengelolaan Catatan.
    """
    def __init__(self) -> None:
        pass

    def buatCatatan(self, idNotebook: str, idPengguna: str, judul: str, isi: str = "") -> Optional[Dict[str, Any]]:
        """Membuat catatan baru di dalam notebook tertentu."""
        pass

    def simpanCatatan(self, idCatatan: str, judul: str, isiKonten: str) -> bool:
        """Menyimpan pembaruan judul dan isi teks catatan (dukungan auto-save)."""
        pass

    def hapusCatatan(self, idCatatan: str) -> bool:
        """Menghapus catatan dan relasi dependensinya."""
        pass

    def getCatatanDetail(self, idCatatan: str) -> Optional[Dict[str, Any]]:
        """Mengambil data lengkap sebuah catatan berserta lampiran dan tag-nya."""
        pass

    def getDaftarCatatanByNotebook(self, idNotebook: str) -> List[Dict[str, Any]]:
        """Mengambil seluruh ringkasan catatan di dalam suatu notebook."""
        pass

    def unggahLampiran(self, idCatatan: str, berkasNama: str, tipe: str, ukuran: int, pathFile: str) -> bool:
        """Mengunggah dan mengaitkan berkas media ke dalam catatan."""
        pass
