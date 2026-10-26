"""
Package Entities FlowNote v2.0
Mendefinisikan 18 entitas sistem murni berbasis OOP dengan enkapsulasi (private attributes).
"""

from app.entities.pengguna import Pengguna
from app.entities.mahasiswa_dosen import MahasiswaDosen
from app.entities.admin import Admin
from app.entities.notebook import Notebook
from app.entities.catatan import Catatan
from app.entities.tag import Tag
from app.entities.editor_teks import EditorTeks
from app.entities.lampiran_media import LampiranMedia
from app.entities.tugas_todo import TugasTodo
from app.entities.jadwal_kalender import JadwalKalender
from app.entities.konfigurasi import Konfigurasi
from app.entities.log_backup import LogBackup
from app.entities.produk_digital import ProdukDigital
from app.entities.keranjang import Keranjang
from app.entities.transaksi_pos import TransaksiPOS
from app.entities.voucher import Voucher
from app.entities.pertemanan import Pertemanan
from app.entities.akses_catatan_dibagi import AksesCatatanDibagi

__all__ = [
    "Pengguna",
    "MahasiswaDosen",
    "Admin",
    "Notebook",
    "Catatan",
    "Tag",
    "EditorTeks",
    "LampiranMedia",
    "TugasTodo",
    "JadwalKalender",
    "Konfigurasi",
    "LogBackup",
    "ProdukDigital",
    "Keranjang",
    "TransaksiPOS",
    "Voucher",
    "Pertemanan",
    "AksesCatatanDibagi",
]
