from typing import List, Dict, Any, Optional

class NotebookController:
    """
    Controller untuk menangani use case UC-03: Pengelolaan Notebook (Folder Catatan).
    """
    def __init__(self) -> None:
        pass

    def buatNotebook(self, idPengguna: str, namaNotebook: str) -> Optional[Dict[str, Any]]:
        """Membuat notebook baru milik pengguna."""
        pass

    def ubahNamaNotebook(self, idNotebook: str, namaBaru: str) -> bool:
        """Mengubah label nama notebook."""
        pass

    def hapusNotebook(self, idNotebook: str) -> bool:
        """Menghapus notebook berserta seluruh catatan di dalamnya."""
        pass

    def getDaftarNotebook(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil seluruh daftar notebook milik pengguna."""
        pass
