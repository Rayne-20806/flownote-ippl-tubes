# ==============================================================================
# FlowNote v2.0 - Application Factory
# File ini menginisialisasi aplikasi Flask, konfigurasi, dan registrasi Controller/Routes
# ==============================================================================

from flask import Flask
from config.settings import Config

def create_app():
    """
    Inisialisasi instance aplikasi Flask dengan arsitektur BCE:
    - Boundary: template_folder diset ke direktori 'boundary'
    - Static: static_folder diset ke '../static'
    """
    app = Flask(
        __name__,
        template_folder="boundary",
        static_folder="../static"
    )
    app.config.from_object(Config)

    # Registrasi Blueprints / Controllers
    from app.controllers.auth_controller import auth_bp
    from app.controllers.store_controller import store_bp
    from app.controllers.admin_controller import admin_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(store_bp)
    app.register_blueprint(admin_bp)

    return app
