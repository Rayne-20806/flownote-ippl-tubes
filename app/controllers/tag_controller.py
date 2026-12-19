# ==============================================================================
# FlowNote v2.0 - Tag & Label Controller (UC-05)
# Manajemen Taksonomi Tag, Frekuensi Penggunaan, & Konsolidasi Label Catatan
# ==============================================================================

from typing import List, Dict, Any, Tuple
from flask import Blueprint, render_template, request, redirect, url_for
from database.connection import get_db_connection, db_transaction
from app.utils.helpers import api_response, generate_id, get_current_user, get_current_user_id
from app.utils.db_services import format_relative_id

tag_bp = Blueprint("tag", __name__)


# Menormalisasi format penulisan nama tag agar konsisten diawali tanda '#' tanpa spasi berlebih
def _normalize_tag(nama: str) -> str:
    clean = str(nama or "").strip()
    if not clean:
        return ""
    if not clean.startswith("#"):
        clean = "#" + clean
    return clean[:50]


# Kelas TagController: Controller untuk menangani use case UC-05: Pelabelan Tag pada Catatan
class TagController:
    """
    Controller untuk menangani use case UC-05: Pelabelan Tag pada Catatan.
    Seluruh mutasi tag memverifikasi kepemilikan terhadap tabel Catatan (idPengguna).
    """

    # Konstruktor: menginisialisasi objek controller TagController
    def __init__(self) -> None:
        pass

    # Menautkan tag baru ke dalam catatan milik idPengguna
    def pasangTag(
        self,
        idCatatan: str,
        idPengguna: str,
        namaTag: str,
        warnaLabel: str = "#7B3F4B",
    ) -> Tuple[bool, str, Any]:
        """Menautkan tag baru ke dalam catatan milik idPengguna."""
        tag_norm = _normalize_tag(namaTag)
        if len(tag_norm) < 2:
            return False, "Nama tag minimal 1 karakter selain #.", None
        color = str(warnaLabel or "#7B3F4B").strip()[:20] or "#7B3F4B"

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idCatatan FROM Catatan WHERE idCatatan = %s AND idPengguna = %s LIMIT 1;",
                    (idCatatan, idPengguna),
                )
                if not cursor.fetchone():
                    return False, "Catatan target tidak ditemukan atau bukan milik Anda.", None

                cursor.execute(
                    """
                    SELECT idTag FROM Tag
                    WHERE idCatatan = %s
                      AND LOWER(REPLACE(namaTag, '#', '')) = LOWER(REPLACE(%s, '#', ''))
                    LIMIT 1;
                    """,
                    (idCatatan, tag_norm),
                )
                existing = cursor.fetchone()
                if existing:
                    return False, f"Tag {tag_norm} sudah terpasang pada catatan ini.", None

                new_id = generate_id("TAG", 8)
                cursor.execute(
                    """
                    INSERT INTO Tag (idTag, idCatatan, namaTag, warnaLabel)
                    VALUES (%s, %s, %s, %s);
                    """,
                    (new_id, idCatatan, tag_norm, color),
                )
                return True, f"Tag {tag_norm} berhasil ditambahkan.", {
                    "idTag": new_id,
                    "idCatatan": idCatatan,
                    "namaTag": tag_norm,
                    "warnaLabel": color,
                }
        except Exception as exc:
            print(f"[TagController.pasangTag] Error: {exc}")
            return False, "Gagal menambahkan tag.", None
        finally:
            if conn:
                conn.close()

    # Menghapus satu baris tag dari catatan jika dimiliki oleh idPengguna
    def hapusTag(self, idTag: str, idPengguna: str) -> Tuple[bool, str]:
        """Menghapus satu baris tag dari catatan jika dimiliki oleh idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT t.idTag, t.namaTag
                    FROM Tag t
                    JOIN Catatan c ON t.idCatatan = c.idCatatan
                    WHERE t.idTag = %s AND c.idPengguna = %s
                    LIMIT 1;
                    """,
                    (idTag, idPengguna),
                )
                row = cursor.fetchone()
                if not row:
                    return False, "Tag tidak ditemukan atau bukan milik Anda."
                cursor.execute("DELETE FROM Tag WHERE idTag = %s;", (idTag,))
            return True, f"Tag {row['namaTag']} dihapus."
        except Exception as exc:
            print(f"[TagController.hapusTag] Error: {exc}")
            return False, "Gagal menghapus tag."
        finally:
            if conn:
                conn.close()

    # Menghapus seluruh kemunculan nama tag di semua catatan milik idPengguna
    def hapusGroupTag(self, idPengguna: str, raw_name: str) -> Tuple[bool, str]:
        """Menghapus seluruh kemunculan nama tag di semua catatan milik idPengguna."""
        tag_norm = _normalize_tag(raw_name)
        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        DELETE t FROM Tag t
                        JOIN Catatan c ON t.idCatatan = c.idCatatan
                        WHERE c.idPengguna = %s
                          AND LOWER(REPLACE(t.namaTag, '#', '')) = LOWER(REPLACE(%s, '#', ''));
                        """,
                        (idPengguna, tag_norm),
                    )
                    deleted = cursor.rowcount
            if deleted == 0:
                return False, "Tag tidak ditemukan pada catatan Anda."
            return True, f"Tag {tag_norm} dihapus dari {deleted} relasi catatan."
        except Exception as exc:
            print(f"[TagController.hapusGroupTag] Error: {exc}")
            return False, "Gagal menghapus tag."

    # Mengubah nama label tag lintas catatan milik idPengguna
    def renameGroupTag(self, idPengguna: str, old_name: str, new_name: str) -> Tuple[bool, str]:
        """Mengubah nama label tag lintas catatan milik idPengguna."""
        old_norm = _normalize_tag(old_name)
        new_norm = _normalize_tag(new_name)
        if len(new_norm) < 2:
            return False, "Nama tag baru minimal 1 karakter."
        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT t.idTag, t.idCatatan
                        FROM Tag t
                        JOIN Catatan c ON t.idCatatan = c.idCatatan
                        WHERE c.idPengguna = %s
                          AND LOWER(REPLACE(t.namaTag, '#', '')) = LOWER(REPLACE(%s, '#', ''));
                        """,
                        (idPengguna, old_norm),
                    )
                    rows = cursor.fetchall()
                    if not rows:
                        return False, "Tag asal tidak ditemukan."

                    for r in rows:
                        cursor.execute(
                            """
                            SELECT idTag FROM Tag
                            WHERE idCatatan = %s
                              AND LOWER(REPLACE(namaTag, '#', '')) = LOWER(REPLACE(%s, '#', ''))
                              AND idTag <> %s
                            LIMIT 1;
                            """,
                            (r["idCatatan"], new_norm, r["idTag"]),
                        )
                        if cursor.fetchone():
                            cursor.execute("DELETE FROM Tag WHERE idTag = %s;", (r["idTag"],))
                        else:
                            cursor.execute("UPDATE Tag SET namaTag = %s WHERE idTag = %s;", (new_norm, r["idTag"]))
            return True, f"Tag berhasil diubah menjadi {new_norm}."
        except Exception as exc:
            print(f"[TagController.renameGroupTag] Error: {exc}")
            return False, "Gagal mengubah nama tag."

    # Melebur tag asal ke dalam tag target secara atomik di semua catatan milik idPengguna
    def mergeTags(self, idPengguna: str, source_tag: str, target_tag: str) -> Tuple[bool, str]:
        """Melebur tag asal ke dalam tag target secara atomik di semua catatan milik idPengguna."""
        src = _normalize_tag(source_tag)
        tgt = _normalize_tag(target_tag)
        if not src or not tgt or src.lower() == tgt.lower():
            return False, "Tag asal dan target harus berbeda dan tidak boleh kosong."
        return self.renameGroupTag(idPengguna, src, tgt)

    # Mengambil daftar tag aktif pada suatu catatan
    def getTagByCatatan(self, idCatatan: str, idPengguna: str = None) -> List[Dict[str, Any]]:
        """Mengambil daftar tag aktif pada suatu catatan."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                if idPengguna:
                    cursor.execute(
                        """
                        SELECT t.idTag, t.idCatatan, t.namaTag, t.warnaLabel
                        FROM Tag t
                        JOIN Catatan c ON t.idCatatan = c.idCatatan
                        WHERE t.idCatatan = %s AND c.idPengguna = %s
                        ORDER BY t.idTag ASC;
                        """,
                        (idCatatan, idPengguna),
                    )
                else:
                    cursor.execute(
                        "SELECT idTag, idCatatan, namaTag, warnaLabel FROM Tag WHERE idCatatan = %s ORDER BY idTag ASC;",
                        (idCatatan,),
                    )
                return cursor.fetchall()
        except Exception as exc:
            print(f"[TagController.getTagByCatatan] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mengambil taksonomi tag agregat milik user + statistik + daftar catatan untuk selector
    def getDaftarTagAgregat(self, idPengguna: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any], List[Dict[str, Any]]]:
        """Mengambil taksonomi tag agregat milik user + statistik + daftar catatan untuk selector."""
        conn = None
        tags: List[Dict[str, Any]] = []
        notes_list: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT MIN(t.idTag) AS sampleId,
                           t.namaTag,
                           MIN(t.warnaLabel) AS warnaLabel,
                           COUNT(DISTINCT t.idCatatan) AS usage_count,
                           MAX(c.tglDiubah) AS last_used_dt,
                           MIN(n.NamaNotebook) AS sample_notebook
                    FROM Tag t
                    JOIN Catatan c ON t.idCatatan = c.idCatatan
                    LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                    WHERE c.idPengguna = %s
                      AND LOWER(REPLACE(t.namaTag, '#', '')) NOT IN ('bookmark', 'pinned')
                    GROUP BY t.namaTag
                    ORDER BY usage_count DESC, t.namaTag ASC;
                    """,
                    (idPengguna,),
                )
                rows = cursor.fetchall()

                cursor.execute(
                    "SELECT COUNT(*) AS cnt FROM Catatan WHERE idPengguna = %s;",
                    (idPengguna,),
                )
                total_notes = int((cursor.fetchone() or {}).get("cnt") or 0)

                cursor.execute(
                    """
                    SELECT c.idCatatan, c.judulCatatan, n.NamaNotebook
                    FROM Catatan c
                    LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                    WHERE c.idPengguna = %s
                    ORDER BY c.tglDiubah DESC;
                    """,
                    (idPengguna,),
                )
                notes_list = cursor.fetchall()

            total_links = 0
            for r in rows:
                cnt = int(r["usage_count"] or 0)
                total_links += cnt
                tag_label = _normalize_tag(r["namaTag"])
                category = "populer" if cnt >= 3 else "medium"
                tags.append({
                    "id": r["sampleId"],
                    "name": tag_label,
                    "color": r.get("warnaLabel") or "#7B3F4B",
                    "notebook": f"Notebook: {r.get('sample_notebook') or 'Umum'}",
                    "count": cnt,
                    "last_used": format_relative_id(r.get("last_used_dt")),
                    "category": category,
                })

            max_cnt = max((t["count"] for t in tags), default=0)
            most_popular = tags[0] if tags else {"name": "-", "count": 0}
            avg_per_note = round(total_links / total_notes, 1) if total_notes > 0 else 0.0
            rankings = []
            for t in tags[:6]:
                pct = int(round((t["count"] / max_cnt) * 100)) if max_cnt > 0 else 0
                rankings.append({
                    "name": t["name"],
                    "count": t["count"],
                    "pct": pct,
                    "color": t["color"],
                })

            stats = {
                "most_popular": {"name": most_popular["name"], "count": most_popular["count"]},
                "avg_per_note": avg_per_note,
                "unused_tags_count": 0,
                "rankings": rankings,
            }
            return tags, stats, notes_list
        except Exception as exc:
            print(f"[TagController.getDaftarTagAgregat] Error: {exc}")
            return [], {"most_popular": {"name": "-", "count": 0}, "avg_per_note": 0, "unused_tags_count": 0, "rankings": []}, []
        finally:
            if conn:
                conn.close()


tag_controller = TagController()


# Memastikan seluruh rute modul Tag hanya diakses pengguna aktif
@tag_bp.before_request
def require_login():
    """Memastikan seluruh rute modul Tag hanya diakses pengguna aktif."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# [GET /tags] Menampilkan halaman utama Kelola Tag & Label milik user (UC-05)
@tag_bp.route("/tags", methods=["GET"])
def tags_page():
    """Menampilkan halaman utama Kelola Tag & Label milik user (UC-05)."""
    user_id = get_current_user_id()
    tags, stats, user_notes = tag_controller.getDaftarTagAgregat(user_id)
    return render_template(
        "notes/tags.html",
        tags=tags,
        stats=stats,
        user_notes=user_notes,
        total_tags=len(tags),
        page=1,
        total_pages=1,
    )


# [GET /api/tags] JSON daftar taksonomi tag & statistik milik user login
@tag_bp.route("/api/tags", methods=["GET"])
def api_list_tags():
    """JSON daftar taksonomi tag & statistik milik user login."""
    user_id = get_current_user_id()
    tags, stats, user_notes = tag_controller.getDaftarTagAgregat(user_id)
    return api_response(True, "Daftar tag diambil.", {"tags": tags, "stats": stats, "notes": user_notes})


# [POST /api/tags] Memasang tag baru ke catatan milik user login
@tag_bp.route("/api/tags", methods=["POST"])
def api_add_tag():
    """Memasang tag baru ke catatan milik user login."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    nama = payload.get("namaTag") or payload.get("name") or ""
    warna = payload.get("warnaLabel") or payload.get("color") or "#7B3F4B"
    id_catatan = payload.get("idCatatan")

    if not id_catatan:
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idCatatan FROM Catatan WHERE idPengguna = %s ORDER BY tglDiubah DESC LIMIT 1;",
                    (user_id,),
                )
                latest = cursor.fetchone()
                if not latest:
                    return api_response(
                        False,
                        "Anda belum memiliki catatan. Buat minimal 1 catatan terlebih dahulu untuk memasang tag.",
                        status_code=400,
                    )
                id_catatan = latest["idCatatan"]
        finally:
            if conn:
                conn.close()

    ok, msg, created = tag_controller.pasangTag(id_catatan, user_id, nama, warna)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg, {"tag": created}, status_code=201)


# [PUT/PATCH /api/tags/<path:tag_ref>] Mengubah nama tag di seluruh catatan milik user
@tag_bp.route("/api/tags/<path:tag_ref>", methods=["PUT", "PATCH"])
def api_rename_tag(tag_ref: str):
    """Mengubah nama tag di seluruh catatan milik user."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    old_name = payload.get("oldName") or tag_ref
    new_name = payload.get("newName") or payload.get("namaTag") or ""
    ok, msg = tag_controller.renameGroupTag(user_id, old_name, new_name)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg, {"newName": _normalize_tag(new_name)})


# [DELETE /api/tags/<path:tag_ref>] Menghapus tag berdasarkan idTag spesifik (mode=single) atau seluruh group nama tag
@tag_bp.route("/api/tags/<path:tag_ref>", methods=["DELETE"])
def api_delete_tag(tag_ref: str):
    """Menghapus tag berdasarkan idTag spesifik (mode=single) atau seluruh group nama tag."""
    user_id = get_current_user_id()
    mode = request.args.get("mode", "group")
    if mode == "single":
        ok, msg = tag_controller.hapusTag(tag_ref, user_id)
    else:
        name_param = request.args.get("name") or tag_ref
        ok, msg = tag_controller.hapusGroupTag(user_id, name_param)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg)


# [POST /api/tags/merge] Melebur dua tag milik user secara atomik
@tag_bp.route("/api/tags/merge", methods=["POST"])
def api_merge_tags():
    """Melebur dua tag milik user secara atomik."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    source_tag = payload.get("sourceTag") or ""
    target_tag = payload.get("targetTag") or ""
    ok, msg = tag_controller.mergeTags(user_id, source_tag, target_tag)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg)
