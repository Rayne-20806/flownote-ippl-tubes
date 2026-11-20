# ==============================================================================
# FlowNote v2.0 - Seed Akun Administrator (Runner Script)
# ==============================================================================

import pymysql
from app.utils.security import hash_password
from database.connection import get_db_connection

def seed_admin():
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # Data Kredensial Administrator Resmi FlowNote
            idPengguna = "ADM001"
            namaLengkap = "Administrator FlowNote"
            email = "admin@flownote.ac.id"
            plain_pass = "password123"
            hashed_pass = hash_password(plain_pass)
            tipeAkun = "Admin"
            kodeAkses = "ADM-ROOT-001"

            # 1. Cek duplikasi di tabel Pengguna
            cursor.execute("SELECT idPengguna FROM Pengguna WHERE email = %s OR idPengguna = %s LIMIT 1;", (email, idPengguna))
            existing_user = cursor.fetchone()

            if not existing_user:
                cursor.execute("""
                    INSERT INTO Pengguna (idPengguna, namaLengkap, email, passwordHash, tipeAkun)
                    VALUES (%s, %s, %s, %s, %s);
                """, (idPengguna, namaLengkap, email, hashed_pass, tipeAkun))
                print(f"[BERHASIL] Akun Pengguna Admin baru dibuat: {email} (ID: {idPengguna})")
            else:
                idPengguna = existing_user['idPengguna']
                cursor.execute("""
                    UPDATE Pengguna 
                    SET namaLengkap = %s, email = %s, passwordHash = %s, tipeAkun = %s 
                    WHERE idPengguna = %s;
                """, (namaLengkap, email, hashed_pass, tipeAkun, idPengguna))
                print(f"[BERHASIL] Kredensial Pengguna Admin ({idPengguna}) diperbarui dengan password valid.")

            # 2. Cek duplikasi di tabel Admin
            cursor.execute("SELECT idPengguna FROM Admin WHERE idPengguna = %s LIMIT 1;", (idPengguna,))
            existing_admin = cursor.fetchone()

            if not existing_admin:
                cursor.execute("""
                    INSERT INTO Admin (idPengguna, kodeAkses, terakhirLogin)
                    VALUES (%s, %s, NOW());
                """, (idPengguna, kodeAkses))
                print(f"[BERHASIL] Entri tabel Admin dibuat dengan Kode Akses: {kodeAkses}")
            else:
                cursor.execute("""
                    UPDATE Admin 
                    SET kodeAkses = %s, terakhirLogin = NOW() 
                    WHERE idPengguna = %s;
                """, (kodeAkses, idPengguna))
                print(f"[BERHASIL] Entri tabel Admin ({idPengguna}) disinkronkan dengan Kode Akses: {kodeAkses}")

            print("="*60)
            print("AKUN ADMINISTRATOR SIAP DIUJI COBA:")
            print(f"  URL Login : http://127.0.0.1:5000/login")
            print(f"  Email     : {email}")
            print(f"  Password  : {plain_pass}")
            print(f"  Tipe Akun : {tipeAkun}")
            print(f"  Kode Akses: {kodeAkses}")
            print("="*60)

    except Exception as e:
        print(f"[ERROR] Gagal melakukan seeding akun admin: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    seed_admin()
