# ==============================================================================
# FlowNote v2.0 - Digital Store Catalog Controller (UC-09 & UC-10)
# Katalog Produk Digital Terhubung MySQL (ProdukDigital + Ownership Check)
# ==============================================================================

from typing import List, Dict, Any, Optional
from flask import Blueprint, render_template, request, redirect, url_for
from database.connection import get_db_connection
from app.utils.helpers import api_response, get_current_user, get_current_user_id
from app.utils.db_services import get_user_owned_product_ids
from app.entities.produk_digital import ProdukDigital

store_bp = Blueprint("store", __name__)

PRODUCT_IMAGE_BY_ID = {
    "PRD001": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=600&q=80",
    "PRD002": "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=600&q=80",
    "PRD003": "https://images.unsplash.com/photo-1517842645767-c639042777db?auto=format&fit=crop&w=600&q=80",
    "PRD004": "https://images.unsplash.com/photo-1499750310107-5fef28a66643?auto=format&fit=crop&w=600&q=80",
    "PRD005": "https://images.unsplash.com/photo-1455390582262-044cdead277a?auto=format&fit=crop&w=600&q=80",
}

DEFAULT_PRODUCT_IMAGE = "https://images.unsplash.com/photo-1532094349884-543bc11b234d?auto=format&fit=crop&w=600&q=80"


# Memformat angka nominal harga menjadi string mata uang Rupiah (contoh: Rp 25.000)
def format_rupiah(amount: float) -> str:
    try:
        val = int(round(float(amount or 0)))
    except (TypeError, ValueError):
        val = 0
    return f"Rp {val:,}".replace(",", ".")


# Menentukan kategori, badge, & gambar pratinjau katalog berdasarkan nama atau ID produk
def _infer_product_meta(nama: str, pid: str) -> Dict[str, str]:
    low = str(nama or "").lower()
    if "thesis" in low or "skripsi" in low or "riset" in low:
        return {"category": "Research & Thesis", "cartBadge": "Riset & Skripsi", "badge": "Akademik", "badgeType": "academic"}
    if "budget" in low or "financ" in low or "uang" in low:
        return {"category": "Financial Tracker", "cartBadge": "Keuangan", "badge": "Populer", "badgeType": "scholarship"}
    if "fitness" in low or "habit" in low:
        return {"category": "Habit & Productivity", "cartBadge": "Produktivitas", "badge": "Rekomendasi", "badgeType": "recommend"}
    if "premium" in low or "subscription" in low:
        return {"category": "Subscription", "cartBadge": "Membership", "badge": "Premium", "badgeType": "hot"}
    if "lab" in low or "science" in low:
        return {"category": "Lab Notebooks", "cartBadge": "Laboratorium", "badge": "Sains & Riset", "badgeType": "science"}
    return {"category": "Academic Planner", "cartBadge": "Academic", "badge": "Terlaris" if pid == "PRD001" else "Template", "badgeType": "hot" if pid == "PRD001" else "academic"}


# Mengubah baris tabel ProdukDigital menjadi dictionary siap tampil beserta status kepemilikan user
def serialize_product(row: Dict[str, Any], owned_ids: Optional[set] = None) -> Dict[str, Any]:
    entity = ProdukDigital(
        idProduk=row["idProduk"],
        namaProduk=row["namaProduk"],
        deskripsi=row.get("deskripsi") or "",
        harga=float(row.get("harga") or 0.0),
        statusTersedia=bool(row.get("statusTersedia", True)),
        fileTemplateUrl=row.get("fileTemplateUrl") or "",
    )
    meta = _infer_product_meta(entity.getNamaProduk(), entity.getIdProduk())
    owned_set = owned_ids or set()
    is_owned = (entity.getIdProduk() in owned_set) or ("PRD005" in owned_set and entity.getIdProduk() != "PRD005")
    harga = entity.getHarga()
    is_free = harga <= 0

    return {
        "id": entity.getIdProduk(),
        "idProduk": entity.getIdProduk(),
        "title": entity.getNamaProduk(),
        "namaProduk": entity.getNamaProduk(),
        "shortTitle": (entity.getNamaProduk()[:28] + "...") if len(entity.getNamaProduk()) > 28 else entity.getNamaProduk(),
        "desc": entity.getDeskripsi() or "Template digital akademik resmi FlowNote v2.0.",
        "deskripsi": entity.getDeskripsi() or "",
        "author": "FlowNote Official",
        "rating": "4.9",
        "reviews": "120",
        "price": harga,
        "harga": harga,
        "hargaFormatted": "Gratis" if is_free else format_rupiah(harga),
        "isFree": is_free,
        "statusTersedia": entity.getStatusTersedia(),
        "fileTemplateUrl": entity.getFileTemplateUrl(),
        "category": meta["category"],
        "cartBadge": meta["cartBadge"],
        "badge": "Dimiliki" if is_owned else ("Gratis" if is_free else meta["badge"]),
        "badgeType": "free" if (is_owned or is_free) else meta["badgeType"],
        "image": PRODUCT_IMAGE_BY_ID.get(entity.getIdProduk(), DEFAULT_PRODUCT_IMAGE),
        "isOwned": is_owned,
    }


# Kelas StoreController: Controller untuk menangani Katalog Marketplace Digital Store (UC-09 & UC-10)
class StoreController:
    """
    Controller untuk menangani Katalog Marketplace Digital Store (UC-09 & UC-10).
    """

    # Konstruktor: menginisialisasi objek controller StoreController
    def __init__(self) -> None:
        pass

    # Mengambil daftar template digital dari MySQL ProdukDigital
    def getKatalogProduk(
        self, kategori: Optional[str] = None, idPengguna: Optional[str] = None, include_unavailable: bool = False
    ) -> List[Dict[str, Any]]:
        """Mengambil daftar template digital dari MySQL ProdukDigital."""
        conn = None
        try:
            conn = get_db_connection()
            owned_ids = get_user_owned_product_ids(conn, idPengguna) if idPengguna else set()
            with conn.cursor() as cursor:
                if include_unavailable:
                    cursor.execute("SELECT * FROM ProdukDigital ORDER BY idProduk ASC;")
                else:
                    cursor.execute("SELECT * FROM ProdukDigital WHERE statusTersedia = TRUE ORDER BY idProduk ASC;")
                rows = cursor.fetchall()
            products = [serialize_product(r, owned_ids) for r in rows]
            if kategori and kategori.lower() != "all":
                products = [p for p in products if p["category"].lower() == kategori.lower()]
            return products
        except Exception as exc:
            print(f"[StoreController.getKatalogProduk] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()

    # Mengambil rincian produk digital berdasarkan idProduk
    def getDetailProduk(self, idProduk: str, idPengguna: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Mengambil rincian produk digital berdasarkan idProduk."""
        conn = None
        try:
            conn = get_db_connection()
            owned_ids = get_user_owned_product_ids(conn, idPengguna) if idPengguna else set()
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM ProdukDigital WHERE idProduk = %s LIMIT 1;", (idProduk,))
                row = cursor.fetchone()
            return serialize_product(row, owned_ids) if row else None
        except Exception as exc:
            print(f"[StoreController.getDetailProduk] Error: {exc}")
            return None
        finally:
            if conn:
                conn.close()

    # Mencari template digital di MySQL berdasarkan nama atau deskripsi
    def cariProduk(self, keyword: str, idPengguna: Optional[str] = None) -> List[Dict[str, Any]]:
        """Mencari template digital di MySQL berdasarkan nama atau deskripsi."""
        q = str(keyword or "").strip()
        like = f"%{q}%"
        conn = None
        try:
            conn = get_db_connection()
            owned_ids = get_user_owned_product_ids(conn, idPengguna) if idPengguna else set()
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM ProdukDigital
                    WHERE statusTersedia = TRUE
                      AND (namaProduk LIKE %s OR deskripsi LIKE %s)
                    ORDER BY idProduk ASC;
                    """,
                    (like, like),
                )
                rows = cursor.fetchall()
            return [serialize_product(r, owned_ids) for r in rows]
        except Exception as exc:
            print(f"[StoreController.cariProduk] Error: {exc}")
            return []
        finally:
            if conn:
                conn.close()


store_controller = StoreController()


# Memastikan seluruh rute modul Store hanya diakses pengguna login
@store_bp.before_request
def require_login():
    """Memastikan seluruh rute modul Store hanya diakses pengguna login."""
    if not get_current_user():
        if request.path.startswith("/api/"):
            return api_response(False, "Sesi login diperlukan.", status_code=401)
        return redirect(url_for("auth.login"))


# [GET /store] Menampilkan halaman katalog Digital Store (UC-09) dari MySQL
@store_bp.route("/store", methods=["GET"])
def catalog():
    """Menampilkan halaman katalog Digital Store (UC-09) dari MySQL."""
    from app.controllers.transaction_pos_controller import pos_controller

    user_id = get_current_user_id()
    products = store_controller.getKatalogProduk(idPengguna=user_id)
    cart_data = pos_controller.getKeranjang(user_id)
    categories = sorted(list({p["category"] for p in products}))
    return render_template(
        "store/catalog.html",
        products=products,
        categories=categories,
        cart=cart_data,
        products_json=products,
    )


# [GET /api/store/products] JSON daftar produk katalog dengan filter keyword & kategori
@store_bp.route("/api/store/products", methods=["GET"])
def api_store_products():
    """JSON daftar produk katalog dengan filter keyword & kategori."""
    user_id = get_current_user_id()
    q = request.args.get("q", "").strip()
    cat = request.args.get("category", "all").strip()
    if q:
        items = store_controller.cariProduk(q, user_id)
    else:
        items = store_controller.getKatalogProduk(cat, user_id)
    if q and cat and cat.lower() != "all":
        items = [p for p in items if p["category"].lower() == cat.lower()]
    return api_response(True, "Katalog produk diambil.", {"products": items})


# [GET /api/store/products/<idProduk>] JSON detail produk digital
@store_bp.route("/api/store/products/<idProduk>", methods=["GET"])
def api_store_product_detail(idProduk: str):
    """JSON detail produk digital."""
    user_id = get_current_user_id()
    item = store_controller.getDetailProduk(idProduk, user_id)
    if not item:
        return api_response(False, "Produk tidak ditemukan.", status_code=404)
    return api_response(True, "Detail produk ditemukan.", {"product": item})
