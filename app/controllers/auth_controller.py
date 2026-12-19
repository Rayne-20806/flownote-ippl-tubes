import os
import re
import time
import uuid
import bcrypt
import pymysql
from datetime import datetime
from typing import Optional, Dict, Any
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from database.connection import get_db_connection, db_transaction
from app.utils.helpers import generate_id
from app.utils.db_services import (
    ensure_default_config,
    format_tanggal_id,
    format_relative_id,
    strip_html,
    parse_todo_payload,
    parse_schedule_title,
    mark_user_online,
    mark_user_offline,
    now_wib,
    MONTHS_SHORT_ID,
)

# Blueprint Flask untuk modul Autentikasi Pengguna
auth_bp = Blueprint('auth', __name__)

# Kelas AuthController: Controller untuk menangani use case autentikasi (UC-01: Registrasi, UC-02: Login)
class AuthController:
    """
    Controller untuk menangani use case autentikasi (UC-01: Registrasi, UC-02: Login).
    Menerapkan pemrosesan logika bisnis, hashing password dengan Bcrypt, dan query database MySQL.
    """
    # Konstruktor: menginisialisasi objek controller AuthController
    def __init__(self) -> None:
        pass

    # Mendaftarkan akun Pengguna baru ke dalam basis data MySQL dengan pesan status jelas
    def register_akun(
        self,
        namaLengkap: str,
        email: str,
        password: str,
        tipeAkun: str = "Mahasiswa",
        nomorInduk: Optional[str] = None,
        prodi: Optional[str] = "Teknik Informatika"
    ) -> tuple[bool, str]:
        """
        Mendaftarkan akun Pengguna baru ke dalam basis data MySQL dengan pesan status jelas.
        Menolak email atau NIM/NIP duplikat serta membuat Notebook dan Konfigurasi awal secara atomik.
        """
        nama_clean = str(namaLengkap or "").strip()
        email_clean = str(email or "").strip().lower()
        id_clean = str(nomorInduk or "").strip()

        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    # 1. Periksa apakah email sudah terdaftar (case-insensitive)
                    cursor.execute("SELECT idPengguna FROM Pengguna WHERE LOWER(email) = %s LIMIT 1;", (email_clean,))
                    if cursor.fetchone():
                        return False, "Pendaftaran gagal: Email sudah terdaftar. Tidak dapat menggunakan email duplikat, silakan login atau gunakan email lain."

                    # 2. Tetapkan ID Pengguna unik & cegah duplikat NIM/NIP
                    idPengguna = id_clean if id_clean else f"USR{uuid.uuid4().hex[:6].upper()}"
                    cursor.execute("SELECT idPengguna FROM Pengguna WHERE LOWER(idPengguna) = LOWER(%s) LIMIT 1;", (idPengguna,))
                    if cursor.fetchone():
                        return False, "Pendaftaran gagal: NIM/NIP atau ID pengguna sudah terdaftar pada akun lain."

                    # 3. Hash password menggunakan Bcrypt
                    salt = bcrypt.gensalt(rounds=12)
                    passwordHash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

                    # 4. Insert ke tabel Pengguna
                    cursor.execute(
                        """
                        INSERT INTO Pengguna (idPengguna, namaLengkap, email, passwordHash, tipeAkun)
                        VALUES (%s, %s, %s, %s, %s);
                        """,
                        (idPengguna, nama_clean, email_clean, passwordHash, tipeAkun),
                    )

                    # 5. Buat Notebook default awal agar workspace baru langsung siap pakai
                    default_nb_id = None
                    if tipeAkun in ["Mahasiswa", "Dosen"]:
                        default_nb_id = generate_id("NB", 8)
                        cursor.execute(
                            """
                            INSERT INTO Notebook (idNotebook, idPengguna, NamaNotebook, tanggalDibuat, jumlahCatatan)
                            VALUES (%s, %s, 'Kuliah', NOW(), 0);
                            """,
                            (default_nb_id, idPengguna),
                        )
                        cursor.execute(
                            """
                            INSERT INTO MahasiswaDosen (idPengguna, idNotebook, prodi)
                            VALUES (%s, %s, %s);
                            """,
                            (idPengguna, default_nb_id, prodi or "Teknik Informatika"),
                        )

                    # 6. Buat Konfigurasi default untuk akun baru
                    ensure_default_config(conn, idPengguna)

            return True, "Pendaftaran akun berhasil! Silakan masuk dengan kredensial baru Anda."
        except pymysql.err.IntegrityError as err:
            print(f"[AuthController.register] Integrity Error: {err}")
            return False, "Pendaftaran gagal: Email atau NIM/NIP sudah digunakan pada akun lain."
        except pymysql.MySQLError as err:
            print(f"[AuthController.register] Database Error: {err}")
            return False, "Pendaftaran gagal karena gangguan koneksi basis data MySQL."
        except Exception as e:
            print(f"[AuthController.register] Error: {e}")
            return False, "Terjadi kesalahan saat memproses pendaftaran akun."

    # Wrapper kompatibilitas untuk pendaftaran akun baru yang mengembalikan bool
    def register(
        self,
        namaLengkap: str,
        email: str,
        password: str,
        tipeAkun: str = "Mahasiswa",
        nomorInduk: Optional[str] = None,
        prodi: Optional[str] = "Teknik Informatika"
    ) -> bool:
        """Wrapper kompatibilitas untuk pendaftaran akun baru yang mengembalikan bool."""
        ok, _ = self.register_akun(
            namaLengkap=namaLengkap,
            email=email,
            password=password,
            tipeAkun=tipeAkun,
            nomorInduk=nomorInduk,
            prodi=prodi,
        )
        return ok

    # Memvalidasi kredensial email / nama lengkap & password pengguna sesuai SKPL (FR-013, UC-08)
    def login(self, emailOrUsername: str, passwordPlain: str) -> Optional[Dict[str, Any]]:
        """
        Memvalidasi kredensial email / nama lengkap & password pengguna sesuai SKPL (FR-013, UC-08).
        Tabel Pengguna hanya menyimpan email dan namaLengkap (pencarian case-insensitive).
        """
        ident = str(emailOrUsername or "").strip()
        if not ident or not passwordPlain:
            return None

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = """
                    SELECT p.idPengguna, p.namaLengkap, p.email, p.passwordHash, p.tipeAkun,
                           md.idNotebook, md.prodi
                    FROM Pengguna p
                    LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                    WHERE LOWER(p.email) = LOWER(%s)
                       OR LOWER(p.namaLengkap) = LOWER(%s)
                    ORDER BY
                        CASE
                            WHEN LOWER(p.email) = LOWER(%s) THEN 1
                            ELSE 2
                        END ASC
                    LIMIT 10;
                """
                cursor.execute(sql, (ident, ident, ident))
                candidates = cursor.fetchall()

                if not candidates:
                    return None

                matched_user = None
                for candidate in candidates:
                    stored_hash = candidate['passwordHash']
                    if isinstance(stored_hash, str):
                        stored_hash = stored_hash.encode('utf-8')
                    if bcrypt.checkpw(passwordPlain.encode('utf-8'), stored_hash):
                        matched_user = candidate
                        break

                if not matched_user:
                    return None

                # Catat terakhirLogin bila Admin
                if str(matched_user.get('tipeAkun', '')).strip().lower() == 'admin':
                    cursor.execute(
                        "UPDATE Admin SET terakhirLogin = NOW() WHERE idPengguna = %s;",
                        (matched_user['idPengguna'],),
                    )
                # Pastikan konfigurasi pengguna tersedia
                ensure_default_config(conn, matched_user['idPengguna'])

                # Password valid, kembalikan data pengguna (tanpa hash password)
                return {
                    'idPengguna': matched_user['idPengguna'],
                    'namaLengkap': matched_user['namaLengkap'],
                    'email': matched_user['email'],
                    'tipeAkun': matched_user['tipeAkun'],
                    'prodi': matched_user.get('prodi', ''),
                    'idNotebook': matched_user.get('idNotebook', '')
                }

        except pymysql.MySQLError as err:
            print(f"[AuthController.login] Database Error: {err}")
            return None
        except Exception as e:
            print(f"[AuthController.login] Error: {e}")
            return None
        finally:
            if conn:
                conn.close()

    # Menghapus sesi login pengguna aktif
    def logout(self, idPengguna: str) -> bool:
        """Menghapus sesi login pengguna aktif."""
        return True

    # Memperbarui passwordHash akun pengguna terdaftar di tabel Pengguna (Lupa Password)
    def reset_password(self, emailOrUsername: str, newPasswordPlain: str) -> tuple[bool, str]:
        """
        Memperbarui passwordHash akun pengguna terdaftar di tabel Pengguna (Lupa Password).
        Sesuai SKPL, pencocokan dilakukan berdasarkan email atau nama lengkap terdaftar.
        """
        ident = str(emailOrUsername or "").strip()
        if not ident:
            return False, "Email atau Nama Lengkap wajib diisi."

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT idPengguna, email
                    FROM Pengguna
                    WHERE LOWER(email) = LOWER(%s)
                    LIMIT 1;
                    """,
                    (ident,),
                )
                user = cursor.fetchone()

                if not user:
                    cursor.execute(
                        """
                        SELECT idPengguna, email
                        FROM Pengguna
                        WHERE LOWER(namaLengkap) = LOWER(%s)
                        LIMIT 5;
                        """,
                        (ident,),
                    )
                    matches = cursor.fetchall()
                    if len(matches) > 1:
                        return False, "Nama lengkap cocok dengan lebih dari satu akun. Gunakan email kampus lengkap Anda."
                    if len(matches) == 1:
                        user = matches[0]

                if not user:
                    return False, "Email atau Nama Lengkap tidak ditemukan dalam sistem FlowNote."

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

    # Memverifikasi hak akses khusus admin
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


# [GET/POST /login] Rute autentikasi Login Pengguna (UC-02)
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

    # Tangkap parameter input formulir (mendukung field 'email' maupun 'username')
    email = (request.form.get('email') or request.form.get('username') or '').strip()
    password = request.form.get('password', '')
    remember_raw = str(request.form.get('remember') or '').strip().lower()
    remember_me = remember_raw in ('on', 'true', '1', 'yes')

    if not email or not password:
        return render_template(
            'auth/login.html',
            error="Username atau Password salah",
            email=email
        ), 401

    # Eksekusi pengecekan kredensial melalui controller
    user = auth_controller.login(email, password)

    if user:
        # Buat sesi login Flask sesuai pilihan "Ingat sesi"
        session.clear()
        session['user'] = user
        mark_user_online(user['idPengguna'])
        if remember_me:
            session.permanent = True
        else:
            session.permanent = False
            session['ephemeral_auth'] = True
            session['last_activity'] = int(time.time())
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


# [GET/POST /register] Rute registrasi akun baru pengguna (UC-01)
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
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    tipeAkun_raw = request.form.get('tipeAkun', 'Mahasiswa').strip()
    tipeAkun = "Dosen" if tipeAkun_raw.lower() == "dosen" else "Mahasiswa"

    # 1. Validasi Kekosongan Bidang (Required Fields)
    if not namaLengkap or not nomorInduk or not email or not password:
        return render_template(
            'auth/register.html',
            error="Semua field wajib diisi.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400

    # 2. Validasi Format Nama Lengkap (hanya huruf, spasi, tanda baca gelar)
    if not re.match(r"^[a-zA-Z\s\.,']+$", namaLengkap):
        return render_template(
            'auth/register.html',
            error="Nama lengkap hanya boleh berisi karakter huruf, spasi, dan gelar akademik.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400

    # 3. Validasi NIM/NIP (hanya angka, panjang 7-20 digit)
    if not nomorInduk.isdigit():
        return render_template(
            'auth/register.html',
            error="NIM/NIP hanya boleh berisi karakter angka.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400

    if len(nomorInduk) < 7 or len(nomorInduk) > 20:
        return render_template(
            'auth/register.html',
            error="NIM/NIP harus memiliki panjang antara 7 hingga 20 digit angka.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400

    # 4. Validasi Format Email Kampus Resmi (.ac.id atau .edu)
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.(ac\.id|edu)$", email.lower()):
        return render_template(
            'auth/register.html',
            error="Email harus menggunakan alamat email resmi institusi kampus (berakhiran .ac.id atau .edu).",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400

    # 5. Validasi Kekuatan Kata Sandi (minimal 8 karakter, kombinasi huruf dan angka)
    if len(password) < 8:
        return render_template(
            'auth/register.html',
            error="Password harus memiliki minimal 8 karakter.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400

    if not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        return render_template(
            'auth/register.html',
            error="Password wajib mengandung kombinasi karakter huruf dan angka.",
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400

    ok, reg_msg = auth_controller.register_akun(
        namaLengkap=namaLengkap,
        email=email,
        password=password,
        tipeAkun=tipeAkun,
        nomorInduk=nomorInduk
    )

    if ok:
        return render_template(
            'auth/login.html',
            success=reg_msg,
            email=email
        )
    else:
        return render_template(
            'auth/register.html',
            error=reg_msg,
            namaLengkap=namaLengkap,
            nomorInduk=nomorInduk,
            email=email,
            tipeAkun=tipeAkun
        ), 400


# [GET/POST /forgot-password] Rute pemulihan / reset kata sandi pengguna (Terhubung langsung ke MySQL Pengguna)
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


# [GET /logout] Menghapus sesi login pengguna, menandai offline real-time, dan redirect ke halaman login
@auth_bp.route('/logout', methods=['GET'])
def logout():
    """Menghapus sesi login pengguna, menandai offline real-time, dan redirect ke halaman login."""
    curr = session.get('user')
    if isinstance(curr, dict) and curr.get('idPengguna'):
        mark_user_offline(curr['idPengguna'])
    session.clear()
    return redirect(url_for('auth.login'))


# [GET /dashboard] Halaman Beranda utama FlowNote v2.0 terhubung langsung ke data MySQL per pengguna
@auth_bp.route('/dashboard', methods=['GET'])
def dashboard():
    """
    Halaman Beranda utama FlowNote v2.0 terhubung langsung ke data MySQL per pengguna.
    """
    if 'user' not in session:
        return redirect(url_for('auth.login'))

    user = session['user']
    user_id = user['idPengguna']
    first_name = str(user.get('namaLengkap') or 'Student').split()[0]

    hour = now_wib().hour
    if 4 <= hour < 12:
        greeting_label = "Good Morning"
    elif 12 <= hour < 17:
        greeting_label = "Good Afternoon"
    else:
        greeting_label = "Good Evening"

    today_str = format_tanggal_id(now_wib())

    recent_notes = []
    total_notes_count = 0
    pending_todos = []
    total_todos = 0
    done_todos = 0
    pending_count = 0
    upcoming_schedules = []

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # 1. Total catatan & 3 catatan terbaru milik user login
            cursor.execute(
                "SELECT COUNT(*) AS cnt FROM Catatan WHERE idPengguna = %s;",
                (user_id,),
            )
            total_notes_count = int((cursor.fetchone() or {}).get('cnt', 0))

            cursor.execute(
                """
                SELECT c.idCatatan, c.judulCatatan, c.isiKonten, c.tglDiubah, c.statusSimpan,
                       n.NamaNotebook,
                       EXISTS(
                           SELECT 1 FROM Tag t
                           WHERE t.idCatatan = c.idCatatan AND LOWER(REPLACE(t.namaTag, '#', '')) = 'bookmark'
                       ) AS is_bookmarked
                FROM Catatan c
                LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                WHERE c.idPengguna = %s
                ORDER BY c.tglDiubah DESC
                LIMIT 3;
                """,
                (user_id,),
            )
            for row in cursor.fetchall():
                plain = strip_html(row.get('isiKonten') or '')
                snippet = (plain[:110] + '...') if len(plain) > 110 else (plain or 'Belum ada konten catatan.')
                recent_notes.append({
                    'idCatatan': row['idCatatan'],
                    'judulCatatan': row['judulCatatan'],
                    'notebook': row.get('NamaNotebook') or 'Umum',
                    'snippet': snippet,
                    'updated_rel': format_relative_id(row.get('tglDiubah')),
                    'is_bookmarked': bool(row.get('is_bookmarked')),
                })

            # 2. Ringkasan Tugas (TugasTodo)
            cursor.execute(
                """
                SELECT COUNT(*) AS total_cnt,
                       SUM(CASE WHEN isSelesai = 1 THEN 1 ELSE 0 END) AS done_cnt
                FROM TugasTodo
                WHERE idPengguna = %s;
                """,
                (user_id,),
            )
            t_stat = cursor.fetchone() or {}
            total_todos = int(t_stat.get('total_cnt') or 0)
            done_todos = int(t_stat.get('done_cnt') or 0)
            pending_count = max(0, total_todos - done_todos)

            cursor.execute(
                """
                SELECT idTugasTodo, isiTugas, isSelesai, tglDibuat
                FROM TugasTodo
                WHERE idPengguna = %s
                ORDER BY isSelesai ASC, tglDibuat DESC
                LIMIT 5;
                """,
                (user_id,),
            )
            now_dt = now_wib()
            for row in cursor.fetchall():
                dt = row.get('tglDibuat')
                parsed_td = parse_todo_payload(row.get('isiTugas'))
                raw_tenggat = str(parsed_td.get('tenggat') or '').strip()
                date_label = "-"
                if raw_tenggat:
                    try:
                        if "T" in raw_tenggat or (" " in raw_tenggat and len(raw_tenggat) >= 16 and raw_tenggat[4:5] == "-"):
                            dt_t = datetime.strptime(raw_tenggat[:16].replace(" ", "T"), "%Y-%m-%dT%H:%M")
                            date_label = f"{dt_t.day} {MONTHS_SHORT_ID[dt_t.month]} {dt_t.year}, {dt_t.strftime('%H:%M')}"
                        else:
                            dt_t = datetime.strptime(raw_tenggat[:10], "%Y-%m-%d")
                            date_label = f"{dt_t.day} {MONTHS_SHORT_ID[dt_t.month]} {dt_t.year}"
                    except ValueError:
                        date_label = raw_tenggat
                elif isinstance(dt, datetime):
                    if dt.date() == now_dt.date():
                        date_label = f"Hari Ini, {dt.strftime('%H:%M')}"
                    else:
                        date_label = f"{dt.day} {MONTHS_SHORT_ID[dt.month]} {dt.year}"
                pending_todos.append({
                    'idTugasTodo': row['idTugasTodo'],
                    'isiTugas': parsed_td.get('title') or row['isiTugas'],
                    'isSelesai': bool(row['isSelesai']),
                    'date_label': date_label,
                })

            # 3. Agenda Terdekat (JadwalKalender — hanya agenda mendatang / hari ini yang belum lewat)
            cursor.execute(
                """
                SELECT idJadwal, judulKegiatan, tanggalJadwal, pengingatAktif
                FROM JadwalKalender
                WHERE idPengguna = %s AND tanggalJadwal >= NOW()
                ORDER BY tanggalJadwal ASC
                LIMIT 4;
                """,
                (user_id,),
            )
            sched_rows = cursor.fetchall()

            has_today_schedule = False
            today_date = now_wib().date()
            for row in sched_rows:
                dt = row.get('tanggalJadwal')
                parsed_sched = parse_schedule_title(row.get('judulKegiatan'))
                time_badge = "-"
                if isinstance(dt, datetime):
                    if dt.date() == today_date:
                        has_today_schedule = True
                    jam_disp = f"{dt.strftime('%H:%M')} - {parsed_sched['end_time']}" if parsed_sched['end_time'] else dt.strftime('%H:%M')
                    time_badge = f"{dt.day} {MONTHS_SHORT_ID[dt.month]} {dt.year} • {jam_disp} WIB"
                upcoming_schedules.append({
                    'idJadwal': row['idJadwal'],
                    'judulKegiatan': parsed_sched['title'],
                    'time_badge': time_badge,
                    'pengingatAktif': bool(row['pengingatAktif']),
                })
    except Exception as exc:
        print(f"[auth.dashboard] Error: {exc}")
    finally:
        if conn:
            conn.close()

    agenda_badge = "Hari Ini" if has_today_schedule else ("Terjadwal" if upcoming_schedules else "Kosong")
    completion_pct = int(round((done_todos / total_todos) * 100)) if total_todos > 0 else 0
    circumference = 251.32
    donut_offset = round(circumference * (1 - completion_pct / 100.0), 2)

    return render_template(
        'dashboard/dashboard.html',
        greeting_title=f"{greeting_label}, {first_name}!",
        today_str=today_str,
        recent_notes=recent_notes,
        total_notes_count=total_notes_count,
        pending_todos=pending_todos,
        total_todos=total_todos,
        done_todos=done_todos,
        pending_count=pending_count,
        upcoming_schedules=upcoming_schedules,
        agenda_badge=agenda_badge,
        completion_pct=completion_pct,
        donut_offset=donut_offset,
    )
