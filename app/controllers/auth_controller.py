import os
import re
import uuid
import bcrypt
import pymysql
from typing import Optional, Dict, Any
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from database.connection import get_db_connection

# Blueprint Flask untuk modul Autentikasi Pengguna
auth_bp = Blueprint('auth', __name__)

class AuthController:
    """
    Controller untuk menangani use case autentikasi (UC-01: Registrasi, UC-02: Login).
    Menerapkan pemrosesan logika bisnis, hashing password dengan Bcrypt, dan query database MySQL.
    """
    def __init__(self) -> None:
        pass

    def register(
        self,
        namaLengkap: str,
        email: str,
        password: str,
        tipeAkun: str = "Mahasiswa",
        nomorInduk: Optional[str] = None,
        prodi: Optional[str] = "Teknik Informatika"
    ) -> bool:
        """
        Mendaftarkan akun Pengguna baru ke dalam basis data MySQL.
        Password dienkripsi menggunakan Bcrypt hash sebelum disimpan.
        """
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                # 1. Periksa apakah email sudah terdaftar
                check_sql = "SELECT idPengguna FROM Pengguna WHERE email = %s LIMIT 1;"
                cursor.execute(check_sql, (email,))
                if cursor.fetchone():
                    return False

                # 2. Hash password menggunakan Bcrypt
                salt = bcrypt.gensalt(rounds=12)
                passwordHash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

                # 3. Tetapkan ID Pengguna unik (gunakan NIM/NIP jika ada, atau UUID)
                idPengguna = nomorInduk if nomorInduk else f"USR{uuid.uuid4().hex[:6].upper()}"

                # Pastikan idPengguna belum terdaftar
                check_id_sql = "SELECT idPengguna FROM Pengguna WHERE idPengguna = %s LIMIT 1;"
                cursor.execute(check_id_sql, (idPengguna,))
                if cursor.fetchone():
                    return False

                # 4. Insert ke tabel Pengguna
                insert_user_sql = """
                    INSERT INTO Pengguna (idPengguna, namaLengkap, email, passwordHash, tipeAkun)
                    VALUES (%s, %s, %s, %s, %s);
                """
                cursor.execute(insert_user_sql, (idPengguna, namaLengkap, email, passwordHash, tipeAkun))

                # 5. Insert ke tabel spesialisasi (MahasiswaDosen) jika ada nomor induk/prodi
                if tipeAkun in ["Mahasiswa", "Dosen"]:
                    insert_mhs_sql = """
                        INSERT INTO MahasiswaDosen (idPengguna, idNotebook, prodi)
                        VALUES (%s, NULL, %s);
                    """
                    cursor.execute(insert_mhs_sql, (idPengguna, prodi or "Informatika"))

            return True
        except pymysql.MySQLError as err:
            print(f"[AuthController.register] Database Error: {err}")
            return False
        except Exception as e:
            print(f"[AuthController.register] Error: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def login(self, emailOrUsername: str, passwordPlain: str) -> Optional[Dict[str, Any]]:
        """
        Memvalidasi kredensial email/username & password pengguna.
        Mengambil hash dari basis data dan memverifikasinya menggunakan bcrypt.checkpw().
        """
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                # Query pencarian pengguna berdasarkan email atau idPengguna
                sql = """
                    SELECT p.idPengguna, p.namaLengkap, p.email, p.passwordHash, p.tipeAkun,
                           md.idNotebook, md.prodi
                    FROM Pengguna p
                    LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                    WHERE p.email = %s OR p.idPengguna = %s
                    LIMIT 1;
                """
                cursor.execute(sql, (emailOrUsername, emailOrUsername))
                user = cursor.fetchone()

                if not user:
                    return None

                # Verifikasi hash bcrypt
                stored_hash = user['passwordHash']
                if isinstance(stored_hash, str):
                    stored_hash = stored_hash.encode('utf-8')

                if bcrypt.checkpw(passwordPlain.encode('utf-8'), stored_hash):
                    # Password valid, kembalikan data pengguna (tanpa hash password)
                    return {
                        'idPengguna': user['idPengguna'],
                        'namaLengkap': user['namaLengkap'],
                        'email': user['email'],
                        'tipeAkun': user['tipeAkun'],
                        'prodi': user.get('prodi', ''),
                        'idNotebook': user.get('idNotebook', '')
                    }
                else:
                    return None

        except pymysql.MySQLError as err:
            print(f"[AuthController.login] Database Error: {err}")
            return None
        except Exception as e:
            print(f"[AuthController.login] Error: {e}")
            return None
        finally:
            if conn:
                conn.close()

    def logout(self, idPengguna: str) -> bool:
        """Menghapus sesi login pengguna aktif."""
        return True

    def reset_password(self, emailOrUsername: str, newPasswordPlain: str) -> tuple[bool, str]:
        """
        Memperbarui passwordHash akun pengguna terdaftar di tabel Pengguna (Lupa Password).
        """
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = "SELECT idPengguna, email FROM Pengguna WHERE email = %s OR idPengguna = %s LIMIT 1;"
                cursor.execute(sql, (emailOrUsername, emailOrUsername))
                user = cursor.fetchone()

                if not user:
                    return False, "Email atau Username tidak ditemukan dalam sistem FlowNote."

                salt = bcrypt.gensalt(rounds=12)
                new_hash = bcrypt.hashpw(newPasswordPlain.encode('utf-8'), salt).decode('utf-8')

                update_sql = "UPDATE Pengguna SET passwordHash = %s WHERE idPengguna = %s;"
                cursor.execute(update_sql, (new_hash, user['idPengguna']))
                return True, "Kata sandi berhasil diperbarui! Silakan masuk dengan kata sandi baru Anda."
        except pymysql.MySQLError as err:
            print(f"[AuthController.reset_password] Database Error: {err}")
            return False, "Gagal terhubung ke basis data MySQL. Pastikan layanan database aktif."
        except Exception as e:
            print(f"[AuthController.reset_password] Error: {e}")
            return False, "Terjadi kesalahan saat memproses pembaruan kata sandi."
        finally:
            if conn:
                conn.close()

    def verifikasiAksesAdmin(self, idPengguna: str, kodeAkses: str) -> bool:
        """Memverifikasi hak akses khusus admin."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = "SELECT kodeAkses FROM Admin WHERE idPengguna = %s LIMIT 1;"
                cursor.execute(sql, (idPengguna,))
                admin_data = cursor.fetchone()
                if admin_data and admin_data['kodeAkses'] == kodeAkses:
                    return True
            return False
        except Exception:
            return False
        finally:
            if conn:
                conn.close()


# Inisialisasi controller singleton
auth_controller = AuthController()


# ==============================================================================
# FLASK ROUTE HANDLERS (BOUNDARY INTERFACING)
# ==============================================================================

@auth_bp.route('/', methods=['GET'])
def index():
    """Halaman root dialihkan ke halaman login, dashboard, atau manajemen database admin sesuai role."""
    if 'user' in session:
        user_type = str(session['user'].get('tipeAkun', '')).strip().lower()
        if user_type == 'admin':
            return redirect('/admin/database')
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Rute autentikasi Login Pengguna (UC-02).
    GET  : Menampilkan halaman antarmuka formulir Login.
    POST : Menangkap input, validasi kredensial via DB MySQL, dan redirect sesuai peran pengguna.
    """
    if request.method == 'GET':
        if 'user' in session:
            user_type = str(session['user'].get('tipeAkun', '')).strip().lower()
            if user_type == 'admin':
                return redirect('/admin/database')
            return redirect(url_for('auth.dashboard'))
        return render_template('auth/login.html')

    # Tangkap parameter input formulir
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')

    if not email or not password:
        return render_template(
            'auth/login.html',
            error="Username atau Password salah",
            email=email
        ), 401

    # Eksekusi pengecekan kredensial melalui controller
    user = auth_controller.login(email, password)

    if user:
        # Buat sesi login Flask
        session['user'] = user
        user_type = str(user.get('tipeAkun', '')).strip().lower()
        if user_type == 'admin':
            return redirect('/admin/database')
        return redirect(url_for('auth.dashboard'))
    else:
        # Kembalikan pesan error persis sesuai panduan tugas ke antarmuka web
        return render_template(
            'auth/login.html',
            error="Username atau Password salah",
            email=email
        ), 401


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Rute registrasi akun baru pengguna (UC-01).
    GET  : Menampilkan halaman antarmuka formulir Pendaftaran.
    POST : Menangkap input, hash password dengan bcrypt, dan simpan ke basis data.
    """
    if request.method == 'GET':
        return render_template('auth/register.html')

    namaLengkap = request.form.get('namaLengkap', '').strip()
    nomorInduk = request.form.get('nomorInduk', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')

    # 1. Validasi Kekosongan Bidang (Required Fields)
    if not namaLengkap or not nomorInduk or not email or not password:
        return render_template(
            'auth/register.html',
            error="Semua field wajib diisi.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400

    # 2. Validasi Format Nama Lengkap (hanya huruf, spasi, tanda baca gelar)
    if not re.match(r"^[a-zA-Z\s\.,']+$", namaLengkap):
        return render_template(
            'auth/register.html',
            error="Nama lengkap hanya boleh berisi karakter huruf, spasi, dan gelar akademik.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400

    # 3. Validasi NIM/NIP (hanya angka, panjang 7-20 digit)
    if not nomorInduk.isdigit():
        return render_template(
            'auth/register.html',
            error="NIM/NIP hanya boleh berisi karakter angka.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400

    if len(nomorInduk) < 7 or len(nomorInduk) > 20:
        return render_template(
            'auth/register.html',
            error="NIM/NIP harus memiliki panjang antara 7 hingga 20 digit angka.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400

    # 4. Validasi Format Email Kampus Resmi (.ac.id atau .edu)
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.(ac\.id|edu)$", email.lower()):
        return render_template(
            'auth/register.html',
            error="Email harus menggunakan alamat email resmi institusi kampus (berakhiran .ac.id atau .edu).",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400

    # 5. Validasi Kekuatan Kata Sandi (minimal 8 karakter, kombinasi huruf dan angka)
    if len(password) < 8:
        return render_template(
            'auth/register.html',
            error="Password harus memiliki minimal 8 karakter.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400

    if not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        return render_template(
            'auth/register.html',
            error="Password wajib mengandung kombinasi karakter huruf dan angka.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400

    success = auth_controller.register(
        namaLengkap=namaLengkap,
        email=email,
        password=password,
        tipeAkun="Mahasiswa",
        nomorInduk=nomorInduk
    )

    if success:
        return render_template(
            'auth/login.html',
            success="Pendaftaran akun berhasil! Silakan masuk dengan kredensial baru Anda.",
            email=email
        )
    else:
        return render_template(
            'auth/register.html',
            error="Pendaftaran gagal. Email mungkin sudah digunakan atau database offline.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email
        ), 400


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """
    Rute pemulihan / reset kata sandi pengguna (Terhubung langsung ke MySQL Pengguna).
    """
    if request.method == 'GET':
        if 'user' in session:
            return redirect(url_for('auth.index'))
        return render_template('auth/forgot_password.html')

    email = request.form.get('email', '').strip()
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')

    if not email or not new_password or not confirm_password:
        return render_template(
            'auth/forgot_password.html',
            error="Semua bidang wajib diisi.",
            email=email
        ), 400

    if len(new_password) < 8:
        return render_template(
            'auth/forgot_password.html',
            error="Password baru minimal 8 karakter.",
            email=email
        ), 400

    if not (re.search(r"[A-Za-z]", new_password) and re.search(r"\d", new_password)):
        return render_template(
            'auth/forgot_password.html',
            error="Password baru wajib mengandung kombinasi karakter huruf dan angka.",
            email=email
        ), 400

    if new_password != confirm_password:
        return render_template(
            'auth/forgot_password.html',
            error="Konfirmasi password tidak cocok dengan password baru.",
            email=email
        ), 400

    ok, msg = auth_controller.reset_password(email, new_password)
    if ok:
        return render_template(
            'auth/login.html',
            success=msg,
            email=email
        )
    else:
        return render_template(
            'auth/forgot_password.html',
            error=msg,
            email=email
        ), 400


@auth_bp.route('/logout', methods=['GET'])
def logout():
    """Menghapus sesi login pengguna dan redirect ke halaman login."""
    session.clear()
    return redirect(url_for('auth.login'))


@auth_bp.route('/dashboard', methods=['GET'])
def dashboard():
    """
    Halaman placeholder Dashboard pengujian login (Testing Login Berhasil).
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    return render_template('dashboard/dashboard.html')
