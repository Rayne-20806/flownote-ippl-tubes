# ==============================================================================
# FlowNote v2.0 - Admin Controller (admin_controller.py)
# Menangani panel administrasi (UC-14: Manajemen Database, UC-15: Kelola Store)
# ==============================================================================

from flask import Blueprint, render_template, session, redirect, url_for, request

admin_bp = Blueprint('admin', __name__)

@admin_bp.before_request
def require_admin_auth():
    """
    Memastikan pengguna telah terautentikasi dan memiliki peran 'Admin'
    sebelum mengakses seluruh route di dalam panel administrasi.
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    user_type = str(session['user'].get('tipeAkun', '')).strip().lower()
    if user_type != 'admin':
        # Jika Mahasiswa/Dosen mencoba mengakses URL Admin, redirect ke dashboard pengguna
        return redirect(url_for('auth.dashboard'))

@admin_bp.route('/admin', methods=['GET'])
@admin_bp.route('/admin/', methods=['GET'])
def admin_root():
    """
    Rute default admin dialihkan langsung ke halaman utama: Manajemen Database MySQL (UC-14).
    """
    return redirect('/admin/database')

@admin_bp.route('/admin/database', methods=['GET'])
def admin_database():
    """
    Menampilkan antarmuka Panel Manajemen Database MySQL (UC-14: Backup & Recovery).
    Halaman utama modul Administrasi FlowNote v2.0.
    """
    return render_template('admin/backup_recovery.html')

@admin_bp.route('/admin/store', methods=['GET'])
def admin_store():
    """
    Menampilkan antarmuka Panel Kelola Produk Digital Store (UC-15).
    """
    return render_template('admin/admin_dashboard.html')
