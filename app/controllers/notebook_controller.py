# ==============================================================================
# FlowNote v2.0 - Notebook Controller (UC-01 & UC-02)
# Controller Full-Stack Manajemen Folder Notebook (MySQL Per Pengguna)
# ==============================================================================

from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, redirect, url_for
from database.connection import get_db_connection, db_transaction
from app.utils.helpers import (
    api_response,
    generate_id,
    slugify_text,
    get_current_user,
    get_current_user_id,
)
from app.utils.db_services import (
    format_relative_id,
    strip_html,
    format_tanggal_id,
    extract_upload_paths_from_html,
    delete_local_upload_files,
)
from app.entities.notebook import Notebook

notebooks_bp = Blueprint("notebooks", __name__)


# Kelas NotebookController: Controller untuk menangani use case UC-01: Pengelolaan Notebook (Folder Catatan)
class NotebookController:
    """
    Controller untuk menangani use case UC-01: Pengelolaan Notebook (Folder Catatan).
    Seluruh operasi diverifikasi kepemilikan terhadap idPengguna.
    """

    # Konstruktor: menginisialisasi objek controller NotebookController
    def __init__(self) -> None:
        pass

    # Membuat notebook baru milik pengguna tanpa duplikasi nama
    def buatNotebook(self, idPengguna: str, namaNotebook: str) -> tuple[Optional[Dict[str, Any]], str]:
        """Membuat notebook baru milik pengguna tanpa duplikasi nama."""
        nama_clean = str(namaNotebook or "").strip()
        if len(nama_clean) < 2:
            return None, "Nama notebook wajib diisi minimal 2 karakter."
        if len(nama_clean) > 100:
            nama_clean = nama_clean[:100]

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT idNotebook FROM Notebook
                    WHERE idPengguna = %s AND LOWER(NamaNotebook) = LOWER(%s)
                    LIMIT 1;
                    """,
                    (idPengguna, nama_clean),
                )
                if cursor.fetchone():
                    return None, f"Notebook '{nama_clean}' sudah ada di workspace Anda."

                nb_id = generate_id("NB", 8)
                cursor.execute(
                    """
                    INSERT INTO Notebook (idNotebook, idPengguna, NamaNotebook, tanggalDibuat, jumlahCatatan)
                    VALUES (%s, %s, %s, NOW(), 0);
                    """,
                    (nb_id, idPengguna, nama_clean),
                )
                cursor.execute(
                    "SELECT idNotebook, idPengguna, NamaNotebook, tanggalDibuat, jumlahCatatan FROM Notebook WHERE idNotebook = %s;",
                    (nb_id,),
                )
                row = cursor.fetchone()

            entity = Notebook(
                idNotebook=row["idNotebook"],
                idPengguna=row["idPengguna"],
                namaNotebook=row["NamaNotebook"],
                tanggalDibuat=row["tanggalDibuat"],
                jumlahCatatan=0,
            )
            detail = entity.getDetailNotebook()
            detail["slug"] = slugify_text(detail["NamaNotebook"])
            detail["update_time"] = "Baru saja dibuat"
            detail["updated_ts"] = row["tanggalDibuat"].strftime("%Y-%m-%dT%H:%M:%S") if row.get("tanggalDibuat") else ""
            detail["total_catatan"] = 0
            detail["nama"] = detail["NamaNotebook"]
            return detail, "Folder notebook berhasil dibuat."
        except Exception as exc:
            print(f"[NotebookController.buatNotebook] Error: {exc}")
            return None, "Gagal membuat notebook di database."
        finally:
            if conn:
                conn.close()

    # Mengubah label nama notebook milik pengguna
    def ubahNamaNotebook(self, idNotebook: str, idPengguna: str, namaBaru: str) -> tuple[bool, str]:
        """Mengubah label nama notebook milik pengguna."""
        nama_clean = str(namaBaru or "").strip()
        if len(nama_clean) < 2:
            return False, "Nama notebook baru minimal 2 karakter."

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idNotebook FROM Notebook WHERE idNotebook = %s AND idPengguna = %s LIMIT 1;",
                    (idNotebook, idPengguna),
                )
                if not cursor.fetchone():
                    return False, "Notebook tidak ditemukan atau akses ditolak."

                cursor.execute(
                    """
                    SELECT idNotebook FROM Notebook
                    WHERE idPengguna = %s AND LOWER(NamaNotebook) = LOWER(%s) AND idNotebook <> %s
                    LIMIT 1;
                    """,
                    (idPengguna, nama_clean, idNotebook),
                )
                if cursor.fetchone():
                    return False, f"Folder '{nama_clean}' sudah digunakan."

                cursor.execute(
                    "UPDATE Notebook SET NamaNotebook = %s WHERE idNotebook = %s AND idPengguna = %s;",
                    (nama_clean[:100], idNotebook, idPengguna),
                )
            return True, f"Nama notebook diubah menjadi '{nama_clean}'."
        except Exception as exc:
            print(f"[NotebookController.ubahNamaNotebook] Error: {exc}")
            return False, "Gagal mengubah nama notebook."
        finally:
            if conn:
                conn.close()

    # Menghapus notebook beserta seluruh catatan dan berkas lampiran fisiknya secara atomik
    def hapusNotebook(self, idNotebook: str, idPengguna: str) -> tuple[bool, str]:
        """Menghapus notebook beserta seluruh catatan dan berkas lampiran fisiknya secara atomik."""
        media_paths: List[str] = []
        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "SELECT idNotebook, NamaNotebook FROM Notebook WHERE idNotebook = %s AND idPengguna = %s LIMIT 1;",
                        (idNotebook, idPengguna),
                    )
                    row = cursor.fetchone()
                    if not row:
                        return False, "Notebook tidak ditemukan atau bukan milik Anda."

                    cursor.execute(
                        """
                        SELECT m.PathLokasi
                        FROM LampiranMedia m
                        JOIN Catatan c ON m.idCatatan = c.idCatatan
                        WHERE c.idNotebook = %s AND c.idPengguna = %s;
                        """,
                        (idNotebook, idPengguna),
                    )
                    media_paths = [r["PathLokasi"] for r in cursor.fetchall() if r.get("PathLokasi")]

                    cursor.execute(
                        "SELECT isiKonten FROM Catatan WHERE idNotebook = %s AND idPengguna = %s;",
                        (idNotebook, idPengguna),
                    )
                    for cr in cursor.fetchall():
                        media_paths.extend(extract_upload_paths_from_html(cr.get("isiKonten") or ""))

                    cursor.execute(
                        "DELETE FROM Notebook WHERE idNotebook = %s AND idPengguna = %s;",
                        (idNotebook, idPengguna),
                    )
            delete_local_upload_files(media_paths)
            return True, f"Notebook '{row['NamaNotebook']}' beserta seluruh catatan dan berkas lampirannya berhasil dihapus permanen."
        except Exception as exc:
            print(f"[NotebookController.hapusNotebook] Error: {exc}")
            return False, "Gagal menghapus notebook dari database."

    # Mengambil seluruh daftar notebook milik idPengguna beserta jumlah catatan aktual
    def getDaftarNotebook(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil seluruh daftar notebook milik idPengguna beserta jumlah catatan aktual."""
        conn = None
        folders: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT n.idNotebook, n.idPengguna, n.NamaNotebook, n.tanggalDibuat,
                           COUNT(c.idCatatan) AS real_count,
                           MAX(c.tglDiubah) AS last_note_update,
                           GREATEST(
                               n.tanggalDibuat,
                               COALESCE(MAX(c.tglDiubah), n.tanggalDibuat)
                           ) AS effective_updated
                    FROM Notebook n
                    LEFT JOIN Catatan c ON n.idNotebook = c.idNotebook
                    WHERE n.idPengguna = %s
                    GROUP BY n.idNotebook, n.idPengguna, n.NamaNotebook, n.tanggalDibuat
                    ORDER BY effective_updated DESC, n.NamaNotebook ASC;
                    """,
                    (idPengguna,),
                )
                for row in cursor.fetchall():
                    real_cnt = int(row["real_count"] or 0)
                    last_dt = row.get("effective_updated") or row.get("last_note_update") or row.get("tanggalDibuat")
                    folders.append({
                        "idNotebook": row["idNotebook"],
                        "slug": slugify_text(row["NamaNotebook"]),
                        "nama": row["NamaNotebook"],
                        "NamaNotebook": row["NamaNotebook"],
                        "total_catatan": real_cnt,
                        "update_time": format_relative_id(last_dt),
                        "updated_ts": last_dt.strftime("%Y-%m-%dT%H:%M:%S") if last_dt else "",
                        "deskripsi": f"Repositori catatan akademik dalam folder {row['NamaNotebook']} milik Anda.",
                    })
            return folders
        except Exception as exc:
            print(f"[NotebookController.getDaftarNotebook] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mencari notebook milik idPengguna berdasarkan idNotebook atau slug nama
    def getNotebookDetail(self, idPengguna: str, slug_or_id: str) -> Optional[Dict[str, Any]]:
        """Mencari notebook milik idPengguna berdasarkan idNotebook atau slug nama."""
        target = str(slug_or_id or "").strip().lower()
        folders = self.getDaftarNotebook(idPengguna)
        for f in folders:
            if f["idNotebook"].lower() == target or f["slug"] == target:
                return f
        return None

    # Mengambil catatan lengkap dengan tag di dalam notebook milik idPengguna
    def getNotesInsideNotebook(self, idNotebook: str, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil catatan lengkap dengan tag di dalam notebook milik idPengguna."""
        conn = None
        notes: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT c.idCatatan, c.judulCatatan, c.isiKonten, c.tglDibuat, c.tglDiubah, c.statusSimpan
                    FROM Catatan c
                    WHERE c.idNotebook = %s AND c.idPengguna = %s
                    ORDER BY c.tglDiubah DESC;
                    """,
                    (idNotebook, idPengguna),
                )
                note_rows = cursor.fetchall()
                for row in note_rows:
                    cursor.execute(
                        "SELECT namaTag FROM Tag WHERE idCatatan = %s ORDER BY idTag ASC;",
                        (row["idCatatan"],),
                    )
                    tag_names = [r["namaTag"] for r in cursor.fetchall()]
                    is_bookmarked = any(t.lstrip("#").lower() == "bookmark" for t in tag_names)
                    display_tags = [t if t.startswith("#") else f"#{t}" for t in tag_names]
                    non_sys_tags = [t for t in display_tags if t.lstrip("#").lower() not in ("bookmark", "pinned")]
                    kategori_raw = non_sys_tags[0].lstrip("#") if non_sys_tags else "Catatan"
                    kategori_disp = kategori_raw.upper()
                    kategori_key = kategori_raw.lower()
                    tags_filter_list = [t.lstrip("#").lower() for t in non_sys_tags] or ["catatan"]

                    updated_dt = row.get("tglDiubah") or row.get("tglDibuat")
                    updated_ts = updated_dt.strftime("%Y-%m-%dT%H:%M:%S") if updated_dt else ""
                    plain = strip_html(row.get("isiKonten") or "")
                    word_count = len(plain.split()) if plain else 0
                    read_mins = max(1, (word_count + 179) // 180)
                    notes.append({
                        "id": row["idCatatan"],
                        "idCatatan": row["idCatatan"],
                        "slug": row["idCatatan"],
                        "kategori": kategori_disp,
                        "kategori_raw": kategori_raw,
                        "kategori_key": kategori_key,
                        "tags_filter": ",".join(tags_filter_list),
                        "updated_ts": updated_ts,
                        "judul": row["judulCatatan"],
                        "cuplikan": (plain[:150] + "...") if len(plain) > 150 else (plain or "Belum ada isi konten."),
                        "tgl": format_tanggal_id(updated_dt),
                        "estimasi": f"{read_mins} min baca",
                        "tags": non_sys_tags,
                        "is_bookmarked": is_bookmarked,
                    })
            notes.sort(key=lambda item: 0 if item["is_bookmarked"] else 1)
            return notes
        except Exception as exc:
            print(f"[NotebookController.getNotesInsideNotebook] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()


notebook_controller = NotebookController()


# ==============================================================================
# AUTENTIKASI AKSES & SESI PENGGUNA (DEFENSIVE ACCESS CONTROL)
# ==============================================================================

@notebooks_bp.before_request
def require_login():
    """Memastikan seluruh rute modul Notebooks hanya diakses user login."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# ==============================================================================
# ROUTE FLASK (BOUNDARY DISPATCHER + REST API)
# ==============================================================================

@notebooks_bp.route("/notebooks", methods=["GET"])
def list_notebooks():
    """Menampilkan halaman utama daftar folder notebook milik user (UC-01)."""
    user_id = get_current_user_id()
    folders = notebook_controller.getDaftarNotebook(user_id)
    return render_template("notes/notebooks.html", folders=folders)


# [GET /notebooks/<slug>] Menampilkan isi catatan dalam suatu notebook milik user (UC-01 & UC-02)
@notebooks_bp.route("/notebooks/<slug>", methods=["GET"])
def detail_notebook(slug: str):
    """Menampilkan isi catatan dalam suatu notebook milik user (UC-01 & UC-02)."""
    user_id = get_current_user_id()
    folders = notebook_controller.getDaftarNotebook(user_id)
    current_folder = notebook_controller.getNotebookDetail(user_id, slug)
    if not current_folder:
        return (
            render_template(
                "notes/notebooks.html",
                folders=folders,
                error_msg="Notebook tidak ditemukan atau bukan milik akun Anda.",
            ),
            404,
        )

    notes = notebook_controller.getNotesInsideNotebook(current_folder["idNotebook"], user_id)

    label_counts: Dict[str, Dict[str, Any]] = {}
    for n in notes:
        seen_in_note = set()
        for raw_key in (n.get("tags_filter") or "catatan").split(","):
            k = raw_key.strip().lower()
            if not k or k in seen_in_note:
                continue
            seen_in_note.add(k)
            if k not in label_counts:
                # Cari representasi label asli dari tag atau kategori
                pretty = n["kategori_raw"] if k == n["kategori_key"] else k.title()
                for t in n.get("tags", []):
                    clean_t = t.lstrip("#")
                    if clean_t.lower() == k:
                        pretty = clean_t
                        break
                label_counts[k] = {"key": k, "label": pretty, "count": 0}
            label_counts[k]["count"] += 1

    available_labels = sorted(label_counts.values(), key=lambda x: x["label"].lower())

    return render_template(
        "notes/notebook_detail.html",
        folder=current_folder,
        folders=folders,
        notes=notes,
        available_labels=available_labels,
    )


# [GET /api/notebooks] JSON daftar notebook milik pengguna login
@notebooks_bp.route("/api/notebooks", methods=["GET"])
def api_list_notebooks():
    """JSON daftar notebook milik pengguna login."""
    user_id = get_current_user_id()
    folders = notebook_controller.getDaftarNotebook(user_id)
    return api_response(True, "Daftar notebook berhasil diambil.", {"notebooks": folders})


# [POST /api/notebooks] Membuat notebook baru milik pengguna login
@notebooks_bp.route("/api/notebooks", methods=["POST"])
def api_create_notebook():
    """Membuat notebook baru milik pengguna login."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    nama = payload.get("namaNotebook") or payload.get("nama") or ""
    created, msg = notebook_controller.buatNotebook(user_id, nama)
    if not created:
        status = 409 if "sudah ada" in msg.lower() else 400
        return api_response(False, msg, status_code=status)
    return api_response(True, msg, {"notebook": created}, status_code=201)


# [PUT/PATCH /api/notebooks/<idNotebook>] Mengubah nama notebook milik pengguna login
@notebooks_bp.route("/api/notebooks/<idNotebook>", methods=["PUT", "PATCH"])
def api_rename_notebook(idNotebook: str):
    """Mengubah nama notebook milik pengguna login."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    nama_baru = payload.get("namaNotebook") or payload.get("namaBaru") or ""
    ok, msg = notebook_controller.ubahNamaNotebook(idNotebook, user_id, nama_baru)
    if not ok:
        status = 404 if "tidak ditemukan" in msg.lower() else 400
        return api_response(False, msg, status_code=status)
    return api_response(True, msg, {"idNotebook": idNotebook, "NamaNotebook": nama_baru.strip(), "slug": slugify_text(nama_baru)})


# [DELETE /api/notebooks/<idNotebook>] Menghapus notebook beserta catatan di dalamnya secara atomik
@notebooks_bp.route("/api/notebooks/<idNotebook>", methods=["DELETE"])
def api_delete_notebook(idNotebook: str):
    """Menghapus notebook beserta catatan di dalamnya secara atomik."""
    user_id = get_current_user_id()
    ok, msg = notebook_controller.hapusNotebook(idNotebook, user_id)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg)
