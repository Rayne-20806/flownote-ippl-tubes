# ==============================================================================
# FlowNote v2.0 - Friend & Community Controller (UC-12)
# Manajemen Relasi Pertemanan Akademik, Permintaan Masuk, & Kolaborasi (MySQL)
# ==============================================================================

from typing import List, Dict, Any, Tuple
from flask import Blueprint, render_template, request, redirect, url_for
from database.connection import get_db_connection
from app.utils.helpers import api_response, generate_id, get_current_user, get_current_user_id
from app.utils.db_services import (
    compute_initials,
    format_relative_id,
    get_user_avatar_url,
    get_online_user_ids,
)
from app.entities.pertemanan import Pertemanan

friend_bp = Blueprint("friend", __name__)


# Kelas FriendController: Controller untuk menangani use case UC-12: Manajemen Relasi Pertemanan Antar Pengguna
class FriendController:
    """
    Controller untuk menangani use case UC-12: Manajemen Relasi Pertemanan Antar Pengguna.
    """

    # Konstruktor: menginisialisasi objek controller FriendController
    def __init__(self) -> None:
        pass

    # Mengirimkan permintaan pertemanan ke pengguna lain (cari via idPengguna, email, atau nama)
    def kirimPermintaan(self, idPengirim: str, identifier: str) -> Tuple[bool, str, Any]:
        """Mengirimkan permintaan pertemanan ke pengguna lain (cari via idPengguna, email, atau nama)."""
        q = str(identifier or "").strip().lstrip("@")
        if not q:
            return False, "Masukkan NIM/ID, email, atau nama pengguna tujuan.", None

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT idPengguna, namaLengkap, email, tipeAkun
                    FROM Pengguna
                    WHERE (idPengguna = %s OR LOWER(email) = LOWER(%s) OR LOWER(namaLengkap) = LOWER(%s)
                           OR LOWER(SUBSTRING_INDEX(email, '@', 1)) = LOWER(%s))
                      AND LOWER(tipeAkun) <> 'admin'
                    LIMIT 1;
                    """,
                    (q, q, q, q),
                )
                target = cursor.fetchone()
                if not target:
                    return False, f"Pengguna '{identifier}' tidak ditemukan di sistem FlowNote.", None

                target_id = target["idPengguna"]
                if target_id == idPengirim:
                    return False, "Anda tidak dapat mengirim permintaan pertemanan ke diri sendiri.", None

                cursor.execute(
                    """
                    SELECT idPertemanan, status, idPengirim
                    FROM Pertemanan
                    WHERE (idPengirim = %s AND idPenerima = %s)
                       OR (idPengirim = %s AND idPenerima = %s)
                    LIMIT 1;
                    """,
                    (idPengirim, target_id, target_id, idPengirim),
                )
                existing = cursor.fetchone()
                if existing:
                    st = str(existing["status"] or "").lower()
                    if st in ("diterima", "accepted"):
                        return False, f"{target['namaLengkap']} sudah berada di daftar teman Anda.", None
                    return False, f"Permintaan pertemanan dengan {target['namaLengkap']} masih berstatus Pending.", None

                new_id = generate_id("FRD", 8)
                entity = Pertemanan(new_id, idPengirim, target_id, "Pending")
                cursor.execute(
                    """
                    INSERT INTO Pertemanan (idPertemanan, idPengirim, idPenerima, status)
                    VALUES (%s, %s, %s, %s);
                    """,
                    (entity.getIdPertemanan(), entity.getIdPengirim(), entity.getIdPenerima(), entity.getStatusPertemanan()),
                )
            return True, f"Permintaan pertemanan dikirim ke {target['namaLengkap']}.", {
                "idPertemanan": new_id,
                "target": target,
            }
        except Exception as exc:
            print(f"[FriendController.kirimPermintaan] Error: {exc}")
            return False, "Gagal mengirim permintaan pertemanan.", None
        finally:
            if conn:
                conn.close()

    # Menerima atau menolak permintaan pertemanan yang masuk ke idPengguna
    def responPermintaan(self, idPertemanan: str, idPengguna: str, terima: bool) -> Tuple[bool, str]:
        """Menerima atau menolak permintaan pertemanan yang masuk ke idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT pr.idPertemanan, pr.idPengirim, pr.status, p.namaLengkap
                    FROM Pertemanan pr
                    JOIN Pengguna p ON pr.idPengirim = p.idPengguna
                    WHERE pr.idPertemanan = %s AND pr.idPenerima = %s AND pr.status = 'Pending'
                    LIMIT 1;
                    """,
                    (idPertemanan, idPengguna),
                )
                row = cursor.fetchone()
                if not row:
                    return False, "Permintaan pertemanan tidak ditemukan."

                if terima:
                    cursor.execute(
                        "UPDATE Pertemanan SET status = 'Diterima' WHERE idPertemanan = %s;",
                        (idPertemanan,),
                    )
                    return True, f"Anda kini berteman dengan {row['namaLengkap']}."
                else:
                    cursor.execute("DELETE FROM Pertemanan WHERE idPertemanan = %s;", (idPertemanan,))
                    return True, f"Permintaan pertemanan dari {row['namaLengkap']} ditolak."
        except Exception as exc:
            print(f"[FriendController.responPermintaan] Error: {exc}")
            return False, "Gagal memproses respon pertemanan."
        finally:
            if conn:
                conn.close()

    # Menghapus relasi pertemanan milik idPengguna
    def hapusPertemanan(self, idPertemanan: str, idPengguna: str) -> Tuple[bool, str]:
        """Menghapus relasi pertemanan milik idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM Pertemanan
                    WHERE idPertemanan = %s AND (idPengirim = %s OR idPenerima = %s);
                    """,
                    (idPertemanan, idPengguna, idPengguna),
                )
                if cursor.rowcount == 0:
                    return False, "Relasi pertemanan tidak ditemukan."
            return True, "Relasi pertemanan dihapus."
        except Exception as exc:
            print(f"[FriendController.hapusPertemanan] Error: {exc}")
            return False, "Gagal menghapus teman."
        finally:
            if conn:
                conn.close()

    # Mengambil daftar teman aktif (status Diterima) milik idPengguna
    def getDaftarTeman(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar teman aktif (status Diterima) milik idPengguna."""
        conn = None
        friends: List[Dict[str, Any]] = []
        palettes = [
            ("#F5EBEB", "#7B3F4B"),
            ("#EFECE8", "#4A3E42"),
            ("#F0EAE1", "#7A5E3F"),
            ("#EDF2F7", "#2B6CB0"),
        ]
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT pr.idPertemanan,
                           p.idPengguna AS friend_id,
                           p.namaLengkap,
                           p.email,
                           p.tipeAkun,
                           COALESCE(md.prodi, p.tipeAkun) AS prodi
                    FROM Pertemanan pr
                    JOIN Pengguna p
                      ON p.idPengguna = CASE
                           WHEN pr.idPengirim = %s THEN pr.idPenerima
                           ELSE pr.idPengirim
                         END
                    LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                    WHERE (pr.idPengirim = %s OR pr.idPenerima = %s)
                      AND LOWER(pr.status) IN ('diterima', 'accepted')
                    ORDER BY p.namaLengkap ASC;
                    """,
                    (idPengguna, idPengguna, idPengguna),
                )
                online_ids = get_online_user_ids()
                for idx, r in enumerate(cursor.fetchall()):
                    bg, fg = palettes[idx % len(palettes)]
                    is_online = r["friend_id"] in online_ids
                    friends.append({
                        "id": r["idPertemanan"],
                        "idPertemanan": r["idPertemanan"],
                        "friend_id": r["friend_id"],
                        "name": r["namaLengkap"],
                        "username": "@" + r["email"].split("@")[0],
                        "email": r["email"],
                        "initials": compute_initials(r["namaLengkap"]),
                        "avatar_url": get_user_avatar_url(r["friend_id"]),
                        "role": f"{r['tipeAkun']} {r['prodi']}",
                        "status": "Online" if is_online else "Offline",
                        "is_online": is_online,
                        "avatar_bg": bg,
                        "avatar_color": fg,
                    })
            return friends
        except Exception as exc:
            print(f"[FriendController.getDaftarTeman] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mengambil daftar permintaan pertemanan berstatus Pending yang ditujukan ke idPengguna
    def getPermintaanMasuk(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar permintaan pertemanan berstatus Pending yang ditujukan ke idPengguna."""
        conn = None
        reqs: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT pr.idPertemanan, p.idPengguna, p.namaLengkap, p.email, p.tipeAkun,
                           COALESCE(md.prodi, 'Teknik Informatika') AS prodi
                    FROM Pertemanan pr
                    JOIN Pengguna p ON pr.idPengirim = p.idPengguna
                    LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                    WHERE pr.idPenerima = %s AND LOWER(pr.status) = 'pending'
                    ORDER BY pr.idPertemanan DESC;
                    """,
                    (idPengguna,),
                )
                for r in cursor.fetchall():
                    reqs.append({
                        "id": r["idPertemanan"],
                        "idPertemanan": r["idPertemanan"],
                        "idPengirim": r["idPengguna"],
                        "name": r["namaLengkap"],
                        "username": "@" + r["email"].split("@")[0],
                        "email": r["email"],
                        "initials": compute_initials(r["namaLengkap"]),
                        "avatar_url": get_user_avatar_url(r["idPengguna"]),
                        "prodi": r["prodi"],
                        "semester_lab": f"{r['tipeAkun']} • Terverifikasi Kampus",
                        "time": "Menunggu Konfirmasi",
                    })
            return reqs
        except Exception as exc:
            print(f"[FriendController.getPermintaanMasuk] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mencari calon teman di tabel Pengguna (selain diri sendiri & Admin) beserta status relasi & foto profil real-time
    def cariPengguna(self, idPengguna: str, query: str) -> List[Dict[str, Any]]:
        """Mencari calon teman di tabel Pengguna (selain diri sendiri & Admin) beserta status relasi & foto profil real-time."""
        q = str(query or "").strip().lstrip("@")
        like = f"%{q}%"
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT idPertemanan, idPengirim, idPenerima, status
                    FROM Pertemanan
                    WHERE idPengirim = %s OR idPenerima = %s;
                    """,
                    (idPengguna, idPengguna),
                )
                rel_map: Dict[str, Dict[str, str]] = {}
                for rel in cursor.fetchall():
                    other_id = rel["idPenerima"] if rel["idPengirim"] == idPengguna else rel["idPengirim"]
                    st_low = str(rel.get("status") or "").strip().lower()
                    if st_low in ("diterima", "accepted"):
                        rel_status = "accepted"
                    elif rel["idPengirim"] == idPengguna:
                        rel_status = "pending_sent"
                    else:
                        rel_status = "pending_received"
                    rel_map[other_id] = {
                        "status": rel_status,
                        "idPertemanan": rel["idPertemanan"],
                    }

                if q:
                    cursor.execute(
                        """
                        SELECT p.idPengguna, p.namaLengkap, p.email, p.tipeAkun,
                               COALESCE(md.prodi, p.tipeAkun) AS prodi
                        FROM Pengguna p
                        LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                        WHERE p.idPengguna <> %s
                          AND LOWER(p.tipeAkun) <> 'admin'
                          AND (
                               p.namaLengkap LIKE %s
                            OR p.email LIKE %s
                            OR p.idPengguna LIKE %s
                            OR COALESCE(md.prodi, '') LIKE %s
                          )
                        ORDER BY p.namaLengkap ASC
                        LIMIT 20;
                        """,
                        (idPengguna, like, like, like, like),
                    )
                else:
                    cursor.execute(
                        """
                        SELECT p.idPengguna, p.namaLengkap, p.email, p.tipeAkun,
                               COALESCE(md.prodi, p.tipeAkun) AS prodi
                        FROM Pengguna p
                        LEFT JOIN MahasiswaDosen md ON p.idPengguna = md.idPengguna
                        WHERE p.idPengguna <> %s
                          AND LOWER(p.tipeAkun) <> 'admin'
                        ORDER BY p.namaLengkap ASC
                        LIMIT 20;
                        """,
                        (idPengguna,),
                    )

                online_ids = get_online_user_ids()
                results: List[Dict[str, Any]] = []
                for r in cursor.fetchall():
                    uid = r["idPengguna"]
                    rel_info = rel_map.get(uid, {"status": "none", "idPertemanan": ""})
                    results.append({
                        "idPengguna": uid,
                        "namaLengkap": r["namaLengkap"],
                        "email": r["email"],
                        "username": "@" + r["email"].split("@")[0],
                        "tipeAkun": r["tipeAkun"],
                        "prodi": r["prodi"],
                        "initials": compute_initials(r["namaLengkap"]),
                        "avatar_url": get_user_avatar_url(uid),
                        "is_online": uid in online_ids,
                        "relation_status": rel_info["status"],
                        "idPertemanan": rel_info["idPertemanan"],
                    })
                return results
        except Exception as exc:
            print(f"[FriendController.cariPengguna] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()


friend_controller = FriendController()


# Memastikan seluruh rute modul Komunitas hanya diakses pengguna aktif
@friend_bp.before_request
def require_login():
    """Memastikan seluruh rute modul Komunitas hanya diakses pengguna aktif."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# [GET /community] Menampilkan halaman Komunitas, Daftar Teman, & Catatan Dibagikan (UC-12 & UC-13)
@friend_bp.route("/community", methods=["GET"])
def community_page():
    """Menampilkan halaman Komunitas, Daftar Teman, & Catatan Dibagikan (UC-12 & UC-13)."""
    from app.controllers.share_notes_controller import share_controller

    user_id = get_current_user_id()
    pending_requests = friend_controller.getPermintaanMasuk(user_id)
    friends = friend_controller.getDaftarTeman(user_id)
    shared_with_me = share_controller.getCatatanDibagikanKeSaya(user_id)
    stats = share_controller.getStatistikKolaborasi(user_id)

    conn = None
    user_notes: List[Dict[str, Any]] = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT idCatatan, judulCatatan FROM Catatan WHERE idPengguna = %s ORDER BY tglDiubah DESC LIMIT 20;",
                (user_id,),
            )
            user_notes = cursor.fetchall()
    finally:
        if conn:
            conn.close()

    return render_template(
        "community/friends.html",
        pending_requests=pending_requests,
        friends=friends,
        shared_with_me=shared_with_me,
        user_notes=user_notes,
        stats=stats,
    )


# [GET /api/friends] JSON daftar teman & permintaan masuk user login
@friend_bp.route("/api/friends", methods=["GET"])
def api_friends_overview():
    """JSON daftar teman & permintaan masuk user login."""
    user_id = get_current_user_id()
    return api_response(
        True,
        "Data komunitas diambil.",
        {
            "friends": friend_controller.getDaftarTeman(user_id),
            "pending_requests": friend_controller.getPermintaanMasuk(user_id),
        },
    )


# [GET /api/users/search] Mencari pengguna terdaftar untuk dikirimkan permintaan pertemanan
@friend_bp.route("/api/users/search", methods=["GET"])
def api_search_users():
    """Mencari pengguna terdaftar untuk dikirimkan permintaan pertemanan."""
    user_id = get_current_user_id()
    q = request.args.get("q", "").strip()
    return api_response(True, "Hasil pencarian pengguna.", {"users": friend_controller.cariPengguna(user_id, q)})


# [POST /api/friends/request] Mengirimkan permintaan pertemanan baru ke tabel Pertemanan
@friend_bp.route("/api/friends/request", methods=["POST"])
def api_send_friend_request():
    """Mengirimkan permintaan pertemanan baru ke tabel Pertemanan."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    identifier = payload.get("identifier") or payload.get("email") or payload.get("idPenerima") or ""
    ok, msg, data = friend_controller.kirimPermintaan(user_id, identifier)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg, data, status_code=201)


# [POST /api/friends/<idPertemanan>/respond] Menerima atau menolak permintaan pertemanan
@friend_bp.route("/api/friends/<idPertemanan>/respond", methods=["POST"])
def api_respond_friend_request(idPertemanan: str):
    """Menerima atau menolak permintaan pertemanan."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    if "terima" in payload:
        terima = bool(payload.get("terima"))
    elif "action" in payload:
        terima = str(payload.get("action")).strip().lower() not in ("decline", "reject", "tolak", "false", "0")
    else:
        terima = True
    ok, msg = friend_controller.responPermintaan(idPertemanan, user_id, terima)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg)


# [DELETE /api/friends/<idPertemanan>] Menghapus teman dari tabel Pertemanan
@friend_bp.route("/api/friends/<idPertemanan>", methods=["DELETE"])
def api_remove_friend(idPertemanan: str):
    """Menghapus teman dari tabel Pertemanan."""
    user_id = get_current_user_id()
    ok, msg = friend_controller.hapusPertemanan(idPertemanan, user_id)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg)
