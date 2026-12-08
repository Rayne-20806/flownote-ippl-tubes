# ==============================================================================
# FlowNote v2.0 - Pure-Python PDF E-Receipt Generator
# Menghasilkan file PDF v1.4 standar (RFC / ISO-32000) tanpa dependensi eksternal
# ==============================================================================

from datetime import datetime
from typing import Dict, Any, List


def _pdf_escape(text: str) -> str:
    """Escape karakter khusus PDF string literal (\\, (, )) dan normalisasi ASCII."""
    safe = str(text or "").encode("latin-1", "replace").decode("latin-1")
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _format_rp(amount: float) -> str:
    try:
        val = int(round(float(amount or 0)))
    except (TypeError, ValueError):
        val = 0
    return f"Rp {val:,}".replace(",", ".")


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
        tgl_str = str(tgl) or datetime.now().strftime("%d %b %Y %H:%M WIB")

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
