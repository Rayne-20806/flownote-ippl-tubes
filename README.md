# FlowNote Web Application (v2.0)

Platform ruang kerja akademik terintegrasi berbasis web untuk pengelolaan catatan perkuliahan, perencanaan tugas, kolaborasi dokumen, dan layanan transaksi Digital Store (Point of Sale).

| Atribut Proyek | Keterangan |
| :--- | :--- |
| Mata Kuliah | Implementasi dan Pengujian Perangkat Lunak (IPPL / SE-IMPTEST) |
| Kelas / Kelompok | S1IF-12-02 / Kelompok 5 |
| Program Studi | S1 Informatika, Fakultas Informatika, Telkom University |
| Dokumen Acuan | `SKPL-FN-V2.0` (`docs/SKPL_Kelompok-5_PerancanganSoftware.docx (FINAL RESULT).pdf`) |
| Pola Arsitektur | Full-Stack Dynamic Web — Boundary-Controller-Entity (BCE) |
| Basis Data | MySQL 8.0+ / MariaDB (`InnoDB`, `utf8mb4`, 18 tabel relasional) |

---

## Daftar Isi

1. [Tentang Proyek](#tentang-proyek)
2. [Arsitektur Sistem (BCE)](#arsitektur-sistem-bce)
3. [Fitur Utama dan Use Case](#fitur-utama-dan-use-case)
4. [Skema Basis Data MySQL](#skema-basis-data-mysql)
5. [Validasi Defensif dan Pengujian](#validasi-defensif-dan-pengujian)
6. [Desain Antarmuka dan Dokumen](#desain-antarmuka-dan-dokumen)
7. [Struktur Direktori](#struktur-direktori)
8. [Panduan Instalasi dan Deployment](#panduan-instalasi-dan-deployment)
9. [Kredensial Pengujian Bawaan](#kredensial-pengujian-bawaan)
10. [Tim Pengembang](#tim-pengembang)

---

## Tentang Proyek

**FlowNote v2.0** dikembangkan sebagai sistem manajemen aktivitas akademik menyeluruh bagi Mahasiswa, Dosen, dan Administrator. Aplikasi dibangun secara full-stack dinamis dengan pemisahan layer **Boundary-Controller-Entity (BCE)** dan terhubung langsung ke basis data MySQL.

Lima modul fungsional utama yang terintegrasi di dalam sistem:

1. **Core Workspace**: Pengelolaan folder Notebook, penyuntingan catatan Rich Text (`H1`–`H6`, Quote block, Code block, Checklist, lampiran media), kategori kartu kustom, pencarian cerdas, dan sistem Tag/Label tersinkronisasi.
2. **Academic Planner**: Pengelolaan daftar tugas (`To-Do List`) lengkap dengan sub-langkah pengerjaan, tenggat waktu, pengingat, serta kalender jadwal akademik mode Bulan, Minggu, dan Hari.
3. **Academic Collaboration**: Jejaring pertemanan sivitas kampus dan pembagian hak baca catatan secara terproteksi (*Read-Only*).
4. **Digital Store dan Point of Sale (PoS)**: Etalase template akademik, keranjang belanja, validasi kode voucher promo, transaksi pembayaran atomik, unduh PDF *E-Receipt*, serta notifikasi email SMTP.
5. **Administration Center**: Pemeliharaan basis data MySQL (*Backup `.sql`*, *Restore*, dan optimasi tabel) serta manajemen CRUD katalog produk digital.

---

## Arsitektur Sistem (BCE)

FlowNote v2.0 memisahkan antarmuka, logika bisnis, dan persistensi data ke dalam tiga lapisan berikut:

```text
+-----------------------------------------------------------------------------+
|                                AKTOR SISTEM                                 |
|                     Mahasiswa  |  Dosen  |  Administrator                   |
+--------------------------------------+--------------------------------------+
                                       | HTTP / Fetch REST API (JSON)
                                       v
+-----------------------------------------------------------------------------+
| 1. BOUNDARY LAYER (Frontend: HTML Jinja2 + CSS + Vanilla JavaScript)        |
|    - Templates  : app/boundary/ (auth, dashboard, notes, planner, store,    |
|                   community, settings, admin, components)                   |
|    - Stylesheet : static/css/ (theme.css Light/Dark, layout, editor, dll.)  |
|    - Client JS  : static/js/ (auth, notebooks, editor, todo, calendar,      |
|                   tags, store_pos, community_share, notifications, admin_*) |
+--------------------------------------+--------------------------------------+
                                       | Blueprint Routing & Validasi
                                       v
+-----------------------------------------------------------------------------+
| 2. CONTROLLER LAYER (Backend: Python + Flask Blueprints & Utils)            |
|    - App Init   : app/__init__.py (global context, Remember Me, idle guard) |
|    - Controllers: app/controllers/ (14 modul blueprint & layanan bisnis)    |
|    - Utilities  : app/utils/ (db_services, helpers, pdf_generator, security)|
+--------------------------------------+--------------------------------------+
                                       | Query Terparameter & Mapping OOP
                                       v
+-----------------------------------------------------------------------------+
| 3. ENTITY LAYER (Persistence: Python OOP Domain + MySQL PyMySQL)            |
|    - Domain OOP : app/entities/ (18 kelas entitas selaras tabel MySQL)      |
|    - Connector  : database/connection.py (PyMySQL DictCursor)               |
|    - Database   : database/migrations/ & database/seeds/ (18 tabel InnoDB)  |
+-----------------------------------------------------------------------------+
```

---

## Fitur Utama dan Use Case

Seluruh **15 Use Cases (`UC-01` s.d. `UC-15`)** dari dokumen SKPL telah diimplementasikan pada controller dan boundary terkait:

| ID | Use Case | Aktor | Controller Utama | Rincian Implementasi |
| :--- | :--- | :--- | :--- | :--- |
| `UC-01` | Mengelola Notebook | Mahasiswa, Dosen | `notebook_controller.py` | CRUD folder notebook tematik, slug URL, penghitungan catatan aktual, serta pembersihan lampiran lokal saat notebook dihapus. |
| `UC-02` | Mengelola Catatan | Mahasiswa, Dosen | `catatan_controller.py` | Rich-text editor (`H1`–`H6`, Bold, Italic, blok Kutipan, Code, Checklist), kategori kartu catatan kustom, bookmark persisten, lampiran media lokal, dan ekspor PDF catatan/ringkasan. |
| `UC-03` | Konfigurasi Sistem | Mahasiswa, Dosen | `config_controller.py` | Pengaturan profil pengguna (email institusi terkunci, unggah/hapus foto profil), preferensi Light/Dark Mode, bahasa, dan auto-save yang disimpan ke tabel `Konfigurasi`. |
| `UC-04` | Pencarian Catatan | Mahasiswa, Dosen | `search_controller.py`, `catatan_controller.py` | Pencarian global *floating dropdown* di topbar (catatan, notebook, tag, tugas), filter berbasis label/notebook, serta pengurutan (`Terbaru`, `Terlama`, `A-Z`, `Z-A`). |
| `UC-05` | Mengelola Tag & Label | Mahasiswa, Dosen | `tag_controller.py` | Manajemen taksonomi label catatan dengan warna kustom serta sinkronisasi tag aktif pada daftar catatan dan filter notebook. |
| `UC-06` | Mengelola To-Do List | Mahasiswa, Dosen | `todo_controller.py` | Daftar tugas aktif/selesai, panel detail (*Langkah-Langkah*, *Tenggat Waktu*, *Ingatkan Saya*, *Catatan Tambahan*), dan ekspor JSON. |
| `UC-07` | Mengelola Kalender Agenda | Mahasiswa, Dosen | `calendar_controller.py` | Penjadwalan agenda perkuliahan, tampilan grid Bulan/Minggu/Hari, ringkasan progres, serta rincian hitungan per kategori. |
| `UC-08` | Autentikasi Pengguna | Semua Aktor | `auth_controller.py` | Registrasi (`Nama Lengkap`, `NIM/NIP`, `Email`, `Password`), login via **Email** atau **Nama Lengkap** terenkripsi Bcrypt, lupa kata sandi, opsi *Ingat sesi di perangkat ini* (`7 hari` vs idle timeout `30 menit`), dan RBAC redirect. |
| `UC-09` | Katalog Digital Store | Mahasiswa, Dosen | `store_controller.py` | Etalase template berlisensi, deteksi produk yang sudah dimiliki user, modal detail produk, dan unduh template gratis/milik pribadi. |
| `UC-10` | Keranjang Belanja | Mahasiswa, Dosen | `store_controller.py` | Penambahan item unik ke tabel `Keranjang`, pembaruan jumlah item/subtotal, dan sinkronisasi badge keranjang. |
| `UC-11` | Transaksi PoS & E-Receipt | Mahasiswa, Dosen | `transaction_pos_controller.py` | Validasi voucher promo (`FLOWMAHASISWA10`), checkout atomik `TransaksiPoS`, modal sukses, halaman E-Receipt, unduh invoice PDF, dan kirim email SMTP. |
| `UC-12` | Komunitas & Teman | Mahasiswa, Dosen | `friend_controller.py` | Pencarian sivitas akademik, pengiriman/persetujuan permintaan teman pada tabel `Pertemanan`, dan status notifikasi topbar. |
| `UC-13` | Berbagi Catatan | Mahasiswa, Dosen | `share_notes_controller.py` | Pembagian akses baca catatan (*Read-Only*) antar pengguna terhubung melalui tabel `AksesCatatanDibagi`. |
| `UC-14` | Manajemen Database MySQL | Administrator | `admin_maintenance_controller.py`, `admin_controller.py` | Statistik 18 tabel, pembuatan berkas snapshot `.sql` di `backups/`, unduh/hapus log backup, dan optimasi/restore tabel. |
| `UC-15` | Kelola Katalog Produk Store | Administrator | `admin_controller.py` | Tambah, ubah, hapus produk `ProdukDigital`, unggah/bersihkan file template, filter status, dan unduh laporan JSON katalog store. |

---

## Skema Basis Data MySQL

Basis data `flownote_db` menggunakan mesin penyimpanan `InnoDB` dengan pengodean `utf8mb4` pada **18 tabel relasional**:

1. `Pengguna` — Master data akun, kredensial hash Bcrypt, dan tipe peran (`Mahasiswa`, `Dosen`, `Admin`).
2. `MahasiswaDosen` — Profil akademik pengguna (program studi dan notebook utama).
3. `Admin` — Data hak akses administrator, kode akses khusus, dan waktu login terakhir.
4. `Konfigurasi` — Preferensi tema antarmuka, bahasa, dan flag auto-save per pengguna.
5. `Notebook` — Direktori folder pengelompokan catatan milik pengguna.
6. `Catatan` — Dokumen naskah catatan, isi HTML/teks, status simpan, dan waktu perubahan (`tglDiubah`).
7. `EditorTeks` — Konfigurasi tampilan jenis dan ukuran font pada editor catatan.
8. `LampiranMedia` — Metadata berkas media pendukung yang terhubung ke catatan.
9. `Tag` — Taksonomi label warna yang terhubung ke catatan dan digunakan pada filter notebook/tag.
10. `TugasTodo` — Item daftar tugas pengguna beserta sub-langkah, tenggat, pengingat, catatan tambahan, dan status selesai.
11. `JadwalKalender` — Jadwal agenda akademik per tanggal, jam, kategori, dan status pengingat.
12. `ProdukDigital` — Master katalog template digital dan paket langganan di Digital Store.
13. `Keranjang` — Daftar item belanja sementara milik pengguna sebelum checkout.
14. `TransaksiPoS` — Catatan transaksi pembayaran, metode bayar, total biaya, dan status `Lunas`.
15. `Voucher` — Daftar kode kupon promosi, persentase diskon, dan masa berlaku.
16. `Pertemanan` — Relasi permintaan dan persetujuan pertemanan antar pengguna.
17. `AksesCatatanDibagi` — Izin akses baca catatan yang dibagikan ke pengguna lain.
18. `LogBackup` — Riwayat eksekusi pencadangan `.sql` oleh Administrator.

Skrip skema dan data awal berada pada:
- DDL (`CREATE TABLE`): [`database/migrations/01_create_tables.sql`](database/migrations/01_create_tables.sql)
- DML (`INSERT` data awal): [`database/seeds/01_seed_data.sql`](database/seeds/01_seed_data.sql)

---

## Validasi Defensif dan Pengujian

Pengujian meliputi validasi formulir defensif IMK, integration suite `app.test_client()` terhadap MySQL live, serta pengujian live interactive browser E2E menggunakan akun Mahasiswa (`USR001`) dan Administrator (`ADM001`):

* **Formulir Autentikasi (`auth_controller.py`, `static/js/auth.js`)**:
  Validasi kolom wajib, format email valid, panjang password minimum 8 karakter, kecocokan konfirmasi kata sandi, dan penolakan duplikasi email/NIM secara *case-insensitive*.
* **Formulir Checkout PoS (`transaction_pos_controller.py`, `static/js/store_pos.js`)**:
  Validasi keranjang tidak kosong, pemilihan metode pembayaran, normalisasi kode voucher huruf kapital, penolakan voucher kedaluwarsa (`TELKOMHEMAT20`), dan pencegahan pembelian ganda produk yang sudah dimiliki.
* **Formulir Katalog Store Admin (`admin_controller.py`, `static/js/admin_store.js`)**:
  Validasi panjang nama produk minimum 3 karakter, deskripsi tidak kosong, harga nominal bulat non-negatif, pemeriksaan ekstensi berkas (`.pdf`, `.fnote`, `.notion`, `.markdown`, `.docx`, `.latex`), serta petunjuk ukuran berkas maksimal 50 MB pada antarmuka modal.
* **Laporan Uji Bug Final**:
  Hasil lengkap uji coba fungsional seluruh modul beserta daftar perbaikan bug terdokumentasi di [`docs/uji-coba-bug-final.md`](docs/uji-coba-bug-final.md).

---

## Desain Antarmuka dan Dokumen

Sistem antarmuka mengusung gaya *Editorial & Academic Minimalism* dengan dukungan Light Mode dan Dark Mode:

* **Palet Warna**: *Burgundy Rose* (`#7B3F4B`), *Warm Cream* (`#F7F3ED`), *Card Surface* (`#FFFCF8`), *Muted Border* (`#E8DFD8`), serta tema gelap (`#151314` / `#1F1B1D`).
* **Tipografi**: *Inter* untuk komponen navigasi/tabel/formulir dan *Newsreader* untuk judul serta tampilan editorial catatan/invoice.
* **Dokumen Referensi**:
  - [`docs/SKPL_Kelompok-5_PerancanganSoftware.docx (FINAL RESULT).pdf`](docs/SKPL_Kelompok-5_PerancanganSoftware.docx%20%28FINAL%20RESULT%29.pdf)
  - [`docs/uji-coba-bug-final.md`](docs/uji-coba-bug-final.md)
  - `docs/figma/` dan `docs/tugas/`

---

## Struktur Direktori

```text
flownote-ippl-tubes/
├── app/
│   ├── __init__.py                         # Factory aplikasi Flask, guard sesi, & context processor
│   ├── boundary/                           # Lapisan Boundary (Template HTML Jinja2)
│   │   ├── admin/                          # Panel manajemen DB & katalog store admin
│   │   ├── auth/                           # Login, registrasi, dan lupa kata sandi
│   │   ├── community/                      # Halaman komunitas & catatan dibagikan
│   │   ├── components/                     # Navbar, sidebar, modal, dan popover notifikasi
│   │   ├── dashboard/                      # Beranda ringkasan workspace
│   │   ├── notes/                          # Daftar notebook, semua catatan, editor, & tag
│   │   ├── planner/                        # To-Do List dan Kalender agenda
│   │   ├── settings/                       # Halaman pengaturan profil & preferensi tema
│   │   ├── store/                          # Katalog store, keranjang, checkout, & E-Receipt
│   │   └── base.html                       # Layout induk aplikasi
│   ├── controllers/                        # Lapisan Controller (14 Flask Blueprints & layanan bisnis)
│   ├── entities/                           # Lapisan Entity (18 kelas OOP pemetaan tabel MySQL)
│   └── utils/                              # Helper respons API, PDF E-Receipt, DB service, & security
├── backups/                                # Lokasi penyimpanan berkas backup .sql dari Admin
├── config/
│   └── settings.py                         # Konfigurasi aplikasi, cookie sesi, dan koneksi DB
├── database/
│   ├── migrations/
│   │   └── 01_create_tables.sql            # Skrip DDL 18 tabel relasional MySQL
│   ├── seeds/
│   │   └── 01_seed_data.sql                # Data awal pengujian untuk 18 tabel
│   └── connection.py                       # Pengelola koneksi PyMySQL (DictCursor)
├── docs/
│   ├── figma/                              # Aset mockup antarmuka Figma
│   ├── tugas/                              # Arsip tugas pekanan mata kuliah IPPL
│   ├── SKPL_Kelompok-5_PerancanganSoftware.docx (FINAL RESULT).pdf
│   └── uji-coba-bug-final.md               # Laporan pengujian browser, integrasi, & perbaikan bug
├── static/
│   ├── css/                                # Lembar gaya desain antarmuka & Dark Mode
│   ├── images/                             # Ilustrasi autentikasi dan ikon aplikasi
│   ├── js/                                 # Interaktivitas client-side & pemanggilan REST API
│   └── uploads/                            # Penyimpanan berkas lampiran media & template dinamis
├── .env.example                            # Template variabel lingkungan lokal/produksi
├── .gitignore                              # Aturan pengabaian berkas Git
├── README.md                               # Dokumentasi utama proyek
├── requirements.txt                        # Daftar dependensi Python (Flask, PyMySQL, Bcrypt, dll.)
└── run.py                                  # Entry point menjalankan server Flask
```

---

## Panduan Instalasi dan Deployment

### 1. Prasyarat Lingkungan

* Python 3.10 atau lebih baru
* MySQL 8.0+ atau MariaDB (misalnya via XAMPP, Laragon, atau MySQL Server)
* Dependensi Python pada `requirements.txt`: `Flask>=3.0.0`, `Werkzeug>=3.0.0`, `PyMySQL>=1.1.0`, `cryptography>=42.0.0`, `python-dotenv>=1.0.0`, dan `bcrypt>=4.1.0`

### 2. Instalasi Lokal

```powershell
git clone https://github.com/Rayne-20806/flownote-ippl-tubes.git
cd flownote-ippl-tubes

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Untuk Linux/macOS, aktifkan virtual environment lewat `source .venv/bin/activate`, lalu jalankan `pip install -r requirements.txt`.

### 3. Konfigurasi `.env`

Salin template `.env.example` menjadi `.env`:

```powershell
Copy-Item .env.example .env
```

Sesuaikan konfigurasi server, basis data MySQL, dan SMTP pada `.env`:

```ini
FLASK_APP=run.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=ganti_dengan_secret_key_acak_yang_kuat

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=flownote_db

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=noreply.flownote@gmail.com
SMTP_PASSWORD=your_app_password
```

### 4. Setup Basis Data MySQL

Buat database `flownote_db`, lalu impor DDL dan seed data melalui phpMyAdmin/MySQL Workbench atau terminal:

```powershell
# Windows PowerShell
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS flownote_db;"
Get-Content database/migrations/01_create_tables.sql | mysql -u root -p flownote_db
Get-Content database/seeds/01_seed_data.sql | mysql -u root -p flownote_db
```

```bash
# Git Bash / Linux / macOS
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS flownote_db;"
mysql -u root -p flownote_db < database/migrations/01_create_tables.sql
mysql -u root -p flownote_db < database/seeds/01_seed_data.sql
```

### 5. Menjalankan Server Lokal

```powershell
.\.venv\Scripts\python.exe run.py
```

Aplikasi dapat diakses di browser pada `http://127.0.0.1:5000`.

### 6. Catatan Hosting Produksi (Non-Statis)

Karena menggunakan backend Python Flask, session server-side, dan database relasional MySQL, aplikasi ini memerlukan platform hosting dinamis yang mendukung WSGI/Python + MySQL persisten (misalnya **PythonAnywhere**, **Railway + MySQL**, atau **VPS**), bukan hosting statis murni. Sebelum deploy produksi:
1. Atur `FLASK_DEBUG=0` dan gunakan `SECRET_KEY` acak yang aman.
2. Konfigurasikan variabel `DB_*` menuju instance MySQL produksi dan impor kedua berkas SQL pada `database/`.
3. Isi kredensial `SMTP_SERVER`, `SMTP_PORT`, `SMTP_USERNAME`, dan App Password pada `SMTP_PASSWORD` agar fitur pengiriman email *E-Receipt* (`FR-020`) berjalan aktif secara langsung.

---

## Kredensial Pengujian Bawaan

Sesuai SKPL (`FR-013`, `UC-08`) dan struktur tabel `Pengguna`, kolom yang tersedia pada database adalah `idPengguna`, `namaLengkap`, `email`, `passwordHash`, dan `tipeAkun` (tidak ada kolom *username* terpisah). Autentikasi pada halaman `/login` maupun `/forgot-password` menerima **Email** atau **Nama Lengkap** terdaftar beserta **Kata Sandi**:

| Peran Akun | ID Pengguna | Nama Lengkap | Email Login | Kata Sandi | Rute Awal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mahasiswa | `USR001` | `Ryan Muhamad Saputra` | `ryan@telkomuniversity.ac.id` | `password123` | `/dashboard` |
| Mahasiswa | `USR002` | `Rizky Al Kahfi` | `rizky@telkomuniversity.ac.id` | `password123` | `/dashboard` |
| Dosen | `USR005` | `Hafidh Nuruddin Akbar` | `hafidh@telkomuniversity.ac.id` | `password123` | `/dashboard` |
| Administrator | `ADM001` | `Administrator FlowNote` | `admin@flownote.ac.id` | `password123` | `/admin/database` |

---

## Tim Pengembang

Dikembangkan oleh **Kelompok 5 — Kelas S1IF-12-02**, Program Studi S1 Informatika, Fakultas Informatika, Telkom University:

| No | Nama Anggota | NIM |
| :---: | :--- | :---: |
| 1 | Ryan Muhamad Saputra | `103112400109` |
| 2 | Rizky Al Kahfi | `103112400104` |
| 3 | Dwi Rahayu Putra | `103112400094` |
| 4 | Rafael Aditya Nugroho | `103112400110` |
| 5 | Hafidh Nuruddin Akbar | `103112400117` |
