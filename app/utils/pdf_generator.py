# ==============================================================================
# FlowNote v2.0 - Pure-Python PDF E-Receipt Generator
# Menghasilkan file PDF v1.4 standar (RFC / ISO-32000) tanpa dependensi eksternal
# ==============================================================================

from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List

WIB_TZ = timezone(timedelta(hours=7))


# Mengembalikan waktu saat ini dalam zona waktu WIB (+07:00) untuk stempel dokumen PDF
def _now_wib() -> datetime:
    """Mengembalikan waktu WIB (+07:00) agar timestamp dokumen PDF selalu akurat di cloud maupun lokal."""
    return datetime.now(WIB_TZ).replace(tzinfo=None)


# Escape karakter khusus PDF string literal (\, (, )) dan normalisasi ASCII
def _pdf_escape(text: str) -> str:
    """Escape karakter khusus PDF string literal (\\, (, )) dan normalisasi ASCII."""
    safe = str(text or "").encode("latin-1", "replace").decode("latin-1")
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


# Memformat angka nominal biaya menjadi teks Rupiah untuk ditampilkan pada dokumen PDF
def _format_rp(amount: float) -> str:
    try:
        val = int(round(float(amount or 0)))
    except (TypeError, ValueError):
        val = 0
    return f"Rp {val:,}".replace(",", ".")


# Membuat dokumen PDF E-Receipt resmi FlowNote Digital Store
def generate_receipt_pdf(receipt_data: Dict[str, Any]) -> bytes:
    """
    Membuat dokumen PDF E-Receipt resmi FlowNote Digital Store.
    receipt_data diharapkan berisi:
      - idTransaksi, tglTransaksi, metodePembayaran, statusPembayaran
      - namaLengkap, email, items (list of {namaProduk, harga})
      - subtotalHarga, diskonPersen, nominalDiskon, totalBiaya, kodeVoucher
    """
    trx_id = receipt_data.get("idTransaksi", "-")
    tgl = receipt_data.get("tglTransaksi", "")
    if isinstance(tgl, datetime):
        tgl_str = tgl.strftime("%d %b %Y %H:%M WIB")
    else:
        tgl_str = str(tgl) or _now_wib().strftime("%d %b %Y %H:%M WIB")

    customer_name = receipt_data.get("namaLengkap", "Mahasiswa Telkom")
    customer_email = receipt_data.get("email", "-")
    metode = receipt_data.get("metodePembayaran", "-")
    status = receipt_data.get("statusPembayaran", "Lunas")
    items: List[Dict[str, Any]] = receipt_data.get("items") or []
    subtotal = float(receipt_data.get("subtotalHarga", 0) or 0)
    diskon_nom = float(receipt_data.get("nominalDiskon", 0) or 0)
    total = float(receipt_data.get("totalBiaya", 0) or 0)
    kode_voucher = receipt_data.get("kodeVoucher") or "-"

    # Bangun stream konten halaman A4 (595 x 842 pt)
    ops: List[str] = []

    # Header bar maroon FlowNote (#7B3F4B -> RGB 0.482 0.247 0.294)
    ops.append("0.482 0.247 0.294 rg")
    ops.append("40 730 515 72 re f")

    # Teks Header putih
    ops.append("1 1 1 rg")
    ops.append("BT /F2 20 Tf 58 773 Td (FLOWNOTE DIGITAL STORE) Tj ET")
    ops.append("BT /F1 10 Tf 58 752 Td (E-Receipt Resmi Transaksi Digital Akademik • Telkom University) Tj ET")

    # Badge Status kanan atas
    ops.append("BT /F2 11 Tf 430 765 Td (STATUS: " + _pdf_escape(status.upper()) + ") Tj ET")

    # Reset ke warna teks gelap
    ops.append("0.12 0.12 0.14 rg")

    # Metadata Transaksi Box
    ops.append("0.97 0.96 0.96 rg 40 620 515 95 re f")
    ops.append("0.85 0.80 0.81 RG 0.8 w 40 620 515 95 re S")

    ops.append("0.12 0.12 0.14 rg")
    ops.append("BT /F2 10 Tf 55 693 Td (ID Transaksi      :) Tj ET")
    ops.append(f"BT /F1 10 Tf 170 693 Td ({_pdf_escape(trx_id)}) Tj ET")

    ops.append("BT /F2 10 Tf 55 675 Td (Tanggal Bayar     :) Tj ET")
    ops.append(f"BT /F1 10 Tf 170 675 Td ({_pdf_escape(tgl_str)}) Tj ET")

    ops.append("BT /F2 10 Tf 55 657 Td (Pembeli           :) Tj ET")
    ops.append(f"BT /F1 10 Tf 170 657 Td ({_pdf_escape(customer_name)} <{_pdf_escape(customer_email)}>) Tj ET")

    ops.append("BT /F2 10 Tf 55 639 Td (Metode Pembayaran :) Tj ET")
    ops.append(f"BT /F1 10 Tf 170 639 Td ({_pdf_escape(metode)}) Tj ET")

    # Tabel Item Header
    y = 592
    ops.append("0.92 0.90 0.91 rg 40 584 515 24 re f")
    ops.append("0.12 0.12 0.14 rg")
    ops.append(f"BT /F2 10 Tf 55 {y} Td (No) Tj ET")
    ops.append(f"BT /F2 10 Tf 90 {y} Td (Nama Produk / Template Digital) Tj ET")
    ops.append(f"BT /F2 10 Tf 450 {y} Td (Harga) Tj ET")

    y -= 26
    if not items:
        ops.append(f"BT /F1 10 Tf 90 {y} Td (Item Paket Digital FlowNote) Tj ET")
        ops.append(f"BT /F1 10 Tf 450 {y} Td ({_pdf_escape(_format_rp(total))}) Tj ET")
        y -= 22
    else:
        for idx, item in enumerate(items[:14], start=1):
            nama = str(item.get("namaProduk", "Produk FlowNote"))[:54]
            harga = _format_rp(item.get("harga", 0))
            ops.append(f"BT /F1 10 Tf 55 {y} Td ({idx}.) Tj ET")
            ops.append(f"BT /F1 10 Tf 90 {y} Td ({_pdf_escape(nama)}) Tj ET")
            ops.append(f"BT /F1 10 Tf 450 {y} Td ({_pdf_escape(harga)}) Tj ET")
            ops.append(f"0.90 0.90 0.92 RG 0.5 w 40 {y - 7} m 555 {y - 7} l S")
            y -= 24

    # Ringkasan Total
    y -= 14
    ops.append(f"0.45 0.45 0.48 RG 0.8 w 310 {y + 18} m 555 {y + 18} l S")
    ops.append(f"BT /F1 10 Tf 320 {y} Td (Subtotal) Tj ET")
    ops.append(f"BT /F1 10 Tf 450 {y} Td ({_pdf_escape(_format_rp(subtotal))}) Tj ET")

    y -= 20
    voucher_label = f"Diskon ({kode_voucher})" if kode_voucher != "-" else "Diskon Voucher"
    ops.append(f"BT /F1 10 Tf 320 {y} Td ({_pdf_escape(voucher_label[:24])}) Tj ET")
    ops.append(f"BT /F1 10 Tf 450 {y} Td (-{_pdf_escape(_format_rp(diskon_nom))}) Tj ET")

    y -= 28
    ops.append(f"0.97 0.94 0.95 rg 310 {y - 8} 245 26 re f")
    ops.append("0.482 0.247 0.294 rg")
    ops.append(f"BT /F2 12 Tf 320 {y} Td (TOTAL DIBAYAR) Tj ET")
    ops.append(f"BT /F2 12 Tf 450 {y} Td ({_pdf_escape(_format_rp(total))}) Tj ET")

    # Footer
    ops.append("0.45 0.45 0.48 rg")
    ops.append("BT /F1 9 Tf 40 70 Td (Terima kasih telah menggunakan FlowNote v2.0. Dokumen ini dibuat otomatis secara sah oleh sistem.) Tj ET")
    ops.append("BT /F1 9 Tf 40 55 Td (Hak Akses Template & Fitur Premium langsung aktif di akun FlowNote Anda.) Tj ET")

    stream_bytes = "\n".join(ops).encode("latin-1", "replace")

    # Susun objek PDF dengan offset XREF akurat
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
        (
            f"6 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)


# Menghasilkan file PDF A4 sederhana dari konten catatan akademik FlowNote v2.0
def generate_note_pdf(note_data: Dict[str, Any]) -> bytes:
    """
    Menghasilkan file PDF A4 sederhana dari konten catatan akademik FlowNote v2.0.
    """
    import textwrap
    import re

    judul = str(note_data.get("judulCatatan") or note_data.get("judul") or "Catatan FlowNote")
    notebook = str(note_data.get("NamaNotebook") or note_data.get("folder_name") or "Workspace")
    penulis = str(note_data.get("penulis") or "Mahasiswa FlowNote")
    tgl = str(note_data.get("terakhir_diedit") or "")
    raw_html = str(note_data.get("isiKonten") or "")
    plain_text = re.sub(r"<br\s*/?>", "\n", raw_html, flags=re.IGNORECASE)
    plain_text = re.sub(r"</(p|div|li|h[1-6]|tr)>", "\n", plain_text, flags=re.IGNORECASE)
    plain_text = re.sub(r"<[^>]+>", "", plain_text)
    plain_text = re.sub(r"\n{3,}", "\n\n", plain_text).strip() or "(Catatan kosong)"

    wrapped_lines: List[str] = []
    for paragraph in plain_text.splitlines():
        p = paragraph.strip()
        if not p:
            wrapped_lines.append("")
            continue
        wrapped_lines.extend(textwrap.wrap(p, width=82) or [""])

    ops: List[str] = [
        "0.482 0.247 0.294 rg",
        "40 765 515 44 re f",
        "1 1 1 rg",
        f"BT /F2 14 Tf 52 786 Td ({_pdf_escape(judul[:60])}) Tj ET",
        f"BT /F1 9 Tf 52 772 Td (Notebook: {_pdf_escape(notebook)} | Penulis: {_pdf_escape(penulis)} | {_pdf_escape(tgl)}) Tj ET",
        "0.12 0.12 0.14 rg",
    ]

    y = 735
    for line in wrapped_lines[:44]:
        if line:
            ops.append(f"BT /F1 10 Tf 48 {y} Td ({_pdf_escape(line)}) Tj ET")
        y -= 15
        if y < 60:
            break

    ops.append("0.50 0.50 0.52 rg")
    ops.append("BT /F1 8 Tf 48 36 Td (Diekspor dari FlowNote v2.0 Digital Notebook) Tj ET")

    stream_bytes = "\n".join(ops).encode("latin-1", "replace")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
        (
            f"6 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)


# Menghasilkan berkas PDF A4 ringkasan daftar catatan pengguna (FR-002 / Ekspor Ringkasan)
def generate_notes_summary_pdf(notes: List[Dict[str, Any]], user_name: str = "Pengguna FlowNote") -> bytes:
    """
    Menghasilkan berkas PDF A4 ringkasan daftar catatan pengguna (FR-002 / Ekspor Ringkasan).
    Mendukung penulisan multi-halaman agar semua catatan tersimpan rapi.
    """
    import textwrap

    generated_at = _now_wib().strftime("%d %b %Y %H:%M WIB")
    header_title = "RINGKASAN CATATAN AKADEMIK - FLOWNOTE v2.0"
    header_sub = f"Pemilik: {_pdf_escape(user_name)} | Total: {len(notes)} Catatan | Diekspor: {generated_at}"

    pages_ops: List[List[str]] = []

    # Menyiapkan kanvas halaman PDF baru beserta header/footer standar FlowNote
    def _new_page(is_first: bool) -> List[str]:
        ops_p: List[str] = []
        if is_first:
            ops_p.extend([
                "0.482 0.247 0.294 rg",
                "40 756 515 52 re f",
                "1 1 1 rg",
                f"BT /F2 14 Tf 54 786 Td ({_pdf_escape(header_title)}) Tj ET",
                f"BT /F1 9 Tf 54 768 Td ({_pdf_escape(header_sub)}) Tj ET",
                "0.12 0.12 0.14 rg",
            ])
        else:
            ops_p.extend([
                "0.95 0.93 0.91 rg",
                "40 784 515 24 re f",
                "0.482 0.247 0.294 rg",
                f"BT /F2 10 Tf 50 792 Td ({_pdf_escape(header_title)} (Lanjutan)) Tj ET",
                "0.12 0.12 0.14 rg",
            ])
        return ops_p

    cur_ops = _new_page(True)
    y = 730

    if not notes:
        cur_ops.append("BT /F1 11 Tf 48 725 Td (Belum ada catatan tersimpan di akun Anda.) Tj ET")
    else:
        for idx, n in enumerate(notes, start=1):
            if y < 120:
                pages_ops.append(cur_ops)
                cur_ops = _new_page(False)
                y = 755

            judul = str(n.get("judul") or n.get("judulCatatan") or "Tanpa Judul")
            folder = str(n.get("folder") or "Notebook")
            waktu = str(n.get("waktu") or "-")
            kata = str(n.get("kata") or "0 kata")
            tags = " ".join(str(t) for t in (n.get("tags") or []))
            excerpt = str(n.get("cuplikan") or "").strip() or "(Belum ada konten.)"

            cur_ops.append("0.482 0.247 0.294 rg")
            cur_ops.append(f"BT /F2 11 Tf 48 {y} Td ({idx}. {_pdf_escape(judul[:72])}) Tj ET")
            y -= 14

            meta_line = f"Notebook: {folder} | Diubah: {waktu} | {kata}"
            if tags:
                meta_line += f" | Tag: {tags}"
            cur_ops.append("0.45 0.38 0.40 rg")
            cur_ops.append(f"BT /F1 8.5 Tf 58 {y} Td ({_pdf_escape(meta_line[:95])}) Tj ET")
            y -= 13

            cur_ops.append("0.15 0.14 0.16 rg")
            for wline in textwrap.wrap(excerpt, width=82)[:3]:
                if y < 65:
                    pages_ops.append(cur_ops)
                    cur_ops = _new_page(False)
                    y = 755
                cur_ops.append(f"BT /F1 9.5 Tf 58 {y} Td ({_pdf_escape(wline)}) Tj ET")
                y -= 13

            cur_ops.append("0.88 0.84 0.81 RG 0.6 w 48 " + str(y + 4) + " m 547 " + str(y + 4) + " l S")
            y -= 12

    pages_ops.append(cur_ops)

    # Assemble multi-page ISO-32000 PDF cleanly
    total_pages = len(pages_ops)
    for pi, ops_p in enumerate(pages_ops, start=1):
        ops_p.append("0.50 0.50 0.52 rg")
        ops_p.append(f"BT /F1 8 Tf 48 34 Td (FlowNote v2.0 Digital Workspace - Halaman {pi} dari {total_pages}) Tj ET")

    objects: List[bytes] = []
    # Obj 1 = Catalog, Obj 2 = Pages, Obj 3 = Font F1, Obj 4 = Font F2
    page_obj_ids = [5 + i * 2 for i in range(total_pages)]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {total_pages} >>\nendobj\n".encode("ascii"))
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    objects.append(b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")

    for i, ops_p in enumerate(pages_ops):
        p_id = 5 + i * 2
        c_id = p_id + 1
        stream_bytes = "\n".join(ops_p).encode("latin-1", "replace")
        objects.append(
            f"{p_id} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {c_id} 0 R >>\nendobj\n".encode("ascii")
        )
        objects.append(
            f"{c_id} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)


# Menghasilkan Laporan Katalog Digital Store & Statistik PoS resmi (PDF A4) untuk Panel Administrator FlowNote v2.0 (UC-15)
def generate_admin_store_report_pdf(
    products: List[Dict[str, Any]],
    stats: Dict[str, Any],
) -> bytes:
    """
    Menghasilkan Laporan Katalog Digital Store & Statistik PoS resmi (PDF A4)
    untuk Panel Administrator FlowNote v2.0 (UC-15).
    """
    generated_at = _now_wib().strftime("%d %b %Y %H:%M WIB")
    active_cnt = sum(1 for p in products if str(p.get("status", "")).lower() == "aktif")
    draft_cnt = len(products) - active_cnt

    total_users = int(stats.get("total_users") or 0)
    total_notes = int(stats.get("total_notes") or 0)
    total_trx = int(stats.get("total_transactions") or 0)
    total_rev = float(stats.get("total_revenue") or 0.0)

    pages_ops: List[List[str]] = []

    # Menyiapkan kanvas halaman PDF baru beserta header/footer standar FlowNote
    def _new_page(is_first: bool) -> List[str]:
        ops_p: List[str] = []
        if is_first:
            ops_p.extend([
                "0.482 0.247 0.294 rg",
                "40 742 515 62 re f",
                "1 1 1 rg",
                "BT /F2 15 Tf 54 780 Td (LAPORAN KATALOG DIGITAL STORE & TRANSAKSI PoS) Tj ET",
                f"BT /F1 9.5 Tf 54 760 Td (FlowNote v2.0 Admin Panel  |  Dicetak: {_pdf_escape(generated_at)}) Tj ET",
                "0.12 0.12 0.14 rg",
                # Kotak Ringkasan Statistik Sistem (4 Metrik)
                "0.97 0.96 0.94 rg 40 662 515 66 re f",
                "0.86 0.81 0.77 RG 0.8 w 40 662 515 66 re S",
                "0.482 0.247 0.294 rg",
                "BT /F2 9.5 Tf 54 712 Td (RINGKASAN OPERASIONAL SISTEM & DIGITAL STORE) Tj ET",
                "0.18 0.16 0.17 rg",
                f"BT /F1 9.5 Tf 54 693 Td (Total Pengguna : {total_users} Akun        |  Total Catatan : {total_notes} Dokumen) Tj ET",
                f"BT /F1 9.5 Tf 54 676 Td (Transaksi Lunas: {total_trx} Transaksi   |  Total Pendapatan : {_pdf_escape(_format_rp(total_rev))}) Tj ET",
                # Ringkasan Katalog
                "0.45 0.38 0.40 rg",
                f"BT /F2 9 Tf 40 644 Td (Total Produk Katalog: {len(products)}  |  Aktif / Terpublikasi: {active_cnt}  |  Draft / Kurasi: {draft_cnt}) Tj ET",
            ])
        else:
            ops_p.extend([
                "0.95 0.93 0.91 rg",
                "40 784 515 24 re f",
                "0.482 0.247 0.294 rg",
                "BT /F2 10 Tf 50 792 Td (LAPORAN KATALOG DIGITAL STORE - FLOWNOTE v2.0 (Lanjutan)) Tj ET",
                "0.12 0.12 0.14 rg",
            ])
        return ops_p

    # Menggambar baris header tabel berlatar warna burgundy pada laporan katalog PDF Admin
    def _draw_table_header(ops_p: List[str], y_pos: int) -> None:
        ops_p.append(f"0.482 0.247 0.294 rg 40 {y_pos - 6} 515 22 re f")
        ops_p.append("1 1 1 rg")
        ops_p.append(f"BT /F2 9 Tf 48 {y_pos + 2} Td (ID) Tj ET")
        ops_p.append(f"BT /F2 9 Tf 105 {y_pos + 2} Td (Nama Produk / Template) Tj ET")
        ops_p.append(f"BT /F2 9 Tf 308 {y_pos + 2} Td (Kategori) Tj ET")
        ops_p.append(f"BT /F2 9 Tf 402 {y_pos + 2} Td (Harga) Tj ET")
        ops_p.append(f"BT /F2 9 Tf 488 {y_pos + 2} Td (Status) Tj ET")
        ops_p.append("0.12 0.12 0.14 rg")

    cur_ops = _new_page(True)
    y = 616
    _draw_table_header(cur_ops, y)
    y -= 24

    if not products:
        cur_ops.append(f"BT /F1 10 Tf 48 {y} Td (Belum ada produk terdaftar di katalog Digital Store.) Tj ET")
    else:
        for idx, p in enumerate(products):
            if y < 90:
                pages_ops.append(cur_ops)
                cur_ops = _new_page(False)
                y = 758
                _draw_table_header(cur_ops, y)
                y -= 24

            if idx % 2 == 1:
                cur_ops.append(f"0.98 0.97 0.96 rg 40 {y - 14} 515 28 re f")

            pid = str(p.get("id") or p.get("idProduk") or "-")[:10]
            nama = str(p.get("name") or p.get("namaProduk") or "-")[:34]
            fname = str(p.get("fileName") or "-")[:34]
            cat = str(p.get("category") or "Template")[:16]
            harga = _format_rp(p.get("price") or 0)
            status = str(p.get("status") or "Aktif")[:10]

            cur_ops.append("0.15 0.14 0.16 rg")
            cur_ops.append(f"BT /F2 8.5 Tf 48 {y} Td ({_pdf_escape(pid)}) Tj ET")
            cur_ops.append(f"BT /F2 8.8 Tf 105 {y} Td ({_pdf_escape(nama)}) Tj ET")
            cur_ops.append(f"BT /F1 8.5 Tf 308 {y} Td ({_pdf_escape(cat)}) Tj ET")
            cur_ops.append(f"BT /F1 8.5 Tf 402 {y} Td ({_pdf_escape(harga)}) Tj ET")
            if status.lower() == "aktif":
                cur_ops.append("0.18 0.49 0.20 rg")
            else:
                cur_ops.append("0.62 0.38 0.12 rg")
            cur_ops.append(f"BT /F2 8.5 Tf 488 {y} Td ({_pdf_escape(status)}) Tj ET")

            cur_ops.append("0.48 0.43 0.44 rg")
            cur_ops.append(f"BT /F1 7.5 Tf 105 {y - 10} Td (Berkas: {_pdf_escape(fname)}) Tj ET")
            cur_ops.append(f"0.89 0.85 0.82 RG 0.5 w 40 {y - 15} m 555 {y - 15} l S")
            y -= 30

    pages_ops.append(cur_ops)

    total_pages = len(pages_ops)
    for pi, ops_p in enumerate(pages_ops, start=1):
        ops_p.append("0.48 0.45 0.47 rg")
        ops_p.append(
            f"BT /F1 8 Tf 40 36 Td (Dokumen Laporan Resmi Administrator FlowNote v2.0  |  Halaman {pi} dari {total_pages}) Tj ET"
        )

    objects: List[bytes] = []
    page_obj_ids = [5 + i * 2 for i in range(total_pages)]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {total_pages} >>\nendobj\n".encode("ascii"))
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    objects.append(b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")

    for i, ops_p in enumerate(pages_ops):
        p_id = 5 + i * 2
        c_id = p_id + 1
        stream_bytes = "\n".join(ops_p).encode("latin-1", "replace")
        objects.append(
            f"{p_id} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {c_id} 0 R >>\nendobj\n".encode("ascii")
        )
        objects.append(
            f"{c_id} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)
