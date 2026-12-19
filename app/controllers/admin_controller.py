# ==============================================================================
# FlowNote v2.0 - Admin Controller (admin_controller.py)
# Panel Administrasi (UC-14: Manajemen Database, UC-15: Kelola Store Katalog)
# ==============================================================================

import os
import json
from flask import Blueprint, render_template, redirect, url_for, request, Response, current_app
from werkzeug.utils import secure_filename
from database.connection import get_db_connection
from app.utils.helpers import (
    api_response,
    generate_id,
    get_current_user,
    is_admin_user,
)
from app.controllers.store_controller import format_rupiah, _infer_product_meta
from app.controllers.admin_maintenance_controller import admin_maintenance_controller
from app.utils.db_services import delete_local_upload_files
from app.utils.pdf_generator import generate_admin_store_report_pdf

admin_bp = Blueprint("admin", __name__)

ALLOWED_STORE_EXT = {".pdf", ".fnote", ".notion", ".markdown", ".docx", ".latex"}


# Mengambil seluruh data produk katalog Digital Store dari tabel ProdukDigital untuk panel Admin
def _fetch_admin_products():
    conn = None
    items = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM ProdukDigital ORDER BY idProduk ASC;")
            for r in cursor.fetchall():
                meta = _infer_product_meta(r["namaProduk"], r["idProduk"])
                is_active = bool(r.get("statusTersedia", True))
                url = str(r.get("fileTemplateUrl") or "")
                fname = os.path.basename(url) if url else "template_resmi.pdf"
                items.append({
                    "id": r["idProduk"],
                    "idProduk": r["idProduk"],
                    "name": r["namaProduk"],
                    "namaProduk": r["namaProduk"],
                    "desc": r.get("deskripsi") or "",
                    "category": meta["category"],
                    "price": int(round(float(r.get("harga") or 0))),
                    "priceFormatted": format_rupiah(r.get("harga") or 0),
                    "status": "Aktif" if is_active else "Draft",
                    "statusTersedia": is_active,
                    "fileName": fname,
                    "fileTemplateUrl": url,
                    "meta": f"Tersinkron • Berkas: {fname}",
                })
        return items
    finally:
        if conn:
            conn.close()


# RBAC ketat: hanya akun Admin yang diizinkan mengakses panel & API Admin
@admin_bp.before_request
def require_admin_auth():
    """RBAC ketat: hanya akun Admin yang diizinkan mengakses panel & API Admin."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))

    if not is_admin_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Akses ditolak: Khusus Administrator.", status_code=403)
        return redirect(url_for("auth.dashboard"))


# [GET /admin] [GET /admin/] Rute root /admin yang otomatis mengarahkan Admin ke halaman Manajemen Database (/admin/database)
@admin_bp.route("/admin", methods=["GET"])
@admin_bp.route("/admin/", methods=["GET"])
def admin_root():
    return redirect("/admin/database")


# [GET /admin/database] Panel Manajemen Database MySQL (UC-14) dengan data nyata dari MySQL
@admin_bp.route("/admin/database", methods=["GET"])
def admin_database():
    """Panel Manajemen Database MySQL (UC-14) dengan data nyata dari MySQL."""
    backups = admin_maintenance_controller.getRiwayatBackup()
    stats = admin_maintenance_controller.getStatistikSistem()
    last_backup = backups[0] if backups else None
    return render_template(
        "admin/backup_recovery.html",
        backups=backups,
        stats=stats,
        last_backup=last_backup,
    )


# [GET /admin/store] Panel Kelola Produk Digital Store (UC-15) terhubung MySQL ProdukDigital
@admin_bp.route("/admin/store", methods=["GET"])
def admin_store():
    """Panel Kelola Produk Digital Store (UC-15) terhubung MySQL ProdukDigital."""
    products = _fetch_admin_products()
    active_count = sum(1 for p in products if p["status"] == "Aktif")
    draft_count = sum(1 for p in products if p["status"] == "Draft")
    return render_template(
        "admin/admin_dashboard.html",
        products=products,
        total_count=len(products),
        active_count=active_count,
        draft_count=draft_count,
    )


# [GET /api/admin/store/products] Endpoint API untuk mengambil daftar lengkap produk Digital Store pada panel Admin
@admin_bp.route("/api/admin/store/products", methods=["GET"])
def api_admin_list_products():
    items = _fetch_admin_products()
    return api_response(True, "Katalog admin diambil.", {"products": items})


# [POST /api/admin/store/products] Menambah produk baru ke tabel ProdukDigital + simpan file template bila ada
@admin_bp.route("/api/admin/store/products", methods=["POST"])
def api_admin_create_product():
    """Menambah produk baru ke tabel ProdukDigital + simpan file template bila ada."""
    if request.content_type and "multipart/form-data" in request.content_type:
        data = request.form
    else:
        data = request.get_json(silent=True) or {}

    nama = str(data.get("namaProduk") or data.get("name") or "").strip()
    desc = str(data.get("deskripsi") or data.get("desc") or "").strip()
    price_raw = str(data.get("harga") or data.get("price") or "").strip()
    status_str = str(data.get("status") or data.get("statusTersedia") or "Aktif").strip().lower()
    is_active = status_str in ("aktif", "true", "1", "yes")

    if len(nama) < 3:
        return api_response(False, "Nama template wajib diisi (minimal 3 karakter).", status_code=400)
    if not desc:
        return api_response(False, "Deskripsi singkat produk tidak boleh kosong.", status_code=400)
    if not price_raw or not price_raw.isdigit():
        return api_response(False, "Format harga tidak valid. Masukkan angka nominal bulat.", status_code=400)
    harga = float(int(price_raw))

    file_url = str(data.get("fileTemplateUrl") or "").strip()
    if "file" in request.files and request.files["file"].filename:
        f = request.files["file"]
        fname = secure_filename(f.filename)
        _, ext = os.path.splitext(fname.lower())
        if ext not in ALLOWED_STORE_EXT:
            return api_response(
                False,
                "Format berkas tidak didukung. Gunakan .pdf, .fnote, .notion, .markdown, .docx, atau .latex.",
                status_code=400,
            )
        dest_dir = os.path.join(current_app.root_path, "..", "static", "uploads", "store_templates")
        os.makedirs(dest_dir, exist_ok=True)
        unique_name = f"{generate_id('TPL', 6)}_{fname}"
        f.save(os.path.join(dest_dir, unique_name))
        file_url = f"/static/uploads/store_templates/{unique_name}"
    elif not file_url:
        file_url = "/static/templates/default_template.pdf"

    new_id = generate_id("PRD", 8)
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO ProdukDigital (idProduk, namaProduk, deskripsi, harga, statusTersedia, fileTemplateUrl)
                VALUES (%s, %s, %s, %s, %s, %s);
                """,
                (new_id, nama[:100], desc, harga, is_active, file_url[:255]),
            )
        products = _fetch_admin_products()
        created = next((p for p in products if p["id"] == new_id), None)
        return api_response(True, f"Produk '{nama}' berhasil dipublikasikan!", {"product": created, "products": products}, status_code=201)
    except Exception as exc:
        print(f"[admin.create_product] Error: {exc}")
        return api_response(False, "Gagal menyimpan produk baru.", status_code=500)
    finally:
        if conn:
            conn.close()


# [PUT/PATCH /api/admin/store/products/<idProduk>] Memperbarui produk di tabel ProdukDigital
@admin_bp.route("/api/admin/store/products/<idProduk>", methods=["PUT", "PATCH"])
def api_admin_update_product(idProduk: str):
    """Memperbarui produk di tabel ProdukDigital."""
    if request.content_type and "multipart/form-data" in request.content_type:
        data = request.form
    else:
        data = request.get_json(silent=True) or {}

    nama = str(data.get("namaProduk") or data.get("name") or "").strip()
    desc = str(data.get("deskripsi") or data.get("desc") or "").strip()
    price_raw = str(data.get("harga") or data.get("price") or "").strip()
    status_str = str(data.get("status") or data.get("statusTersedia") or "Aktif").strip().lower()
    is_active = status_str in ("aktif", "true", "1", "yes")

    if len(nama) < 3 or not desc or not price_raw.isdigit():
        return api_response(False, "Data pembaruan produk tidak valid.", status_code=400)
    harga = float(int(price_raw))

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT fileTemplateUrl FROM ProdukDigital WHERE idProduk = %s LIMIT 1;", (idProduk,))
            row = cursor.fetchone()
            if not row:
                return api_response(False, "Produk tidak ditemukan.", status_code=404)

            old_file_url = row.get("fileTemplateUrl") or ""
            file_url = old_file_url
            replaced_old_file = False
            if "file" in request.files and request.files["file"].filename:
                f = request.files["file"]
                fname = secure_filename(f.filename)
                _, ext = os.path.splitext(fname.lower())
                if ext not in ALLOWED_STORE_EXT:
                    return api_response(False, "Format berkas tidak didukung.", status_code=400)
                dest_dir = os.path.join(current_app.root_path, "..", "static", "uploads", "store_templates")
                os.makedirs(dest_dir, exist_ok=True)
                unique_name = f"{generate_id('TPL', 6)}_{fname}"
                f.save(os.path.join(dest_dir, unique_name))
                file_url = f"/static/uploads/store_templates/{unique_name}"
                replaced_old_file = bool(old_file_url and old_file_url != file_url)

            cursor.execute(
                """
                UPDATE ProdukDigital
                SET namaProduk = %s, deskripsi = %s, harga = %s, statusTersedia = %s, fileTemplateUrl = %s
                WHERE idProduk = %s;
                """,
                (nama[:100], desc, harga, is_active, file_url[:255], idProduk),
            )
        if replaced_old_file:
            delete_local_upload_files([old_file_url])
        products = _fetch_admin_products()
        return api_response(True, f"Perubahan produk '{nama}' disimpan!", {"products": products})
    finally:
        if conn:
            conn.close()


# [DELETE /api/admin/store/products/<idProduk>] Menghapus produk dari tabel ProdukDigital beserta berkas template unggahannya
@admin_bp.route("/api/admin/store/products/<idProduk>", methods=["DELETE"])
def api_admin_delete_product(idProduk: str):
    """Menghapus produk dari tabel ProdukDigital beserta berkas template unggahannya."""
    conn = None
    old_file_url = ""
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT namaProduk, fileTemplateUrl FROM ProdukDigital WHERE idProduk = %s LIMIT 1;", (idProduk,))
            row = cursor.fetchone()
            if not row:
                return api_response(False, "Produk tidak ditemukan.", status_code=404)
            old_file_url = row.get("fileTemplateUrl") or ""
            cursor.execute("DELETE FROM ProdukDigital WHERE idProduk = %s;", (idProduk,))
        if old_file_url:
            delete_local_upload_files([old_file_url])
        products = _fetch_admin_products()
        return api_response(True, f"Produk '{row['namaProduk']}' dihapus dari katalog.", {"products": products})
    finally:
        if conn:
            conn.close()


# [GET /api/admin/store/report] Mengunduh laporan rekapitulasi katalog produk store & transaksi PoS dalam format PDF (atau JSON jika ?format=json)
@admin_bp.route("/api/admin/store/report", methods=["GET"])
def api_admin_store_report():
    """Mengunduh laporan rekapitulasi katalog produk store & transaksi PoS dalam format PDF (atau JSON jika ?format=json)."""
    items = _fetch_admin_products()
    stats = admin_maintenance_controller.getStatistikSistem()
    fmt = request.args.get("format", "pdf").strip().lower()
    if fmt == "json":
        out = json.dumps({"systemStats": stats, "products": items}, indent=2, ensure_ascii=False)
        return Response(
            out,
            mimetype="application/json",
            headers={"Content-Disposition": 'attachment; filename="flownote-store-catalog-report.json"'},
        )
    pdf_bytes = generate_admin_store_report_pdf(items, stats)
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="flownote-laporan-katalog-store.pdf"'},
    )
