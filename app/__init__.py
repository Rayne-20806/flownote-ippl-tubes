# ==============================================================================
# FlowNote v2.0 - Application Factory
# File ini menginisialisasi aplikasi Flask, konfigurasi, dan registrasi Controller/Routes
# ==============================================================================

import os
from flask import Flask, send_from_directory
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
    from app.controllers.notebook_controller import notebooks_bp
    from app.controllers.catatan_controller import catatan_bp
    from app.controllers.todo_controller import todo_bp
    from app.controllers.calendar_controller import calendar_bp
    from app.controllers.tag_controller import tag_bp
    from app.controllers.friend_controller import friend_bp
    from app.controllers.config_controller import config_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(store_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(notebooks_bp)
    app.register_blueprint(catatan_bp)
    app.register_blueprint(todo_bp)
    app.register_blueprint(calendar_bp)
    app.register_blueprint(tag_bp)
    app.register_blueprint(friend_bp)
    app.register_blueprint(config_bp)

    @app.route('/favicon.ico')
    def favicon():
        """Menyajikan berkas favicon resmi FlowNote di root URL."""
        return send_from_directory(
            os.path.join(app.root_path, '..', 'static', 'images', 'icons'),
            'favicon.ico',
            mimetype='image/vnd.microsoft.icon'
        )

    return app
