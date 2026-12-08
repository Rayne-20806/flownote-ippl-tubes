# ==============================================================================
# FlowNote v2.0 - Search Controller (UC-06 / Global & Filtered Search)
# Pencarian Catatan berdasarkan Judul, Isi Konten, Notebook, & Tag di MySQL
# ==============================================================================

from typing import List, Dict, Any
from flask import Blueprint, request
from database.connection import get_db_connection
from app.utils.helpers import api_response, get_current_user, get_current_user_id, slugify_text
from app.utils.db_services import format_relative_id, strip_html

search_bp = Blueprint("search", __name__)


class SearchController:
    """
    Controller untuk menangani pencarian global catatan dan filter berdasarkan tag/notebook.
    Selalu menjaga isolasi data per idPengguna (SKPL UC-04/UC-05/UC-06).
    """

    def __init__(self) -> None:
        pass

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


search_controller = SearchController()


@search_bp.route("/api/search", methods=["GET"])
def api_search_notes():
    """Endpoint pencarian global catatan & tag milik pengguna login."""
    if not get_current_user():
        return api_response(False, "Sesi login diperlukan.", status_code=401)

    user_id = get_current_user_id()
    q = request.args.get("q", "").strip()
    tag = request.args.get("tag", "").strip()

    if tag:
        items = search_controller.filterByTag(user_id, tag)
    else:
        items = search_controller.cariCatatan(user_id, q)

    return api_response(True, f"Ditemukan {len(items)} catatan.", {"notes": items, "total": len(items)})
