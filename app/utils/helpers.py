# ==============================================================================
# FlowNote v2.0 - General Helper Functions
# Modul fungsi bantuan umum untuk standarisasi format response JSON dan validasi data
# ==============================================================================

from flask import jsonify

def api_response(success: bool, message: str, data=None, status_code: int = 200):
    """Standarisasi format JSON response untuk RESTful API Controller."""
    payload = {
        "success": success,
        "message": message,
        "data": data
    }
    return jsonify(payload), status_code
