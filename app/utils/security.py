# ==============================================================================
# FlowNote v2.0 - Security Utility
# Modul utilitas untuk hashing password menggunakan bcrypt dan enkripsi sesi
# ==============================================================================

import bcrypt

# Melakukan hashing password plain-text menggunakan salt bcrypt
def hash_password(plain_password: str) -> str:
    """Melakukan hashing password plain-text menggunakan salt bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain_password.encode('utf-8'), salt).decode('utf-8')

# Memverifikasi kecocokan password plain-text terhadap hash bcrypt
def check_password(plain_password: str, hashed_password: str) -> bool:
    """Memverifikasi kecocokan password plain-text terhadap hash bcrypt."""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
