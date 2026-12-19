# ==============================================================================
# FlowNote v2.0 - Main Application Entry Point
# File ini berfungsi sebagai runner server utama untuk menjalankan aplikasi web FlowNote
# ==============================================================================

from app import create_app
import os

# Inisialisasi objek WSGI aplikasi Flask (dipanggil lokal oleh run.py maupun Gunicorn di Railway)
app = create_app()

# Jalankan server pengembangan lokal jika berkas ini dieksekusi langsung (python run.py)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
