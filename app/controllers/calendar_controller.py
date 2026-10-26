from datetime import date, time
from typing import List, Dict, Any, Optional

class CalendarController:
    """
    Controller untuk menangani use case UC-08: Sinkronisasi Kalender & Agenda Perkuliahan.
    """
    def __init__(self) -> None:
        pass

    def tambahJadwal(self, idPengguna: str, judul: str, tgl: date, jam: Optional[time] = None, deskripsi: str = "") -> bool:
        """Menambahkan jadwal acara/agenda baru ke kalender."""
        pass

    def ubahJadwal(self, idKalender: str, judul: str, tgl: date, jam: Optional[time], deskripsi: str) -> bool:
        """Memperbarui informasi agenda kalender."""
        pass

    def hapusJadwal(self, idKalender: str) -> bool:
        """Menghapus agenda dari kalender."""
        pass

    def getAgendaBulan(self, idPengguna: str, bulan: int, tahun: int) -> List[Dict[str, Any]]:
        """Mengambil seluruh jadwal pengguna pada bulan dan tahun tertentu."""
        pass
