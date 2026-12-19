# ==============================================================================
# FlowNote v2.0 - Catatan Controller (UC-04 & UC-02)
# Controller Full-Stack Semua Catatan, Text Editor, Lampiran Media, & PDF Export
# ==============================================================================

import os
import re
import html
import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from flask import Blueprint, render_template, request, redirect, url_for, Response, current_app
from werkzeug.utils import secure_filename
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
    format_tanggal_id,
    strip_html,
    get_user_owned_product_ids,
    compute_initials,
    get_user_avatar_url,
    extract_upload_paths_from_html,
    delete_local_upload_files,
)
from app.utils.pdf_generator import generate_note_pdf, generate_notes_summary_pdf
from app.entities.catatan import Catatan
from app.entities.editor_teks import EditorTeks

catatan_bp = Blueprint("catatan", __name__)

ALLOWED_IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_VIDEO_EXT = {".mp4", ".webm"}


# Memformat gaya inline teks (tebal & miring) dari Markdown menjadi tag HTML aman
def _format_inline_md(text: str) -> str:
    """Mengonversi sintaks **tebal** dan *miring* menjadi HTML yang sudah di-escape."""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


# Mengonversi teks file template (.fnote/.markdown/.notion/.latex) menjadi blok HTML siap sunting di Text Editor
def _markdown_to_editor_html(raw_text: str) -> str:
    """Mengubah isi berkas teks/markdown template menjadi struktur HTML (Heading, List, Kutipan, Paragraf)."""
    lines = raw_text.replace("\r\n", "\n").splitlines()
    out: List[str] = []
    in_ul = False
    in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    for line in lines:
        s = line.strip()
        if not s:
            close_lists()
            continue
        if re.match(r"^-{3,}$", s):
            close_lists()
            out.append("<hr>")
            continue
        m_h = re.match(r"^(#{1,6})\s+(.+)$", s)
        if m_h:
            close_lists()
            lvl = min(6, max(1, len(m_h.group(1))))
            out.append(f"<h{lvl}>{_format_inline_md(m_h.group(2).strip())}</h{lvl}>")
            continue
        if s.startswith(">"):
            close_lists()
            out.append(f"<blockquote>{_format_inline_md(s.lstrip('>').strip())}</blockquote>")
            continue
        m_ul = re.match(r"^[-*•]\s+(.+)$", s)
        if m_ul:
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{_format_inline_md(m_ul.group(1).strip())}</li>")
            continue
        m_ol = re.match(r"^\d+[.)]\s+(.+)$", s)
        if m_ol:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{_format_inline_md(m_ol.group(1).strip())}</li>")
            continue
        close_lists()
        out.append(f"<p>{_format_inline_md(s)}</p>")

    close_lists()
    return "".join(out)


# Mengekstrak isi paragraf & heading nyata dari berkas Microsoft Word (.docx) unggahan Admin ke HTML
def _extract_docx_to_html(file_path: Path) -> str:
    """Membaca word/document.xml di dalam file .docx menggunakan pustaka standar Python (zipfile + ElementTree)."""
    parts: List[str] = []
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    try:
        with zipfile.ZipFile(file_path, "r") as zf:
            xml_bytes = zf.read("word/document.xml")
        root = ET.fromstring(xml_bytes)
        for p in root.findall(".//w:body/w:p", ns):
            texts = [t.text for t in p.findall(".//w:t", ns) if t.text]
            joined = "".join(texts).strip()
            if not joined:
                continue
            pstyle = p.find("./w:pPr/w:pStyle", ns)
            style_val = (pstyle.attrib.get(f"{{{ns['w']}}}val", "") if pstyle is not None else "").lower()
            safe_txt = html.escape(joined)
            if "heading1" in style_val or "title" in style_val:
                parts.append(f"<h2>{safe_txt}</h2>")
            elif "heading2" in style_val:
                parts.append(f"<h3>{safe_txt}</h3>")
            elif "heading3" in style_val:
                parts.append(f"<h4>{safe_txt}</h4>")
            else:
                parts.append(f"<p>{safe_txt}</p>")
            if len(parts) >= 120:
                break
    except Exception as exc:
        print(f"[_extract_docx_to_html] Notice: {exc}")
    return "".join(parts)


# Menentukan kelas tema visual template yang berbeda-beda sesuai jenis/ID template Digital Store
def _resolve_template_theme(product_id: str, product_name: str) -> Tuple[str, str]:
    """Mengembalikan pasangan (css_theme_class, label_badge) agar tiap template memiliki nuansa kertas/banner berbeda."""
    pid = str(product_id or "").upper()
    low = str(product_name or "").lower()
    if pid == "PRD001" or "academic" in low or "planner" in low:
        return "fn-tpl-academic", "TEMPLATE ACADEMIC PLANNER"
    if pid == "PRD002" or "financial" in low or "budget" in low or "keuangan" in low:
        return "fn-tpl-finance", "TEMPLATE FINANCIAL & BUDGETING"
    if pid == "PRD003" or "fitness" in low or "habit" in low:
        return "fn-tpl-habit", "TEMPLATE HABIT & FITNESS TRACKER"
    if pid == "PRD004" or "thesis" in low or "riset" in low or "skripsi" in low or "kti" in low or "pendahuluan" in low:
        return "fn-tpl-thesis", "TEMPLATE RISET & KARYA ILMIAH"
    return "fn-tpl-custom", "TEMPLATE DIGITAL STORE"


# Membangkitkan kerangka konten HTML di Text Editor: membaca berkas unggahan Admin (.fnote/.markdown/.docx/.pdf) atau preset terstruktur per produk
def _template_starter_html(
    product_name: str,
    deskripsi: str,
    product_id: str = "",
    file_template_url: str = "",
) -> str:
    """
    Membangkitkan struktur catatan HTML nyata sesuai produk Digital Store:
    1. Jika Admin mengunggah berkas asli di static/uploads/store_templates/, isi berkas (.fnote/.markdown/.notion/.latex/.docx)
       langsung dirender menjadi HTML editable (atau tautan unduh/pratinjau untuk .pdf).
    2. Jika produk bawaan (PRD001-PRD004), gunakan preset struktur & tema visual yang berbeda tiap produk.
    """
    theme_cls, badge_lbl = _resolve_template_theme(product_id, product_name)
    safe_name = html.escape(str(product_name or "Template Digital"))
    safe_desc = html.escape(str(deskripsi or ""))
    banner_html = (
        f'<div class="fn-tpl-banner {theme_cls}">'
        f'<div class="fn-tpl-badge">{badge_lbl}</div>'
        f'<h2 class="fn-tpl-title">{safe_name}</h2>'
        f'<p class="fn-tpl-subtitle">{safe_desc}</p>'
        f"</div>"
    )

    # 1. Coba baca file template asli yang diunggah Admin ke static/uploads/store_templates/
    url_clean = str(file_template_url or "").strip()
    if url_clean.startswith("/static/uploads/"):
        base_root = Path(__file__).resolve().parents[2]
        uploads_root = (base_root / "static" / "uploads").resolve()
        sub_rel = url_clean[len("/static/uploads/"):].lstrip("/\\")
        file_path = (uploads_root / sub_rel).resolve()
        try:
            file_path.relative_to(uploads_root)
            if file_path.is_file():
                ext = file_path.suffix.lower()
                if ext in {".fnote", ".markdown", ".md", ".notion", ".latex", ".txt"}:
                    raw_text = file_path.read_text(encoding="utf-8", errors="ignore").strip()
                    if raw_text:
                        return banner_html + _markdown_to_editor_html(raw_text)
                elif ext == ".docx":
                    docx_html = _extract_docx_to_html(file_path)
                    if docx_html:
                        return banner_html + docx_html
                elif ext == ".pdf":
                    safe_url = html.escape(url_clean)
                    safe_fname = html.escape(file_path.name)
                    return (
                        banner_html
                        + f'<div class="fn-tpl-pdf-card">'
                        + f"<p><strong>Berkas Template PDF Resmi:</strong> {safe_fname}</p>"
                        + f'<p><a href="{safe_url}" target="_blank" rel="noopener">Buka / Unduh Berkas Template PDF ↗</a></p>'
                        + "</div>"
                        + "<h3>Ringkasan & Catatan Pengerjaan</h3>"
                        + "<ul>"
                        + "<li><strong>Bagian 1 — Poin Inti:</strong> Catat rangkuman struktur dokumen di sini.</li>"
                        + "<li><strong>Bagian 2 — Revisi / Masukan:</strong> Tuliskan daftar perbaikan atau sitasi penting.</li>"
                        + "<li><strong>Bagian 3 — Target Selesai:</strong> Tandai progres penyelesaian dokumen Anda.</li>"
                        + "</ul>"
                    )
        except Exception as exc:
            print(f"[_template_starter_html] File read notice: {exc}")

    # 2. Preset khusus yang berbeda struktur & tema untuk setiap produk bawaan (PRD001-PRD004)
    pid = str(product_id or "").upper()
    if pid == "PRD001":
        return (
            banner_html
            + "<h3>1. Target Indeks Prestasi & Fokus Semester</h3>"
            + "<ul>"
            + "<li><strong>Target IP Semester:</strong> 3.85 / 4.00</li>"
            + "<li><strong>Mata Kuliah Prioritas:</strong> Implementasi & Pengujian Perangkat Lunak, Basis Data, Jaringan.</li>"
            + "</ul>"
            + "<h3>2. Jadwal Kuliah & Evaluasi Mingguan</h3>"
            + '<table class="fn-tpl-table"><thead><tr><th>Hari</th><th>Mata Kuliah</th><th>Target Tugas / Kuis</th><th>Status</th></tr></thead>'
            + "<tbody>"
            + "<tr><td>Senin</td><td>IPPL (S1IF-12-02)</td><td>Review SKPL & Implementasi Modul</td><td>Berjalan</td></tr>"
            + "<tr><td>Rabu</td><td>Praktikum / Asistensi</td><td>Pengujian Black-Box & Dokumentasi</td><td>Terjadwal</td></tr>"
            + "<tr><td>Jumat</td><td>Evaluasi Mandiri</td><td>Rangkuman Materi Pekan Ini</td><td>Belum</td></tr>"
            + "</tbody></table>"
            + "<h3>3. Checklist Persiapan UTS / UAS</h3>"
            + "<ul><li>Rangkum seluruh slide perkuliahan ke folder Notebook.</li><li>Selesaikan latihan soal & studi kasus mingguan.</li></ul>"
        )
    if pid == "PRD002":
        return (
            banner_html
            + "<h3>1. Ringkasan Anggaran Bulanan Mahasiswa</h3>"
            + '<table class="fn-tpl-table"><thead><tr><th>Pos Keuangan</th><th>Alokasi (Rp)</th><th>Realisasi (Rp)</th><th>Catatan</th></tr></thead>'
            + "<tbody>"
            + "<tr><td>Uang Saku / Pemasukan</td><td>Rp 2.000.000</td><td>Rp 2.000.000</td><td>Awal bulan</td></tr>"
            + "<tr><td>Konsumsi & Harian</td><td>Rp 900.000</td><td>Rp 0</td><td>Target Rp 30.000/hari</td></tr>"
            + "<tr><td>Kebutuhan Kuliah & Internet</td><td>Rp 350.000</td><td>Rp 0</td><td>Kuota, cetak laporan</td></tr>"
            + "<tr><td>Dana Darurat & Tabungan</td><td>Rp 500.000</td><td>Rp 0</td><td>Wajib sisihkan dulu</td></tr>"
            + "</tbody></table>"
            + "<h3>2. Evaluasi Kas Mingguan</h3>"
            + "<blockquote>Catat setiap pengeluaran di atas Rp 25.000 agar arus kas akhir bulan tetap sehat dan terkendali.</blockquote>"
        )
    if pid == "PRD003":
        return (
            banner_html
            + "<h3>1. Target Kebugaran & Kebiasaan Utama</h3>"
            + "<ul>"
            + "<li><strong>Olahraga Rutin:</strong> Lari / Gym / Stretching minimal 30 menit (4x seminggu).</li>"
            + "<li><strong>Hidrasi & Tidur:</strong> Minum 2 liter air/hari & tidur sebelum pukul 23:00 WIB.</li>"
            + "<li><strong>Fokus Belajar:</strong> 4 sesi Pomodoro (25 menit fokus + 5 menit istirahat) setiap hari.</li>"
            + "</ul>"
            + "<h3>2. Pelacak Kebiasaan 7 Hari</h3>"
            + '<table class="fn-tpl-table"><thead><tr><th>Kebiasaan Harian</th><th>Sen</th><th>Sel</th><th>Rab</th><th>Kam</th><th>Jum</th><th>Sab</th><th>Min</th></tr></thead>'
            + "<tbody>"
            + "<tr><td>Olahraga 30 Menit</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td></tr>"
            + "<tr><td>Belajar / Riset 2 Jam</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td></tr>"
            + "<tr><td>Tidur Cukup 7 Jam</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td><td>[ ]</td></tr>"
            + "</tbody></table>"
        )
    if pid == "PRD004":
        return (
            banner_html
            + "<h3>1. Kerangka Bab Skripsi / Karya Tulis Ilmiah</h3>"
            + "<ol>"
            + "<li><strong>Bab 1 — Pendahuluan:</strong> Latar Belakang, Batasan Masalah, Rumusan Masalah, Tujuan, & Manfaat.</li>"
            + "<li><strong>Bab 2 — Tinjauan Pustaka:</strong> Landasan Teori, Penelitian Terdahulu, & Kerangka Pemikiran.</li>"
            + "<li><strong>Bab 3 — Metodologi Penelitian:</strong> Arsitektur Sistem, Metode Pengumpulan Data, & Skenario Uji.</li>"
            + "</ol>"
            + "<h3>2. Log Bimbingan Dosen Pembimbing</h3>"
            + '<table class="fn-tpl-table"><thead><tr><th>Tanggal</th><th>Topik Bimbingan</th><th>Masukan / Revisi Dosen</th><th>Status</th></tr></thead>'
            + "<tbody>"
            + "<tr><td>DD/MM/2026</td><td>Pengajuan Rumusan Masalah</td><td>Persempit batasan lokasi & tambah 3 jurnal terbaru</td><td>Revisi</td></tr>"
            + "</tbody></table>"
            + "<h3>3. Daftar Referensi / Sitasi Inti</h3>"
            + "<blockquote>Tuliskan daftar jurnal terakreditasi (IEEE, ACM, Sinta, WHO) beserta ringkasan temuan utamanya di sini.</blockquote>"
        )

    # 3. Fallback terstruktur untuk template custom lain yang belum punya file fisik teks
    return (
        banner_html
        + "<h3>Struktur Utama Catatan</h3>"
        + "<ul>"
        + "<li><strong>Tujuan Akademik / Target Minggu Ini:</strong> Tuliskan prioritas utama Anda.</li>"
        + "<li><strong>Ringkasan Materi / Riset:</strong> Catat poin referensi inti di bagian ini.</li>"
        + "<li><strong>Tindak Lanjut (Action Items):</strong> Susun daftar tugas yang perlu diselesaikan.</li>"
        + "</ul>"
    )


# Kelas CatatanController: Controller untuk menangani use case UC-04 & UC-02: Pembuatan, Penyuntingan, Auto-Save, Manajemen Media, Pemindahan Folder, dan Ekspo...
class CatatanController:
    """
    Controller untuk menangani use case UC-04 & UC-02: Pembuatan, Penyuntingan,
    Auto-Save, Manajemen Media, Pemindahan Folder, dan Ekspor PDF Catatan.
    """

    # Konstruktor: menginisialisasi objek controller CatatanController
    def __init__(self) -> None:
        pass

    # Membuat catatan baru secara atomik dengan verifikasi kepemilikan notebook & lisensi template
    def buatCatatan(
        self,
        idNotebook: Optional[str],
        idPengguna: str,
        judul: str,
        isi: str = "",
        templateId: str = "blank",
        kategori: str = "",
    ) -> Tuple[Optional[Dict[str, Any]], str]:
        """Membuat catatan baru secara atomik dengan verifikasi kepemilikan notebook & lisensi template."""
        judul_clean = str(judul or "").strip()
        if len(judul_clean) < 3:
            return None, "Judul catatan wajib diisi minimal 3 karakter."

        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    # 1. Tentukan notebook target milik idPengguna
                    target_nb_id = str(idNotebook or "").strip()
                    nb_row = None
                    if target_nb_id:
                        cursor.execute(
                            """
                            SELECT idNotebook, NamaNotebook FROM Notebook
                            WHERE idPengguna = %s AND (idNotebook = %s OR LOWER(NamaNotebook) = LOWER(%s))
                            LIMIT 1;
                            """,
                            (idPengguna, target_nb_id, target_nb_id.replace("-", " ")),
                        )
                        nb_row = cursor.fetchone()

                    if not nb_row:
                        cursor.execute(
                            "SELECT idNotebook, NamaNotebook FROM Notebook WHERE idPengguna = %s ORDER BY tanggalDibuat ASC LIMIT 1;",
                            (idPengguna,),
                        )
                        nb_row = cursor.fetchone()

                    if not nb_row:
                        new_nb_id = generate_id("NB", 8)
                        cursor.execute(
                            "INSERT INTO Notebook (idNotebook, idPengguna, NamaNotebook, tanggalDibuat, jumlahCatatan) VALUES (%s, %s, 'Kuliah', NOW(), 0);",
                            (new_nb_id, idPengguna),
                        )
                        nb_row = {"idNotebook": new_nb_id, "NamaNotebook": "Kuliah"}

                    resolved_nb_id = nb_row["idNotebook"]

                    # 2. Verifikasi lisensi template Digital Store bila memilih template selain 'blank'
                    isi_final = isi
                    tpl_key = str(templateId or "blank").strip()
                    if tpl_key and tpl_key != "blank":
                        owned_ids = get_user_owned_product_ids(conn, idPengguna)
                        is_premium = "PRD005" in owned_ids
                        alias_map = {"academic": "PRD001", "thesis": "PRD004"}
                        resolved_prod_id = alias_map.get(tpl_key.lower(), tpl_key)

                        if not is_premium and resolved_prod_id not in owned_ids:
                            return None, "Anda belum memiliki lisensi template ini di Digital Store."

                        cursor.execute(
                            "SELECT idProduk, namaProduk, deskripsi, fileTemplateUrl FROM ProdukDigital WHERE idProduk = %s LIMIT 1;",
                            (resolved_prod_id,),
                        )
                        prod = cursor.fetchone()
                        if prod:
                            isi_final = isi or _template_starter_html(
                                prod["namaProduk"],
                                prod.get("deskripsi") or "",
                                product_id=prod.get("idProduk") or resolved_prod_id,
                                file_template_url=prod.get("fileTemplateUrl") or "",
                            )

                    if not isi_final:
                        isi_final = "<p>Mulai tulis ide, rangkuman materi kuliah, atau sintesis riset Anda di sini...</p>"

                    # 3. Simpan entitas Catatan + EditorTeks + perbarui Notebook.jumlahCatatan
                    note_id = generate_id("NOT", 8)
                    editor_id = generate_id("EDT", 8)
                    cursor.execute(
                        """
                        INSERT INTO Catatan (idCatatan, idNotebook, idPengguna, judulCatatan, isiKonten, tglDibuat, tglDiubah, statusSimpan)
                        VALUES (%s, %s, %s, %s, %s, NOW(), NOW(), 'Tersimpan');
                        """,
                        (note_id, resolved_nb_id, idPengguna, judul_clean[:200], isi_final),
                    )
                    cursor.execute(
                        "INSERT INTO EditorTeks (idEditor, idCatatan, jenisFont, ukuranFont) VALUES (%s, %s, 'Inter', 14);",
                        (editor_id, note_id),
                    )
                    kat_clean = str(kategori or "").strip().lstrip("#")[:40]
                    if kat_clean and kat_clean.lower() not in ("catatan", "umum", "default", "standar"):
                        cursor.execute(
                            "INSERT INTO Tag (idTag, idCatatan, namaTag, warnaLabel) VALUES (%s, %s, %s, '#7B3F4B');",
                            (generate_id("TAG", 8), note_id, f"#{kat_clean}"),
                        )
                    cursor.execute(
                        "UPDATE Notebook SET jumlahCatatan = (SELECT COUNT(*) FROM Catatan WHERE idNotebook = %s) WHERE idNotebook = %s;",
                        (resolved_nb_id, resolved_nb_id),
                    )

                    note_entity = Catatan(
                        idCatatan=note_id,
                        idNotebook=resolved_nb_id,
                        idPengguna=idPengguna,
                        judulCatatan=judul_clean[:200],
                        isiKonten=isi_final,
                        tglDibuat=None,
                        tglDiubah=None,
                    )
                    detail = note_entity.getDetailCatatan()
                    detail["NamaNotebook"] = nb_row["NamaNotebook"]
                    detail["folder_slug"] = slugify_text(nb_row["NamaNotebook"])
                    return detail, "Catatan baru berhasil dibuat."
        except Exception as exc:
            print(f"[CatatanController.buatCatatan] Error: {exc}")
            return None, "Gagal membuat catatan di database."

    # Menyimpan pembaruan judul, konten, dan konfigurasi editor (auto-save / manual)
    def simpanCatatan(
        self,
        idCatatan: str,
        idPengguna: str,
        judul: str,
        isiKonten: str,
        jenisFont: Optional[str] = None,
        ukuranFont: Optional[int] = None,
    ) -> Tuple[bool, str, int]:
        """Menyimpan pembaruan judul, konten, dan konfigurasi editor (auto-save / manual)."""
        judul_clean = str(judul or "").strip()
        if not judul_clean:
            return False, "Judul catatan tidak boleh kosong.", 400

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idPengguna FROM Catatan WHERE idCatatan = %s LIMIT 1;",
                    (idCatatan,),
                )
                row = cursor.fetchone()
                if not row:
                    return False, "Catatan tidak ditemukan.", 404
                if row["idPengguna"] != idPengguna:
                    return False, "Anda tidak memiliki izin menyunting catatan ini (Read-Only / bukan pemilik).", 403

                cursor.execute(
                    """
                    UPDATE Catatan
                    SET judulCatatan = %s, isiKonten = %s, tglDiubah = NOW(), statusSimpan = 'Tersimpan'
                    WHERE idCatatan = %s AND idPengguna = %s;
                    """,
                    (judul_clean[:200], isiKonten, idCatatan, idPengguna),
                )

                if jenisFont or ukuranFont:
                    font_val = str(jenisFont or "Inter")[:50]
                    size_val = max(10, min(32, int(ukuranFont or 14)))
                    cursor.execute("SELECT idEditor FROM EditorTeks WHERE idCatatan = %s LIMIT 1;", (idCatatan,))
                    if cursor.fetchone():
                        cursor.execute(
                            "UPDATE EditorTeks SET jenisFont = %s, ukuranFont = %s WHERE idCatatan = %s;",
                            (font_val, size_val, idCatatan),
                        )
                    else:
                        cursor.execute(
                            "INSERT INTO EditorTeks (idEditor, idCatatan, jenisFont, ukuranFont) VALUES (%s, %s, %s, %s);",
                            (generate_id("EDT", 8), idCatatan, font_val, size_val),
                        )

            return True, "Catatan tersimpan otomatis.", 200
        except Exception as exc:
            print(f"[CatatanController.simpanCatatan] Error: {exc}")
            return False, "Gagal menyimpan perubahan catatan.", 500
        finally:
            if conn:
                conn.close()

    # Menghapus catatan milik pengguna, menyinkronkan jumlahCatatan, & menghapus file upload fisik
    def hapusCatatan(self, idCatatan: str, idPengguna: str) -> Tuple[bool, str, int]:
        """Menghapus catatan milik pengguna, menyinkronkan jumlahCatatan, & menghapus file upload fisik."""
        media_paths: List[str] = []
        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "SELECT idPengguna, idNotebook, isiKonten FROM Catatan WHERE idCatatan = %s LIMIT 1;",
                        (idCatatan,),
                    )
                    row = cursor.fetchone()
                    if not row:
                        return False, "Catatan tidak ditemukan.", 404
                    if row["idPengguna"] != idPengguna:
                        return False, "Akses ditolak: Anda hanya dapat menghapus catatan milik sendiri.", 403

                    cursor.execute(
                        "SELECT PathLokasi FROM LampiranMedia WHERE idCatatan = %s;",
                        (idCatatan,),
                    )
                    media_paths = [r["PathLokasi"] for r in cursor.fetchall() if r.get("PathLokasi")]
                    media_paths.extend(extract_upload_paths_from_html(row.get("isiKonten") or ""))

                    nb_id = row["idNotebook"]
                    cursor.execute("DELETE FROM Catatan WHERE idCatatan = %s AND idPengguna = %s;", (idCatatan, idPengguna))
                    cursor.execute(
                        "UPDATE Notebook SET jumlahCatatan = (SELECT COUNT(*) FROM Catatan WHERE idNotebook = %s) WHERE idNotebook = %s;",
                        (nb_id, nb_id),
                    )
            delete_local_upload_files(media_paths)
            return True, "Catatan beserta berkas lampirannya berhasil dihapus permanen.", 200
        except Exception as exc:
            print(f"[CatatanController.hapusCatatan] Error: {exc}")
            return False, "Gagal menghapus catatan.", 500

    # Memindahkan catatan ke notebook lain milik pengguna secara atomik
    def pindahNotebook(self, idCatatan: str, idPengguna: str, idNotebookBaru: str) -> Tuple[bool, str]:
        """Memindahkan catatan ke notebook lain milik pengguna secara atomik."""
        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "SELECT idNotebook FROM Catatan WHERE idCatatan = %s AND idPengguna = %s LIMIT 1;",
                        (idCatatan, idPengguna),
                    )
                    c_row = cursor.fetchone()
                    if not c_row:
                        return False, "Catatan tidak ditemukan."

                    cursor.execute(
                        "SELECT idNotebook, NamaNotebook FROM Notebook WHERE idNotebook = %s AND idPengguna = %s LIMIT 1;",
                        (idNotebookBaru, idPengguna),
                    )
                    nb_row = cursor.fetchone()
                    if not nb_row:
                        return False, "Notebook tujuan tidak valid."

                    old_nb_id = c_row["idNotebook"]
                    cursor.execute(
                        "UPDATE Catatan SET idNotebook = %s, tglDiubah = NOW() WHERE idCatatan = %s;",
                        (idNotebookBaru, idCatatan),
                    )
                    for nbid in {old_nb_id, idNotebookBaru}:
                        cursor.execute(
                            "UPDATE Notebook SET jumlahCatatan = (SELECT COUNT(*) FROM Catatan WHERE idNotebook = %s) WHERE idNotebook = %s;",
                            (nbid, nbid),
                        )
            return True, f"Catatan dipindahkan ke '{nb_row['NamaNotebook']}'."
        except Exception as exc:
            print(f"[CatatanController.pindahNotebook] Error: {exc}")
            return False, "Gagal memindahkan catatan."

    # Mengambil detail catatan lengkap (plus EditorTeks, Tag, LampiranMedia)
    def getCatatanDetail(self, note_ref: str, idPengguna: str) -> Optional[Dict[str, Any]]:
        """
        Mengambil detail catatan lengkap (plus EditorTeks, Tag, LampiranMedia).
        Mendukung akses pemilik maupun penerima sah di AksesCatatanDibagi (Read-Only).
        """
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT c.*, n.NamaNotebook, p.namaLengkap AS author_name,
                           e.idEditor, e.jenisFont, e.ukuranFont
                    FROM Catatan c
                    LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                    LEFT JOIN Pengguna p ON c.idPengguna = p.idPengguna
                    LEFT JOIN EditorTeks e ON c.idCatatan = e.idCatatan
                    WHERE c.idCatatan = %s
                    LIMIT 1;
                    """,
                    (note_ref,),
                )
                row = cursor.fetchone()
                if not row:
                    return None

                is_owner = row["idPengguna"] == idPengguna
                is_read_only = False
                if not is_owner:
                    cursor.execute(
                        """
                        SELECT hakAkses FROM AksesCatatanDibagi
                        WHERE idCatatan = %s AND idPenggunaPenerima = %s
                        LIMIT 1;
                        """,
                        (row["idCatatan"], idPengguna),
                    )
                    share = cursor.fetchone()
                    if not share:
                        return None
                    is_read_only = str(share.get("hakAkses") or "Read-Only").lower() != "read & edit"

                cursor.execute(
                    "SELECT idTag, namaTag, warnaLabel FROM Tag WHERE idCatatan = %s ORDER BY idTag ASC;",
                    (row["idCatatan"],),
                )
                tags = cursor.fetchall()

                cursor.execute(
                    "SELECT idMedia, NamaFile, TipeFile, PathLokasi, ukuranFile FROM LampiranMedia WHERE idCatatan = %s;",
                    (row["idCatatan"],),
                )
                media_list = cursor.fetchall()

            editor_cfg = EditorTeks(
                idEditor=row.get("idEditor") or "",
                idCatatan=row["idCatatan"],
                jenisFont=row.get("jenisFont") or "Inter",
                ukuranFont=int(row.get("ukuranFont") or 14),
            ).getPengaturanEditor()

            plain = strip_html(row.get("isiKonten") or "")
            words = len(plain.split()) if plain else 0
            chars = len(plain)
            read_mins = max(1, (words + 179) // 180)
            tag_strings = [t["namaTag"] if t["namaTag"].startswith("#") else f"#{t['namaTag']}" for t in tags]
            non_sys_tags = [t for t in tag_strings if t.lstrip("#").lower() not in ("bookmark", "pinned")]
            non_sys_tag_rows = [t for t in tags if str(t.get("namaTag") or "").lstrip("#").lower() not in ("bookmark", "pinned")]
            kategori_raw = non_sys_tags[0].lstrip("#") if non_sys_tags else "Catatan"

            return {
                "id": row["idCatatan"],
                "idCatatan": row["idCatatan"],
                "idNotebook": row["idNotebook"],
                "slug": row["idCatatan"],
                "folder_name": row.get("NamaNotebook") or "Workspace",
                "folder_slug": slugify_text(row.get("NamaNotebook") or "workspace"),
                "sub_section": "Catatan Dibagikan (Read-Only)" if is_read_only else (row.get("NamaNotebook") or "Catatan"),
                "kategori": kategori_raw.upper(),
                "kategori_raw": kategori_raw,
                "judul": row["judulCatatan"],
                "judulCatatan": row["judulCatatan"],
                "isiKonten": row.get("isiKonten") or "",
                "tags": non_sys_tags,
                "tag_rows": non_sys_tag_rows,
                "media": media_list,
                "editor": editor_cfg,
                "penulis": row.get("author_name") or "Pengguna FlowNote",
                "author_initials": compute_initials(row.get("author_name") or "FN"),
                "author_avatar_url": get_user_avatar_url(row["idPengguna"]),
                "terakhir_diedit": format_tanggal_id(row.get("tglDiubah"), with_time=True),
                "estimasi_baca": f"{read_mins} min baca",
                "status_versi": "Mode Baca (Shared)" if is_read_only else "Tersinkronisasi",
                "status_simpan": row.get("statusSimpan") or "Tersimpan",
                "total_kata": words,
                "total_karakter": chars,
                "is_owner": is_owner,
                "is_read_only": is_read_only,
            }
        except Exception as exc:
            print(f"[CatatanController.getCatatanDetail] Error: {exc}")
            return None
        finally:
            if conn:
                conn.close()

    # Mengambil seluruh catatan milik user berserta filter folder/tag dan daftar ringkasan folder
    def getAllCatatanByUser(
        self, idPengguna: str, query: str = "", tag_filter: str = "", folder_filter: str = ""
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
        """Mengambil seluruh catatan milik user berserta filter folder/tag dan daftar ringkasan folder."""
        conn = None
        notes: List[Dict[str, Any]] = []
        folders: List[Dict[str, Any]] = []
        all_tags_set = set()
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT n.idNotebook, n.NamaNotebook, COUNT(c.idCatatan) AS cnt
                    FROM Notebook n
                    LEFT JOIN Catatan c ON n.idNotebook = c.idNotebook
                    WHERE n.idPengguna = %s
                    GROUP BY n.idNotebook, n.NamaNotebook
                    ORDER BY n.NamaNotebook ASC;
                    """,
                    (idPengguna,),
                )
                for f in cursor.fetchall():
                    folders.append({
                        "idNotebook": f["idNotebook"],
                        "nama": f["NamaNotebook"],
                        "slug": slugify_text(f["NamaNotebook"]),
                        "count": int(f["cnt"] or 0),
                    })

                cursor.execute(
                    """
                    SELECT c.idCatatan, c.idNotebook, c.judulCatatan, c.isiKonten,
                           c.tglDibuat, c.tglDiubah, c.statusSimpan, n.NamaNotebook
                    FROM Catatan c
                    LEFT JOIN Notebook n ON c.idNotebook = n.idNotebook
                    WHERE c.idPengguna = %s
                    ORDER BY c.tglDiubah DESC;
                    """,
                    (idPengguna,),
                )
                rows = cursor.fetchall()

                for row in rows:
                    cursor.execute("SELECT namaTag FROM Tag WHERE idCatatan = %s ORDER BY idTag ASC;", (row["idCatatan"],))
                    raw_tags = [r["namaTag"] if r["namaTag"].startswith("#") else f"#{r['namaTag']}" for r in cursor.fetchall()]
                    is_bookmarked = any(t.lstrip("#").lower() == "bookmark" for t in raw_tags)
                    tag_list = [t for t in raw_tags if t.lstrip("#").lower() not in ("bookmark", "pinned")]
                    for tg in tag_list:
                        all_tags_set.add(tg)

                    nb_name = row.get("NamaNotebook") or "Umum"
                    nb_slug = slugify_text(nb_name)
                    plain = strip_html(row.get("isiKonten") or "")

                    if query:
                        q_low = query.lower()
                        in_title = q_low in row["judulCatatan"].lower()
                        in_body = q_low in plain.lower()
                        in_tags = any(q_low in t.lower() for t in tag_list)
                        if not (in_title or in_body or in_tags):
                            continue

                    if folder_filter and folder_filter != "semua":
                        if nb_slug != folder_filter.lower() and row["idNotebook"] != folder_filter:
                            continue

                    if tag_filter and tag_filter != "semua":
                        tf_low = tag_filter.lower().lstrip("#")
                        if not any(tf_low in t.lower() for t in tag_list):
                            continue

                    words = len(plain.split()) if plain else 0
                    updated_dt = row.get("tglDiubah") or row.get("tglDibuat")
                    updated_ts = updated_dt.strftime("%Y-%m-%dT%H:%M:%S") if updated_dt else ""
                    notes.append({
                        "id": row["idCatatan"],
                        "idCatatan": row["idCatatan"],
                        "slug": row["idCatatan"],
                        "folder": nb_name,
                        "folder_slug": nb_slug,
                        "is_bookmarked": is_bookmarked,
                        "is_pinned": False,
                        "is_starred": is_bookmarked,
                        "judul": row["judulCatatan"],
                        "cuplikan": (plain[:150] + "...") if len(plain) > 150 else (plain or "Belum ada konten."),
                        "tags": tag_list,
                        "tags_filter": ",".join(t.lower() for t in tag_list),
                        "updated_ts": updated_ts,
                        "waktu": format_relative_id(updated_dt),
                        "kata": f"{words} kata",
                        "char_count": len(plain),
                    })
            notes.sort(key=lambda item: 0 if item["is_bookmarked"] else 1)
            return notes, folders, sorted(all_tags_set)
        except Exception as exc:
            print(f"[CatatanController.getAllCatatanByUser] Error: {exc}")
            return [], [], []
        finally:
            if conn:
                conn.close()

    # Mengambil ringkasan catatan dalam sebuah notebook
    def getDaftarCatatanByNotebook(self, idNotebook: str, idPengguna: str = None) -> List[Dict[str, Any]]:
        """Mengambil ringkasan catatan dalam sebuah notebook."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                if idPengguna:
                    cursor.execute(
                        "SELECT idCatatan, judulCatatan, tglDiubah, statusSimpan FROM Catatan WHERE idNotebook = %s AND idPengguna = %s ORDER BY tglDiubah DESC;",
                        (idNotebook, idPengguna),
                    )
                else:
                    cursor.execute(
                        "SELECT idCatatan, judulCatatan, tglDiubah, statusSimpan FROM Catatan WHERE idNotebook = %s ORDER BY tglDiubah DESC;",
                        (idNotebook,),
                    )
                return cursor.fetchall()
        finally:
            if conn:
                conn.close()

    # Menyimpan metadata berkas media atau tautan media ke tabel LampiranMedia
    def unggahLampiran(
        self, idCatatan: str, idPengguna: str, berkasNama: str, tipe: str, ukuran: float, pathFile: str
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Menyimpan metadata berkas media atau tautan media ke tabel LampiranMedia."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idCatatan FROM Catatan WHERE idCatatan = %s AND idPengguna = %s LIMIT 1;",
                    (idCatatan, idPengguna),
                )
                if not cursor.fetchone():
                    return False, "Catatan tidak ditemukan atau bukan milik Anda.", None

                media_id = generate_id("MED", 8)
                cursor.execute(
                    """
                    INSERT INTO LampiranMedia (idMedia, idCatatan, NamaFile, TipeFile, PathLokasi, ukuranFile)
                    VALUES (%s, %s, %s, %s, %s, %s);
                    """,
                    (media_id, idCatatan, berkasNama[:150], tipe[:50], pathFile[:255], float(ukuran)),
                )
                return True, "Lampiran media berhasil disimpan.", {
                    "idMedia": media_id,
                    "NamaFile": berkasNama,
                    "TipeFile": tipe,
                    "PathLokasi": pathFile,
                    "ukuranFile": ukuran,
                }
        except Exception as exc:
            print(f"[CatatanController.unggahLampiran] Error: {exc}")
            return False, "Gagal menyimpan lampiran media ke database.", None
        finally:
            if conn:
                conn.close()

    # Toggle tag #Bookmark pada catatan milik idPengguna
    def toggleBookmark(self, idCatatan: str, idPengguna: str) -> Tuple[bool, bool, str]:
        """Toggle tag #Bookmark pada catatan milik idPengguna."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idCatatan FROM Catatan WHERE idCatatan = %s AND idPengguna = %s LIMIT 1;",
                    (idCatatan, idPengguna),
                )
                if not cursor.fetchone():
                    return False, False, "Catatan tidak ditemukan atau bukan milik Anda."

                cursor.execute(
                    "SELECT idTag FROM Tag WHERE idCatatan = %s AND LOWER(REPLACE(namaTag, '#', '')) = 'bookmark' LIMIT 1;",
                    (idCatatan,),
                )
                existing = cursor.fetchone()
                if existing:
                    cursor.execute("DELETE FROM Tag WHERE idTag = %s;", (existing["idTag"],))
                    return True, False, "Bookmark catatan dilepas."
                else:
                    cursor.execute(
                        "INSERT INTO Tag (idTag, idCatatan, namaTag, warnaLabel) VALUES (%s, %s, '#Bookmark', '#D98236');",
                        (generate_id("TAG", 8), idCatatan),
                    )
                    return True, True, "Catatan ditambahkan ke Bookmark."
        except Exception as exc:
            print(f"[CatatanController.toggleBookmark] Error: {exc}")
            return False, False, "Gagal memperbarui bookmark."
        finally:
            if conn:
                conn.close()

    # Memperbarui label kategori utama catatan pada tabel Tag MySQL
    def ubahKategoriCatatan(
        self, idCatatan: str, idPengguna: str, kategoriBaru: str
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """Memperbarui label kategori utama catatan pada tabel Tag MySQL."""
        kat_clean = str(kategoriBaru or "").strip().lstrip("#")[:40]
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT idPengguna FROM Catatan WHERE idCatatan = %s LIMIT 1;",
                    (idCatatan,),
                )
                note_row = cursor.fetchone()
                if not note_row:
                    return False, "Catatan tidak ditemukan.", {}
                if note_row["idPengguna"] != idPengguna:
                    return False, "Anda tidak memiliki izin mengubah kategori catatan ini.", {}

                cursor.execute(
                    """
                    SELECT idTag, namaTag FROM Tag
                    WHERE idCatatan = %s
                      AND LOWER(REPLACE(namaTag, '#', '')) NOT IN ('bookmark', 'pinned')
                    ORDER BY idTag ASC
                    LIMIT 1;
                    """,
                    (idCatatan,),
                )
                primary_tag = cursor.fetchone()

                if not kat_clean or kat_clean.lower() in ("catatan", "umum", "default", "standar"):
                    if primary_tag:
                        cursor.execute("DELETE FROM Tag WHERE idTag = %s;", (primary_tag["idTag"],))
                    final_raw = "Catatan"
                else:
                    formatted_tag = f"#{kat_clean}"
                    if primary_tag:
                        cursor.execute(
                            "UPDATE Tag SET namaTag = %s WHERE idTag = %s;",
                            (formatted_tag, primary_tag["idTag"]),
                        )
                    else:
                        cursor.execute(
                            "INSERT INTO Tag (idTag, idCatatan, namaTag, warnaLabel) VALUES (%s, %s, %s, '#7B3F4B');",
                            (generate_id("TAG", 8), idCatatan, formatted_tag),
                        )
                    final_raw = kat_clean

                cursor.execute("UPDATE Catatan SET tglDiubah = NOW() WHERE idCatatan = %s;", (idCatatan,))
            return True, f"Kategori catatan diperbarui menjadi '{final_raw}'.", {
                "kategori": final_raw.upper(),
                "kategori_raw": final_raw,
                "kategori_key": final_raw.lower(),
            }
        except Exception as exc:
            print(f"[CatatanController.ubahKategoriCatatan] Error: {exc}")
            return False, "Gagal memperbarui kategori catatan.", {}
        finally:
            if conn:
                conn.close()


catatan_controller = CatatanController()


# Memastikan seluruh rute modul Catatan terproteksi sesi pengguna
@catatan_bp.before_request
def require_login():
    """Memastikan seluruh rute modul Catatan terproteksi sesi pengguna."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# [GET /notes] Menampilkan halaman Semua Catatan milik user login (UC-04)
@catatan_bp.route("/notes", methods=["GET"])
def all_notes():
    """Menampilkan halaman Semua Catatan milik user login (UC-04)."""
    user_id = get_current_user_id()
    q = request.args.get("q", "").strip()
    tag = request.args.get("tag", "").strip()
    folder = request.args.get("folder", "").strip()
    notes, folders, available_tags = catatan_controller.getAllCatatanByUser(user_id, q, tag, folder)
    return render_template(
        "notes/all_notes.html",
        notes=notes,
        folders=folders,
        available_tags=available_tags,
        total_notes=len(notes),
        search_query=q,
    )


# [GET /notes/export-summary] Mengunduh ringkasan seluruh catatan user dalam format PDF (atau JSON bila ?format=json)
@catatan_bp.route("/notes/export-summary", methods=["GET"])
def export_notes_summary():
    """Mengunduh ringkasan seluruh catatan user dalam format PDF (atau JSON bila ?format=json)."""
    user = get_current_user() or {}
    user_id = get_current_user_id()
    notes, _, _ = catatan_controller.getAllCatatanByUser(user_id)
    fmt = request.args.get("format", "pdf").strip().lower()
    if fmt == "json":
        payload = json.dumps({"total": len(notes), "notes": notes}, indent=2, ensure_ascii=False)
        return Response(
            payload,
            mimetype="application/json",
            headers={"Content-Disposition": 'attachment; filename="flownote-notes-summary.json"'},
        )
    pdf_bytes = generate_notes_summary_pdf(notes, user_name=user.get("namaLengkap") or "Pengguna FlowNote")
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="flownote-ringkasan-catatan.pdf"'},
    )


# [GET /notes/<slug>] Menampilkan halaman Text Editor Catatan dari MySQL (UC-02 & UC-13 read-only)
@catatan_bp.route("/notes/<slug>", methods=["GET"])
def editor(slug: str):
    """Menampilkan halaman Text Editor Catatan dari MySQL (UC-02 & UC-13 read-only)."""
    user_id = get_current_user_id()
    note_data = catatan_controller.getCatatanDetail(slug, user_id)
    if not note_data:
        notes, folders, available_tags = catatan_controller.getAllCatatanByUser(user_id)
        return (
            render_template(
                "notes/all_notes.html",
                notes=notes,
                folders=folders,
                available_tags=available_tags,
                total_notes=len(notes),
                error_msg="Catatan tidak ditemukan atau Anda tidak memiliki akses ke catatan tersebut.",
            ),
            404,
        )
    return render_template("notes/editor.html", note=note_data)


# [GET /notes/<idCatatan>/export-pdf] Mengekspor lembar catatan ke berkas PDF A4 valid
@catatan_bp.route("/notes/<idCatatan>/export-pdf", methods=["GET"])
def export_note_pdf(idCatatan: str):
    """Mengekspor lembar catatan ke berkas PDF A4 valid."""
    user_id = get_current_user_id()
    note_data = catatan_controller.getCatatanDetail(idCatatan, user_id)
    if not note_data:
        return api_response(False, "Catatan tidak ditemukan atau akses ditolak.", status_code=404)
    pdf_bytes = generate_note_pdf(note_data)
    safe_name = slugify_text(note_data.get("judulCatatan") or "catatan")
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}.pdf"'},
    )


# [GET /api/notes] JSON daftar catatan milik user login
@catatan_bp.route("/api/notes", methods=["GET"])
def api_list_notes():
    """JSON daftar catatan milik user login."""
    user_id = get_current_user_id()
    q = request.args.get("q", "").strip()
    tag = request.args.get("tag", "").strip()
    folder = request.args.get("folder", "").strip()
    notes, folders, _ = catatan_controller.getAllCatatanByUser(user_id, q, tag, folder)
    return api_response(True, "Catatan berhasil diambil.", {"notes": notes, "folders": folders, "total": len(notes)})


# [POST /api/notes] Membuat catatan baru pada notebook & template yang dimiliki user
@catatan_bp.route("/api/notes", methods=["POST"])
def api_create_note():
    """Membuat catatan baru pada notebook & template yang dimiliki user."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    id_notebook = payload.get("idNotebook") or payload.get("folder") or ""
    judul = payload.get("judulCatatan") or payload.get("judul") or ""
    isi = payload.get("isiKonten") or payload.get("isi") or ""
    template_id = payload.get("templateId") or "blank"
    kategori = payload.get("kategori") or payload.get("category") or ""

    created, msg = catatan_controller.buatCatatan(id_notebook, user_id, judul, isi, template_id, kategori=kategori)
    if not created:
        status = 403 if "lisensi" in msg.lower() else 400
        return api_response(False, msg, status_code=status)
    return api_response(True, msg, {"note": created}, status_code=201)


# [PUT/PATCH /api/notes/<idCatatan>] Menyimpan pembaruan isi & judul catatan (manual / auto-save)
@catatan_bp.route("/api/notes/<idCatatan>", methods=["PUT", "PATCH"])
def api_save_note(idCatatan: str):
    """Menyimpan pembaruan isi & judul catatan (manual / auto-save)."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    judul = payload.get("judulCatatan") or payload.get("judul") or ""
    isi = payload.get("isiKonten") if "isiKonten" in payload else (payload.get("isi") or "")
    jenis_font = payload.get("jenisFont")
    ukuran_font = payload.get("ukuranFont")

    ok, msg, code = catatan_controller.simpanCatatan(idCatatan, user_id, judul, isi, jenis_font, ukuran_font)
    return api_response(ok, msg, status_code=code)


# [DELETE /api/notes/<idCatatan>] Menghapus catatan milik user login
@catatan_bp.route("/api/notes/<idCatatan>", methods=["DELETE"])
def api_delete_note(idCatatan: str):
    """Menghapus catatan milik user login."""
    user_id = get_current_user_id()
    ok, msg, code = catatan_controller.hapusCatatan(idCatatan, user_id)
    return api_response(ok, msg, status_code=code)


# [POST/PUT /api/notes/<idCatatan>/move] Memindahkan catatan ke notebook lain milik user
@catatan_bp.route("/api/notes/<idCatatan>/move", methods=["POST", "PUT"])
def api_move_note(idCatatan: str):
    """Memindahkan catatan ke notebook lain milik user."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    nb_id = payload.get("idNotebook") or ""
    ok, msg = catatan_controller.pindahNotebook(idCatatan, user_id, nb_id)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg)


# [POST /api/notes/<idCatatan>/bookmark] Toggle bookmark pada catatan milik user
@catatan_bp.route("/api/notes/<idCatatan>/bookmark", methods=["POST"])
def api_toggle_bookmark(idCatatan: str):
    """Toggle bookmark pada catatan milik user."""
    user_id = get_current_user_id()
    ok, state, msg = catatan_controller.toggleBookmark(idCatatan, user_id)
    if not ok:
        return api_response(False, msg, status_code=404)
    return api_response(True, msg, {"bookmarked": state})


# [POST/PUT /api/notes/<idCatatan>/category] Memperbarui kategori / label utama catatan milik user
@catatan_bp.route("/api/notes/<idCatatan>/category", methods=["POST", "PUT"])
def api_update_note_category(idCatatan: str):
    """Memperbarui kategori / label utama catatan milik user."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    kategori = payload.get("kategori") or payload.get("category") or "Catatan"
    ok, msg, data = catatan_controller.ubahKategoriCatatan(idCatatan, user_id, kategori)
    if not ok:
        status = 403 if "izin" in msg.lower() else 404
        return api_response(False, msg, status_code=status)
    return api_response(True, msg, data)


# [POST /api/notes/<idCatatan>/media] Mengunggah berkas gambar/video lokal atau menyimpan URL media tervalidasi ke LampiranMedia
@catatan_bp.route("/api/notes/<idCatatan>/media", methods=["POST"])
def api_upload_media(idCatatan: str):
    """Mengunggah berkas gambar/video lokal atau menyimpan URL media tervalidasi ke LampiranMedia."""
    user_id = get_current_user_id()

    if "file" in request.files and request.files["file"].filename:
        f = request.files["file"]
        fname = secure_filename(f.filename)
        _, ext = os.path.splitext(fname.lower())
        if ext in ALLOWED_IMAGE_EXT:
            media_type = "image"
        elif ext in ALLOWED_VIDEO_EXT:
            media_type = "video"
        else:
            return api_response(
                False,
                "Format file tidak didukung. Gunakan .jpg, .png, .webp, .mp4, atau .webm.",
                status_code=400,
            )

        upload_dir = os.path.join(current_app.root_path, "..", "static", "uploads", user_id)
        os.makedirs(upload_dir, exist_ok=True)
        unique_name = f"{generate_id('F', 6)}_{fname}"
        dest_path = os.path.join(upload_dir, unique_name)
        f.save(dest_path)
        size_kb = round(os.path.getsize(dest_path) / 1024.0, 2)
        if size_kb > 10240:
            os.remove(dest_path)
            return api_response(False, "Ukuran berkas melebihi batas maksimal 10 MB.", status_code=400)

        rel_url = f"/static/uploads/{user_id}/{unique_name}"
        ok, msg, media_obj = catatan_controller.unggahLampiran(idCatatan, user_id, fname, media_type, size_kb, rel_url)
        if not ok:
            if os.path.exists(dest_path):
                os.remove(dest_path)
            status = 403 if "bukan milik" in msg.lower() else 400
            return api_response(False, msg, status_code=status)
        return api_response(True, msg, {"media": media_obj}, status_code=201)

    # Fallback JSON URL mode
    payload = request.get_json(silent=True) or {}
    media_url = str(payload.get("url") or "").strip()
    media_type = str(payload.get("type") or "image").strip().lower()
    low = media_url.lower()
    if media_type == "image":
        valid = any(low.endswith(ext) for ext in ALLOWED_IMAGE_EXT) or low.startswith("http")
    else:
        valid = any(low.endswith(ext) for ext in ALLOWED_VIDEO_EXT) or "youtube.com" in low or "youtu.be" in low

    if not media_url or not valid:
        return api_response(
            False,
            "Format tautan media tidak valid. Gunakan .jpg, .png, .mp4, atau tautan YouTube.",
            status_code=400,
        )

    ok, msg, media_obj = catatan_controller.unggahLampiran(
        idCatatan, user_id, os.path.basename(media_url.split("?")[0]) or "media-link", media_type, 0.0, media_url
    )
    if not ok:
        status = 403 if "bukan milik" in msg.lower() else 400
        return api_response(False, msg, status_code=status)
    return api_response(True, msg, {"media": media_obj}, status_code=201)
