# ==============================================================================
# FlowNote v2.0 - Calendar & Agenda Controller (UC-07)
# Sinkronisasi Kalender Akademik, Penjadwalan Sesi, & Batas Tenggat (MySQL)
# ==============================================================================

import calendar as pycal
from datetime import datetime, date, time
from typing import List, Dict, Any, Optional, Tuple
from flask import Blueprint, render_template, request, redirect, url_for
from database.connection import get_db_connection
from app.utils.helpers import api_response, generate_id, get_current_user, get_current_user_id
from app.utils.db_services import (
    MONTHS_ID,
    MONTHS_SHORT_ID,
    parse_schedule_title,
    encode_schedule_title,
    now_wib,
)
from app.entities.jadwal_kalender import JadwalKalender

calendar_bp = Blueprint("calendar", __name__)


CATEGORY_STYLE = {
    "regular": {"dot": "#7B3F4B", "label": "Akan Datang", "badge_cls": "badge-upcoming"},
    "discussion": {"dot": "#4A5568", "label": "Diskusi / Praktikum", "badge_cls": "badge-upcoming"},
    "deadline": {"dot": "#C53030", "label": "Tenggat", "badge_cls": "badge-deadline"},
    "consultation": {"dot": "#8E7260", "label": "Konsultasi", "badge_cls": "badge-upcoming"},
}


# Menentukan kategori warna agenda kalender (Kuliah, Praktikum, Tenggat) berdasarkan kata kunci judul
def _infer_category(judul: str) -> str:
    low = judul.lower()
    if any(k in low for k in ("deadline", "tenggat", "submit", "uas", "uts", "evaluasi", "kuis")):
        return "deadline"
    if any(k in low for k in ("diskusi", "meeting", "rapat", "praktikum", "lab", "kelompok")):
        return "discussion"
    if any(k in low for k in ("bimbingan", "konsultasi", "dosen", "pa")):
        return "consultation"
    return "regular"


# Mengubah baris tabel JadwalKalender menjadi dictionary JSON lengkap dengan rentang jam & status waktu
def _serialize_schedule(row: Dict[str, Any], now_dt: datetime) -> Dict[str, Any]:
    dt: datetime = row["tanggalJadwal"]
    parsed = parse_schedule_title(row.get("judulKegiatan") or "")
    title = parsed["title"]
    desc_raw = parsed["desc"]
    desc = desc_raw if desc_raw else ("Pengingat aktif 1 jam sebelum acara" if row.get("pengingatAktif") else "Tanpa pengingat")
    end_time_str = parsed["end_time"]

    cat = parsed["category"] or _infer_category(f"{title} {desc_raw}")
    if cat not in CATEGORY_STYLE:
        cat = "regular"
    style = CATEGORY_STYLE[cat]
    is_past = isinstance(dt, datetime) and dt < now_dt
    badge_label = "Selesai" if is_past else style["label"]
    badge_cls = "badge-done" if is_past else style["badge_cls"]

    date_key = dt.strftime("%Y-%m-%d") if isinstance(dt, datetime) else ""
    start_str = dt.strftime("%H:%M") if isinstance(dt, datetime) else "09:00"
    time_range = f"{start_str} - {end_time_str}" if end_time_str else start_str
    return {
        "id": row["idJadwal"],
        "idJadwal": row["idJadwal"],
        "dateKey": date_key,
        "time": time_range,
        "startTime": start_str,
        "endTime": end_time_str,
        "title": title,
        "desc": desc,
        "descRaw": desc_raw,
        "badge": badge_label,
        "status_badge": badge_label,
        "badgeClass": badge_cls,
        "badge_class": badge_cls,
        "category": cat,
        "dotColor": style["dot"],
        "category_dot": style["dot"],
        "pengingatAktif": bool(row.get("pengingatAktif", True)),
        "isPast": is_past,
    }


# Menyusun struktur grid kalender bulanan (Senin–Minggu) beserta penanda tanggal yang memiliki agenda
def _build_month_grid(year: int, month: int, agenda_by_date: Dict[str, List[Dict[str, Any]]], selected_day: int) -> List[Dict[str, Any]]:
    cal = pycal.Calendar(firstweekday=0)
    days_out: List[Dict[str, Any]] = []
    for d in cal.itermonthdates(year, month):
        in_month = (d.month == month and d.year == year)
        dkey = d.strftime("%Y-%m-%d")
        evs = agenda_by_date.get(dkey, []) if in_month else []
        dots = [ev["category"] for ev in evs[:4]]
        days_out.append({
            "day": d.day,
            "in_month": in_month,
            "dots": dots,
            "is_selected": in_month and (d.day == selected_day),
        })
    return days_out


# Memastikan jadwal kalender baru/edit tidak berada di tanggal atau jam yang sudah lewat
def _validate_future_schedule_dt(tgl: date, dt_val: datetime) -> Optional[str]:
    """Memastikan jadwal kalender baru/edit tidak berada di tanggal atau jam yang sudah lewat."""
    now_min = now_wib().replace(second=0, microsecond=0)
    if tgl < now_min.date():
        return "Tidak dapat menambahkan jadwal pada tanggal yang sudah lewat."
    if dt_val < now_min:
        return (
            f"Jam jadwal ({dt_val.strftime('%H:%M')}) sudah melewati waktu sekarang "
            f"({now_min.strftime('%H:%M')}). Pilih jam setelah pukul sekarang."
        )
    return None


# Kelas CalendarController: Controller untuk menangani use case UC-07: Sinkronisasi Kalender & Agenda Perkuliahan
class CalendarController:
    """
    Controller untuk menangani use case UC-07: Sinkronisasi Kalender & Agenda Perkuliahan.
    """

    # Konstruktor: menginisialisasi objek controller CalendarController
    def __init__(self) -> None:
        pass

    # Menambahkan jadwal acara/agenda baru ke JadwalKalender
    def tambahJadwal(
        self,
        idPengguna: str,
        judul: str,
        tgl: date,
        jam: Optional[time] = None,
        deskripsi: str = "",
        pengingatAktif: bool = True,
        jamSelesai: str = "",
        kategori: str = "",
    ) -> Tuple[Optional[Dict[str, Any]], str]:
        """Menambahkan jadwal acara/agenda baru ke JadwalKalender."""
        title_clean = str(judul or "").strip()
        if len(title_clean) < 2:
            return None, "Judul agenda minimal 2 karakter."

        if jam is None:
            jam = time(9, 0)
        dt_val = datetime.combine(tgl, jam)
        err_dt = _validate_future_schedule_dt(tgl, dt_val)
        if err_dt:
            return None, err_dt

        end_clean = str(jamSelesai or "").strip()[:5]
        if end_clean:
            try:
                parsed_end = datetime.strptime(end_clean, "%H:%M").time()
                if parsed_end <= jam:
                    return None, f"Jam selesai ({end_clean}) harus lebih lambat daripada jam mulai ({jam.strftime('%H:%M')})."
            except ValueError:
                return None, "Format jam selesai tidak valid (gunakan HH:MM)."

        combined = encode_schedule_title(
            title=title_clean,
            end_time=end_clean,
            category=kategori,
            desc=deskripsi,
            max_len=150,
        )

        conn = None
        try:
            conn = get_db_connection()
            new_id = generate_id("CAL", 8)
            entity = JadwalKalender(new_id, idPengguna, combined, dt_val, bool(pengingatAktif))
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO JadwalKalender (idJadwal, idPengguna, judulKegiatan, tanggalJadwal, pengingatAktif)
                    VALUES (%s, %s, %s, %s, %s);
                    """,
                    (
                        entity.getIdJadwal(),
                        entity.getIdPengguna(),
                        entity.getJudulKegiatan(),
                        entity.getTanggalJadwal(),
                        entity.getPengingatAktif(),
                    ),
                )
                cursor.execute(
                    "SELECT idJadwal, idPengguna, judulKegiatan, tanggalJadwal, pengingatAktif FROM JadwalKalender WHERE idJadwal = %s;",
                    (new_id,),
                )
                row = cursor.fetchone()
            return _serialize_schedule(row, now_wib()), "Jadwal agenda berhasil disimpan."
        except Exception as exc:
            print(f"[CalendarController.tambahJadwal] Error: {exc}")
            return None, "Gagal menambahkan jadwal ke database."
        finally:
            if conn:
                conn.close()

    # Memperbarui informasi agenda kalender milik idPengguna dan mengembalikan event terbaru
    def ubahJadwal(
        self,
        idKalender: str,
        idPengguna: str,
        judul: str,
        tgl: date,
        jam: Optional[time],
        deskripsi: str = "",
        pengingatAktif: bool = True,
        jamSelesai: str = "",
        kategori: str = "",
    ) -> Tuple[Optional[Dict[str, Any]], str]:
        """Memperbarui informasi agenda kalender milik idPengguna dan mengembalikan event terbaru."""
        title_clean = str(judul or "").strip()
        if len(title_clean) < 2:
            return None, "Judul agenda minimal 2 karakter."
        start_time = jam or time(9, 0)
        dt_val = datetime.combine(tgl, start_time)
        err_dt = _validate_future_schedule_dt(tgl, dt_val)
        if err_dt:
            return None, err_dt

        end_clean = str(jamSelesai or "").strip()[:5]
        if end_clean:
            try:
                parsed_end = datetime.strptime(end_clean, "%H:%M").time()
                if parsed_end <= start_time:
                    return None, f"Jam selesai ({end_clean}) harus lebih lambat daripada jam mulai ({start_time.strftime('%H:%M')})."
            except ValueError:
                return None, "Format jam selesai tidak valid (gunakan HH:MM)."

        combined = encode_schedule_title(
            title=title_clean,
            end_time=end_clean,
            category=kategori,
            desc=deskripsi,
            max_len=150,
        )

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idJadwal FROM JadwalKalender WHERE idJadwal = %s AND idPengguna = %s LIMIT 1;",
                    (idKalender, idPengguna),
                )
                if not cursor.fetchone():
                    return None, "Jadwal tidak ditemukan atau bukan milik Anda."
                cursor.execute(
                    """
                    UPDATE JadwalKalender
                    SET judulKegiatan = %s, tanggalJadwal = %s, pengingatAktif = %s
                    WHERE idJadwal = %s AND idPengguna = %s;
                    """,
                    (combined, dt_val, bool(pengingatAktif), idKalender, idPengguna),
                )
                cursor.execute(
                    "SELECT idJadwal, idPengguna, judulKegiatan, tanggalJadwal, pengingatAktif FROM JadwalKalender WHERE idJadwal = %s;",
                    (idKalender,),
                )
                updated_row = cursor.fetchone()
            return _serialize_schedule(updated_row, now_wib()), "Jadwal berhasil diperbarui."
        except Exception as exc:
            print(f"[CalendarController.ubahJadwal] Error: {exc}")
            return None, "Gagal mengubah jadwal."
        finally:
            if conn:
                conn.close()

    # Menghapus agenda dari JadwalKalender milik idPengguna
    def hapusJadwal(self, idKalender: str, idPengguna: str) -> Tuple[bool, str]:
        """Menghapus agenda dari JadwalKalender milik idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM JadwalKalender WHERE idJadwal = %s AND idPengguna = %s;",
                    (idKalender, idPengguna),
                )
                if cursor.rowcount == 0:
                    return False, "Agenda tidak ditemukan atau bukan milik Anda."
            return True, "Agenda berhasil dihapus dari kalender."
        except Exception as exc:
            print(f"[CalendarController.hapusJadwal] Error: {exc}")
            return False, "Gagal menghapus jadwal."
        finally:
            if conn:
                conn.close()

    # Mengambil seluruh jadwal milik user & metrik bulan tertentu (atau seluruh jadwal)
    def getAgendaBulan(self, idPengguna: str, bulan: Optional[int] = None, tahun: Optional[int] = None) -> Dict[str, Any]:
        """Mengambil seluruh jadwal milik user & metrik bulan tertentu (atau seluruh jadwal)."""
        now_dt = now_wib()
        target_month = bulan or now_dt.month
        target_year = tahun or now_dt.year
        conn = None
        agenda_by_date: Dict[str, List[Dict[str, Any]]] = {}
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT idJadwal, idPengguna, judulKegiatan, tanggalJadwal, pengingatAktif
                    FROM JadwalKalender
                    WHERE idPengguna = %s
                    ORDER BY tanggalJadwal ASC;
                    """,
                    (idPengguna,),
                )
                rows = cursor.fetchall()

            all_items = [_serialize_schedule(r, now_dt) for r in rows]
            for item in all_items:
                if item["dateKey"]:
                    agenda_by_date.setdefault(item["dateKey"], []).append(item)

            month_prefix = f"{target_year:04d}-{target_month:02d}-"
            month_items = [it for it in all_items if it["dateKey"].startswith(month_prefix)]

            done_cnt = sum(1 for it in month_items if it["badgeClass"] == "badge-done")
            upcoming_cnt = sum(1 for it in month_items if it["badgeClass"] != "badge-done")
            crit_cnt = sum(1 for it in month_items if it["category"] == "deadline")
            total_cnt = len(month_items)
            pct = int(round((done_cnt / total_cnt) * 100)) if total_cnt > 0 else 0

            cat_counts = {"regular": 0, "discussion": 0, "deadline": 0, "consultation": 0}
            for it in month_items:
                cat_counts[it["category"]] = cat_counts.get(it["category"], 0) + 1

            summary = {
                "total_agenda": total_cnt,
                "agenda_subtitle": f"Data tersimpan bulan {MONTHS_ID[target_month]}",
                "selesai": done_cnt,
                "mendatang": upcoming_cnt,
                "progres_pct": pct,
                "tenggat_kritis": crit_cnt,
                "tenggat_subtitle": f"{crit_cnt} agenda tenggat/evaluasi bulan ini",
            }
            categories = [
                {
                    "key": "regular",
                    "title": "Perkuliahan Reguler",
                    "count_badge": f"{cat_counts['regular']} Sesi",
                    "dot_color": "#7B3F4B",
                    "badge_bg": "#F5EFEB",
                    "desc": "Perkuliahan tatap muka & teori kelas mingguan sesuai jadwal.",
                },
                {
                    "key": "discussion",
                    "title": "Praktikum & Diskusi",
                    "count_badge": f"{cat_counts['discussion']} Sesi",
                    "dot_color": "#4A5568",
                    "badge_bg": "#EDF2F7",
                    "desc": "Praktikum laboratorium komputer dan diskusi proyek tim.",
                },
                {
                    "key": "deadline",
                    "title": "Tenggat & Evaluasi",
                    "count_badge": f"{cat_counts['deadline']} Jadwal",
                    "dot_color": "#C53030",
                    "badge_bg": "#FFF5F5",
                    "desc": "Batas pengumpulan laporan, kuis daring, dan ujian evaluasi.",
                },
                {
                    "key": "consultation",
                    "title": "Konsultasi Dosen",
                    "count_badge": f"{cat_counts['consultation']} Sesi",
                    "dot_color": "#D8C7B8",
                    "badge_bg": "#F7F3ED",
                    "desc": "Bimbingan berkala akademik dan konsultasi riset mandiri.",
                },
            ]
            today_key = now_dt.strftime("%Y-%m-%d")
            days_grid = _build_month_grid(target_year, target_month, agenda_by_date, now_dt.day)

            return {
                "today_year": target_year,
                "today_month": target_month,
                "today_day": now_dt.day,
                "today_key": today_key,
                "month_name": f"{MONTHS_ID[target_month]} {target_year}",
                "selected_date_label": f"{now_dt.day} {MONTHS_SHORT_ID[target_month]}",
                "days": days_grid,
                "today_agenda": agenda_by_date.get(today_key, []),
                "agenda_by_date": agenda_by_date,
                "summary": summary,
                "categories": categories,
            }
        except Exception as exc:
            print(f"[CalendarController.getAgendaBulan] Error: {exc}")
            return {
                "today_year": target_year,
                "today_month": target_month,
                "today_day": now_dt.day,
                "today_key": now_dt.strftime("%Y-%m-%d"),
                "month_name": f"{MONTHS_ID[target_month]} {target_year}",
                "selected_date_label": f"{now_dt.day} {MONTHS_SHORT_ID[target_month]}",
                "days": [],
                "today_agenda": [],
                "agenda_by_date": {},
                "summary": {"total_agenda": 0, "agenda_subtitle": "-", "selesai": 0, "mendatang": 0, "progres_pct": 0, "tenggat_kritis": 0, "tenggat_subtitle": "-"},
                "categories": [],
            }
        finally:
            if conn:
                conn.close()


calendar_controller = CalendarController()


# Memastikan seluruh rute Kalender hanya diakses user login
@calendar_bp.before_request
def require_login():
    """Memastikan seluruh rute Kalender hanya diakses user login."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# [GET /calendar] Menampilkan halaman utama Kalender & Agenda (UC-07) dari MySQL
@calendar_bp.route("/calendar", methods=["GET"])
def calendar_page():
    """Menampilkan halaman utama Kalender & Agenda (UC-07) dari MySQL."""
    user_id = get_current_user_id()
    month = request.args.get("month", type=int)
    year = request.args.get("year", type=int)
    data = calendar_controller.getAgendaBulan(user_id, month, year)
    return render_template(
        "planner/calendar.html",
        month_name=data["month_name"],
        days=data["days"],
        selected_date_label=data["selected_date_label"],
        today_agenda=data["today_agenda"],
        summary=data["summary"],
        categories=data["categories"],
        calendar_bootstrap={
            "todayYear": data["today_year"],
            "todayMonth": data["today_month"],
            "todayDay": data["today_day"],
            "todayKey": data["today_key"],
            "agendaByDate": data["agenda_by_date"],
        },
    )


# [GET /api/calendar] JSON seluruh agenda kalender user login
@calendar_bp.route("/api/calendar", methods=["GET"])
def api_get_calendar():
    """JSON seluruh agenda kalender user login."""
    user_id = get_current_user_id()
    month = request.args.get("month", type=int)
    year = request.args.get("year", type=int)
    return api_response(True, "Agenda kalender berhasil diambil.", calendar_controller.getAgendaBulan(user_id, month, year))


# [POST /api/calendar] Menyimpan jadwal agenda baru ke tabel JadwalKalender
@calendar_bp.route("/api/calendar", methods=["POST"])
def api_create_schedule():
    """Menyimpan jadwal agenda baru ke tabel JadwalKalender."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    judul = payload.get("judulKegiatan") or payload.get("title") or ""
    tgl_str = str(payload.get("date") or payload.get("tanggal") or "").strip()
    jam_str = str(payload.get("startTime") or payload.get("jam") or "09:00").strip()
    end_str = str(payload.get("endTime") or payload.get("jamSelesai") or "").strip()
    kategori = str(payload.get("category") or payload.get("kategori") or "").strip()
    desc = payload.get("desc") or payload.get("deskripsi") or ""
    remind = bool(payload.get("pengingatAktif", True))

    try:
        parsed_date = datetime.strptime(tgl_str, "%Y-%m-%d").date()
    except ValueError:
        return api_response(False, "Format tanggal tidak valid (gunakan YYYY-MM-DD).", status_code=400)

    try:
        parsed_time = datetime.strptime(jam_str[:5], "%H:%M").time()
    except ValueError:
        parsed_time = time(9, 0)

    created, msg = calendar_controller.tambahJadwal(
        user_id, judul, parsed_date, parsed_time, desc, remind, jamSelesai=end_str, kategori=kategori
    )
    if not created:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg, {"event": created}, status_code=201)


# [PUT /api/calendar/<idJadwal>] Memperbarui agenda jadwal milik user
@calendar_bp.route("/api/calendar/<idJadwal>", methods=["PUT"])
def api_update_schedule(idJadwal: str):
    """Memperbarui agenda jadwal milik user."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    judul = payload.get("judulKegiatan") or payload.get("title") or ""
    tgl_str = str(payload.get("date") or "").strip()
    jam_str = str(payload.get("startTime") or "09:00").strip()
    end_str = str(payload.get("endTime") or payload.get("jamSelesai") or "").strip()
    kategori = str(payload.get("category") or payload.get("kategori") or "").strip()
    desc = payload.get("desc") or ""
    remind = bool(payload.get("pengingatAktif", True))

    try:
        parsed_date = datetime.strptime(tgl_str, "%Y-%m-%d").date()
        parsed_time = datetime.strptime(jam_str[:5], "%H:%M").time()
    except ValueError:
        return api_response(False, "Format tanggal atau jam tidak valid.", status_code=400)

    updated, msg = calendar_controller.ubahJadwal(
        idJadwal, user_id, judul, parsed_date, parsed_time, desc, remind, jamSelesai=end_str, kategori=kategori
    )
    if not updated:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg, {"event": updated})


# [DELETE /api/calendar/<idJadwal>] Menghapus jadwal agenda dari JadwalKalender
@calendar_bp.route("/api/calendar/<idJadwal>", methods=["DELETE"])
def api_delete_schedule(idJadwal: str):
    """Menghapus jadwal agenda dari JadwalKalender."""
    user_id = get_current_user_id()
    ok, msg = calendar_controller.hapusJadwal(idJadwal, user_id)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg)
