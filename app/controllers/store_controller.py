# ==============================================================================
# FlowNote v2.0 - Store & PoS Controller (UC-09, UC-10, UC-11)
# Controller untuk menangani Katalog Marketplace, Keranjang, dan Transaksi PoS
# ==============================================================================

from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for

store_bp = Blueprint('store', __name__)

class StoreController:
    """
    Controller untuk menangani use case UC-09 & UC-10: Katalog Marketplace Template Digital.
    """
    def __init__(self) -> None:
        pass

    def getKatalogProduk(self, kategori: Optional[str] = None) -> List[Dict[str, Any]]:
        """Mengambil daftar seluruh template digital yang tersedia di store."""
        pass

    def getDetailProduk(self, idProduk: str) -> Optional[Dict[str, Any]]:
        """Mengambil rincian spesifikasi dan harga suatu template digital."""
        pass

    def cariProduk(self, keyword: str) -> List[Dict[str, Any]]:
        """Mencari template catatan berdasarkan judul atau kategori."""
        pass


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@store_bp.before_request
def require_login():
    """
    Memastikan seluruh rute di modul Store & PoS hanya dapat diakses
    oleh pengguna yang memiliki sesi login aktif ('user' in session).
    Jika belum login, otomatis dilempar ke halaman login (/login).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER)
# ==============================================================================

@store_bp.route('/store', methods=['GET'])
def catalog():
    """Menampilkan halaman katalog Digital Store (UC-09)."""
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    return render_template('store/catalog.html')

@store_bp.route('/store/cart', methods=['GET'])
def cart():
    """Menampilkan halaman Keranjang Belanja (UC-10)."""
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    return render_template('store/cart.html')

@store_bp.route('/store/checkout', methods=['GET'])
def checkout():
    """Menampilkan halaman Transaksi PoS & Checkout Pembayaran (UC-11)."""
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    return render_template('store/checkout.html')

@store_bp.route('/store/receipt', methods=['GET'])
def receipt():
    """Menampilkan halaman Konfirmasi Pembayaran & E-Receipt Resmi (UC-11)."""
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    return render_template('store/receipt.html')
