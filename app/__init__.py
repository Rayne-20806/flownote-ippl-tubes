# ==============================================================================
# FlowNote v2.0 - Application Factory
# File ini menginisialisasi aplikasi Flask, konfigurasi, dan registrasi Controller/Routes
# ==============================================================================

import os
from flask import Flask, send_from_directory, session
from config.settings import Config
from app.utils.db_services import build_global_template_context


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

    @app.context_processor
    def inject_flownote_context():
        user = session.get("user")
        if isinstance(user, dict) and user.get("idPengguna"):
            return build_global_template_context(user["idPengguna"])
        return {
            "global_config": {"modeTema": "Light", "bahasa": "Indonesia", "autoSaveAktif": True, "notifAktif": True},
            "sidebar_notebooks": [],
            "owned_templates": [],
            "owned_product_ids": [],
            "user_is_premium": False,
            "global_notif_count": 0,
        }

    # Registrasi Blueprints / Controllers
    from app.controllers.auth_controller import auth_bp
    from app.controllers.store_controller import store_bp
    from app.controllers.transaction_pos_controller import pos_bp
    from app.controllers.admin_controller import admin_bp
    from app.controllers.admin_maintenance_controller import admin_maintenance_bp
    from app.controllers.notebook_controller import notebooks_bp
    from app.controllers.catatan_controller import catatan_bp
    from app.controllers.todo_controller import todo_bp
    from app.controllers.calendar_controller import calendar_bp
    from app.controllers.tag_controller import tag_bp
    from app.controllers.friend_controller import friend_bp
    from app.controllers.config_controller import config_bp
    from app.controllers.search_controller import search_bp
    from app.controllers.share_notes_controller import share_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(store_bp)
    app.register_blueprint(pos_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(admin_maintenance_bp)
    app.register_blueprint(notebooks_bp)
    app.register_blueprint(catatan_bp)
    app.register_blueprint(todo_bp)
    app.register_blueprint(calendar_bp)
    app.register_blueprint(tag_bp)
    app.register_blueprint(friend_bp)
    app.register_blueprint(config_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(share_bp)

    @app.route('/favicon.ico')
    def favicon():
        """Menyajikan berkas favicon resmi FlowNote di root URL."""
        return send_from_directory(
            os.path.join(app.root_path, '..', 'static', 'images', 'icons'),
            'favicon.ico',
            mimetype='image/vnd.microsoft.icon'
        )

    return app
