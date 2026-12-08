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
from app.utils.db_services import format_relative_id, format_tanggal_id, MONTHS_SHORT_ID
from app.entities.tugas_todo import TugasTodo

todo_bp = Blueprint("todo", __name__)


def _serialize_todo(row: Dict[str, Any]) -> Dict[str, Any]:
    dt = row.get("tglDibuat")
    entity = TugasTodo(
        idTugas=row["idTugasTodo"],
        idPengguna=row["idPengguna"],
        isiTugas=row["isiTugas"],
        isSelesai=bool(row["isSelesai"]),
        tglDibuat=dt,
    )
    due_label = "-"
    if isinstance(dt, datetime):
        due_label = f"{dt.day} {MONTHS_SHORT_ID[dt.month]} {dt.year}"
    text = entity.getIsiTugas()
    priority_high = any(k in text.lower() for k in ("skripsi", "deadline", "besok", "urgent", "penting", "!"))
    return {
        "id": entity.getIdTugas(),
        "idTugasTodo": entity.getIdTugas(),
        "title": text,
        "isiTugas": text,
        "isSelesai": entity.getStatusTugas(),
        "subtitle": "Tugas Akademik Pengguna • MySQL",
        "due_date": due_label,
        "priority_high": priority_high,
        "tag": "#Skripsi" if "skripsi" in text.lower() else "#Akademik",
        "tenggat_waktu": format_tanggal_id(dt, with_time=True) if dt else "-",
        "dibuat_pada": format_tanggal_id(dt) if dt else "-",
        "time": format_relative_id(dt),
    }


class TodoController:
    """
    Controller untuk menangani use case UC-06: Pengelolaan Daftar Tugas (To-Do List).
    Semua operasi scoped per idPengguna pada tabel TugasTodo.
    """

    def __init__(self) -> None:
        pass

    def tambahTugas(
        self, idPengguna: str, deskripsi: str, tenggatWaktu: Optional[date] = None
    ) -> Tuple[Optional[Dict[str, Any]], str]:
        """Membuat item tugas to-do baru ke MySQL."""
        isi = str(deskripsi or "").strip()
        if len(isi) < 2:
            return None, "Deskripsi tugas minimal 2 karakter."
        if tenggatWaktu and f"{tenggatWaktu}" not in isi:
            isi = f"{isi} (Tenggat: {tenggatWaktu})"

        conn = None
        try:
            conn = get_db_connection()
            new_id = generate_id("TODO", 8)
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO TugasTodo (idTugasTodo, idPengguna, isiTugas, isSelesai, tglDibuat)
                    VALUES (%s, %s, %s, FALSE, NOW());
                    """,
                    (new_id, idPengguna, isi[:255]),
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

    def updateIsiTugas(self, idTodo: str, idPengguna: str, isiBaru: str) -> Tuple[bool, str]:
        """Memperbarui teks tugas to-do milik idPengguna."""
        clean = str(isiBaru or "").strip()
        if len(clean) < 2:
            return False, "Isi tugas minimal 2 karakter."
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE TugasTodo SET isiTugas = %s WHERE idTugasTodo = %s AND idPengguna = %s;",
                    (clean[:255], idTodo, idPengguna),
                )
                if cursor.rowcount == 0:
                    return False, "Tugas tidak ditemukan atau bukan milik Anda."
            return True, "Tugas berhasil diperbarui."
        except Exception as exc:
            print(f"[TodoController.updateIsiTugas] Error: {exc}")
            return False, "Gagal memperbarui tugas."
        finally:
            if conn:
                conn.close()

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


@todo_bp.before_request
def require_login():
    """Memastikan seluruh rute To-Do List hanya diakses pengguna login."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


@todo_bp.route("/todo", methods=["GET"])
def todo_page():
    """Menampilkan halaman utama To-Do List (UC-06) dari MySQL."""
    user_id = get_current_user_id()
    data = todo_controller.getDaftarTugas(user_id)
    tasks_map = {t["id"]: t for t in data["tasks"]}
    return render_template(
        "planner/todo.html",
        progress=data["progress"],
        tasks=data["tasks"],
        completed_tasks=data["completed_tasks"],
        selected_task=data["selected_task"],
        tasks_map=tasks_map,
    )


@todo_bp.route("/api/todos", methods=["GET"])
def api_list_todos():
    """JSON daftar to-do & statistik progres milik user login."""
    user_id = get_current_user_id()
    return api_response(True, "Daftar tugas diambil.", todo_controller.getDaftarTugas(user_id))


@todo_bp.route("/api/todos", methods=["POST"])
def api_create_todo():
    """Menambah tugas baru ke tabel TugasTodo."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    isi = payload.get("isiTugas") or payload.get("title") or ""
    tenggat = payload.get("tenggat")
    created, msg = todo_controller.tambahTugas(user_id, isi, tenggat)
    if not created:
        return api_response(False, msg, status_code=400)
    data = todo_controller.getDaftarTugas(user_id)
    return api_response(True, msg, {"task": created, "stats": data["stats"]}, status_code=201)


@todo_bp.route("/api/todos/<idTodo>", methods=["PUT"])
def api_update_todo(idTodo: str):
    """Memperbarui deskripsi isiTugas pada TugasTodo."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    isi = payload.get("isiTugas") or payload.get("title") or ""
    ok, msg = todo_controller.updateIsiTugas(idTodo, user_id, isi)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg)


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


@todo_bp.route("/api/todos/completed", methods=["DELETE"])
def api_clear_completed_todos():
    """Menghapus semua tugas selesai milik pengguna login."""
    user_id = get_current_user_id()
    cnt, msg = todo_controller.hapusTugasSelesai(user_id)
    data = todo_controller.getDaftarTugas(user_id)
    return api_response(True, msg, {"deleted": cnt, "stats": data["stats"]})


@todo_bp.route("/api/todos/<idTodo>", methods=["DELETE"])
def api_delete_todo(idTodo: str):
    """Menghapus satu tugas milik pengguna login."""
    user_id = get_current_user_id()
    ok, msg = todo_controller.hapusTugas(idTodo, user_id)
    if not ok:
        return api_response(False, msg, status_code=404)
    data = todo_controller.getDaftarTugas(user_id)
    return api_response(True, msg, {"stats": data["stats"]})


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
