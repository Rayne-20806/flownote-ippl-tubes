# ==============================================================================
# FlowNote v2.0 - Shared Database Services (Entity & Global Context Helpers)
# Layanan bersama untuk isolasi data per pengguna, kepemilikan Digital Store,
# konfigurasi default, notifikasi real-time, dan formatting waktu Indonesia.
# ==============================================================================

import html
import json
import re
import time
import threading
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List, Set, Optional
from flask import has_request_context, session
from database.connection import get_db_connection
from app.utils.helpers import generate_id, slugify_text


MONTHS_ID = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

MONTHS_SHORT_ID = [
    "", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des"
]

# Zona waktu resmi Indonesia Barat (WIB / UTC+7) yang konsisten di Windows maupun server Linux Railway
WIB_TZ = timezone(timedelta(hours=7))


# Mengembalikan objek datetime naive dalam zona waktu WIB (+07:00) lintas sistem operasi
def now_wib() -> datetime:
    """Mengembalikan waktu saat ini dalam zona waktu WIB (+07:00) tanpa bergantung pada TZ sistem operasi."""
    return datetime.now(WIB_TZ).replace(tzinfo=None)


# Memformat datetime Python menjadi string tanggal bahasa Indonesia
def format_tanggal_id(dt: Optional[datetime], with_time: bool = False) -> str:
    """Memformat datetime Python menjadi string tanggal bahasa Indonesia."""
    if not isinstance(dt, datetime):
        return "-"
    base = f"{dt.day} {MONTHS_ID[dt.month]} {dt.year}"
    if with_time:
        return f"{base} • {dt.strftime('%H:%M')} WIB"
    return base


# Memformat selisih waktu ke bahasa Indonesia yang mudah dibaca
def format_relative_id(dt: Optional[datetime]) -> str:
    """Memformat selisih waktu ke bahasa Indonesia yang mudah dibaca."""
    if not isinstance(dt, datetime):
        return "Baru saja"
    now = now_wib()
    diff = now - dt
    secs = int(diff.total_seconds())
    # Toleransi selisih jam kecil (<= 60 detik) agar catatan baru tetap tampil "Baru saja"
    if -60 <= secs < 60:
        return "Baru saja"
    if secs < -60:
        return f"{dt.day} {MONTHS_SHORT_ID[dt.month]} {dt.year}, {dt.strftime('%H:%M')}"
    mins = secs // 60
    if mins < 60:
        return f"Diperbarui {mins} menit lalu"
    hours = mins // 60
    if hours < 24 and dt.date() == now.date():
        return f"Diperbarui {hours} jam lalu"
    if (now.date() - dt.date()).days == 1:
        return f"Kemarin, {dt.strftime('%H:%M')}"
    return f"{dt.day} {MONTHS_SHORT_ID[dt.month]} {dt.year}, {dt.strftime('%H:%M')}"


# Menghapus tag HTML & meng-unescape entitas (&amp;, &quot;) untuk cuplikan teks bersih pada kartu catatan
def strip_html(html_text: str) -> str:
    """Menghapus tag HTML untuk membuat cuplikan teks bersih pada kartu catatan."""
    text = re.sub(r"<[^>]+>", " ", str(html_text or ""))
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


# Menghasilkan maksimal 2 huruf inisial dari nama lengkap
def compute_initials(nama: str) -> str:
    """Menghasilkan maksimal 2 huruf inisial dari nama lengkap."""
    parts = [p for p in str(nama or "").strip().split() if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    if len(parts) == 1:
        return parts[0][:2].upper()
    return "FN"


# Mem-parsing kolom Keranjang.listIdProduk menjadi list string ID produk
def parse_product_list(raw_val: Any) -> List[str]:
    """Mem-parsing kolom Keranjang.listIdProduk menjadi list string ID produk."""
    if isinstance(raw_val, list):
        return [str(x) for x in raw_val if x]
    if not raw_val:
        return []
    try:
        parsed = json.loads(str(raw_val))
        if isinstance(parsed, list):
            return [str(x) for x in parsed if x]
    except (ValueError, TypeError):
        pass
    return [x.strip() for x in str(raw_val).split(",") if x.strip()]


# Mengambil path lokal `/static/uploads/...` yang tertanam di HTML catatan
def extract_upload_paths_from_html(html_text: str) -> List[str]:
    """Mengambil path lokal `/static/uploads/...` yang tertanam di HTML catatan."""
    if not html_text:
        return []
    return re.findall(r"/static/uploads/[^\s\"'<>]+", str(html_text))


# Menghapus berkas fisik lampiran lokal yang berada secara aman di bawah `static/uploads/` beserta subdirektori user jika sudah kosong
def delete_local_upload_files(paths: List[str], root_dir: Optional[str] = None) -> int:
    """
    Menghapus berkas fisik lampiran lokal yang berada secara aman di bawah `static/uploads/`
    beserta subdirektori user jika sudah kosong.
    """
    if not paths:
        return 0
    base_root = Path(root_dir) if root_dir else Path(__file__).resolve().parents[2]
    uploads_dir = (base_root / "static" / "uploads").resolve()
    if not uploads_dir.exists():
        return 0

    removed = 0
    seen = set()
    for raw_path in paths:
        rel = str(raw_path or "").strip()
        if not rel.startswith("/static/uploads/") or rel in seen:
            continue
        seen.add(rel)
        sub_rel = rel[len("/static/uploads/"):].lstrip("/\\")
        if not sub_rel:
            continue
        candidate = (uploads_dir / sub_rel).resolve()
        try:
            candidate.relative_to(uploads_dir)
        except ValueError:
            continue

        if candidate.is_file():
            try:
                candidate.unlink()
                removed += 1
                parent = candidate.parent
                if parent != uploads_dir and parent.exists() and not any(parent.iterdir()):
                    parent.rmdir()
            except OSError as exc:
                print(f"[delete_local_upload_files] Gagal hapus {candidate}: {exc}")
    return removed


ALLOWED_AVATAR_EXT = (".png", ".jpg", ".jpeg", ".webp")
ONLINE_TTL_SECONDS = 300
_PRESENCE_LOCK = threading.Lock()


# Mengembalikan path file instance/online_presence.json dan memastikan folder instance/ tersedia
def _presence_file_path(root_dir: Optional[str] = None) -> Path:
    base_root = Path(root_dir) if root_dir else Path(__file__).resolve().parents[2]
    inst_dir = base_root / "instance"
    inst_dir.mkdir(parents=True, exist_ok=True)
    return inst_dir / "online_presence.json"


# Membaca peta timestamp aktivitas terakhir pengguna dari file presence JSON
def _load_presence_map(root_dir: Optional[str] = None) -> Dict[str, float]:
    path = _presence_file_path(root_dir)
    if not path.is_file():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            return {str(k): float(v) for k, v in raw.items() if isinstance(v, (int, float))}
    except Exception:
        pass
    return {}


# Menyimpan peta timestamp aktivitas terakhir pengguna ke file presence JSON
def _save_presence_map(data: Dict[str, float], root_dir: Optional[str] = None) -> None:
    path = _presence_file_path(root_dir)
    try:
        path.write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass


# Mencatat aktivitas terakhir pengguna agar status online (titik hijau) tampil real-time
def mark_user_online(id_pengguna: str, root_dir: Optional[str] = None) -> None:
    """Mencatat aktivitas terakhir pengguna agar status online (titik hijau) tampil real-time."""
    uid = str(id_pengguna or "").strip()
    if not uid:
        return
    now = time.time()
    with _PRESENCE_LOCK:
        data = _load_presence_map(root_dir)
        # Bersihkan entri kedaluwarsa (> 1 jam) agar file tetap ringkas
        data = {k: v for k, v in data.items() if (now - v) <= 3600}
        data[uid] = now
        _save_presence_map(data, root_dir)


# Menandai pengguna langsung offline (titik abu-abu) saat logout / sesi habis
def mark_user_offline(id_pengguna: str, root_dir: Optional[str] = None) -> None:
    """Menandai pengguna langsung offline (titik abu-abu) saat logout / sesi habis."""
    uid = str(id_pengguna or "").strip()
    if not uid:
        return
    with _PRESENCE_LOCK:
        data = _load_presence_map(root_dir)
        if uid in data:
            del data[uid]
            _save_presence_map(data, root_dir)


# Mengembalikan himpunan idPengguna yang sedang aktif dalam jendela ttl_seconds terakhir
def get_online_user_ids(ttl_seconds: int = ONLINE_TTL_SECONDS, root_dir: Optional[str] = None) -> Set[str]:
    """Mengembalikan himpunan idPengguna yang sedang aktif dalam jendela ttl_seconds terakhir."""
    now = time.time()
    with _PRESENCE_LOCK:
        data = _load_presence_map(root_dir)
    return {uid for uid, ts in data.items() if (now - ts) <= ttl_seconds}


# Memeriksa apakah pengguna tertentu sedang online
def is_user_online(id_pengguna: str, ttl_seconds: int = ONLINE_TTL_SECONDS, root_dir: Optional[str] = None) -> bool:
    """Memeriksa apakah pengguna tertentu sedang online."""
    uid = str(id_pengguna or "").strip()
    if not uid:
        return False
    return uid in get_online_user_ids(ttl_seconds=ttl_seconds, root_dir=root_dir)


# Mengembalikan URL lokal foto profil pengguna bila tersedia di static/uploads/avatars/
def get_user_avatar_url(id_pengguna: str, root_dir: Optional[str] = None) -> Optional[str]:
    """Mengembalikan URL lokal foto profil pengguna bila tersedia di static/uploads/avatars/."""
    safe_uid = re.sub(r"[^A-Za-z0-9_\-]", "", str(id_pengguna or "").strip())
    if not safe_uid:
        return None
    base_root = Path(root_dir) if root_dir else Path(__file__).resolve().parents[2]
    avatar_dir = (base_root / "static" / "uploads" / "avatars").resolve()
    if not avatar_dir.exists():
        return None
    for ext in ALLOWED_AVATAR_EXT:
        candidate = avatar_dir / f"{safe_uid}{ext}"
        if candidate.is_file():
            mtime = int(candidate.stat().st_mtime)
            return f"/static/uploads/avatars/{safe_uid}{ext}?v={mtime}"
    return None


# Menghapus berkas foto profil lama milik id_pengguna dari static/uploads/avatars/
def delete_user_avatar_files(id_pengguna: str, root_dir: Optional[str] = None) -> int:
    """Menghapus berkas foto profil lama milik id_pengguna dari static/uploads/avatars/."""
    safe_uid = re.sub(r"[^A-Za-z0-9_\-]", "", str(id_pengguna or "").strip())
    if not safe_uid:
        return 0
    base_root = Path(root_dir) if root_dir else Path(__file__).resolve().parents[2]
    avatar_dir = (base_root / "static" / "uploads" / "avatars").resolve()
    if not avatar_dir.exists():
        return 0
    removed = 0
    for ext in ALLOWED_AVATAR_EXT:
        candidate = avatar_dir / f"{safe_uid}{ext}"
        if candidate.is_file():
            try:
                candidate.unlink()
                removed += 1
            except OSError:
                pass
    return removed


# Mem-parsing isiTugas (plain text lama atau JSON terstruktur dengan substeps, tenggat waktu, pengingat, dan catatan tambahan) menjadi...
def parse_todo_payload(raw_val: Any) -> Dict[str, Any]:
    """
    Mem-parsing isiTugas (plain text lama atau JSON terstruktur dengan substeps,
    tenggat waktu, pengingat, dan catatan tambahan) menjadi dictionary seragam.
    """
    raw = str(raw_val or "").strip()
    if raw.startswith("{"):
        try:
            obj = json.loads(raw)
            if isinstance(obj, dict) and "t" in obj:
                substeps = []
                for idx, s in enumerate(obj.get("s") or []):
                    if isinstance(s, dict):
                        txt = str(s.get("text") or s.get("title") or "").strip()
                        if txt:
                            substeps.append({
                                "id": str(s.get("id") or f"step-{idx}"),
                                "text": txt,
                                "done": bool(s.get("done")),
                            })
                    elif isinstance(s, str) and s.strip():
                        substeps.append({"id": f"step-{idx}", "text": s.strip(), "done": False})
                return {
                    "title": str(obj.get("t") or "").strip(),
                    "tenggat": str(obj.get("d") or "").strip(),
                    "pengingat": str(obj.get("r") or "").strip(),
                    "catatan": str(obj.get("n") or "").strip(),
                    "substeps": substeps,
                }
        except (ValueError, TypeError):
            pass

    title = raw
    tenggat = ""
    pengingat = ""
    m_rem = re.search(r"\[Ingat:\s*([^\]]+)\]", title)
    if m_rem:
        pengingat = m_rem.group(1).strip()
        title = (title[:m_rem.start()] + title[m_rem.end():]).strip()
    m_due = re.search(r"\(Tenggat:\s*([^)]+)\)", title)
    if m_due:
        tenggat = m_due.group(1).strip()
        title = (title[:m_due.start()] + title[m_due.end():]).strip()

    return {
        "title": title or raw,
        "tenggat": tenggat,
        "pengingat": pengingat,
        "catatan": "",
        "substeps": [],
    }


# Mengemas isi tugas + metadata opsional ke format simpan TugasToDo
def encode_todo_payload(
    title: str,
    tenggat: str = "",
    pengingat: str = "",
    catatan: str = "",
    substeps: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """Mengemas isi tugas + metadata opsional ke format simpan TugasToDo."""
    t_clean = str(title or "").strip()[:240]
    d_clean = str(tenggat or "").strip()[:80]
    r_clean = str(pengingat or "").strip()[:80]
    n_clean = str(catatan or "").strip()[:1000]
    clean_steps = []
    for idx, s in enumerate(substeps or []):
        if isinstance(s, dict):
            txt = str(s.get("text") or "").strip()[:180]
            if txt:
                clean_steps.append({
                    "id": str(s.get("id") or f"step-{idx}"),
                    "text": txt,
                    "done": bool(s.get("done")),
                })
    if not d_clean and not r_clean and not n_clean and not clean_steps:
        return t_clean
    return json.dumps(
        {"t": t_clean, "d": d_clean, "r": r_clean, "n": n_clean, "s": clean_steps},
        separators=(",", ":"),
        ensure_ascii=False,
    )


# Mem-parsing kolom JadwalKalender.judulKegiatan (format lama maupun format bermetadata `[HH:MM|category] Judul • Deskripsi`) tanpa me...
def parse_schedule_title(raw_val: Any) -> Dict[str, str]:
    """
    Mem-parsing kolom JadwalKalender.judulKegiatan (format lama maupun format
    bermetadata `[HH:MM|category] Judul • Deskripsi`) tanpa mengubah skema 18 tabel SKPL.
    """
    raw = str(raw_val or "").strip()
    end_time = ""
    category = ""
    rest = raw

    m = re.match(r"^\[(\d{2}:\d{2})(?:\|([a-zA-Z]+))?\]\s*(.*)$", raw)
    if m:
        end_time = m.group(1).strip()
        cat_cand = (m.group(2) or "").strip().lower()
        if cat_cand in ("regular", "discussion", "deadline", "consultation"):
            category = cat_cand
        rest = m.group(3).strip()

    if " • " in rest:
        title, desc = rest.split(" • ", 1)
    else:
        title, desc = rest, ""

    return {
        "title": title.strip() or raw,
        "desc": desc.strip(),
        "end_time": end_time,
        "category": category,
    }


# Mengemas judul jadwal, jam selesai, kategori, & deskripsi ke kolom judulKegiatan (VARCHAR 150)
def encode_schedule_title(
    title: str,
    end_time: str = "",
    category: str = "",
    desc: str = "",
    max_len: int = 150,
) -> str:
    """Mengemas judul jadwal, jam selesai, kategori, & deskripsi ke kolom judulKegiatan (VARCHAR 150)."""
    title_clean = str(title or "").strip()
    desc_clean = str(desc or "").strip()
    end_clean = str(end_time or "").strip()[:5]
    cat_clean = str(category or "").strip().lower()

    prefix = ""
    if re.match(r"^\d{2}:\d{2}$", end_clean):
        if cat_clean in ("regular", "discussion", "deadline", "consultation"):
            prefix = f"[{end_clean}|{cat_clean}] "
        else:
            prefix = f"[{end_clean}] "

    body = f"{title_clean} • {desc_clean}" if desc_clean else title_clean
    return f"{prefix}{body}"[:max_len]


# Memastikan baris Konfigurasi ada di MySQL untuk id_pengguna dan mengembalikannya
def ensure_default_config(conn, id_pengguna: str) -> Dict[str, Any]:
    """
    Memastikan baris Konfigurasi ada di MySQL untuk id_pengguna dan mengembalikannya.
    """
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT idConfig, idPengguna, modeTema, bahasa, autoSaveAktif
            FROM Konfigurasi
            WHERE idPengguna = %s
            LIMIT 1;
            """,
            (id_pengguna,),
        )
        cfg = cursor.fetchone()
        if cfg:
            cfg["autoSaveAktif"] = bool(cfg.get("autoSaveAktif", True))
            return cfg

        new_cfg_id = generate_id("CFG", 8)
        cursor.execute(
            """
            INSERT INTO Konfigurasi (idConfig, idPengguna, modeTema, bahasa, autoSaveAktif)
            VALUES (%s, %s, 'Light', 'Indonesia', TRUE);
            """,
            (new_cfg_id, id_pengguna),
        )
        return {
            "idConfig": new_cfg_id,
            "idPengguna": id_pengguna,
            "modeTema": "Light",
            "bahasa": "Indonesia",
            "autoSaveAktif": True,
        }


# Peta NIM/NIP akademik asli untuk akun seed bawaan (USR001-USR005 & ADM001)
SEEDED_USER_NIM_MAP: Dict[str, str] = {
    "USR001": "103112400109",
    "USR002": "103112400104",
    "USR003": "103112400094",
    "USR004": "103112400110",
    "USR005": "103112400117",
    "ADM001": "ADM-ROOT-001",
}

# Konstanta produk & durasi validasi langganan Premium (1 bulan = 30 hari kalender)
PREMIUM_SUBSCRIPTION_PRODUCT_ID = "PRD005"
PREMIUM_SUBSCRIPTION_DAYS = 30


# Mengembalikan nomor NIM/NIP tampilan (memetakan akun seed USR001-USR005 ke NIM asli; akun baru langsung pakai idPengguna)
def resolve_display_nim(id_pengguna: str) -> str:
    """Mengembalikan NIM/NIP tampilan agar akun seed tidak tampil sebagai ID internal USR001."""
    uid = str(id_pengguna or "").strip()
    return SEEDED_USER_NIM_MAP.get(uid.upper(), uid)


# Memvalidasi status langganan Premium 1 bulan (PRD005) berdasarkan tanggal transaksi lunas + 30 hari
def get_user_subscription_info(conn, id_pengguna: str) -> Dict[str, Any]:
    """
    Memvalidasi masa berlaku paket FlowNote Premium Subscription 1 Bulan (PRD005).
    Langganan dianggap aktif hanya jika transaksi lunas terbaru masih berada dalam rentang 30 hari.
    """
    now = now_wib()
    latest_sub_dt: Optional[datetime] = None

    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT t.tglTransaksi, k.listIdProduk
            FROM TransaksiPoS t
            JOIN Keranjang k ON t.idKeranjang = k.idKeranjang
            WHERE t.idPengguna = %s AND LOWER(t.statusPembayaran) = 'lunas'
            ORDER BY t.tglTransaksi DESC;
            """,
            (id_pengguna,),
        )
        for row in cursor.fetchall():
            pids = parse_product_list(row.get("listIdProduk"))
            if PREMIUM_SUBSCRIPTION_PRODUCT_ID in pids:
                tgl = row.get("tglTransaksi")
                if isinstance(tgl, datetime):
                    latest_sub_dt = tgl
                    break

    if not latest_sub_dt:
        return {
            "is_active": False,
            "is_expired": False,
            "started_at": None,
            "expires_at": None,
            "days_left": 0,
            "expires_display": "",
            "status_note": "Upgrade ke Premium (30 hari) untuk membuka akses tak terbatas ke seluruh template di Digital Store.",
        }

    expires_at = latest_sub_dt + timedelta(days=PREMIUM_SUBSCRIPTION_DAYS)
    expires_display = format_tanggal_id(expires_at, with_time=False)

    if now <= expires_at:
        remaining_secs = (expires_at - now).total_seconds()
        days_left = max(1, int((remaining_secs + 86399) // 86400))
        return {
            "is_active": True,
            "is_expired": False,
            "started_at": latest_sub_dt,
            "expires_at": expires_at,
            "days_left": days_left,
            "expires_display": expires_display,
            "status_note": f"Langganan 1 bulan aktif hingga {expires_display} ({days_left} hari tersisa). Seluruh template Digital Store terbuka penuh.",
        }

    return {
        "is_active": False,
        "is_expired": True,
        "started_at": latest_sub_dt,
        "expires_at": expires_at,
        "days_left": 0,
        "expires_display": expires_display,
        "status_note": f"Masa berlaku langganan 1 bulan telah berakhir pada {expires_display}. Perpanjang di Digital Store untuk membuka kembali semua template.",
    }


# Mengembalikan himpunan idProduk yang sah dimiliki user (template satuan seumur hidup; PRD005 divalidasi aktif 30 hari)
def get_user_owned_product_ids(conn, id_pengguna: str) -> Set[str]:
    """
    Mengembalikan himpunan idProduk yang sah dimiliki user berdasarkan
    TransaksiPoS berstatus 'Lunas' yang terhubung ke Keranjang.
    Khusus paket langganan 1 bulan (PRD005), kepemilikan hanya aktif selama <= 30 hari sejak tglTransaksi.
    """
    owned: Set[str] = set()
    sub_info = get_user_subscription_info(conn, id_pengguna)

    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT k.listIdProduk
            FROM TransaksiPoS t
            JOIN Keranjang k ON t.idKeranjang = k.idKeranjang
            WHERE t.idPengguna = %s AND LOWER(t.statusPembayaran) = 'lunas';
            """,
            (id_pengguna,),
        )
        for row in cursor.fetchall():
            for pid in parse_product_list(row.get("listIdProduk")):
                if pid == PREMIUM_SUBSCRIPTION_PRODUCT_ID:
                    continue
                owned.add(pid)

    if sub_info["is_active"]:
        owned.add(PREMIUM_SUBSCRIPTION_PRODUCT_ID)

    return owned


# Mengambil daftar notifikasi real-time milik pengguna dari MySQL: 1
def get_user_notifications(
    conn,
    id_pengguna: str,
    read_ids: Optional[Set[str]] = None,
) -> List[Dict[str, Any]]:
    """
    Mengambil daftar notifikasi real-time milik pengguna dari MySQL:
    1. Permintaan Pertemanan masuk (Pending) -> kategori 'pertemanan'
    2. Pengingat Jadwal Kalender aktif 7 hari ke depan -> kategori 'jadwal'
    3. Catatan yang dibagikan ke pengguna (Read-Only) -> kategori 'catatan'
    4. Transaksi Digital Store terbaru berstatus Lunas -> kategori 'store'
    """
    read_set = set(read_ids or set())
    items: List[Dict[str, Any]] = []

    with conn.cursor() as cursor:
        # 1. Pertemanan (Incoming Pending)
        cursor.execute(
            """
            SELECT pt.idPertemanan, pt.idPengirim, u.namaLengkap, u.email
            FROM Pertemanan pt
            JOIN Pengguna u ON pt.idPengirim = u.idPengguna
            WHERE pt.idPenerima = %s AND pt.status = 'Pending'
            ORDER BY pt.idPertemanan DESC
            LIMIT 10;
            """,
            (id_pengguna,),
        )
        for row in cursor.fetchall():
            nid = f"fr-{row['idPertemanan']}"
            sender_name = row.get("namaLengkap") or "Pengguna FlowNote"
            items.append({
                "id": nid,
                "category": "pertemanan",
                "is_unread": nid not in read_set,
                "actionable": True,
                "idPertemanan": row["idPertemanan"],
                "sender_name": sender_name,
                "sender_initials": compute_initials(sender_name),
                "sender_avatar_url": get_user_avatar_url(row["idPengirim"]),
                "title": sender_name,
                "message": "mengirimkan permintaan pertemanan kepada Anda.",
                "meta": "Permintaan Masuk • Komunitas",
                "link": "/community",
                "_sort_weight": 4,
            })

        # 2. JadwalKalender (Upcoming 7 days with pengingatAktif = TRUE)
        cursor.execute(
            """
            SELECT idJadwal, judulKegiatan, tanggalJadwal
            FROM JadwalKalender
            WHERE idPengguna = %s AND pengingatAktif = TRUE
              AND tanggalJadwal >= NOW()
              AND tanggalJadwal <= DATE_ADD(NOW(), INTERVAL 7 DAY)
            ORDER BY tanggalJadwal ASC
            LIMIT 10;
            """,
            (id_pengguna,),
        )
        for row in cursor.fetchall():
            nid = f"cal-{row['idJadwal']}"
            tgl = row.get("tanggalJadwal")
            parsed_sched = parse_schedule_title(row.get("judulKegiatan"))
            sched_title = parsed_sched["title"] or "Jadwal"
            end_t = parsed_sched["end_time"]
            time_disp = format_tanggal_id(tgl, with_time=True)
            if end_t and isinstance(tgl, datetime):
                time_disp = f"{tgl.day} {MONTHS_ID[tgl.month]} {tgl.year} • {tgl.strftime('%H:%M')} - {end_t} WIB"
            items.append({
                "id": nid,
                "category": "jadwal",
                "is_unread": nid not in read_set,
                "actionable": False,
                "title": f"Pengingat: {sched_title}",
                "message": f"Jadwal mendatang pada {time_disp}.",
                "meta": f"{time_disp} • Kalender",
                "link": "/calendar",
                "_sort_weight": 3,
            })

        # 3. AksesCatatanDibagi (Shared notes received)
        cursor.execute(
            """
            SELECT a.idAkses, a.idCatatan, a.hakAkses, a.tglDibagikan,
                   c.judulCatatan, u.namaLengkap AS owner_name
            FROM AksesCatatanDibagi a
            JOIN Catatan c ON a.idCatatan = c.idCatatan
            JOIN Pengguna u ON c.idPengguna = u.idPengguna
            WHERE a.idPenggunaPenerima = %s
            ORDER BY a.tglDibagikan DESC
            LIMIT 10;
            """,
            (id_pengguna,),
        )
        for row in cursor.fetchall():
            nid = f"shr-{row['idAkses']}"
            owner_name = row.get("owner_name") or "Pengguna"
            note_title = row.get("judulCatatan") or "Catatan Tanpa Judul"
            hak_akses = row.get("hakAkses") or "Read-Only"
            items.append({
                "id": nid,
                "category": "catatan",
                "is_unread": nid not in read_set,
                "actionable": False,
                "title": owner_name,
                "note_title": note_title,
                "hak_akses": hak_akses,
                "message": f'membagikan catatan "{note_title}"',
                "meta": f"{format_relative_id(row.get('tglDibagikan'))} • Catatan Dibagikan",
                "link": f"/notes/{row['idCatatan']}",
                "_sort_weight": 2,
            })

        # 4. TransaksiPoS (Latest Lunas purchases for current user)
        cursor.execute("SELECT idProduk, namaProduk FROM ProdukDigital;")
        prod_map = {p["idProduk"]: p["namaProduk"] for p in cursor.fetchall()}

        cursor.execute(
            """
            SELECT t.idTransaksi, t.tglTransaksi, t.totalBiaya, k.listIdProduk
            FROM TransaksiPoS t
            LEFT JOIN Keranjang k ON t.idKeranjang = k.idKeranjang
            WHERE t.idPengguna = %s AND LOWER(t.statusPembayaran) = 'lunas'
            ORDER BY t.tglTransaksi DESC
            LIMIT 5;
            """,
            (id_pengguna,),
        )
        for row in cursor.fetchall():
            nid = f"trx-{row['idTransaksi']}"
            pids = parse_product_list(row.get("listIdProduk"))
            names = [prod_map.get(pid, pid) for pid in pids]
            product_summary = ", ".join(names) if names else "Item Digital Store"
            items.append({
                "id": nid,
                "category": "store",
                "is_unread": False,
                "actionable": False,
                "title": f"Pembayaran Lunas — {row['idTransaksi']}",
                "message": f'Produk "{product_summary}" terbuka & E-Receipt tersedia.',
                "meta": f"{format_relative_id(row.get('tglTransaksi'))} • Digital Store",
                "link": f"/store/receipt/{row['idTransaksi']}",
                "_sort_weight": 1,
            })

    return items


# Menghitung total notifikasi aktif belum dibaca milik pengguna
def get_user_notif_count(conn, id_pengguna: str, read_ids: Optional[Set[str]] = None) -> int:
    """Menghitung total notifikasi aktif belum dibaca milik pengguna."""
    items = get_user_notifications(conn, id_pengguna, read_ids=read_ids)
    return sum(1 for item in items if item.get("is_unread"))


# Mengambil data konteks global untuk Jinja2 (sidebar notebooks, tema MySQL, template store yang dimiliki, status premium, dan badge n...
def build_global_template_context(id_pengguna: str) -> Dict[str, Any]:
    """
    Mengambil data konteks global untuk Jinja2 (sidebar notebooks, tema MySQL,
    template store yang dimiliki, status premium, dan badge notifikasi).
    """
    conn = None
    try:
        conn = get_db_connection()
        cfg = ensure_default_config(conn, id_pengguna)

        with conn.cursor() as cursor:
            # 1. Notifikasi preference check from JadwalKalender (or default True)
            cursor.execute(
                """
                SELECT COUNT(*) AS total_j, SUM(CASE WHEN pengingatAktif = 1 THEN 1 ELSE 0 END) AS active_j
                FROM JadwalKalender WHERE idPengguna = %s;
                """,
                (id_pengguna,),
            )
            j_row = cursor.fetchone() or {}
            total_j = int(j_row.get("total_j") or 0)
            active_j = int(j_row.get("active_j") or 0)
            cfg["notifAktif"] = True if total_j == 0 else (active_j > 0)

            # 2. Notebooks milik pengguna
            cursor.execute(
                """
                SELECT n.idNotebook, n.NamaNotebook, n.tanggalDibuat,
                       COUNT(c.idCatatan) AS real_count
                FROM Notebook n
                LEFT JOIN Catatan c ON n.idNotebook = c.idNotebook
                WHERE n.idPengguna = %s
                GROUP BY n.idNotebook, n.NamaNotebook, n.tanggalDibuat
                ORDER BY n.tanggalDibuat ASC, n.NamaNotebook ASC;
                """,
                (id_pengguna,),
            )
            notebooks = []
            for row in cursor.fetchall():
                notebooks.append({
                    "idNotebook": row["idNotebook"],
                    "NamaNotebook": row["NamaNotebook"],
                    "slug": slugify_text(row["NamaNotebook"]),
                    "jumlahCatatan": int(row["real_count"] or 0),
                })

            # 3. Kepemilikan Digital Store & Template Catatan
            owned_ids = get_user_owned_product_ids(conn, id_pengguna)
            is_premium = "PRD005" in owned_ids

            cursor.execute(
                """
                SELECT idProduk, namaProduk, deskripsi, harga, statusTersedia, fileTemplateUrl
                FROM ProdukDigital
                WHERE statusTersedia = TRUE
                ORDER BY idProduk ASC;
                """
            )
            owned_templates = []
            for prod in cursor.fetchall():
                pid = prod["idProduk"]
                if pid == "PRD005":
                    continue
                if is_premium or (pid in owned_ids):
                    owned_templates.append({
                        "idProduk": pid,
                        "namaProduk": prod["namaProduk"],
                        "deskripsi": prod["deskripsi"],
                        "fileTemplateUrl": prod["fileTemplateUrl"],
                    })

            cursor.execute(
                "SELECT namaLengkap FROM Pengguna WHERE idPengguna = %s LIMIT 1;",
                (id_pengguna,),
            )
            u_row = cursor.fetchone() or {}
            user_initials = compute_initials(u_row.get("namaLengkap") or "FN")

        read_ids = set(session.get("notif_read_ids", [])) if has_request_context() else set()
        notifications = get_user_notifications(conn, id_pengguna, read_ids=read_ids)
        notif_count = sum(1 for item in notifications if item.get("is_unread"))
        avatar_url = get_user_avatar_url(id_pengguna)
        return {
            "global_config": cfg,
            "sidebar_notebooks": notebooks,
            "owned_templates": owned_templates,
            "owned_product_ids": sorted(list(owned_ids)),
            "user_is_premium": is_premium,
            "global_notifications": notifications,
            "global_notif_count": notif_count,
            "current_avatar_url": avatar_url,
            "current_user_initials": user_initials,
        }
    except Exception as exc:
        print(f"[build_global_template_context] Error: {exc}")
        return {
            "global_config": {"modeTema": "Light", "bahasa": "Indonesia", "autoSaveAktif": True, "notifAktif": True},
            "sidebar_notebooks": [],
            "owned_templates": [],
            "owned_product_ids": [],
            "user_is_premium": False,
            "global_notifications": [],
            "global_notif_count": 0,
            "current_avatar_url": None,
            "current_user_initials": "FN",
        }
    finally:
        if conn:
            conn.close()
