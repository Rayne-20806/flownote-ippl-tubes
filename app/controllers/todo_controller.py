# ==============================================================================
# FlowNote v2.0 - To-Do List Controller (UC-06)
# Pengelolaan Daftar Tugas Terstruktur, Checklist, & Progres Akademik (MySQL)
# ==============================================================================

import json
from datetime import datetime, date
from typing import List, Dict, Any, Optional, Tuple
from flask import Blueprint, render_template, request, redirect, url_for, Response
from database.connection import get_db_connection
from app.utils.helpers import api_response, generate_id, get_current_user, get_current_user_id
from app.utils.db_services import (
    format_relative_id,
    format_tanggal_id,
    parse_todo_payload,
    encode_todo_payload,
    now_wib,
    MONTHS_SHORT_ID,
)
from app.entities.tugas_todo import TugasTodo

todo_bp = Blueprint("todo", __name__)
_TODO_TEXT_READY = False


# Memastikan kolom TugasTodo.isiTugas bertipe TEXT agar menampung langkah & metadata lengkap
def _ensure_todo_text_schema(conn) -> None:
    """Memastikan kolom TugasTodo.isiTugas bertipe TEXT agar menampung langkah & metadata lengkap."""
    global _TODO_TEXT_READY
    if _TODO_TEXT_READY:
        return
    try:
        with conn.cursor() as cursor:
            cursor.execute("SHOW COLUMNS FROM TugasTodo LIKE 'isiTugas';")
            col = cursor.fetchone() or {}
            col_type = str(col.get("Type") or "").lower()
            if "varchar" in col_type:
                cursor.execute("ALTER TABLE TugasTodo MODIFY COLUMN isiTugas TEXT NOT NULL;")
        _TODO_TEXT_READY = True
    except Exception as exc:
        print(f"[todo._ensure_todo_text_schema] Notice: {exc}")


# Memformat tampilan teks tenggat waktu tugas To-Do agar mudah dibaca pengguna
def _format_due_display(tenggat_str: str, fallback_dt: Optional[datetime]) -> str:
    val = str(tenggat_str or "").strip()
    if val:
        try:
            if "T" in val or (" " in val and len(val) >= 16 and val[4:5] == "-"):
                dt_p = datetime.strptime(val[:16].replace(" ", "T"), "%Y-%m-%dT%H:%M")
                return f"{dt_p.day} {MONTHS_SHORT_ID[dt_p.month]} {dt_p.year}, {dt_p.strftime('%H:%M')}"
            dt_p = datetime.strptime(val[:10], "%Y-%m-%d")
            return f"{dt_p.day} {MONTHS_SHORT_ID[dt_p.month]} {dt_p.year}"
        except ValueError:
            return val
    if isinstance(fallback_dt, datetime):
        return f"{fallback_dt.day} {MONTHS_SHORT_ID[fallback_dt.month]} {fallback_dt.year}"
    return "-"


# Memvalidasi agar tenggat waktu terstruktur tidak berada di tanggal/jam lampau
def _validate_future_deadline_str(tenggat_str: str) -> Optional[str]:
    """Memvalidasi agar tenggat waktu terstruktur tidak berada di tanggal/jam lampau."""
    val = str(tenggat_str or "").strip()
    if not val:
        return None
    now_min = now_wib().replace(second=0, microsecond=0)
    try:
        if "T" in val or (" " in val and len(val) >= 16 and val[4:5] == "-"):
            dt_p = datetime.strptime(val[:16].replace(" ", "T"), "%Y-%m-%dT%H:%M")
            if dt_p.date() < now_min.date():
                return "Tenggat waktu tidak dapat diatur pada tanggal yang sudah lewat."
            if dt_p < now_min:
                return f"Jam tenggat ({dt_p.strftime('%H:%M')}) sudah melewati waktu sekarang ({now_min.strftime('%H:%M')})."
        elif len(val) >= 10 and val[4:5] == "-" and val[7:8] == "-":
            d_p = datetime.strptime(val[:10], "%Y-%m-%d").date()
            if d_p < now_min.date():
                return "Tenggat waktu tidak dapat diatur pada tanggal yang sudah lewat."
    except ValueError:
        pass
    return None


# Mengubah baris tabel TugasTodo menjadi dictionary JSON lengkap dengan daftar sub-langkah & pengingat
def _serialize_todo(row: Dict[str, Any]) -> Dict[str, Any]:
    dt = row.get("tglDibuat")
    entity = TugasTodo(
        idTugas=row["idTugasTodo"],
        idPengguna=row["idPengguna"],
        isiTugas=row["isiTugas"],
        isSelesai=bool(row["isSelesai"]),
        tglDibuat=dt,
    )
    parsed = parse_todo_payload(entity.getIsiTugas())
    title = parsed["title"]
    tenggat = parsed["tenggat"]
    pengingat = parsed["pengingat"]
    catatan = parsed["catatan"]
    substeps = parsed["substeps"]

    due_label = _format_due_display(tenggat, dt)
    priority_high = any(k in title.lower() for k in ("skripsi", "deadline", "besok", "urgent", "penting", "!"))
    return {
        "id": entity.getIdTugas(),
        "idTugasTodo": entity.getIdTugas(),
        "title": title,
        "isiTugas": title,
        "isSelesai": entity.getStatusTugas(),
        "subtitle": "Tugas Akademik Pengguna",
        "due_date": due_label if tenggat else f"Dibuat {due_label}",
        "tenggat": tenggat,
        "tenggat_waktu": _format_due_display(tenggat, None) if tenggat else "Belum diatur",
        "pengingat": pengingat,
        "pengingat_display": pengingat if pengingat else "Tidak diatur",
        "catatan": catatan,
        "substeps": substeps,
        "priority_high": priority_high,
        "tag": "#Skripsi" if "skripsi" in title.lower() else "#Akademik",
        "dibuat_pada": format_tanggal_id(dt, with_time=True) if dt else "-",
        "created_ts": dt.strftime("%Y-%m-%dT%H:%M:%S") if isinstance(dt, datetime) else "",
        "due_sort": (tenggat[:16].replace(" ", "T") if tenggat else "9999-12-31T23:59"),
        "time": format_relative_id(dt),
    }


# Kelas TodoController: Controller untuk menangani use case UC-06: Pengelolaan Daftar Tugas (To-Do List)
class TodoController:
    """
    Controller untuk menangani use case UC-06: Pengelolaan Daftar Tugas (To-Do List).
    Semua operasi scoped per idPengguna pada tabel TugasTodo.
    """

    # Konstruktor: menginisialisasi objek controller TodoController
    def __init__(self) -> None:
        pass

    # Membuat item tugas to-do baru beserta detail tenggat/pengingat/langkah ke MySQL
    def tambahTugas(
        self,
        idPengguna: str,
        deskripsi: str,
        tenggatWaktu: Optional[str] = None,
        pengingat: str = "",
        catatan: str = "",
        substeps: Optional[List[Dict[str, Any]]] = None,
    ) -> Tuple[Optional[Dict[str, Any]], str]:
        """Membuat item tugas to-do baru beserta detail tenggat/pengingat/langkah ke MySQL."""
        parsed_in = parse_todo_payload(deskripsi)
        title_clean = parsed_in["title"]
        tenggat_val = str(tenggatWaktu or parsed_in["tenggat"] or "").strip()
        pengingat_val = str(pengingat or parsed_in["pengingat"] or "").strip()

        if len(title_clean) < 2:
            return None, "Deskripsi tugas minimal 2 karakter."

        err_due = _validate_future_deadline_str(tenggat_val)
        if err_due:
            return None, err_due

        stored_val = encode_todo_payload(
            title=title_clean,
            tenggat=tenggat_val,
            pengingat=pengingat_val,
            catatan=catatan,
            substeps=substeps,
        )

        conn = None
        try:
            conn = get_db_connection()
            _ensure_todo_text_schema(conn)
            new_id = generate_id("TODO", 8)
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO TugasTodo (idTugasTodo, idPengguna, isiTugas, isSelesai, tglDibuat)
                    VALUES (%s, %s, %s, FALSE, NOW());
                    """,
                    (new_id, idPengguna, stored_val),
                )
                cursor.execute(
                    "SELECT idTugasTodo, idPengguna, isiTugas, isSelesai, tglDibuat FROM TugasTodo WHERE idTugasTodo = %s;",
                    (new_id,),
                )
                row = cursor.fetchone()
            return _serialize_todo(row), "Tugas berhasil ditambahkan ke To-Do List."
        except Exception as exc:
            print(f"[TodoController.tambahTugas] Error: {exc}")
            return None, "Gagal menambahkan tugas."
        finally:
            if conn:
                conn.close()

    # Memperbarui judul tugas to-do milik idPengguna sambil mempertahankan metadata lain
    def updateIsiTugas(self, idTodo: str, idPengguna: str, isiBaru: str) -> Tuple[bool, str]:
        """Memperbarui judul tugas to-do milik idPengguna sambil mempertahankan metadata lain."""
        clean = str(isiBaru or "").strip()
        if len(clean) < 2:
            return False, "Isi tugas minimal 2 karakter."
        ok, msg, _ = self.updateDetailTugas(idTodo, idPengguna, {"title": clean})
        return ok, msg

    # Memperbarui judul, tenggat waktu, pengingat, catatan tambahan, dan daftar langkah
    def updateDetailTugas(
        self, idTodo: str, idPengguna: str, changes: Dict[str, Any]
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Memperbarui judul, tenggat waktu, pengingat, catatan tambahan, dan daftar langkah."""
        conn = None
        try:
            conn = get_db_connection()
            _ensure_todo_text_schema(conn)
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idTugasTodo, idPengguna, isiTugas, isSelesai, tglDibuat FROM TugasTodo WHERE idTugasTodo = %s AND idPengguna = %s LIMIT 1;",
                    (idTodo, idPengguna),
                )
                row = cursor.fetchone()
                if not row:
                    return False, "Tugas tidak ditemukan atau bukan milik Anda.", None

                curr = parse_todo_payload(row.get("isiTugas"))
                new_title = curr["title"]
                if "title" in changes or "isiTugas" in changes:
                    cand = str(changes.get("title") or changes.get("isiTugas") or "").strip()
                    if len(cand) < 2:
                        return False, "Judul tugas minimal 2 karakter.", None
                    new_title = cand

                new_tenggat = str(changes["tenggat"]).strip() if "tenggat" in changes else curr["tenggat"]
                if "tenggat" in changes and new_tenggat:
                    err_due = _validate_future_deadline_str(new_tenggat)
                    if err_due:
                        return False, err_due, None
                new_pengingat = str(changes["pengingat"]).strip() if "pengingat" in changes else curr["pengingat"]
                new_catatan = str(changes["catatan"]).strip() if "catatan" in changes else curr["catatan"]
                new_substeps = changes["substeps"] if "substeps" in changes else curr["substeps"]

                encoded = encode_todo_payload(
                    title=new_title,
                    tenggat=new_tenggat,
                    pengingat=new_pengingat,
                    catatan=new_catatan,
                    substeps=new_substeps,
                )
                cursor.execute(
                    "UPDATE TugasTodo SET isiTugas = %s WHERE idTugasTodo = %s AND idPengguna = %s;",
                    (encoded, idTodo, idPengguna),
                )
                cursor.execute(
                    "SELECT idTugasTodo, idPengguna, isiTugas, isSelesai, tglDibuat FROM TugasTodo WHERE idTugasTodo = %s;",
                    (idTodo,),
                )
                updated_row = cursor.fetchone()
            return True, "Detail tugas berhasil disimpan.", _serialize_todo(updated_row)
        except Exception as exc:
            print(f"[TodoController.updateDetailTugas] Error: {exc}")
            return False, "Gagal memperbarui tugas.", None
        finally:
            if conn:
                conn.close()

    # Mengubah status tugas (Selesai / Belum Selesai) milik idPengguna
    def ubahStatusTugas(self, idTodo: str, idPengguna: str, status_done: Optional[bool] = None) -> Tuple[bool, Optional[bool], str]:
        """Mengubah status tugas (Selesai / Belum Selesai) milik idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT isSelesai FROM TugasTodo WHERE idTugasTodo = %s AND idPengguna = %s LIMIT 1;",
                    (idTodo, idPengguna),
                )
                row = cursor.fetchone()
                if not row:
                    return False, None, "Tugas tidak ditemukan atau akses ditolak."

                new_state = (not bool(row["isSelesai"])) if status_done is None else bool(status_done)
                cursor.execute(
                    "UPDATE TugasTodo SET isSelesai = %s WHERE idTugasTodo = %s AND idPengguna = %s;",
                    (new_state, idTodo, idPengguna),
                )
            return True, new_state, ("Tugas ditandai selesai!" if new_state else "Tugas dikembalikan ke daftar aktif.")
        except Exception as exc:
            print(f"[TodoController.ubahStatusTugas] Error: {exc}")
            return False, None, "Gagal memperbarui status tugas."
        finally:
            if conn:
                conn.close()

    # Menghapus tugas milik idPengguna
    def hapusTugas(self, idTodo: str, idPengguna: str) -> Tuple[bool, str]:
        """Menghapus tugas milik idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM TugasTodo WHERE idTugasTodo = %s AND idPengguna = %s;",
                    (idTodo, idPengguna),
                )
                if cursor.rowcount == 0:
                    return False, "Tugas tidak ditemukan atau akses ditolak."
            return True, "Tugas berhasil dihapus."
        except Exception as exc:
            print(f"[TodoController.hapusTugas] Error: {exc}")
            return False, "Gagal menghapus tugas."
        finally:
            if conn:
                conn.close()

    # Menghapus seluruh tugas berstatus Selesai milik idPengguna
    def hapusTugasSelesai(self, idPengguna: str) -> Tuple[int, str]:
        """Menghapus seluruh tugas berstatus Selesai milik idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM TugasTodo WHERE idPengguna = %s AND isSelesai = TRUE;",
                    (idPengguna,),
                )
                cnt = cursor.rowcount
            return cnt, f"{cnt} tugas selesai berhasil dibersihkan."
        except Exception as exc:
            print(f"[TodoController.hapusTugasSelesai] Error: {exc}")
            return 0, "Gagal menghapus tugas selesai."
        finally:
            if conn:
                conn.close()

    # Mengambil daftar tugas aktif, tugas selesai, dan metrik progres milik idPengguna
    def getDaftarTugas(self, idPengguna: str) -> Dict[str, Any]:
        """Mengambil daftar tugas aktif, tugas selesai, dan metrik progres milik idPengguna."""
        conn = None
        active_tasks: List[Dict[str, Any]] = []
        completed_tasks: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT idTugasTodo, idPengguna, isiTugas, isSelesai, tglDibuat
                    FROM TugasTodo
                    WHERE idPengguna = %s
                    ORDER BY tglDibuat DESC;
                    """,
                    (idPengguna,),
                )
                for row in cursor.fetchall():
                    item = _serialize_todo(row)
                    if item["isSelesai"]:
                        completed_tasks.append(item)
                    else:
                        active_tasks.append(item)

            if active_tasks:
                active_tasks[0]["is_selected"] = True

            total = len(active_tasks) + len(completed_tasks)
            done_cnt = len(completed_tasks)
            pct = int(round((done_cnt / total) * 100)) if total > 0 else 0
            progress = {
                "percentage": pct,
                "completed_topics": done_cnt,
                "total_topics": total,
                "active_count": len(active_tasks),
                "done_count": done_cnt,
            }
            return {
                "tasks": active_tasks,
                "completed_tasks": completed_tasks,
                "progress": progress,
                "selected_task": active_tasks[0] if active_tasks else None,
                "stats": {
                    "total": total,
                    "done": done_cnt,
                    "pending": len(active_tasks),
                    "pct": pct,
                },
            }
        except Exception as exc:
            print(f"[TodoController.getDaftarTugas] Error: {exc}")
            return {
                "tasks": [],
                "completed_tasks": [],
                "progress": {"percentage": 0, "completed_topics": 0, "total_topics": 0, "active_count": 0, "done_count": 0},
                "selected_task": None,
                "stats": {"total": 0, "done": 0, "pending": 0, "pct": 0},
            }
        finally:
            if conn:
                conn.close()


todo_controller = TodoController()


# Memastikan seluruh rute To-Do List hanya diakses pengguna login
@todo_bp.before_request
def require_login():
    """Memastikan seluruh rute To-Do List hanya diakses pengguna login."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# [GET /todo] Menampilkan halaman utama To-Do List (UC-06) dari MySQL
@todo_bp.route("/todo", methods=["GET"])
def todo_page():
    """Menampilkan halaman utama To-Do List (UC-06) dari MySQL."""
    user_id = get_current_user_id()
    data = todo_controller.getDaftarTugas(user_id)
    tasks_map = {t["id"]: t for t in (data["tasks"] + data["completed_tasks"])}
    return render_template(
        "planner/todo.html",
        progress=data["progress"],
        tasks=data["tasks"],
        completed_tasks=data["completed_tasks"],
        selected_task=data["selected_task"],
        tasks_map=tasks_map,
    )


# [GET /api/todos] JSON daftar to-do & statistik progres milik user login
@todo_bp.route("/api/todos", methods=["GET"])
def api_list_todos():
    """JSON daftar to-do & statistik progres milik user login."""
    user_id = get_current_user_id()
    return api_response(True, "Daftar tugas diambil.", todo_controller.getDaftarTugas(user_id))


# [POST /api/todos] Menambah tugas baru ke tabel TugasTodo
@todo_bp.route("/api/todos", methods=["POST"])
def api_create_todo():
    """Menambah tugas baru ke tabel TugasTodo."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    isi = payload.get("isiTugas") or payload.get("title") or ""
    tenggat = payload.get("tenggat") or ""
    pengingat = payload.get("pengingat") or ""
    catatan = payload.get("catatan") or ""
    substeps = payload.get("substeps")
    created, msg = todo_controller.tambahTugas(
        user_id, isi, tenggatWaktu=tenggat, pengingat=pengingat, catatan=catatan, substeps=substeps
    )
    if not created:
        return api_response(False, msg, status_code=400)
    data = todo_controller.getDaftarTugas(user_id)
    return api_response(True, msg, {"task": created, "stats": data["stats"]}, status_code=201)


# [PUT /api/todos/<idTodo>] Memperbarui judul, tenggat, pengingat, catatan, dan langkah-langkah tugas di MySQL
@todo_bp.route("/api/todos/<idTodo>", methods=["PUT"])
def api_update_todo(idTodo: str):
    """Memperbarui judul, tenggat, pengingat, catatan, dan langkah-langkah tugas di MySQL."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    ok, msg, updated_task = todo_controller.updateDetailTugas(idTodo, user_id, payload)
    if not ok:
        status = 404 if "tidak ditemukan" in msg.lower() else 400
        return api_response(False, msg, status_code=status)
    return api_response(True, msg, {"task": updated_task})


# [PATCH/POST /api/todos/<idTodo>/toggle] Mengubah status Selesai / Belum Selesai tugas di MySQL
@todo_bp.route("/api/todos/<idTodo>/toggle", methods=["PATCH", "POST"])
def api_toggle_todo(idTodo: str):
    """Mengubah status Selesai / Belum Selesai tugas di MySQL."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    explicit = payload.get("isSelesai") if "isSelesai" in payload else None
    ok, new_state, msg = todo_controller.ubahStatusTugas(idTodo, user_id, explicit)
    if not ok:
        return api_response(False, msg, status_code=404)
    data = todo_controller.getDaftarTugas(user_id)
    return api_response(True, msg, {"idTugasTodo": idTodo, "isSelesai": new_state, "stats": data["stats"]})


# [DELETE /api/todos/completed] Menghapus semua tugas selesai milik pengguna login
@todo_bp.route("/api/todos/completed", methods=["DELETE"])
def api_clear_completed_todos():
    """Menghapus semua tugas selesai milik pengguna login."""
    user_id = get_current_user_id()
    cnt, msg = todo_controller.hapusTugasSelesai(user_id)
    data = todo_controller.getDaftarTugas(user_id)
    return api_response(True, msg, {"deleted": cnt, "stats": data["stats"]})


# [DELETE /api/todos/<idTodo>] Menghapus satu tugas milik pengguna login
@todo_bp.route("/api/todos/<idTodo>", methods=["DELETE"])
def api_delete_todo(idTodo: str):
    """Menghapus satu tugas milik pengguna login."""
    user_id = get_current_user_id()
    ok, msg = todo_controller.hapusTugas(idTodo, user_id)
    if not ok:
        return api_response(False, msg, status_code=404)
    data = todo_controller.getDaftarTugas(user_id)
    return api_response(True, msg, {"stats": data["stats"]})


# [GET /api/todos/export] Mengunduh daftar tugas user dalam format JSON
@todo_bp.route("/api/todos/export", methods=["GET"])
def api_export_todos():
    """Mengunduh daftar tugas user dalam format JSON."""
    user_id = get_current_user_id()
    data = todo_controller.getDaftarTugas(user_id)
    out = json.dumps({"progress": data["progress"], "active": data["tasks"], "completed": data["completed_tasks"]}, indent=2, ensure_ascii=False)
    return Response(
        out,
        mimetype="application/json",
        headers={"Content-Disposition": 'attachment; filename="flownote-todo-list.json"'},
    )
