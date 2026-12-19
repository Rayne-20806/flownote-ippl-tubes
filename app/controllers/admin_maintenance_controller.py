# ==============================================================================
# FlowNote v2.0 - Admin Database Maintenance Controller (UC-14)
# Pencadangan (.sql dump nyata), Pemulihan (.sql), Optimasi 18 Tabel, & Statistik
# ==============================================================================

import os
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from flask import Blueprint, request, Response, current_app, redirect, url_for
from database.connection import get_db_connection
from config.settings import Config
from app.utils.helpers import api_response, generate_id, get_current_user, get_current_user_id, is_admin_user
from app.utils.db_services import format_tanggal_id, now_wib, MONTHS_SHORT_ID
from app.entities.log_backup import LogBackup

admin_maintenance_bp = Blueprint("admin_maintenance", __name__)


# Mengembalikan path absolut folder backups/ dan membuatnya otomatis jika belum ada
def _backup_dir() -> str:
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    bdir = os.path.join(root, "backups")
    os.makedirs(bdir, exist_ok=True)
    return bdir


# Membangun skrip SQL dump autentik seluruh tabel FlowNote dari PyMySQL
def _build_sql_dump(conn) -> str:
    """Membangun skrip SQL dump autentik seluruh tabel FlowNote dari PyMySQL."""
    lines = [
        "-- =============================================================================",
        f"-- FlowNote v2.0 Database Backup Snapshot",
        f"-- Database: {Config.DB_NAME}",
        f"-- Generated: {now_wib().strftime('%Y-%m-%d %H:%M:%S WIB')}",
        "-- =============================================================================",
        "",
        "SET FOREIGN_KEY_CHECKS=0;",
        "",
    ]
    with conn.cursor() as cursor:
        cursor.execute("SHOW TABLES;")
        table_rows = cursor.fetchall()
        table_names = [list(r.values())[0] for r in table_rows]

        for tbl in table_names:
            cursor.execute(f"SHOW CREATE TABLE `{tbl}`;")
            create_info = cursor.fetchone()
            create_sql = list(create_info.values())[1] if create_info else ""
            lines.append(f"-- Structure for table `{tbl}`")
            lines.append(f"DROP TABLE IF EXISTS `{tbl}`;")
            lines.append(f"{create_sql};")
            lines.append("")

            cursor.execute(f"SELECT * FROM `{tbl}`;")
            data_rows = cursor.fetchall()
            if data_rows:
                cols = list(data_rows[0].keys())
                col_sql = ", ".join(f"`{c}`" for c in cols)
                lines.append(f"-- Data for table `{tbl}` ({len(data_rows)} rows)")
                for r in data_rows:
                    vals = ", ".join(conn.escape(r[c]) for c in cols)
                    lines.append(f"INSERT INTO `{tbl}` ({col_sql}) VALUES ({vals});")
                lines.append("")

    lines.append("SET FOREIGN_KEY_CHECKS=1;")
    return "\n".join(lines) + "\n"


# Memformat ukuran berkas byte menjadi format ramah baca (B, KB, MB, GB)
def _format_size(num_bytes: int) -> str:
    if num_bytes <= 0:
        return "Snapshot SQL"
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024.0:.1f} KB"
    return f"{num_bytes / (1024.0 * 1024.0):.2f} MB"


# Kelas AdminMaintenanceController: Controller untuk menangani use case UC-14: Backup, Restore, Optimasi, & Statistik DB
class AdminMaintenanceController:
    """
    Controller untuk menangani use case UC-14: Backup, Restore, Optimasi, & Statistik DB.
    """

    # Konstruktor: menginisialisasi objek controller AdminMaintenanceController
    def __init__(self) -> None:
        pass

    # Melakukan export dump SQL nyata ke disk dan mencatat riwayat di LogBackup
    def jalankanBackupDatabase(self, idAdmin: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """Melakukan export dump SQL nyata ke disk dan mencatat riwayat di LogBackup."""
        conn = None
        try:
            conn = get_db_connection()
            sql_dump = _build_sql_dump(conn)

            ts = now_wib()
            filename = f"flownote_backup_{ts.strftime('%Y%m%d_%H%M%S')}.sql"
            abs_path = os.path.join(_backup_dir(), filename)
            with open(abs_path, "w", encoding="utf-8") as fh:
                fh.write(sql_dump)
            size_bytes = os.path.getsize(abs_path)

            log_id = generate_id("BAK", 8)
            rel_path = f"/backups/{filename}"

            with conn.cursor() as cursor:
                cursor.execute("SELECT idPengguna FROM Admin WHERE idPengguna = %s LIMIT 1;", (idAdmin,))
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO Admin (idPengguna, kodeAkses, terakhirLogin) VALUES (%s, 'ADM-ROOT', NOW());",
                        (idAdmin,),
                    )

                entity = LogBackup(log_id, idAdmin, ts, rel_path, True)
                cursor.execute(
                    """
                    INSERT INTO LogBackup (idLog, idAdmin, waktuBackup, lokasiFileBackup, statusSukses)
                    VALUES (%s, %s, NOW(), %s, %s);
                    """,
                    (entity.getIdLog(), entity.getIdAdmin(), entity.getLokasiFileBackup(), entity.getStatusSukses()),
                )

            item = {
                "idLog": log_id,
                "filename": filename,
                "lokasiFileBackup": rel_path,
                "waktuFormatted": f"{ts.day} {MONTHS_SHORT_ID[ts.month]} {ts.year}, {ts.strftime('%H:%M')} WIB",
                "bannerDate": format_tanggal_id(ts),
                "sizeFormatted": _format_size(size_bytes),
                "statusSukses": True,
            }
            return item, f"Backup Database Berhasil ({filename})"
        except Exception as exc:
            print(f"[AdminMaintenanceController.jalankanBackupDatabase] Error: {exc}")
            return None, f"Gagal membuat cadangan database: {exc}"
        finally:
            if conn:
                conn.close()

    # Mengambil histori seluruh aktivitas backup dari tabel LogBackup
    def getRiwayatBackup(self) -> List[Dict[str, Any]]:
        """Mengambil histori seluruh aktivitas backup dari tabel LogBackup."""
        conn = None
        out: List[Dict[str, Any]] = []
        bdir = _backup_dir()
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT lb.idLog, lb.idAdmin, lb.waktuBackup, lb.lokasiFileBackup, lb.statusSukses,
                           COALESCE(p.namaLengkap, 'Administrator') AS adminName
                    FROM LogBackup lb
                    LEFT JOIN Pengguna p ON lb.idAdmin = p.idPengguna
                    ORDER BY lb.waktuBackup DESC, lb.idLog DESC;
                    """
                )
                for r in cursor.fetchall():
                    loc = str(r.get("lokasiFileBackup") or "")
                    fname = os.path.basename(loc) or f"{r['idLog']}.sql"
                    disk_path = os.path.join(bdir, fname)
                    size_bytes = os.path.getsize(disk_path) if os.path.isfile(disk_path) else 0
                    dt = r.get("waktuBackup")
                    waktu_fmt = f"{dt.day} {MONTHS_SHORT_ID[dt.month]} {dt.year}, {dt.strftime('%H:%M')} WIB" if isinstance(dt, datetime) else "-"
                    banner_dt = format_tanggal_id(dt) if isinstance(dt, datetime) else "-"
                    out.append({
                        "idLog": r["idLog"],
                        "idAdmin": r["idAdmin"],
                        "adminName": r["adminName"],
                        "filename": fname,
                        "lokasiFileBackup": loc,
                        "waktuFormatted": waktu_fmt,
                        "bannerDate": banner_dt,
                        "sizeFormatted": _format_size(size_bytes),
                        "statusSukses": bool(r.get("statusSukses", True)),
                    })
            return out
        except Exception as exc:
            print(f"[AdminMaintenanceController.getRiwayatBackup] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mengambil isi berkas SQL backup (dari disk jika ada, atau generate live untuk arsip seed)
    def unduhFileBackup(self, idBackup: str) -> Tuple[Optional[bytes], Optional[str]]:
        """Mengambil isi berkas SQL backup (dari disk jika ada, atau generate live untuk arsip seed)."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idLog, lokasiFileBackup FROM LogBackup WHERE idLog = %s OR lokasiFileBackup LIKE %s LIMIT 1;",
                    (idBackup, f"%{idBackup}"),
                )
                row = cursor.fetchone()
                if not row:
                    return None, None
                fname = os.path.basename(row["lokasiFileBackup"]) or f"{row['idLog']}.sql"
                disk_path = os.path.join(_backup_dir(), fname)
                if os.path.isfile(disk_path):
                    with open(disk_path, "rb") as fh:
                        return fh.read(), fname
                dump_str = _build_sql_dump(conn)
                return dump_str.encode("utf-8"), fname
        finally:
            if conn:
                conn.close()

    # Menghapus catatan LogBackup dan file cadangan dari disk bila ada
    def hapusFileBackup(self, idBackup: str) -> Tuple[bool, str]:
        """Menghapus catatan LogBackup dan file cadangan dari disk bila ada."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT idLog, lokasiFileBackup FROM LogBackup WHERE idLog = %s LIMIT 1;", (idBackup,))
                row = cursor.fetchone()
                if not row:
                    return False, "Riwayat backup tidak ditemukan."
                fname = os.path.basename(row["lokasiFileBackup"] or "")
                disk_path = os.path.join(_backup_dir(), fname)
                if fname and os.path.isfile(disk_path):
                    os.remove(disk_path)
                cursor.execute("DELETE FROM LogBackup WHERE idLog = %s;", (idBackup,))
            return True, f"Berkas cadangan {fname} dihapus."
        except Exception as exc:
            print(f"[AdminMaintenanceController.hapusFileBackup] Error: {exc}")
            return False, "Gagal menghapus riwayat backup."
        finally:
            if conn:
                conn.close()

    # Memvalidasi dan mengeksekusi pernyataan SQL restore ke database MySQL
    def pulihkanDatabase(self, idAdmin: str, sql_text: str, filename: str) -> Tuple[bool, str]:
        """Memvalidasi dan mengeksekusi pernyataan SQL restore ke database MySQL."""
        upper = sql_text.upper()
        if not any(tok in upper for tok in ("INSERT ", "CREATE TABLE", "UPDATE ", "SET ")):
            return False, "Berkas .sql tidak mengandung instruksi SQL yang valid."

        conn = None
        try:
            conn = get_db_connection(autocommit=False)
            statements = []
            buf = []
            for line in sql_text.splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("--") or stripped.startswith("/*"):
                    continue
                buf.append(line)
                if stripped.endswith(";"):
                    stmt = "\n".join(buf).strip()
                    if stmt:
                        statements.append(stmt)
                    buf = []

            if not statements:
                return False, "Tidak ada perintah SQL yang dapat dijalankan pada berkas."

            with conn.cursor() as cursor:
                cursor.execute("SET FOREIGN_KEY_CHECKS=0;")
                for stmt in statements:
                    cursor.execute(stmt)
                cursor.execute("SET FOREIGN_KEY_CHECKS=1;")
                log_id = generate_id("BAK", 8)
                cursor.execute(
                    "INSERT INTO LogBackup (idLog, idAdmin, waktuBackup, lokasiFileBackup, statusSukses) VALUES (%s, %s, NOW(), %s, TRUE);",
                    (log_id, idAdmin, f"/backups/restored_{filename}"),
                )
            conn.commit()
            return True, f"Pemulihan Database Berhasil ({filename}, {len(statements)} query dieksekusi)."
        except Exception as exc:
            if conn:
                conn.rollback()
            print(f"[AdminMaintenanceController.pulihkanDatabase] Error: {exc}")
            return False, f"Gagal memulihkan database: {exc}"
        finally:
            if conn:
                conn.close()

    # Menghasilkan statistik real-time seluruh entitas sistem dari MySQL
    def getStatistikSistem(self) -> Dict[str, Any]:
        """Menghasilkan statistik real-time seluruh entitas sistem dari MySQL."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SHOW TABLES;")
                tbl_count = len(cursor.fetchall())
                cursor.execute("SELECT COUNT(*) AS cnt FROM Pengguna;")
                users_cnt = int((cursor.fetchone() or {}).get("cnt") or 0)
                cursor.execute("SELECT COUNT(*) AS cnt FROM Catatan;")
                notes_cnt = int((cursor.fetchone() or {}).get("cnt") or 0)
                cursor.execute("SELECT COUNT(*) AS cnt, COALESCE(SUM(totalBiaya), 0) AS rev FROM TransaksiPoS WHERE LOWER(statusPembayaran) = 'lunas';")
                trx_row = cursor.fetchone() or {}
                cursor.execute("SELECT COUNT(*) AS cnt FROM ProdukDigital;")
                prod_cnt = int((cursor.fetchone() or {}).get("cnt") or 0)
            return {
                "total_tables": tbl_count,
                "total_users": users_cnt,
                "total_notes": notes_cnt,
                "total_transactions": int(trx_row.get("cnt") or 0),
                "total_revenue": float(trx_row.get("rev") or 0.0),
                "total_products": prod_cnt,
            }
        except Exception as exc:
            print(f"[AdminMaintenanceController.getStatistikSistem] Error: {exc}")
            return {"total_tables": 18, "total_users": 0, "total_notes": 0, "total_transactions": 0, "total_revenue": 0.0, "total_products": 0}
        finally:
            if conn:
                conn.close()

    # Menjalankan OPTIMIZE TABLE pada seluruh tabel basis data MySQL
    def jalankanOptimasiTabel(self) -> Tuple[bool, List[str]]:
        """Menjalankan OPTIMIZE TABLE pada seluruh tabel basis data MySQL."""
        conn = None
        optimized: List[str] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SHOW TABLES;")
                tables = [list(r.values())[0] for r in cursor.fetchall()]
                for tbl in tables:
                    cursor.execute(f"OPTIMIZE TABLE `{tbl}`;")
                    cursor.fetchall()
                    optimized.append(tbl)
            return True, optimized
        except Exception as exc:
            print(f"[AdminMaintenanceController.jalankanOptimasiTabel] Error: {exc}")
            return False, optimized
        finally:
            if conn:
                conn.close()


admin_maintenance_controller = AdminMaintenanceController()


# Hook proteksi RBAC: memastikan hanya akun Administrator yang boleh mengakses endpoint manajemen database
@admin_maintenance_bp.before_request
def require_admin_role():
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))
    if not is_admin_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Akses ditolak: Khusus Administrator.", status_code=403)
        return redirect("/dashboard")


# [GET /api/admin/database/backups] Endpoint API untuk mengambil daftar riwayat log backup database beserta status statistik
@admin_maintenance_bp.route("/api/admin/database/backups", methods=["GET"])
def api_list_backups():
    return api_response(
        True,
        "Riwayat backup diambil.",
        {
            "backups": admin_maintenance_controller.getRiwayatBackup(),
            "stats": admin_maintenance_controller.getStatistikSistem(),
        },
    )


# [POST /api/admin/database/backup] Endpoint API untuk menjalankan pembuatan snapshot backup MySQL (.sql) baru
@admin_maintenance_bp.route("/api/admin/database/backup", methods=["POST"])
def api_run_backup():
    admin_id = get_current_user_id()
    item, msg = admin_maintenance_controller.jalankanBackupDatabase(admin_id)
    if not item:
        return api_response(False, msg, status_code=500)
    return api_response(True, msg, {"backup": item, "stats": admin_maintenance_controller.getStatistikSistem()}, status_code=201)


# [GET /api/admin/database/backups/<idBackup>/download] Endpoint API untuk mengunduh berkas arsip backup (.sql) berdasarkan ID log backup
@admin_maintenance_bp.route("/api/admin/database/backups/<idBackup>/download", methods=["GET"])
def api_download_backup(idBackup: str):
    data, fname = admin_maintenance_controller.unduhFileBackup(idBackup)
    if not data or not fname:
        return api_response(False, "Berkas cadangan tidak ditemukan.", status_code=404)
    return Response(
        data,
        mimetype="application/sql",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


# [DELETE /api/admin/database/backups/<idBackup>] Endpoint API untuk menghapus log riwayat serta berkas fisik backup (.sql)
@admin_maintenance_bp.route("/api/admin/database/backups/<idBackup>", methods=["DELETE"])
def api_delete_backup(idBackup: str):
    ok, msg = admin_maintenance_controller.hapusFileBackup(idBackup)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg)


# [POST /api/admin/database/restore] Endpoint API untuk memulihkan struktur & isi database MySQL dari file unggahan (.sql)
@admin_maintenance_bp.route("/api/admin/database/restore", methods=["POST"])
def api_restore_database():
    if "file" not in request.files or not request.files["file"].filename:
        return api_response(False, "Format berkas cadangan tidak valid", status_code=400)
    f = request.files["file"]
    if not f.filename.lower().endswith(".sql"):
        return api_response(False, "Format berkas cadangan tidak valid", status_code=400)
    raw = f.read().decode("utf-8", errors="replace")
    ok, msg = admin_maintenance_controller.pulihkanDatabase(get_current_user_id(), raw, f.filename)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg, {"stats": admin_maintenance_controller.getStatistikSistem()})


# [POST /api/admin/database/optimize] Endpoint API untuk menjalankan OPTIMIZE TABLE pada seluruh 18 tabel MySQL
@admin_maintenance_bp.route("/api/admin/database/optimize", methods=["POST"])
def api_optimize_tables():
    ok, tables = admin_maintenance_controller.jalankanOptimasiTabel()
    if not ok:
        return api_response(False, "Gagal menjalankan optimasi tabel.", status_code=500)
    return api_response(True, f"OPTIMIZE TABLE selesai pada {len(tables)} tabel MySQL.", {"tables": tables})
