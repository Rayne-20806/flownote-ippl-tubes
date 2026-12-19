# ==============================================================================
# FlowNote v2.0 - Share Notes Controller (UC-13)
# Berbagi Catatan & Manajemen Hak Akses Read-Only Berbasis Relasi Teman (MySQL)
# ==============================================================================

from typing import List, Dict, Any, Tuple
from flask import Blueprint, request
from database.connection import get_db_connection
from app.utils.helpers import api_response, generate_id, get_current_user, get_current_user_id
from app.utils.db_services import compute_initials, format_relative_id, strip_html, get_user_avatar_url
from app.entities.akses_catatan_dibagi import AksesCatatanDibagi

share_bp = Blueprint("share", __name__)

STRICT_NOT_FRIEND_MSG = "Pengguna harus berada di daftar teman kamu sebelum dapat berbagi catatan"


# Kelas ShareNotesController: Controller untuk menangani use case UC-13: Berbagi Catatan & Manajemen Hak Akses
class ShareNotesController:
    """
    Controller untuk menangani use case UC-13: Berbagi Catatan & Manajemen Hak Akses.
    """

    # Konstruktor: menginisialisasi objek controller ShareNotesController
    def __init__(self) -> None:
        pass

    # Memberikan hak akses (Read-Only) suatu catatan kepada teman terdaftar
    def bagikanCatatan(
        self,
        idCatatan: str,
        idPemilik: str,
        recipient_identifier: str,
        hakAkses: str = "Read-Only",
    ) -> Tuple[bool, str, Any, int]:
        """
        Memberikan hak akses (Read-Only) suatu catatan kepada teman terdaftar.
        Mematuhi syarat UC-13 SKPL: penerima wajib sudah berada di daftar teman (Diterima).
        """
        q = str(recipient_identifier or "").strip().lstrip("@")
        if not q:
            return False, "Masukkan nama, username, atau email teman yang akan diundang.", None, 400

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                # 1. Pastikan catatan benar-benar milik idPemilik
                cursor.execute(
                    "SELECT idCatatan, judulCatatan FROM Catatan WHERE idCatatan = %s AND idPengguna = %s LIMIT 1;",
                    (idCatatan, idPemilik),
                )
                note = cursor.fetchone()
                if not note:
                    return False, "Catatan tidak ditemukan atau Anda bukan pemilik catatan.", None, 404

                # 2. Cari akun penerima
                cursor.execute(
                    """
                    SELECT p.idPengguna, p.namaLengkap, p.email, p.tipeAkun,
                           COALESCE(md.prodi, p.tipeAkun) AS prodi
                    FROM Pengguna p
                    LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                    WHERE p.idPengguna = %s
                       OR LOWER(p.email) = LOWER(%s)
                       OR LOWER(p.namaLengkap) = LOWER(%s)
                       OR LOWER(SUBSTRING_INDEX(p.email, '@', 1)) = LOWER(%s)
                    LIMIT 1;
                    """,
                    (q, q, q, q),
                )
                target = cursor.fetchone()
                if not target:
                    return False, STRICT_NOT_FRIEND_MSG, None, 403

                target_id = target["idPengguna"]
                if target_id == idPemilik:
                    return False, "Anda tidak perlu membagikan catatan ke akun Anda sendiri.", None, 400

                # 3. Validasi ketat UC-13: Penerima WAJIB berteman ('Diterima') dengan pemilik
                cursor.execute(
                    """
                    SELECT idPertemanan FROM Pertemanan
                    WHERE LOWER(status) IN ('diterima', 'accepted')
                      AND ((idPengirim = %s AND idPenerima = %s) OR (idPengirim = %s AND idPenerima = %s))
                    LIMIT 1;
                    """,
                    (idPemilik, target_id, target_id, idPemilik),
                )
                if not cursor.fetchone():
                    return False, STRICT_NOT_FRIEND_MSG, None, 403

                # 4. Cegah duplikasi akses untuk catatan yang sama
                cursor.execute(
                    """
                    SELECT idAkses FROM AksesCatatanDibagi
                    WHERE idCatatan = %s AND idPenggunaPenerima = %s
                    LIMIT 1;
                    """,
                    (idCatatan, target_id),
                )
                if cursor.fetchone():
                    return False, f"{target['namaLengkap']} sudah memiliki akses ke catatan ini.", None, 409

                # 5. Simpan akses ke MySQL
                safe_access = "Read-Only" if str(hakAkses or "").lower() not in ("read & edit", "write") else "Read & Edit"
                akses_id = generate_id("SHR", 8)
                entity = AksesCatatanDibagi(akses_id, idCatatan, target_id, safe_access)
                cursor.execute(
                    """
                    INSERT INTO AksesCatatanDibagi (idAkses, idCatatan, idPenggunaPenerima, hakAkses, tglDibagikan)
                    VALUES (%s, %s, %s, %s, NOW());
                    """,
                    (entity.getIdAkses(), entity.getIdCatatan(), entity.getIdPenggunaPenerima(), entity.getHakAkses()),
                )

                return True, f"Akses baca diberikan kepada {target['namaLengkap']}.", {
                    "idAkses": akses_id,
                    "idCatatan": idCatatan,
                    "idPenggunaPenerima": target_id,
                    "namaLengkap": target["namaLengkap"],
                    "email": target["email"],
                    "prodi": target["prodi"],
                    "initials": compute_initials(target["namaLengkap"]),
                    "avatar_url": get_user_avatar_url(target_id),
                    "hakAkses": safe_access,
                }, 201
        except Exception as exc:
            print(f"[ShareNotesController.bagikanCatatan] Error: {exc}")
            return False, "Gagal membagikan catatan.", None, 500
        finally:
            if conn:
                conn.close()

    # Mencabut izin akses kolaborasi dari catatan milik idPemilik
    def cabutAkses(self, idAkses: str, idPemilik: str) -> Tuple[bool, str]:
        """Mencabut izin akses kolaborasi dari catatan milik idPemilik."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE a FROM AksesCatatanDibagi a
                    JOIN Catatan c ON a.idCatatan = c.idCatatan
                    WHERE a.idAkses = %s AND c.idPengguna = %s;
                    """,
                    (idAkses, idPemilik),
                )
                if cursor.rowcount == 0:
                    return False, "Data akses tidak ditemukan atau Anda tidak berhak mencabutnya."
            return True, "Akses baca catatan telah dicabut."
        except Exception as exc:
            print(f"[ShareNotesController.cabutAkses] Error: {exc}")
            return False, "Gagal mencabut akses catatan."
        finally:
            if conn:
                conn.close()

    # Mengubah izin akses kolaborator atas catatan milik idPemilik
    def updateHakAkses(self, idAkses: str, idPemilik: str, hakAksesBaru: str) -> Tuple[bool, str]:
        """Mengubah izin akses kolaborator atas catatan milik idPemilik."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE AksesCatatanDibagi a
                    JOIN Catatan c ON a.idCatatan = c.idCatatan
                    SET a.hakAkses = %s
                    WHERE a.idAkses = %s AND c.idPengguna = %s;
                    """,
                    (hakAksesBaru[:30], idAkses, idPemilik),
                )
                if cursor.rowcount == 0:
                    return False, "Data akses tidak ditemukan."
            return True, "Hak akses diperbarui."
        except Exception as exc:
            print(f"[ShareNotesController.updateHakAkses] Error: {exc}")
            return False, "Gagal mengubah hak akses."
        finally:
            if conn:
                conn.close()

    # Mengambil daftar teman yang telah diberi akses terhadap idCatatan
    def getDaftarAksesCatatan(self, idCatatan: str, idPemilik: str) -> List[Dict[str, Any]]:
        """Mengambil daftar teman yang telah diberi akses terhadap idCatatan."""
        conn = None
        members: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idCatatan FROM Catatan WHERE idCatatan = %s AND idPengguna = %s LIMIT 1;",
                    (idCatatan, idPemilik),
                )
                if not cursor.fetchone():
                    return []

                cursor.execute(
                    """
                    SELECT a.idAkses, a.hakAkses, a.tglDibagikan,
                           p.idPengguna, p.namaLengkap, p.email, COALESCE(md.prodi, p.tipeAkun) AS prodi
                    FROM AksesCatatanDibagi a
                    JOIN Pengguna p ON a.idPenggunaPenerima = p.idPengguna
                    LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                    WHERE a.idCatatan = %s
                    ORDER BY a.tglDibagikan DESC;
                    """,
                    (idCatatan,),
                )
                for r in cursor.fetchall():
                    members.append({
                        "idAkses": r["idAkses"],
                        "idPengguna": r["idPengguna"],
                        "namaLengkap": r["namaLengkap"],
                        "email": r["email"],
                        "prodi": r["prodi"],
                        "initials": compute_initials(r["namaLengkap"]),
                        "avatar_url": get_user_avatar_url(r["idPengguna"]),
                        "hakAkses": r["hakAkses"],
                    })
            return members
        except Exception as exc:
            print(f"[ShareNotesController.getDaftarAksesCatatan] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mengambil daftar catatan milik pengguna lain yang dibagikan ke idPengguna
    def getCatatanDibagikanKeSaya(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar catatan milik pengguna lain yang dibagikan ke idPengguna."""
        conn = None
        items: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT a.idAkses, a.hakAkses, a.tglDibagikan,
                           c.idCatatan, c.judulCatatan, c.isiKonten,
                           p.idPengguna AS pemilik_id,
                           p.namaLengkap AS pemilik,
                           COALESCE(n.NamaNotebook, 'Umum') AS folder_name
                    FROM AksesCatatanDibagi a
                    JOIN Catatan c ON a.idCatatan = c.idCatatan
                    JOIN Pengguna p ON c.idPengguna = p.idPengguna
                    LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                    WHERE a.idPenggunaPenerima = %s
                    ORDER BY a.tglDibagikan DESC;
                    """,
                    (idPengguna,),
                )
                for r in cursor.fetchall():
                    items.append({
                        "idAkses": r["idAkses"],
                        "idCatatan": r["idCatatan"],
                        "judulCatatan": r["judulCatatan"],
                        "cuplikan": strip_html(r.get("isiKonten") or "")[:120],
                        "pemilik": r["pemilik"],
                        "pemilik_avatar_url": get_user_avatar_url(r["pemilik_id"]),
                        "folder_name": r["folder_name"],
                        "hakAkses": r["hakAkses"],
                        "dibagikan": format_relative_id(r.get("tglDibagikan")),
                    })
            return items
        except Exception as exc:
            print(f"[ShareNotesController.getCatatanDibagikanKeSaya] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Menghitung metrik statistik berbagi & kolaborasi nyata milik idPengguna
    def getStatistikKolaborasi(self, idPengguna: str) -> Dict[str, Any]:
        """Menghitung metrik statistik berbagi & kolaborasi nyata milik idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT COUNT(DISTINCT a.idCatatan) AS shared_notes,
                           COUNT(DISTINCT a.idPenggunaPenerima) AS shared_access
                    FROM AksesCatatanDibagi a
                    JOIN Catatan c ON a.idCatatan = c.idCatatan
                    WHERE c.idPengguna = %s;
                    """,
                    (idPengguna,),
                )
                own = cursor.fetchone() or {}

                cursor.execute(
                    "SELECT COUNT(*) AS cnt FROM AksesCatatanDibagi WHERE idPenggunaPenerima = %s;",
                    (idPengguna,),
                )
                recv = cursor.fetchone() or {}

                cursor.execute(
                    "SELECT COUNT(*) AS cnt FROM Notebook WHERE idPengguna = %s;",
                    (idPengguna,),
                )
                nb_cnt = cursor.fetchone() or {}

            return {
                "shared_notes": int(own.get("shared_notes") or 0),
                "active_labs": int(nb_cnt.get("cnt") or 0),
                "shared_access": int(own.get("shared_access") or 0),
                "received_notes": int(recv.get("cnt") or 0),
            }
        except Exception:
            return {"shared_notes": 0, "active_labs": 0, "shared_access": 0, "received_notes": 0}
        finally:
            if conn:
                conn.close()


share_controller = ShareNotesController()


# Memastikan seluruh rute Share Notes hanya diakses pengguna aktif
@share_bp.before_request
def require_login():
    """Memastikan seluruh rute Share Notes hanya diakses pengguna aktif."""
    if not get_current_user():
        return api_response(False, "Sesi login diperlukan.", status_code=401)


# [GET /api/notes/<idCatatan>/shares] Mengambil daftar teman yang telah memiliki akses terhadap idCatatan
@share_bp.route("/api/notes/<idCatatan>/shares", methods=["GET"])
def api_get_note_shares(idCatatan: str):
    """Mengambil daftar teman yang telah memiliki akses terhadap idCatatan."""
    user_id = get_current_user_id()
    members = share_controller.getDaftarAksesCatatan(idCatatan, user_id)
    return api_response(True, "Daftar akses catatan diambil.", {"members": members})


# [POST /api/notes/<idCatatan>/share] Membagikan catatan ke teman terdaftar dengan hak akses Read-Only
@share_bp.route("/api/notes/<idCatatan>/share", methods=["POST"])
def api_share_note(idCatatan: str):
    """Membagikan catatan ke teman terdaftar dengan hak akses Read-Only."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    recipient = payload.get("recipient") or payload.get("identifier") or ""
    hak_akses = payload.get("hakAkses") or "Read-Only"
    ok, msg, data, code = share_controller.bagikanCatatan(idCatatan, user_id, recipient, hak_akses)
    return api_response(ok, msg, data, status_code=code)


# [DELETE /api/shares/<idAkses>] Mencabut izin akses catatan dibagikan
@share_bp.route("/api/shares/<idAkses>", methods=["DELETE"])
def api_revoke_share(idAkses: str):
    """Mencabut izin akses catatan dibagikan."""
    user_id = get_current_user_id()
    ok, msg = share_controller.cabutAkses(idAkses, user_id)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg)


# [GET /api/shared-with-me] Mengambil daftar catatan yang dibagikan teman ke user login
@share_bp.route("/api/shared-with-me", methods=["GET"])
def api_shared_with_me():
    """Mengambil daftar catatan yang dibagikan teman ke user login."""
    user_id = get_current_user_id()
    items = share_controller.getCatatanDibagikanKeSaya(user_id)
    return api_response(True, "Daftar catatan dibagikan berhasil diambil.", {"notes": items})
