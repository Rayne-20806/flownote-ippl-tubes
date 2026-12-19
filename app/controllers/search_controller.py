# ==============================================================================
# FlowNote v2.0 - Search Controller (UC-06 / Global & Filtered Search)
# Pencarian Catatan berdasarkan Judul, Isi Konten, Notebook, & Tag di MySQL
# ==============================================================================

from typing import List, Dict, Any
from flask import Blueprint, request
from database.connection import get_db_connection
from app.utils.helpers import api_response, get_current_user, get_current_user_id, slugify_text
from app.utils.db_services import format_relative_id, strip_html, parse_todo_payload

search_bp = Blueprint("search", __name__)


# Kelas SearchController: Controller untuk menangani pencarian global catatan dan filter berdasarkan tag/notebook
class SearchController:
    """
    Controller untuk menangani pencarian global catatan dan filter berdasarkan tag/notebook.
    Selalu menjaga isolasi data per idPengguna (SKPL UC-04/UC-05/UC-06).
    """

    # Konstruktor: menginisialisasi objek controller SearchController
    def __init__(self) -> None:
        pass

    # Mencari catatan milik idPengguna berdasarkan kecocokan judul, isi konten, atau tag
    def cariCatatan(self, idPengguna: str, kataKunci: str) -> List[Dict[str, Any]]:
        """Mencari catatan milik idPengguna berdasarkan kecocokan judul, isi konten, atau tag."""
        q = str(kataKunci or "").strip()
        like_pat = f"%{q}%"
        conn = None
        results: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT DISTINCT c.idCatatan, c.idNotebook, c.judulCatatan, c.isiKonten,
                           c.tglDibuat, c.tglDiubah, c.statusSimpan,
                           n.NamaNotebook
                    FROM Catatan c
                    LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                    LEFT JOIN Tag t ON t.idCatatan = c.idCatatan
                    WHERE c.idPengguna = %s
                      AND (
                          %s = ''
                          OR c.judulCatatan LIKE %s
                          OR c.isiKonten LIKE %s
                          OR t.namaTag LIKE %s
                          OR n.NamaNotebook LIKE %s
                      )
                    ORDER BY c.tglDiubah DESC;
                    """,
                    (idPengguna, q, like_pat, like_pat, like_pat, like_pat),
                )
                rows = cursor.fetchall()
                for row in rows:
                    plain = strip_html(row.get("isiKonten") or "")
                    results.append({
                        "idCatatan": row["idCatatan"],
                        "idNotebook": row["idNotebook"],
                        "NamaNotebook": row.get("NamaNotebook") or "Umum",
                        "folder_slug": slugify_text(row.get("NamaNotebook") or "umum"),
                        "judulCatatan": row["judulCatatan"],
                        "cuplikan": (plain[:150] + "...") if len(plain) > 150 else (plain or "Catatan kosong"),
                        "tglDiubah": format_relative_id(row.get("tglDiubah")),
                        "statusSimpan": row.get("statusSimpan") or "Tersimpan",
                    })
            return results
        except Exception as exc:
            print(f"[SearchController.cariCatatan] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Menampilkan daftar catatan milik idPengguna yang memiliki tag tertentu
    def filterByTag(self, idPengguna: str, namaTag: str) -> List[Dict[str, Any]]:
        """Menampilkan daftar catatan milik idPengguna yang memiliki tag tertentu."""
        clean_tag = str(namaTag or "").strip().lstrip("#")
        like_tag = f"%{clean_tag}%"
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT DISTINCT c.idCatatan, c.idNotebook, c.judulCatatan, c.isiKonten,
                           c.tglDiubah, c.statusSimpan, n.NamaNotebook
                    FROM Catatan c
                    JOIN Tag t ON t.idCatatan = c.idCatatan
                    LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                    WHERE c.idPengguna = %s
                      AND LOWER(REPLACE(t.namaTag, '#', '')) LIKE LOWER(%s)
                    ORDER BY c.tglDiubah DESC;
                    """,
                    (idPengguna, like_tag),
                )
                rows = cursor.fetchall()
                return [
                    {
                        "idCatatan": r["idCatatan"],
                        "idNotebook": r["idNotebook"],
                        "NamaNotebook": r.get("NamaNotebook") or "Umum",
                        "judulCatatan": r["judulCatatan"],
                        "cuplikan": strip_html(r.get("isiKonten") or "")[:140],
                        "tglDiubah": format_relative_id(r.get("tglDiubah")),
                    }
                    for r in rows
                ]
        except Exception as exc:
            print(f"[SearchController.filterByTag] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()


    # Pencarian lintas entitas (Catatan, Notebook, Tag, Tugas To-Do) untuk topbar floating search
    def cariGlobal(self, idPengguna: str, kataKunci: str) -> Dict[str, Any]:
        """Pencarian lintas entitas (Catatan, Notebook, Tag, Tugas To-Do) untuk topbar floating search."""
        q = str(kataKunci or "").strip()
        notes_full = self.cariCatatan(idPengguna, q)
        if not q:
            return {"notes_full": notes_full, "notebooks": [], "tags": [], "todos": []}

        like_pat = f"%{q}%"
        like_tag = f"%{q.lstrip('#')}%"
        conn = None
        notebooks: List[Dict[str, Any]] = []
        tags: List[Dict[str, Any]] = []
        todos: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT n.idNotebook, n.NamaNotebook, COUNT(c.idCatatan) AS total_catatan
                    FROM Notebook n
                    LEFT JOIN Catatan c ON n.idNotebook = c.idNotebook
                    WHERE n.idPengguna = %s AND n.NamaNotebook LIKE %s
                    GROUP BY n.idNotebook, n.NamaNotebook
                    ORDER BY n.NamaNotebook ASC
                    LIMIT 5;
                    """,
                    (idPengguna, like_pat),
                )
                for r in cursor.fetchall():
                    slug = slugify_text(r["NamaNotebook"])
                    notebooks.append({
                        "idNotebook": r["idNotebook"],
                        "NamaNotebook": r["NamaNotebook"],
                        "slug": slug,
                        "totalCatatan": int(r.get("total_catatan") or 0),
                        "url": f"/notebooks/{slug}",
                    })

                cursor.execute(
                    """
                    SELECT t.namaTag, t.warnaLabel, COUNT(DISTINCT t.idCatatan) AS total_catatan
                    FROM Tag t
                    JOIN Catatan c ON t.idCatatan = c.idCatatan
                    WHERE c.idPengguna = %s
                      AND LOWER(REPLACE(t.namaTag, '#', '')) NOT IN ('bookmark', 'pinned')
                      AND LOWER(REPLACE(t.namaTag, '#', '')) LIKE LOWER(%s)
                    GROUP BY t.namaTag, t.warnaLabel
                    ORDER BY total_catatan DESC, t.namaTag ASC
                    LIMIT 6;
                    """,
                    (idPengguna, like_tag),
                )
                for r in cursor.fetchall():
                    tag_raw = str(r["namaTag"] or "")
                    tag_clean = tag_raw.lstrip("#")
                    display_tag = tag_raw if tag_raw.startswith("#") else f"#{tag_raw}"
                    tags.append({
                        "namaTag": display_tag,
                        "cleanTag": tag_clean,
                        "warnaLabel": r.get("warnaLabel") or "#7B3F4B",
                        "totalCatatan": int(r.get("total_catatan") or 0),
                        "url": f"/notes?tag={tag_clean}",
                    })

                cursor.execute(
                    """
                    SELECT idTugasTodo, isiTugas, isSelesai
                    FROM TugasTodo
                    WHERE idPengguna = %s
                    ORDER BY tglDibuat DESC
                    LIMIT 30;
                    """,
                    (idPengguna,),
                )
                q_low = q.lower()
                for r in cursor.fetchall():
                    parsed = parse_todo_payload(r.get("isiTugas"))
                    if q_low in parsed["title"].lower() or q_low in parsed["catatan"].lower():
                        todos.append({
                            "idTugasTodo": r["idTugasTodo"],
                            "title": parsed["title"],
                            "isSelesai": bool(r.get("isSelesai")),
                            "url": "/todo",
                        })
                        if len(todos) >= 4:
                            break
        except Exception as exc:
            print(f"[SearchController.cariGlobal] Error: {exc}")
        finally:
            if conn:
                conn.close()

        return {
            "notes_full": notes_full,
            "notebooks": notebooks,
            "tags": tags,
            "todos": todos,
        }


search_controller = SearchController()


# [GET /api/search] Endpoint pencarian global catatan, notebook, tag, & tugas milik pengguna login
@search_bp.route("/api/search", methods=["GET"])
def api_search_notes():
    """Endpoint pencarian global catatan, notebook, tag, & tugas milik pengguna login."""
    if not get_current_user():
        return api_response(False, "Sesi login diperlukan.", status_code=401)

    user_id = get_current_user_id()
    q = request.args.get("q", "").strip()
    tag = request.args.get("tag", "").strip()

    if tag:
        items = search_controller.filterByTag(user_id, tag)
        return api_response(
            True,
            f"Ditemukan {len(items)} catatan.",
            {"notes": items, "notebooks": [], "tags": [], "todos": [], "total": len(items)},
        )

    res = search_controller.cariGlobal(user_id, q)
    items = res["notes_full"]
    return api_response(
        True,
        f"Ditemukan {len(items)} catatan.",
        {
            "notes": items,
            "notebooks": res["notebooks"],
            "tags": res["tags"],
            "todos": res["todos"],
            "total": len(items),
        },
    )
