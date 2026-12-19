# ==============================================================================
# FlowNote v2.0 - Configuration & Settings Controller (UC-03 & UC-09)
# Preferensi Akun, Penggantian Tema (Light/Dark), & Pengaturan Sistem (Full-Stack)
# ==============================================================================

import os
import re
import pymysql
from typing import Dict, Any, Optional
from flask import Blueprint, render_template, request, session, redirect, url_for, current_app
from werkzeug.utils import secure_filename
from database.connection import get_db_connection, db_transaction
from app.utils.helpers import (
    api_response,
    get_current_user,
    get_current_user_id,
)
from app.utils.db_services import (
    ensure_default_config,
    get_user_owned_product_ids,
    get_user_subscription_info,
    resolve_display_nim,
    compute_initials,
    get_user_notifications,
    get_user_avatar_url,
    delete_user_avatar_files,
)
from app.entities.konfigurasi import Konfigurasi

config_bp = Blueprint("config", __name__)


# Kelas ConfigController: Controller untuk menangani use case UC-03 / UC-09: Pengaturan Preferensi Sistem
class ConfigController:
    """
    Controller untuk menangani use case UC-03 / UC-09: Pengaturan Preferensi Sistem.
    Terhubung langsung ke tabel Konfigurasi, Pengguna, MahasiswaDosen, dan JadwalKalender.
    """

    # Konstruktor: menginisialisasi objek controller ConfigController
    def __init__(self) -> None:
        pass

    # Mengambil data profil lengkap & pengaturan preferensi aktif milik pengguna
    def getPengaturan(self, idPengguna: str) -> Optional[Dict[str, Any]]:
        """Mengambil data profil lengkap & pengaturan preferensi aktif milik pengguna."""
        conn = None
        try:
            conn = get_db_connection()
            cfg_row = ensure_default_config(conn, idPengguna)
            cfg_entity = Konfigurasi(
                idConfig=cfg_row["idConfig"],
                idPengguna=idPengguna,
                modeTema=cfg_row["modeTema"],
                bahasa=cfg_row["bahasa"],
                autoSaveAktif=bool(cfg_row["autoSaveAktif"]),
            )

            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT p.idPengguna, p.namaLengkap, p.email, p.tipeAkun,
                           md.prodi, md.idNotebook
                    FROM Pengguna p
                    LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                    WHERE p.idPengguna = %s
                    LIMIT 1;
                    """,
                    (idPengguna,),
                )
                user = cursor.fetchone()
                if not user:
                    return None

                cursor.execute(
                    """
                    SELECT COUNT(*) AS total_j,
                           SUM(CASE WHEN pengingatAktif = 1 THEN 1 ELSE 0 END) AS active_j
                    FROM JadwalKalender
                    WHERE idPengguna = %s;
                    """,
                    (idPengguna,),
                )
                j_row = cursor.fetchone() or {}
                total_j = int(j_row.get("total_j") or 0)
                active_j = int(j_row.get("active_j") or 0)
                notif_aktif = True if total_j == 0 else (active_j > 0)

            owned_ids = get_user_owned_product_ids(conn, idPengguna)
            sub_info = get_user_subscription_info(conn, idPengguna)
            is_premium = sub_info["is_active"]

            return {
                "profile": {
                    "idPengguna": user["idPengguna"],
                    "nama_lengkap": user["namaLengkap"],
                    "email_institusi": user["email"],
                    "nim": resolve_display_nim(user["idPengguna"]),
                    "departemen_fakultas": user.get("prodi") or ("Administrator Sistem" if user["tipeAkun"] == "Admin" else "Informatika"),
                    "initials": compute_initials(user["namaLengkap"]),
                    "avatar_url": get_user_avatar_url(user["idPengguna"]),
                    "role_badge": user["tipeAkun"],
                    "is_verified": True,
                },
                "pref": {
                    "idConfig": cfg_entity.getIdConfig(),
                    "theme": cfg_entity.getModeTema().lower(),
                    "modeTema": cfg_entity.getModeTema(),
                    "bahasa": cfg_entity.getBahasa(),
                    "autosave_enabled": cfg_entity.getAutoSaveAktif(),
                    "notifications_enabled": notif_aktif,
                    "is_premium": is_premium,
                    "is_premium_expired": sub_info["is_expired"],
                    "premium_expires_display": sub_info["expires_display"],
                    "premium_days_left": sub_info["days_left"],
                    "premium_status_note": sub_info["status_note"],
                    "license_tier": (
                        "FlowNote Premium (Aktif)"
                        if is_premium
                        else ("FlowNote Basic (Langganan Berakhir)" if sub_info["is_expired"] else "FlowNote Basic")
                    ),
                    "app_version": "v2.0.4",
                    "compliance": "ISO/IEC 27001",
                },
            }
        except Exception as exc:
            print(f"[ConfigController.getPengaturan] Error: {exc}")
            return None
        finally:
            if conn:
                conn.close()

    # Memperbarui tema tampilan (Light / Dark) ke MySQL
    def updateTema(self, idPengguna: str, tema: str) -> bool:
        """Memperbarui tema tampilan (Light / Dark) ke MySQL."""
        normalized = "Dark" if str(tema).strip().lower() == "dark" else "Light"
        conn = None
        try:
            conn = get_db_connection()
            ensure_default_config(conn, idPengguna)
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE Konfigurasi SET modeTema = %s WHERE idPengguna = %s;",
                    (normalized, idPengguna),
                )
            return True
        except Exception as exc:
            print(f"[ConfigController.updateTema] Error: {exc}")
            return False
        finally:
            if conn:
                conn.close()

    # Memperbarui preferensi bahasa antarmuka
    def updateBahasa(self, idPengguna: str, bahasa: str) -> bool:
        """Memperbarui preferensi bahasa antarmuka."""
        val = str(bahasa or "Indonesia").strip()[:20] or "Indonesia"
        conn = None
        try:
            conn = get_db_connection()
            ensure_default_config(conn, idPengguna)
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE Konfigurasi SET bahasa = %s WHERE idPengguna = %s;",
                    (val, idPengguna),
                )
            return True
        except Exception as exc:
            print(f"[ConfigController.updateBahasa] Error: {exc}")
            return False
        finally:
            if conn:
                conn.close()

    # Mengaktifkan atau menonaktifkan auto-save pada editor catatan
    def updateAutoSave(self, idPengguna: str, aktif: bool) -> bool:
        """Mengaktifkan atau menonaktifkan auto-save pada editor catatan."""
        conn = None
        try:
            conn = get_db_connection()
            ensure_default_config(conn, idPengguna)
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE Konfigurasi SET autoSaveAktif = %s WHERE idPengguna = %s;",
                    (bool(aktif), idPengguna),
                )
            return True
        except Exception as exc:
            print(f"[ConfigController.updateAutoSave] Error: {exc}")
            return False
        finally:
            if conn:
                conn.close()

    # Mengaktifkan atau menonaktifkan pengingat jadwal di tabel JadwalKalender
    def toggleNotifikasi(self, idPengguna: str, aktif: bool) -> bool:
        """Mengaktifkan atau menonaktifkan pengingat jadwal di tabel JadwalKalender."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE JadwalKalender SET pengingatAktif = %s WHERE idPengguna = %s;",
                    (bool(aktif), idPengguna),
                )
            return True
        except Exception as exc:
            print(f"[ConfigController.toggleNotifikasi] Error: {exc}")
            return False
        finally:
            if conn:
                conn.close()

    # Memperbarui nama lengkap dan prodi pengguna; email institusi dikunci sesuai SKPL
    def updateProfil(
        self, idPengguna: str, namaLengkap: str, email: str, prodi: str
    ) -> tuple[bool, str]:
        """Memperbarui nama lengkap dan prodi pengguna; email institusi dikunci sesuai SKPL."""
        nama_clean = str(namaLengkap or "").strip()
        email_clean = str(email or "").strip().lower()
        prodi_clean = str(prodi or "").strip()

        if len(nama_clean) < 2:
            return False, "Nama lengkap minimal 2 karakter."

        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "SELECT email FROM Pengguna WHERE idPengguna = %s LIMIT 1;",
                        (idPengguna,),
                    )
                    cur_row = cursor.fetchone()
                    if not cur_row:
                        return False, "Akun pengguna tidak ditemukan."
                    locked_email = str(cur_row["email"] or "").strip().lower()
                    if email_clean and email_clean != locked_email:
                        return False, "Email institusi dikunci dan tidak dapat diubah."

                    cursor.execute(
                        "UPDATE Pengguna SET namaLengkap = %s WHERE idPengguna = %s;",
                        (nama_clean[:100], idPengguna),
                    )

                    cursor.execute(
                        "SELECT idPengguna FROM MahasiswaDosen WHERE idPengguna = %s LIMIT 1;",
                        (idPengguna,),
                    )
                    if cursor.fetchone():
                        cursor.execute(
                            "UPDATE MahasiswaDosen SET prodi = %s WHERE idPengguna = %s;",
                            (prodi_clean[:50] or "Informatika", idPengguna),
                        )
            return True, "Profil akun berhasil diperbarui ke database."
        except pymysql.MySQLError as exc:
            print(f"[ConfigController.updateProfil] DB Error: {exc}")
            return False, "Gagal memperbarui profil di database."


config_controller = ConfigController()


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@config_bp.before_request
def require_login():
    """Memastikan seluruh rute modul Pengaturan terproteksi sesi login."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER + REST API)
# ==============================================================================

@config_bp.route("/settings", methods=["GET"])
def settings_page():
    """Menampilkan halaman utama Pengaturan & Konfigurasi Sistem (UC-03)."""
    user_id = get_current_user_id()
    data = config_controller.getPengaturan(user_id)
    if not data:
        return redirect(url_for("auth.logout"))
    return render_template(
        "settings/settings.html",
        profile=data["profile"],
        pref=data["pref"],
    )


# [GET /api/settings] Mengembalikan JSON profil dan preferensi milik pengguna login
@config_bp.route("/api/settings", methods=["GET"])
def api_get_settings():
    """Mengembalikan JSON profil dan preferensi milik pengguna login."""
    user_id = get_current_user_id()
    data = config_controller.getPengaturan(user_id)
    if not data:
        return api_response(False, "Pengguna tidak ditemukan.", status_code=404)
    return api_response(True, "Pengaturan berhasil diambil.", data)


# [PUT/POST /api/settings/profile] Menyimpan perubahan nama & prodi pengguna; menolak upaya penggantian email terkunci
@config_bp.route("/api/settings/profile", methods=["PUT", "POST"])
def api_update_profile():
    """Menyimpan perubahan nama & prodi pengguna; menolak upaya penggantian email terkunci."""
    user = get_current_user()
    payload = request.get_json(silent=True) or {}
    nama = payload.get("namaLengkap") or payload.get("nama_lengkap") or ""
    email = payload.get("email") or payload.get("email_institusi") or ""
    prodi = payload.get("prodi") or payload.get("departemen_fakultas") or "Informatika"

    ok, msg = config_controller.updateProfil(user["idPengguna"], nama, email, prodi)
    if not ok:
        status = 403 if "dikunci" in msg.lower() else 400
        return api_response(False, msg, status_code=status)

    # Sinkronkan data sesi Flask (email tetap dipertahankan dari database/sesi)
    updated_user = dict(user)
    updated_user["namaLengkap"] = str(nama).strip()[:100]
    updated_user["prodi"] = str(prodi).strip()[:50] or updated_user.get("prodi", "")
    session["user"] = updated_user

    data = config_controller.getPengaturan(user["idPengguna"])
    return api_response(True, msg, data)


# Memvalidasi magic bytes header gambar agar berkas bukan skrip/eksekutabel tersamar
def _is_valid_raster_image(raw_head: bytes, ext: str) -> bool:
    """Memvalidasi magic bytes header gambar agar berkas bukan skrip/eksekutabel tersamar."""
    if ext == ".png":
        return raw_head.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in (".jpg", ".jpeg"):
        return raw_head.startswith(b"\xff\xd8\xff")
    if ext == ".webp":
        return len(raw_head) >= 12 and raw_head[:4] == b"RIFF" and raw_head[8:12] == b"WEBP"
    return False


# [POST /api/settings/avatar] Mengunggah & memvalidasi foto profil pengguna ke static/uploads/avatars/
@config_bp.route("/api/settings/avatar", methods=["POST"])
def api_upload_avatar():
    """Mengunggah & memvalidasi foto profil pengguna ke static/uploads/avatars/."""
    user_id = get_current_user_id()
    if "avatar" not in request.files or not request.files["avatar"].filename:
        return api_response(False, "Pilih berkas gambar foto profil terlebih dahulu.", status_code=400)

    f = request.files["avatar"]
    fname = secure_filename(f.filename)
    _, ext = os.path.splitext(fname.lower())
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        return api_response(
            False,
            "Format foto tidak didukung. Gunakan gambar .png, .jpg, .jpeg, atau .webp.",
            status_code=400,
        )

    raw_bytes = f.read(2 * 1024 * 1024 + 1)
    if not raw_bytes:
        return api_response(False, "Berkas foto profil kosong.", status_code=400)
    if len(raw_bytes) > 2 * 1024 * 1024:
        return api_response(False, "Ukuran foto profil maksimal 2 MB.", status_code=400)
    if not _is_valid_raster_image(raw_bytes[:16], ext):
        return api_response(
            False,
            "Berkas bukan file gambar yang valid (header PNG/JPG/WEBP tidak cocok).",
            status_code=400,
        )

    safe_uid = re.sub(r"[^A-Za-z0-9_\-]", "", str(user_id))
    root_dir = os.path.abspath(os.path.join(current_app.root_path, ".."))
    avatar_dir = os.path.join(root_dir, "static", "uploads", "avatars")
    os.makedirs(avatar_dir, exist_ok=True)
    delete_user_avatar_files(safe_uid, root_dir=root_dir)

    dest_path = os.path.join(avatar_dir, f"{safe_uid}{ext}")
    with open(dest_path, "wb") as out_f:
        out_f.write(raw_bytes)

    avatar_url = get_user_avatar_url(safe_uid, root_dir=root_dir)
    return api_response(True, "Foto profil berhasil diperbarui!", {"avatar_url": avatar_url}, status_code=200)


# [DELETE /api/settings/avatar] Menghapus foto profil khusus dan mengembalikan tampilan ke inisial nama
@config_bp.route("/api/settings/avatar", methods=["DELETE"])
def api_delete_avatar():
    """Menghapus foto profil khusus dan mengembalikan tampilan ke inisial nama."""
    user = get_current_user() or {}
    user_id = get_current_user_id()
    root_dir = os.path.abspath(os.path.join(current_app.root_path, ".."))
    delete_user_avatar_files(user_id, root_dir=root_dir)
    initials = compute_initials(user.get("namaLengkap") or "FN")
    return api_response(
        True,
        "Foto profil dihapus; tampilan kembali ke inisial akun.",
        {"avatar_url": None, "initials": initials},
    )


# [PUT/POST /api/settings/theme] Memperbarui modeTema ('Light' / 'Dark') pada tabel Konfigurasi
@config_bp.route("/api/settings/theme", methods=["PUT", "POST"])
def api_update_theme():
    """Memperbarui modeTema ('Light' / 'Dark') pada tabel Konfigurasi."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    tema = payload.get("theme") or payload.get("modeTema") or "light"
    ok = config_controller.updateTema(user_id, tema)
    if not ok:
        return api_response(False, "Gagal menyimpan preferensi tema.", status_code=500)
    normalized = "dark" if str(tema).strip().lower() == "dark" else "light"
    return api_response(True, f"Mode tema {normalized} berhasil disimpan.", {"theme": normalized})


# [PUT/POST /api/settings/preferences] Memperbarui autoSaveAktif, notifikasiAktif, dan bahasa pengguna
@config_bp.route("/api/settings/preferences", methods=["PUT", "POST"])
def api_update_preferences():
    """Memperbarui autoSaveAktif, notifikasiAktif, dan bahasa pengguna."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}

    if "autoSaveAktif" in payload or "autosave_enabled" in payload:
        val = bool(payload.get("autoSaveAktif", payload.get("autosave_enabled")))
        if not config_controller.updateAutoSave(user_id, val):
            return api_response(False, "Gagal menyimpan pengaturan auto-save.", status_code=500)

    if "notifications_enabled" in payload or "notifAktif" in payload:
        val = bool(payload.get("notifications_enabled", payload.get("notifAktif")))
        if not config_controller.toggleNotifikasi(user_id, val):
            return api_response(False, "Gagal menyimpan pengaturan notifikasi.", status_code=500)
        session["notif_enabled"] = val

    if "bahasa" in payload:
        config_controller.updateBahasa(user_id, payload["bahasa"])

    data = config_controller.getPengaturan(user_id)
    return api_response(True, "Preferensi sistem berhasil diperbarui.", data["pref"] if data else None)


# [GET /api/notifications] Mengembalikan daftar notifikasi real-time milik pengguna login dari MySQL
@config_bp.route("/api/notifications", methods=["GET"])
def api_get_notifications():
    """Mengembalikan daftar notifikasi real-time milik pengguna login dari MySQL."""
    user_id = get_current_user_id()
    conn = None
    try:
        conn = get_db_connection()
        read_ids = set(session.get("notif_read_ids", []))
        items = get_user_notifications(conn, user_id, read_ids=read_ids)
        unread_count = sum(1 for item in items if item.get("is_unread"))
        return api_response(
            True,
            "Notifikasi berhasil diambil.",
            {
                "notifications": items,
                "unread_count": unread_count,
                "total_count": len(items),
            },
        )
    except Exception as exc:
        print(f"[api_get_notifications] Error: {exc}")
        return api_response(False, "Gagal memuat notifikasi.", status_code=500)
    finally:
        if conn:
            conn.close()


# [POST /api/notifications/read] Menandai satu atau seluruh notifikasi aktif sebagai sudah dibaca di sesi pengguna
@config_bp.route("/api/notifications/read", methods=["POST"])
def api_mark_notifications_read():
    """Menandai satu atau seluruh notifikasi aktif sebagai sudah dibaca di sesi pengguna."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    mark_all = bool(payload.get("all"))
    target_ids = payload.get("ids") or []

    conn = None
    try:
        conn = get_db_connection()
        current_read = list(session.get("notif_read_ids", []))
        read_set = set(current_read)

        items = get_user_notifications(conn, user_id, read_ids=read_set)
        if mark_all:
            for item in items:
                read_set.add(str(item["id"]))
        elif isinstance(target_ids, list):
            for nid in target_ids:
                if nid:
                    read_set.add(str(nid))

        # Batasi ukuran riwayat ID di cookie session agar tetap ringan
        session["notif_read_ids"] = list(read_set)[-150:]
        session.modified = True

        updated_items = get_user_notifications(conn, user_id, read_ids=read_set)
        unread_count = sum(1 for item in updated_items if item.get("is_unread"))
        return api_response(
            True,
            "Status baca notifikasi diperbarui.",
            {
                "unread_count": unread_count,
                "total_count": len(updated_items),
            },
        )
    except Exception as exc:
        print(f"[api_mark_notifications_read] Error: {exc}")
        return api_response(False, "Gagal memperbarui status notifikasi.", status_code=500)
    finally:
        if conn:
            conn.close()
