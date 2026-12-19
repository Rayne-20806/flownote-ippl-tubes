# ==============================================================================
# FlowNote v2.0 - Transaction & PoS Controller (UC-10 & UC-11)
# Manajemen Keranjang, Validasi Voucher, Checkout Atomik MySQL,
# Pembukaan Akses Digital Store/Premium, PDF Invoice, & Email E-Receipt
# ==============================================================================

import json
import re
import smtplib
from email.message import EmailMessage
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from flask import Blueprint, render_template, request, redirect, url_for, Response
from database.connection import get_db_connection, db_transaction
from config.settings import Config
from app.utils.helpers import api_response, generate_id, get_current_user, get_current_user_id
from app.utils.db_services import (
    get_user_owned_product_ids,
    parse_product_list,
    format_tanggal_id,
    now_wib,
    MONTHS_SHORT_ID,
)
from app.utils.pdf_generator import generate_receipt_pdf
from app.controllers.store_controller import serialize_product, format_rupiah
from app.entities.keranjang import Keranjang
from app.entities.transaksi_pos import TransaksiPOS
from app.entities.voucher import Voucher

pos_bp = Blueprint("pos", __name__)

ALLOWED_PAYMENT_METHODS = {
    "qris": "QRIS (Instan)",
    "bank": "Transfer Bank (VA)",
    "ewallet": "Direct E-Wallet",
    "transfer bank": "Transfer Bank",
    "e-wallet": "Direct E-Wallet",
    "virtual account": "Virtual Account",
}


# Mengambil baris Keranjang AKTIF milik id_pengguna yang belum terikat ke TransaksiPoS mana pun
def _get_active_cart_row(conn, id_pengguna: str, for_update: bool = False) -> Optional[Dict[str, Any]]:
    """
    Mengambil baris Keranjang AKTIF milik id_pengguna yang belum terikat ke TransaksiPoS mana pun.
    Menjamin keranjang transaksi lama tidak pernah termutasi saat transaksi baru dibuat.
    """
    lock_clause = " FOR UPDATE" if for_update else ""
    with conn.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT k.idKeranjang, k.idPengguna, k.totalItem, k.subtotalHarga, k.listIdProduk
            FROM Keranjang k
            WHERE k.idPengguna = %s
              AND NOT EXISTS (
                  SELECT 1 FROM TransaksiPoS t WHERE t.idKeranjang = k.idKeranjang
              )
            ORDER BY k.idKeranjang DESC
            LIMIT 1{lock_clause};
            """,
            (id_pengguna,),
        )
        return cursor.fetchone()


# Mengambil harga & detail otoritatif dari tabel ProdukDigital di server
def _hydrate_cart_items(conn, product_ids: List[str], owned_ids: Optional[set] = None) -> Tuple[List[Dict[str, Any]], float]:
    """Mengambil harga & detail otoritatif dari tabel ProdukDigital di server."""
    if not product_ids:
        return [], 0.0
    placeholders = ", ".join(["%s"] * len(product_ids))
    with conn.cursor() as cursor:
        cursor.execute(
            f"SELECT * FROM ProdukDigital WHERE idProduk IN ({placeholders}) AND statusTersedia = TRUE;",
            tuple(product_ids),
        )
        rows_by_id = {r["idProduk"]: r for r in cursor.fetchall()}

    items: List[Dict[str, Any]] = []
    subtotal = 0.0
    for pid in product_ids:
        row = rows_by_id.get(pid)
        if row:
            prod = serialize_product(row, owned_ids)
            items.append(prod)
            subtotal += float(prod["harga"])
    return items, round(subtotal, 2)


# Mengirim E-Receipt PDF via SMTP apabila kredensial SMTP tersedia di Config
def _send_ereceipt_email(to_email: str, receipt: Dict[str, Any], pdf_bytes: bytes) -> Tuple[bool, str]:
    """Mengirim E-Receipt PDF via SMTP apabila kredensial SMTP tersedia di Config."""
    if not Config.SMTP_USERNAME or not Config.SMTP_PASSWORD or not to_email:
        return False, "SMTP server belum dikonfigurasi; E-Receipt PDF tersedia untuk diunduh langsung."

    try:
        msg = EmailMessage()
        msg["Subject"] = f"E-Receipt Resmi FlowNote #{receipt['idTransaksi']}"
        msg["From"] = Config.SMTP_USERNAME
        msg["To"] = to_email
        msg.set_content(
            f"Halo {receipt['namaLengkap']},\n\n"
            f"Terima kasih telah berbelanja di FlowNote Digital Store.\n"
            f"ID Transaksi : {receipt['idTransaksi']}\n"
            f"Total Bayar  : {receipt['totalFormatted']}\n"
            f"Metode Bayar : {receipt['metodePembayaran']}\n"
            f"Status       : {receipt['statusPembayaran']}\n\n"
            "Faktur resmi PDF terlampir pada email ini.\n"
        )
        msg.add_attachment(
            pdf_bytes,
            maintype="application",
            subtype="pdf",
            filename=f"Invoice-{receipt['idTransaksi']}.pdf",
        )
        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT, timeout=4) as smtp:
            smtp.starttls()
            smtp.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
            smtp.send_message(msg)
        return True, f"E-Receipt PDF terkirim ke {to_email}."
    except Exception as exc:
        print(f"[_send_ereceipt_email] Non-fatal SMTP error: {exc}")
        return False, f"E-Receipt tersimpan di akun; pengiriman SMTP tertunda ({exc})."


# Kelas TransactionPoSController: Controller untuk menangani use case UC-10 & UC-11: Keranjang, Voucher, & Checkout PoS
class TransactionPoSController:
    """
    Controller untuk menangani use case UC-10 & UC-11: Keranjang, Voucher, & Checkout PoS.
    Menjamin konsistensi ACID dan zero double-checkout atau client price tampering.
    """

    # Konstruktor: menginisialisasi objek controller TransactionPoSController
    def __init__(self) -> None:
        pass

    # Mengambil isi keranjang belanja aktif milik pengguna dari MySQL
    def getKeranjang(self, idPengguna: str) -> Dict[str, Any]:
        """Mengambil isi keranjang belanja aktif milik pengguna dari MySQL."""
        conn = None
        try:
            conn = get_db_connection()
            owned_ids = get_user_owned_product_ids(conn, idPengguna)
            row = _get_active_cart_row(conn, idPengguna)
            if not row:
                return {
                    "idKeranjang": None,
                    "idPengguna": idPengguna,
                    "items": [],
                    "listIdProduk": [],
                    "totalItem": 0,
                    "subtotalHarga": 0.0,
                    "subtotalFormatted": "Rp 0",
                }
            pids = parse_product_list(row.get("listIdProduk"))
            items, subtotal = _hydrate_cart_items(conn, pids, owned_ids)
            return {
                "idKeranjang": row["idKeranjang"],
                "idPengguna": idPengguna,
                "items": items,
                "listIdProduk": [it["idProduk"] for it in items],
                "totalItem": len(items),
                "subtotalHarga": subtotal,
                "subtotalFormatted": format_rupiah(subtotal),
            }
        except Exception as exc:
            print(f"[TransactionPoSController.getKeranjang] Error: {exc}")
            return {
                "idKeranjang": None,
                "idPengguna": idPengguna,
                "items": [],
                "listIdProduk": [],
                "totalItem": 0,
                "subtotalHarga": 0.0,
                "subtotalFormatted": "Rp 0",
            }
        finally:
            if conn:
                conn.close()

    # Menambahkan produk template digital ke keranjang aktif di MySQL secara atomik
    def tambahKeKeranjang(self, idPengguna: str, idProduk: str) -> Tuple[bool, str, Optional[Dict[str, Any]], int]:
        """Menambahkan produk template digital ke keranjang aktif di MySQL secara atomik."""
        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "SELECT * FROM ProdukDigital WHERE idProduk = %s AND statusTersedia = TRUE LIMIT 1;",
                        (idProduk,),
                    )
                    prod = cursor.fetchone()
                    if not prod:
                        return False, "Produk tidak ditemukan atau sedang tidak tersedia.", None, 404

                    owned_ids = get_user_owned_product_ids(conn, idPengguna)
                    if idProduk in owned_ids or ("PRD005" in owned_ids and idProduk != "PRD005"):
                        return False, f"Anda sudah memiliki lisensi '{prod['namaProduk']}'.", None, 409

                    # Produk gratis langsung diaktifkan sebagai transaksi Lunas Rp 0
                    if float(prod.get("harga") or 0) <= 0:
                        crt_id = generate_id("CRT", 8)
                        trx_id = generate_id("TRX", 8)
                        cursor.execute(
                            "INSERT INTO Keranjang (idKeranjang, idPengguna, totalItem, subtotalHarga, listIdProduk) VALUES (%s, %s, 1, 0, %s);",
                            (crt_id, idPengguna, json.dumps([idProduk])),
                        )
                        cursor.execute(
                            "INSERT INTO TransaksiPoS (idTransaksi, idPengguna, idKeranjang, tglTransaksi, totalBiaya, metodePembayaran, statusPembayaran) VALUES (%s, %s, %s, NOW(), 0, 'Klaim Gratis', 'Lunas');",
                            (trx_id, idPengguna, crt_id),
                        )
                        cart_after = self.getKeranjang(idPengguna)
                        return True, f"Template gratis '{prod['namaProduk']}' berhasil dibuka di akun Anda!", {"claimed": True, "idTransaksi": trx_id, "cart": cart_after}, 201

                    cart_row = _get_active_cart_row(conn, idPengguna, for_update=True)
                    if cart_row:
                        crt_id = cart_row["idKeranjang"]
                        pids = parse_product_list(cart_row.get("listIdProduk"))
                    else:
                        crt_id = None
                        pids = []

                    cart_entity = Keranjang(crt_id or generate_id("CRT", 8), idPengguna, listIdProduk=pids)
                    if idProduk in cart_entity.getListIdProduk():
                        return False, "Produk ini sudah ada di dalam keranjang belanja Anda.", None, 409

                    cart_entity.tambahIdProduk(idProduk)
                    new_pids = cart_entity.getListIdProduk()
                    items, subtotal = _hydrate_cart_items(conn, new_pids)
                    cart_entity.hitungSubtotalInternal([it["harga"] for it in items])

                    if cart_row:
                        cursor.execute(
                            """
                            UPDATE Keranjang
                            SET totalItem = %s, subtotalHarga = %s, listIdProduk = %s
                            WHERE idKeranjang = %s;
                            """,
                            (len(items), cart_entity.getSubtotalHarga(), json.dumps(new_pids), crt_id),
                        )
                    else:
                        cursor.execute(
                            """
                            INSERT INTO Keranjang (idKeranjang, idPengguna, totalItem, subtotalHarga, listIdProduk)
                            VALUES (%s, %s, %s, %s, %s);
                            """,
                            (cart_entity.getIdKeranjang(), idPengguna, len(items), cart_entity.getSubtotalHarga(), json.dumps(new_pids)),
                        )

            return True, f"\"{prod['namaProduk']}\" ditambahkan ke keranjang!", {"cart": self.getKeranjang(idPengguna)}, 200
        except Exception as exc:
            print(f"[TransactionPoSController.tambahKeKeranjang] Error: {exc}")
            return False, "Gagal memperbarui keranjang belanja.", None, 500

    # Menghapus item dari keranjang aktif dan mengkalkulasi ulang subtotal dari server
    def hapusDariKeranjang(self, idPengguna: str, idProduk: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Menghapus item dari keranjang aktif dan mengkalkulasi ulang subtotal dari server."""
        try:
            with db_transaction() as conn:
                cart_row = _get_active_cart_row(conn, idPengguna, for_update=True)
                if not cart_row:
                    return False, "Keranjang aktif kosong.", None

                pids = parse_product_list(cart_row.get("listIdProduk"))
                cart_entity = Keranjang(cart_row["idKeranjang"], idPengguna, listIdProduk=pids)
                cart_entity.hapusIdProduk(idProduk)
                remaining = cart_entity.getListIdProduk()
                items, subtotal = _hydrate_cart_items(conn, remaining)

                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE Keranjang
                        SET totalItem = %s, subtotalHarga = %s, listIdProduk = %s
                        WHERE idKeranjang = %s;
                        """,
                        (len(items), subtotal, json.dumps([it["idProduk"] for it in items]), cart_row["idKeranjang"]),
                    )
            return True, "Item dihapus dari keranjang.", self.getKeranjang(idPengguna)
        except Exception as exc:
            print(f"[TransactionPoSController.hapusDariKeranjang] Error: {exc}")
            return False, "Gagal menghapus item dari keranjang.", None

    # Memvalidasi kode voucher terhadap tabel Voucher MySQL (status aktif & tanggal kadaluarsa)
    def validasiVoucher(self, kodeVoucher: str, totalBelanja: float) -> Tuple[bool, str, float, float, int]:
        """Memvalidasi kode voucher terhadap tabel Voucher MySQL (status aktif & tanggal kadaluarsa)."""
        code = str(kodeVoucher or "").strip()
        if not code:
            return False, "Kode voucher tidak boleh kosong.", 0.0, 0.0, 400
        if not re.match(r"^[A-Za-z0-9_-]{3,20}$", code):
            return False, "Format kode voucher tidak valid. Gunakan huruf dan angka.", 0.0, 0.0, 400

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM Voucher WHERE UPPER(kodeVoucher) = UPPER(%s) LIMIT 1;",
                    (code,),
                )
                row = cursor.fetchone()
            if not row:
                return False, "Kode voucher tidak ditemukan atau tidak terdaftar.", 0.0, 0.0, 404

            v_entity = Voucher(
                idVoucher=row["idVoucher"],
                kodeVoucher=row["kodeVoucher"],
                persentaseDiskon=float(row["persentaseDiskon"]),
                tglKadaluarsa=row["tglKadaluarsa"],
                isAktif=bool(row["isAktif"]),
            )
            if not v_entity.getIsAktif():
                return False, f"Kode voucher {v_entity.getKodeVoucher()} sudah tidak aktif.", 0.0, 0.0, 400
            if v_entity.cekKadaluarsa():
                return False, f"Kode voucher {v_entity.getKodeVoucher()} telah kadaluarsa.", 0.0, 0.0, 400

            potongan = v_entity.hitungPotonganHarga(totalBelanja)
            pct = float(v_entity.getPersentaseDiskon())
            return True, f"Voucher {v_entity.getKodeVoucher()} valid! Potongan {int(pct)}% diterapkan.", pct, potongan, 200
        except Exception as exc:
            print(f"[TransactionPoSController.validasiVoucher] Error: {exc}")
            return False, "Gagal memvalidasi voucher.", 0.0, 0.0, 500
        finally:
            if conn:
                conn.close()

    # Memproses checkout PoS secara atomik di MySQL: - Mengunci baris keranjang aktif (FOR UPDATE) agar zero double-checkout race conditio...
    def checkoutPesanan(
        self,
        idPengguna: str,
        metodeBayar: str,
        kodeVoucher: Optional[str] = None,
        add_premium: bool = False,
        payment_details: Optional[Dict[str, Any]] = None,
    ) -> Tuple[bool, str, Optional[Dict[str, Any]], int]:
        """
        Memproses checkout PoS secara atomik di MySQL:
        - Mengunci baris keranjang aktif (FOR UPDATE) agar zero double-checkout race condition
        - Menghitung ulang harga dari ProdukDigital & Voucher di server
        - Mencatat TransaksiPoS berstatus 'Lunas' dan membekukan snapshot keranjang
        """
        raw_method = str(metodeBayar or "").strip().lower()
        if not raw_method or raw_method not in ALLOWED_PAYMENT_METHODS:
            return False, "Silakan pilih metode pembayaran yang valid terlebih dahulu.", None, 400
        method_label = ALLOWED_PAYMENT_METHODS[raw_method]
        if isinstance(payment_details, dict) and payment_details:
            if raw_method == "bank":
                provider = str(payment_details.get("provider") or "VA").strip()[:16]
                acct_digits = re.sub(r"\D", "", str(payment_details.get("accountNumber") or ""))
                if "accountNumber" in payment_details and len(acct_digits) < 6:
                    return False, "Nomor rekening pengirim minimal 6 digit angka.", None, 400
                tail = f" (•{acct_digits[-4:]})" if len(acct_digits) >= 4 else ""
                method_label = f"Transfer Bank {provider}{tail}"[:50]
            elif raw_method == "ewallet":
                provider = str(payment_details.get("provider") or "E-Wallet").strip()[:16]
                phone_digits = re.sub(r"\D", "", str(payment_details.get("phoneNumber") or ""))
                if "phoneNumber" in payment_details and (len(phone_digits) < 9 or len(phone_digits) > 15):
                    return False, "Nomor HP E-Wallet harus 9–15 digit angka.", None, 400
                tail = f" (•{phone_digits[-4:]})" if len(phone_digits) >= 4 else ""
                method_label = f"E-Wallet {provider}{tail}"[:50]

        receipt_id = None
        buyer_email = ""
        try:
            with db_transaction() as conn:
                with conn.cursor() as cursor:
                    if add_premium:
                        owned_ids = get_user_owned_product_ids(conn, idPengguna)
                        if "PRD005" in owned_ids:
                            return False, "Akun Anda sudah memiliki FlowNote Premium aktif.", None, 409
                        cart_row = _get_active_cart_row(conn, idPengguna, for_update=True)
                        pids = parse_product_list(cart_row.get("listIdProduk")) if cart_row else []
                        if "PRD005" not in pids:
                            pids.append("PRD005")
                        items, subtotal = _hydrate_cart_items(conn, pids)
                        if cart_row:
                            cursor.execute(
                                "UPDATE Keranjang SET totalItem = %s, subtotalHarga = %s, listIdProduk = %s WHERE idKeranjang = %s;",
                                (len(items), subtotal, json.dumps(pids), cart_row["idKeranjang"]),
                            )
                        else:
                            crt_id = generate_id("CRT", 8)
                            cursor.execute(
                                "INSERT INTO Keranjang (idKeranjang, idPengguna, totalItem, subtotalHarga, listIdProduk) VALUES (%s, %s, %s, %s, %s);",
                                (crt_id, idPengguna, len(items), subtotal, json.dumps(pids)),
                            )

                    cart_row = _get_active_cart_row(conn, idPengguna, for_update=True)
                    if not cart_row:
                        return False, "Transaksi ditolak: keranjang belanja Anda kosong.", None, 400

                    pids = parse_product_list(cart_row.get("listIdProduk"))
                    items, subtotal = _hydrate_cart_items(conn, pids)
                    if not items:
                        return False, "Keranjang tidak memiliki produk yang tersedia untuk dibeli.", None, 400

                    # Cegah pembelian ulang item yang sudah dimiliki
                    owned_ids = get_user_owned_product_ids(conn, idPengguna)
                    already_owned = [it["namaProduk"] for it in items if it["idProduk"] in owned_ids]
                    if already_owned:
                        return (
                            False,
                            f"Produk sudah Anda miliki: {', '.join(already_owned)}. Hapus dari keranjang sebelum checkout.",
                            None,
                            409,
                        )

                    discount_amount = 0.0
                    discount_pct = 0.0
                    applied_voucher = None
                    if kodeVoucher and str(kodeVoucher).strip():
                        v_code = str(kodeVoucher).strip()
                        cursor.execute(
                            "SELECT * FROM Voucher WHERE UPPER(kodeVoucher) = UPPER(%s) LIMIT 1;",
                            (v_code,),
                        )
                        v_row = cursor.fetchone()
                        if not v_row:
                            return False, "Kode voucher tidak ditemukan.", None, 400
                        v_ent = Voucher(
                            v_row["idVoucher"],
                            v_row["kodeVoucher"],
                            float(v_row["persentaseDiskon"]),
                            v_row["tglKadaluarsa"],
                            bool(v_row["isAktif"]),
                        )
                        if not v_ent.getIsAktif() or v_ent.cekKadaluarsa():
                            return False, f"Kode voucher {v_ent.getKodeVoucher()} sudah tidak berlaku atau kadaluarsa.", None, 400
                        discount_pct = float(v_ent.getPersentaseDiskon())
                        discount_amount = v_ent.hitungPotonganHarga(subtotal)
                        applied_voucher = v_ent.getKodeVoucher()

                    total_biaya = max(0.0, round(subtotal - discount_amount, 2))
                    final_pids = [it["idProduk"] for it in items]

                    # Bekukan angka snapshot pada Keranjang & catat TransaksiPoS
                    cursor.execute(
                        "UPDATE Keranjang SET totalItem = %s, subtotalHarga = %s, listIdProduk = %s WHERE idKeranjang = %s;",
                        (len(items), subtotal, json.dumps(final_pids), cart_row["idKeranjang"]),
                    )

                    trx_id = generate_id("TRX", 8)
                    trx_ent = TransaksiPOS(
                        idTransaksi=trx_id,
                        idPengguna=idPengguna,
                        idKeranjang=cart_row["idKeranjang"],
                        tglTransaksi=now_wib(),
                        totalBiaya=total_biaya,
                        metodePembayaran=method_label,
                        statusPembayaran="Lunas",
                    )
                    cursor.execute(
                        """
                        INSERT INTO TransaksiPoS (idTransaksi, idPengguna, idKeranjang, tglTransaksi, totalBiaya, metodePembayaran, statusPembayaran)
                        VALUES (%s, %s, %s, NOW(), %s, %s, %s);
                        """,
                        (
                            trx_ent.getIdTransaksi(),
                            trx_ent.getIdPengguna(),
                            trx_ent.getIdKeranjang(),
                            trx_ent.getTotalBiaya(),
                            trx_ent.getMetodePembayaran(),
                            trx_ent.getStatusPembayaran(),
                        ),
                    )
                    receipt_id = trx_id

                    cursor.execute("SELECT email FROM Pengguna WHERE idPengguna = %s LIMIT 1;", (idPengguna,))
                    u_row = cursor.fetchone() or {}
                    buyer_email = u_row.get("email") or ""

            receipt = self.getReceiptDetail(receipt_id, idPengguna)
            email_sent = False
            email_note = ""
            if receipt:
                pdf_bytes = generate_receipt_pdf(receipt)
                email_sent, email_note = _send_ereceipt_email(buyer_email, receipt, pdf_bytes)
                receipt["emailSent"] = email_sent
                receipt["emailNote"] = email_note
                if applied_voucher:
                    receipt["kodeVoucher"] = applied_voucher
                    receipt["persentaseDiskon"] = discount_pct

            return True, "Pembayaran berhasil diverifikasi! Akses produk kini aktif di akun Anda.", {"receipt": receipt}, 201
        except Exception as exc:
            print(f"[TransactionPoSController.checkoutPesanan] Error: {exc}")
            return False, "Terjadi kesalahan transaksi saat checkout. Perubahan dibatalkan.", None, 500

    # Mengambil detail transaksi milik idPengguna dari MySQL (ownership check ketat)
    def getReceiptDetail(self, idTransaksi: str, idPengguna: str) -> Optional[Dict[str, Any]]:
        """Mengambil detail transaksi milik idPengguna dari MySQL (ownership check ketat)."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT t.idTransaksi, t.idPengguna, t.idKeranjang, t.tglTransaksi,
                           t.totalBiaya, t.metodePembayaran, t.statusPembayaran,
                           k.subtotalHarga, k.listIdProduk,
                           p.namaLengkap, p.email
                    FROM TransaksiPoS t
                    JOIN Keranjang k ON t.idKeranjang = k.idKeranjang
                    JOIN Pengguna p ON t.idPengguna = p.idPengguna
                    WHERE t.idTransaksi = %s AND t.idPengguna = %s
                    LIMIT 1;
                    """,
                    (idTransaksi, idPengguna),
                )
                row = cursor.fetchone()
                if not row:
                    return None

                pids = parse_product_list(row.get("listIdProduk"))
                items, computed_sub = _hydrate_cart_items(conn, pids)

            subtotal = float(row.get("subtotalHarga") or computed_sub or 0.0)
            if subtotal <= 0 and computed_sub > 0:
                subtotal = computed_sub
            total = float(row.get("totalBiaya") or 0.0)
            diskon = max(0.0, round(subtotal - total, 2))
            tgl = row.get("tglTransaksi")
            tgl_fmt = format_tanggal_id(tgl, with_time=True) if isinstance(tgl, datetime) else str(tgl)

            return {
                "idTransaksi": row["idTransaksi"],
                "invoiceNumber": f"INV-{row['idTransaksi']}",
                "idKeranjang": row["idKeranjang"],
                "tglTransaksi": tgl,
                "tglFormatted": tgl_fmt,
                "namaLengkap": row["namaLengkap"],
                "email": row["email"],
                "metodePembayaran": row.get("metodePembayaran") or "-",
                "statusPembayaran": row.get("statusPembayaran") or "Lunas",
                "items": items,
                "subtotalHarga": subtotal,
                "subtotalFormatted": format_rupiah(subtotal),
                "nominalDiskon": diskon,
                "diskonFormatted": format_rupiah(diskon),
                "totalBiaya": total,
                "totalFormatted": format_rupiah(total),
                "kodeVoucher": "VOUCHER" if diskon > 0 else "-",
            }
        except Exception as exc:
            print(f"[TransactionPoSController.getReceiptDetail] Error: {exc}")
            return None
        finally:
            if conn:
                conn.close()

    # Mengambil daftar seluruh riwayat transaksi milik idPengguna
    def getRiwayatTransaksiUser(self, idPengguna: str) -> List[Dict[str, Any]]:
        """Mengambil daftar seluruh riwayat transaksi milik idPengguna."""
        conn = None
        history: List[Dict[str, Any]] = []
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT t.idTransaksi, t.tglTransaksi, t.totalBiaya, t.metodePembayaran, t.statusPembayaran,
                           k.listIdProduk
                    FROM TransaksiPoS t
                    JOIN Keranjang k ON t.idKeranjang = k.idKeranjang
                    WHERE t.idPengguna = %s
                    ORDER BY t.tglTransaksi DESC, t.idTransaksi DESC;
                    """,
                    (idPengguna,),
                )
                rows = cursor.fetchall()

                for r in rows:
                    pids = parse_product_list(r.get("listIdProduk"))
                    items, _ = _hydrate_cart_items(conn, pids)
                    dt = r.get("tglTransaksi")
                    short_dt = f"{dt.day} {MONTHS_SHORT_ID[dt.month]} {dt.year}" if isinstance(dt, datetime) else "-"
                    first_name = items[0]["namaProduk"] if items else "Paket Produk Digital"
                    extra_cnt = max(0, len(items) - 1)
                    history.append({
                        "idTransaksi": r["idTransaksi"],
                        "shortDate": short_dt,
                        "firstItemName": first_name,
                        "extraLabel": f"(+{extra_cnt} modul lainnya)" if extra_cnt > 0 else "(Pembelian Resmi)",
                        "metodePembayaran": r.get("metodePembayaran") or "-",
                        "totalBiaya": float(r.get("totalBiaya") or 0.0),
                        "totalFormatted": format_rupiah(r.get("totalBiaya") or 0.0),
                        "statusPembayaran": r.get("statusPembayaran") or "Lunas",
                    })
            return history
        except Exception as exc:
            print(f"[TransactionPoSController.getRiwayatTransaksiUser] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mengonfirmasi apakah transaksi telah berstatus Lunas di database
    def verifikasiPembayaran(self, idTransaksi: str, idPengguna: Optional[str] = None) -> bool:
        """Mengonfirmasi apakah transaksi telah berstatus Lunas di database."""
        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                if idPengguna:
                    cursor.execute(
                        "SELECT statusPembayaran FROM TransaksiPoS WHERE idTransaksi = %s AND idPengguna = %s LIMIT 1;",
                        (idTransaksi, idPengguna),
                    )
                else:
                    cursor.execute(
                        "SELECT statusPembayaran FROM TransaksiPoS WHERE idTransaksi = %s LIMIT 1;",
                        (idTransaksi,),
                    )
                row = cursor.fetchone()
            return bool(row and str(row.get("statusPembayaran") or "").lower() == "lunas")
        finally:
            if conn:
                conn.close()

    # Menghasilkan bytes PDF valid E-Receipt milik idPengguna
    def cetakReceiptPDF(self, idTransaksi: str, idPengguna: str) -> Optional[bytes]:
        """Menghasilkan bytes PDF valid E-Receipt milik idPengguna."""
        receipt = self.getReceiptDetail(idTransaksi, idPengguna)
        if not receipt:
            return None
        return generate_receipt_pdf(receipt)


pos_controller = TransactionPoSController()


# Memastikan seluruh rute Keranjang, Checkout PoS, dan Receipt hanya diakses user login
@pos_bp.before_request
def require_login():
    """Memastikan seluruh rute Keranjang, Checkout PoS, dan Receipt hanya diakses user login."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# [GET /store/cart] Menampilkan halaman Keranjang Belanja (UC-10) dari MySQL
@pos_bp.route("/store/cart", methods=["GET"])
def cart():
    """Menampilkan halaman Keranjang Belanja (UC-10) dari MySQL."""
    user_id = get_current_user_id()
    cart_data = pos_controller.getKeranjang(user_id)
    return render_template("store/cart.html", cart=cart_data)


# [GET /store/checkout] Menampilkan halaman Transaksi PoS & Checkout Pembayaran (UC-11) dari MySQL
@pos_bp.route("/store/checkout", methods=["GET"])
def checkout():
    """Menampilkan halaman Transaksi PoS & Checkout Pembayaran (UC-11) dari MySQL."""
    user_id = get_current_user_id()
    cart_data = pos_controller.getKeranjang(user_id)
    return render_template("store/checkout.html", cart=cart_data)


# [GET /store/receipt] [GET /store/receipt/<idTransaksi>] Menampilkan halaman E-Receipt & Riwayat Transaksi Resmi milik pengguna login
@pos_bp.route("/store/receipt", methods=["GET"])
@pos_bp.route("/store/receipt/<idTransaksi>", methods=["GET"])
def receipt(idTransaksi: Optional[str] = None):
    """Menampilkan halaman E-Receipt & Riwayat Transaksi Resmi milik pengguna login."""
    user_id = get_current_user_id()
    history = pos_controller.getRiwayatTransaksiUser(user_id)

    target_id = idTransaksi or (history[0]["idTransaksi"] if history else None)
    active_receipt = None
    if target_id:
        active_receipt = pos_controller.getReceiptDetail(target_id, user_id)
        if idTransaksi and not active_receipt:
            return (
                render_template(
                    "store/receipt.html",
                    receipt=None,
                    history=history,
                    error_msg="Transaksi tidak ditemukan atau Anda tidak memiliki akses ke E-Receipt ini.",
                ),
                404,
            )

    return render_template(
        "store/receipt.html",
        receipt=active_receipt,
        history=history,
    )


# [GET /store/receipt/<idTransaksi>/pdf] Mengunduh dokumen faktur resmi PDF E-Receipt (milik user login)
@pos_bp.route("/store/receipt/<idTransaksi>/pdf", methods=["GET"])
def download_receipt_pdf(idTransaksi: str):
    """Mengunduh dokumen faktur resmi PDF E-Receipt (milik user login)."""
    user_id = get_current_user_id()
    pdf_bytes = pos_controller.cetakReceiptPDF(idTransaksi, user_id)
    if not pdf_bytes:
        return api_response(False, "E-Receipt tidak ditemukan atau akses ditolak.", status_code=404)
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="Invoice-{idTransaksi}.pdf"'},
    )


# [GET /api/store/cart] JSON isi keranjang aktif pengguna login
@pos_bp.route("/api/store/cart", methods=["GET"])
def api_get_cart():
    """JSON isi keranjang aktif pengguna login."""
    user_id = get_current_user_id()
    return api_response(True, "Keranjang aktif diambil.", {"cart": pos_controller.getKeranjang(user_id)})


# [POST /api/store/cart] Menambahkan produk ke keranjang aktif di MySQL
@pos_bp.route("/api/store/cart", methods=["POST"])
def api_add_to_cart():
    """Menambahkan produk ke keranjang aktif di MySQL."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    id_produk = str(payload.get("idProduk") or "").strip()
    if not id_produk:
        return api_response(False, "ID Produk wajib disertakan.", status_code=400)
    ok, msg, data, code = pos_controller.tambahKeKeranjang(user_id, id_produk)
    return api_response(ok, msg, data, status_code=code)


# [DELETE /api/store/cart/<idProduk>] Menghapus produk dari keranjang aktif di MySQL
@pos_bp.route("/api/store/cart/<idProduk>", methods=["DELETE"])
def api_remove_from_cart(idProduk: str):
    """Menghapus produk dari keranjang aktif di MySQL."""
    user_id = get_current_user_id()
    ok, msg, cart_after = pos_controller.hapusDariKeranjang(user_id, idProduk)
    if not ok:
        return api_response(False, msg, status_code=400)
    return api_response(True, msg, {"cart": cart_after})


# [POST /api/store/voucher/validate] Memvalidasi kode voucher & menghitung nominal diskon berbasis MySQL
@pos_bp.route("/api/store/voucher/validate", methods=["POST"])
def api_validate_voucher():
    """Memvalidasi kode voucher & menghitung nominal diskon berbasis MySQL."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    code = payload.get("kodeVoucher") or ""
    cart_data = pos_controller.getKeranjang(user_id)
    subtotal = float(payload.get("subtotal") if "subtotal" in payload and cart_data["totalItem"] == 0 else cart_data["subtotalHarga"])
    ok, msg, pct, discount, status = pos_controller.validasiVoucher(code, subtotal)
    return api_response(
        ok,
        msg,
        {
            "kodeVoucher": str(code).strip().upper(),
            "persentaseDiskon": pct,
            "nominalDiskon": discount,
            "subtotal": subtotal,
            "total": max(0.0, round(subtotal - discount, 2)),
        },
        status_code=status,
    )


# [POST /api/store/checkout] Memproses checkout PoS secara atomik di MySQL
@pos_bp.route("/api/store/checkout", methods=["POST"])
def api_checkout_pos():
    """Memproses checkout PoS secara atomik di MySQL."""
    user_id = get_current_user_id()
    payload = request.get_json(silent=True) or {}
    metode = payload.get("metodePembayaran") or payload.get("paymentMethod") or ""
    kode_voucher = payload.get("kodeVoucher") or ""
    add_premium = bool(payload.get("upgradePremium", False))
    payment_details = payload.get("paymentDetails")

    ok, msg, data, code = pos_controller.checkoutPesanan(
        user_id,
        metode,
        kode_voucher,
        add_premium=add_premium,
        payment_details=payment_details if isinstance(payment_details, dict) else None,
    )
    return api_response(ok, msg, data, status_code=code)


# [POST /api/store/receipt/<idTransaksi>/resend-email] Mengirim ulang salinan PDF E-Receipt ke email pembeli
@pos_bp.route("/api/store/receipt/<idTransaksi>/resend-email", methods=["POST"])
def api_resend_receipt_email(idTransaksi: str):
    """Mengirim ulang salinan PDF E-Receipt ke email pembeli."""
    user_id = get_current_user_id()
    receipt_data = pos_controller.getReceiptDetail(idTransaksi, user_id)
    if not receipt_data:
        return api_response(False, "Transaksi tidak ditemukan.", status_code=404)
    pdf_bytes = generate_receipt_pdf(receipt_data)
    sent, note = _send_ereceipt_email(receipt_data["email"], receipt_data, pdf_bytes)
    return api_response(True, note, {"sent": sent, "email": receipt_data["email"]})
