<div align="center">

  <h1>📖 FlowNote Web Application (v2.0)</h1>
  <p><b>Web-Based Smart Academic Note-Taking, Planner, & Point of Sale (PoS) Digital Store</b></p>

  <p>
    <a href="#-tentang-proyek">Tentang Proyek</a> •
    <a href="#-arsitektur-sistem-bce">Arsitektur Sistem</a> •
    <a href="#-fitur-utama--use-case">Fitur &amp; Use Case</a> •
    <a href="#%EF%B8%8F-skema-basis-data-mysql">Basis Data</a> •
    <a href="#-pengujian-imk-negative-testing">Pengujian IMK</a> •
    <a href="#-desain-antarmuka--figma">Desain &amp; Figma</a> •
    <a href="#-struktur-direktori">Struktur Direktori</a> •
    <a href="#%EF%B8%8F-panduan-instalasi--menjalankan">Panduan Instalasi</a> •
    <a href="#-tim-pengembang">Tim Pengembang</a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Course-SE--IMPTEST%20(IPPL)-red?style=for-the-badge" alt="Course">
    <img src="https://img.shields.io/badge/Class-S1IF--12--02-blue?style=for-the-badge" alt="Class">
    <img src="https://img.shields.io/badge/Group-Group%205-green?style=for-the-badge" alt="Group">
    <img src="https://img.shields.io/badge/Institution-Telkom%20University-crimson?style=for-the-badge" alt="Telkom University">
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/Flask-2.3%2B-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask">
    <img src="https://img.shields.io/badge/MySQL-8.0%2B-4479A1?style=flat-square&logo=mysql&logoColor=white" alt="MySQL">
    <img src="https://img.shields.io/badge/Architecture-BCE%20Pattern-orange?style=flat-square" alt="BCE">
    <img src="https://img.shields.io/badge/Security-Bcrypt%20Hashed-darkgreen?style=flat-square" alt="Security">
  </p>

</div>

<hr />

## 📌 Tentang Proyek

**FlowNote v2.0** adalah platform *smart academic workspace* terintegrasi berbasis web yang dirancang khusus untuk memfasilitasi sivitas akademika (Mahasiswa dan Dosen) dalam mencatat, menstrukturkan materi riset/kuliah, mengelola jadwal tugas harian, dan berkolaborasi dalam jaringan akademik kampus.

Aplikasi ini dikembangkan untuk memenuhi Tugas Besar mata kuliah **Implementasi dan Pengujian Perangkat Lunak (IPPL)** program studi S1 Informatika di Telkom University. Berlandaskan dokumen spesifikasi kebutuhan **SKPL-FN-V2.0 (Revisi 002)**, FlowNote v2.0 mengintegrasikan:
1. **Core Workspace**: Manajemen Catatan berbasis Rich Text (*clean editorial*), Folder Notebook, Tagging bersarang, dan Lampiran Media.
2. **Academic Planner**: Manajemen prioritas tugas harian (*To-Do List*) dan pelacakan agenda perkuliahan (*Kalender Akademik*).
3. **Academic Collaboration**: Jejaring teman kampus terverifikasi SSO domain `.ac.id` serta pembagian catatan terproteksi (*Read-Only*).
4. **Digital Store & Point of Sale (PoS)**: Katalog template penelitian/perkuliahan resmi, kalkulasi keranjang, validasi voucher beasiswa, simulasi transaksi pembayaran instan, dan penerbitan *E-Receipt* resmi berstandar hash SHA-256.
5. **Administration Center**: Pemeliharaan basis data MySQL (*Backup & Recovery snapshot .sql*) serta pengelolaan inventaris katalog produk digital.

---

## 🏛️ Arsitektur Sistem (BCE)

FlowNote v2.0 dirancang menggunakan pola perancangan **Boundary-Controller-Entity (BCE)** untuk memastikan pemisahan tanggung jawab (*Separation of Concerns*), kemudahan pemeliharaan (*Maintainability*), dan keterujian perangkat lunak (*Testability*).

```
               ┌────────────────────────────────────────────────────────┐
               │                     AKTOR SISTEM                       │
               │             (Mahasiswa / Dosen / Admin)                │
               └──────────────────────────┬─────────────────────────────┘
                                          │  HTTP Request / Form Submit
                                          ▼
   ┌────────────────────────────────────────────────────────────────────────────┐
   │ 1. BOUNDARY LAYER (app/boundary/ & static/)                                │
   │    - Jinja2 HTML Templates (base.html, notes, planner, store, admin, dll.) │
   │    - UI Design System (static/css/: theme, layout, editor, store, dll.)    │
   │    - Client-Side Logic & Guard (static/js/: store_pos, todo, editor, dll.) │
   └──────────────────────────────────────┬─────────────────────────────────────┘
                                          │  Routing / Payload Data
                                          ▼
   ┌────────────────────────────────────────────────────────────────────────────┐
   │ 2. CONTROLLER LAYER (app/controllers/)                                     │
   │    - Flask Blueprints & Session Guards (@require_login, @admin_required)   │
   │    - Validasi Alur Bisnis, Autentikasi Bcrypt, & Orkes Transaksi PoS       │
   │    - Controller: auth, catatan, notebook, todo, calendar, store, admin, dll│
   └──────────────────────────────────────┬─────────────────────────────────────┘
                                          │  Data Manipulation / Query
                                          ▼
   ┌────────────────────────────────────────────────────────────────────────────┐
   │ 3. ENTITY LAYER (app/entities/ & database/)                                │
   │    - OOP Domain Classes (Pengguna, Catatan, Notebook, TransaksiPOS, dll.)   │
   │    - Database Connection Manager (database/connection.py - PyMySQL)        │
   │    - 18 Tabel Relasional MySQL (database/migrations/ & database/seeds/)    │
   └────────────────────────────────────────────────────────────────────────────┘
```

### Penjelasan 3 Lapisan BCE:
* **Boundary Layer (`app/boundary/`)**: Menangani seluruh antarmuka interaksi pengguna (*User Interface*). Menerapkan pewarisan layout template Jinja2 modular (`base.html` untuk pengguna dan tata letak khusus untuk Administrator) serta interaksi *client-side reactive* menggunakan JavaScript murni (Vanilla JS).
* **Controller Layer (`app/controllers/`)**: Bertindak sebagai koordinator logika bisnis. Setiap fungsi use case dikelompokkan ke dalam modul *Controller Blueprint* terpisah yang mengelola validasi payload, proteksi sesi (*Session Guard*), dan pengalihan hak akses (*Role-Based Redirection*).
* **Entity Layer (`app/entities/`)**: Mengenkapsulasi entitas data bisnis dalam bentuk kelas Python berorientasi objek yang berkorespondensi langsung satu-ke-satu dengan 18 tabel fisik basis data MySQL.

---

## 🚀 Fitur Utama & Use Case (SKPL-FN-V2.0)

Aplikasi mencakup **15 Use Cases (UC-01 s.d. UC-15)** yang dipetakan sebagai berikut:

| Use Case ID | Nama Use Case | Aktor | Rincian Fungsionalitas |
| :--- | :--- | :--- | :--- |
| **UC-01** | Registrasi Akun Baru | Mahasiswa, Dosen | Pendaftaran akun dengan validasi email kampus, nama lengkap, dan enkripsi kata sandi Bcrypt. |
| **UC-02** | Login Pengguna | Mahasiswa, Dosen, Admin | Autentikasi kredensial, proteksi sesi aktif, dan pengalihan otomatis berdasarkan peran. |
| **UC-03** | Konfigurasi Sistem | Mahasiswa, Dosen | Pengaturan tema visual (*Light/Dark Mode*), preferensi bahasa, dan fitur auto-save naskah. |
| **UC-04** | Mengelola Catatan | Mahasiswa, Dosen | Pembuatan, pengeditan rich-text, pratinjau markdown, pencarian cerdas, dan penghapusan catatan. |
| **UC-05** | Mengelola Tag & Label | Mahasiswa, Dosen | Pengelompokan catatan dengan label warna kustom, pencarian berbasis tag, dan filter kategori. |
| **UC-06** | Mengelola To-Do List | Mahasiswa, Dosen | Manajemen daftar tugas akademik, sub-langkah pengerjaan, deadline, dan progress bar semester. |
| **UC-07** | Mengelola Kalender Agenda | Mahasiswa, Dosen | Penjadwalan perkuliahan mingguan, tenggat tugas riset, dan rekapitulasi agenda bulanan. |
| **UC-08** | Autentikasi & Role Guard | Semua Aktor | Mekanisme pembatasan akses route dan tombol logout penghapus sesi kerja pengguna. |
| **UC-09** | Mengelola Notebook | Mahasiswa, Dosen | Pengelompokan catatan ke dalam folder/buku catatan tematik dengan badge prodi dan deskripsi. |
| **UC-10** | Menampilkan Isi Notebook | Mahasiswa, Dosen | Pratinjau daftar catatan terstruktur di dalam folder notebook spesifik. |
| **UC-11** | Transaksi Digital Store | Mahasiswa, Dosen | Katalog template riset, kalkulasi diskon voucher, checkout PoS, dan penerbitan *E-Receipt* PDF. |
| **UC-12** | Komunitas & Teman | Mahasiswa, Dosen | Jaringan pertemanan sesama sivitas kampus terverifikasi SSO, permintaan teman, dan status online. |
| **UC-13** | Berbagi Catatan | Mahasiswa, Dosen | Pembagian hak baca catatan (*Read-Only*) antar rekan mahasiswa atau dosen pembimbing. |
| **UC-14** | Backup & Recovery Basis Data | Admin | Pembuatan arsip pencadangan instan `.sql` dan pemulihan skema basis data produksi MySQL. |
| **UC-15** | Kelola Katalog Produk Store | Admin | Manajemen inventaris produk digital, penambahan template baru, pengunggahan berkas, dan filter status. |

---

## 🗄️ Skema Basis Data (MySQL)

Arsitektur data FlowNote v2.0 mengelola **18 tabel relasional** berbasis mesin penyimpanan `InnoDB`, pengodean karakter `utf8mb4`, dan aturan integritas referensial `ON DELETE CASCADE` serta `ON UPDATE CASCADE`:

1. `Pengguna`: Master data identitas akun pengguna, email terindeks unik, hash password, dan tipe peran.
2. `MahasiswaDosen`: Data profil akademik sivitas (program studi dan referensi notebook utama).
3. `Admin`: Entitas hak akses administrator root, kode akses khusus, dan log terakhir login.
4. `Konfigurasi`: Preferensi personalisasi pengguna (tema antarmuka, bahasa, flag auto-save).
5. `Notebook`: Direktori folder buku catatan untuk mengelompokkan arsip tulisan.
6. `Catatan`: Entitas dokumen naskah (judul, konten teks, status pin/arsip, slug URL).
7. `EditorTeks`: Pengaturan status sesi dokumen pada antarmuka penulisan teks.
8. `LampiranMedia`: Rekam berkas lampiran (gambar/dokumen pendukung catatan).
9. `Tag`: Entitas kategori label atau taksonomi catatan.
10. `CatatanTag`: Tabel asosiasi relasi banyak-ke-banyak (*many-to-many*) antara Catatan dan Tag.
11. `TugasTodo`: Item daftar tugas akademik dilengkapi tenggat waktu, prioritas, dan status penyelesaian.
12. `JadwalKalender`: Agenda kegiatan akademik berbasis tanggal dan waktu pelaksanaan.
13. `Pertemanan`: Relasi jaringan sosial pertemanan antar pengguna berstatus verifikasi.
14. `AksesCatatanDibagi`: Hak akses izin membaca catatan yang dibagikan ke pengguna lain.
15. `ProdukDigital`: Katalog template akademik dan lisensi modul berbayar di Digital Store.
16. `Keranjang`: Penampung item belanja sementara pengguna sebelum sesi checkout PoS.
17. `Voucher`: Kode kupon promosi dan persentase potongan harga belanja.
18. `TransaksiPOS`: Rekam jejak transaksi pembayaran digital, kanal bayar, dan status lunas.
19. `LogBackup`: Catatan riwayat eksekusi pencadangan basis data yang dilakukan Administrator.

> Berkas DDL tersedia di: `database/migrations/01_create_tables.sql`  
> Berkas DML (Seed Data) tersedia di: `database/seeds/01_seed_data.sql`

---

## 🛡️ Pengujian IMK (Negative Testing Form)

FlowNote v2.0 telah lolos verifikasi **21 skenario Negative Testing Form IMK** (*Interaksi Manusia dan Komputer*) yang dirancang secara defensif pada 3 formulir krusial:

* **Skenario Formulir Autentikasi (`AUTH 01` – `AUTH 06`)**:
  Pengujian kombinasi input kosong, format email non-institusi, panjang password tidak memenuhi standar (< 8 karakter), ketidakcocokan konfirmasi sandi, dan proteksi duplikasi email saat registrasi.
* **Skenario Formulir Transaksi Checkout PoS (`POS 01` – `POS 07`)**:
  Pengujian transaksi tanpa metode pembayaran, keranjang kosong, kode voucher kedaluwarsa/tidak valid, format voucher huruf kecil (otomatis dinormalisasi kapital), sesi transaksi kedaluwarsa (*timeout protection*), dan kegagalan simulasi gerbang pembayaran.
* **Skenario Formulir Katalog Admin (`ADM 01` – `ADM 08`)**:
  Pengujian input harga negatif, nominal harga nol, judul produk terlalu pendek (< 5 karakter), deskripsi kosong, kategori belum dipilih, format file tidak didukung (menolak `.exe`, `.mp4`, `.zip`), dan penanganan berkas unggahan berukuran melebihi batas (maks. 50 MB).

---

## 🎨 Desain Antarmuka & Figma

Desain antarmuka FlowNote v2.0 dirancang menggunakan filosofi **Editorial & Academic Minimalism** yang mengedepankan keterbacaan tinggi (*readability*), kenyamanan sesi penulisan jangka panjang, dan konsistensi visual:

* **Palet Warna Utama**:
  * *Burgundy Rose* (`#7B3F4B`): Aksen primer institusional, tombol aksi utama, dan kartu aktif.
  * *Warm Cream Background* (`#F7F3ED`): Latar belakang editorial yang lembut bagi mata pengguna.
  * *Pure Card Canvas* (`#FFFCF8`): Latar belakang kartu modul dan panel navigasi.
  * *Muted Border* (`#E8DFD8`): Batas kontur pembatas yang halus dan bersih.
  * *Dark Mode Canvas* (`#1E1C24`): Ruang kerja gelap kontras tinggi untuk kenyamanan penulisan malam hari.
* **Tipografi**:
  * **Inter**: Font sans-serif modern untuk hierarki navigasi, tombol, tabel, dan elemen antarmuka mikro.
  * **Newsreader**: Font serif klasik editorial untuk judul dokumen, kartu invoice, dan naskah catatan.
* **Dokumentasi Rancangan UI**:
  Seluruh tangkapan layar antarmuka *High-Fidelity* dari Figma dikelompokkan pada direktori:
  📁 **`docs/figma/`**

---

## 📁 Struktur Direktori

```text
flownote-ippl-tubes/
├── app/
│   ├── boundary/                       # Lapisan Antarmuka (Jinja2 HTML Templates)
│   │   ├── admin/                      # UI Panel Administrator (Backup & Katalog Store)
│   │   │   ├── admin_dashboard.html    # Halaman Kelola Katalog Store (UC-15)
│   │   │   └── backup_recovery.html    # Halaman Manajemen Database MySQL (UC-14)
│   │   ├── auth/                       # UI Autentikasi Pengguna
│   │   │   ├── login.html              # Formulir Masuk Akun (UC-02)
│   │   │   └── register.html           # Formulir Pendaftaran Akun (UC-01)
│   │   ├── community/                  # UI Komunitas & Jejaring Teman
│   │   │   └── friends.html            # Halaman Daftar Teman & Permintaan (UC-12)
│   │   ├── components/                 # Komponen Antarmuka Modular & Reusable
│   │   │   ├── modal_create_note.html  # Modal Dialog Tambah Catatan Baru
│   │   │   ├── modal_share.html        # Modal Bagikan Catatan ke Rekan (UC-13)
│   │   │   ├── navbar.html             # Topbar Navigasi Global
│   │   │   ├── popover_notifications.html # Dropdown Popover Notifikasi Cerdas
│   │   │   └── sidebar.html            # Sidebar Navigasi Menu Pengguna
│   │   ├── dashboard/                  # UI Halaman Utama Ruang Kerja
│   │   │   └── dashboard.html          # Beranda Ringkasan Aktivitas
│   │   ├── notes/                      # UI Pengorganisasian & Penulisan Catatan
│   │   │   ├── all_notes.html          # Halaman Galeri Semua Catatan & Filter (UC-04)
│   │   │   ├── editor.html             # Rich-Text Editor Naskah Catatan (UC-02)
│   │   │   ├── notebook_detail.html    # Isi Direktori Folder Notebook (UC-10)
│   │   │   ├── notebooks.html          # Manajemen Daftar Buku Catatan (UC-09)
│   │   │   └── tags.html               # Manajemen Tag & Taksonomi Catatan (UC-05)
│   │   ├── planner/                    # UI Manajemen Produktivitas
│   │   │   ├── calendar.html           # Kalender & Jadwal Agenda Kuliah (UC-07)
│   │   │   └── todo.html               # Daftar Tugas To-Do List Harian (UC-06)
│   │   ├── settings/                   # UI Preferensi Pengguna
│   │   │   └── settings.html           # Konfigurasi Tema & Profil Akun (UC-03)
│   │   ├── store/                      # UI Digital Store & Point of Sale (PoS)
│   │   │   ├── cart.html               # Halaman Keranjang Belanja PoS
│   │   │   ├── checkout.html           # Halaman Pembayaran & Validasi Transaksi
│   │   │   ├── product_list.html       # Katalog Template Digital Store (UC-11)
│   │   │   └── receipt.html            # Bukti Pembayaran E-Receipt Resmi (UC-11)
│   │   └── base.html                   # Master Layout Template Sivitas Akademika
│   │
│   ├── controllers/                    # Lapisan Logika Bisnis & Routing (Flask Blueprints)
│   │   ├── admin_controller.py         # Controller Navigasi & Operasional Admin
│   │   ├── admin_maintenance_controller.py # Controller Backup & Restore Basis Data
│   │   ├── auth_controller.py          # Controller Autentikasi, Bcrypt, & Session Guard
│   │   ├── calendar_controller.py      # Controller Agenda & Jadwal Kalender
│   │   ├── catatan_controller.py       # Controller CRUD & Pencarian Catatan
│   │   ├── config_controller.py        # Controller Konfigurasi & Personalisasi Akun
│   │   ├── friend_controller.py        # Controller Hubungan Pertemanan Kampus
│   │   ├── notebook_controller.py      # Controller Folder & Kategori Notebook
│   │   ├── search_controller.py        # Controller Pencarian Global Terpadu
│   │   ├── share_notes_controller.py   # Controller Hak Akses Berbagi Catatan
│   │   ├── store_controller.py         # Controller Katalog Digital Store & E-Receipt
│   │   ├── tag_controller.py           # Controller Manajemen Tag Catatan
│   │   ├── todo_controller.py          # Controller Pengelolaan Tugas To-Do
│   │   └── transaction_pos_controller.py # Controller Pemrosesan Transaksi PoS
│   │
│   ├── entities/                       # Lapisan Domain Data (OOP Models)
│   │   ├── admin.py                    # Entitas Akun Administrator
│   │   ├── akses_catatan_dibagi.py     # Entitas Hak Izin Akses Baca
│   │   ├── catatan.py                  # Entitas Naskah Catatan
│   │   ├── editor_teks.py              # Entitas Status Sesi Editor Teks
│   │   ├── jadwal_kalender.py          # Entitas Agenda Kegiatan Kalender
│   │   ├── keranjang.py                # Entitas Item Keranjang Belanja
│   │   ├── konfigurasi.py              # Entitas Preferensi Pengguna
│   │   ├── lampiran_media.py           # Entitas Berkas Lampiran Catatan
│   │   ├── log_backup.py               # Entitas Catatan Riwayat Snapshot DB
│   │   ├── mahasiswa_dosen.py          # Entitas Data Akademik Sivitas
│   │   ├── notebook.py                 # Entitas Folder Buku Catatan
│   │   ├── pengguna.py                 # Entitas Master Akun Pengguna
│   │   ├── pertemanan.py               # Entitas Jaringan Teman Kampus
│   │   ├── produk_digital.py           # Entitas Produk & Template Digital
│   │   ├── tag.py                      # Entitas Label & Kategori Tag
│   │   ├── transaksi_pos.py            # Entitas Transaksi Pembayaran PoS
│   │   ├── tugas_todo.py               # Entitas Item Tugas & Sub-langkah
│   │   └── voucher.py                  # Entitas Diskon & Voucher Promo
│   │
│   ├── utils/                          # Helper Utilitas & Keamanan
│   │   ├── helpers.py                  # Formatting Data & Response Helpers
│   │   └── security.py                 # Enkripsi & Verifikasi Kata Sandi Bcrypt
│   └── __init__.py                     # Application Factory & Blueprint Registration
│
├── config/                             # Pengaturan & Variabel Lingkungan
│   ├── settings.py                     # Kelas Konfigurasi Flask & Database
│   └── __init__.py
│
├── database/                           # Skrip Pengelolaan Basis Data MySQL
│   ├── migrations/
│   │   └── 01_create_tables.sql        # DDL Pembuatan 18 Tabel Relasional
│   ├── seeds/
│   │   └── 01_seed_data.sql            # DML Seeder Akun, Produk, & Contoh Data
│   └── connection.py                   # PyMySQL Connector Manager (DictCursor)
│
├── docs/                               # Dokumentasi Teknis & Hasil Perancangan
│   ├── figma/                          # Tangkapan Layar Mockup Desain UI Figma (.gitkeep)
│   └── SKPL_Kelompok-5_PerancanganSoftware.docx (FINAL RESULT).pdf # Dokumen SKPL Resmi
│
├── static/                             # Aset Statis Antarmuka
│   ├── css/                            # Lembar Gaya Desain (CSS3)
│   │   ├── admin.css                   # Gaya Khusus Panel Administrator
│   │   ├── community.css               # Gaya Halaman Komunitas & Teman
│   │   ├── dashboard.css               # Gaya Beranda & Ringkasan Metrik
│   │   ├── editor.css                  # Gaya Rich Text Editor & Toolbar
│   │   ├── layout.css                  # Gaya Grid Layout, Topbar, & Popover
│   │   ├── login.css                   # Gaya Formulir Masuk & Daftar Akun
│   │   ├── notebooks.css               # Gaya Galeri Folder Notebook & Detail
│   │   ├── planner.css                 # Gaya Kalender & Kartu To-Do List
│   │   ├── settings.css                # Gaya Formulir Pengaturan & Tema
│   │   ├── store.css                   # Gaya Katalog Store, Checkout, & E-Receipt
│   │   ├── tags.css                    # Gaya Panel Kelola Tag & Badges
│   │   └── theme.css                   # Variabel Warna, Spasi, & Font Design System
│   └── js/                             # Logika Interaktivitas Sisi Klien (Vanilla JS)
│       ├── admin_database.js           # Interaksi Backup, Restore, & Log Filter
│       ├── admin_store.js              # Interaksi Tambah Produk & Validasi ADM
│       ├── calendar.js                 # Navigasi Kalender, Agenda, & Modal Jadwal
│       ├── community_share.js          # Aksi Teman, Filter Tab, & Modal Berbagi
│       ├── dashboard.js                # Interaktivitas Kartu Beranda
│       ├── editor.js                   # Toolbar Editor, Format Teks, & Auto-save
│       ├── notebooks.js                # Modal Folder, Grid/List, & Filter Notebook
│       ├── notifications.js            # Kontrol Popover Lonceng & Filter Tab
│       ├── settings.js                 # Toggle Tema Gelap & Penyimpanan Preferensi
│       ├── store_pos.js                # Manajemen Keranjang, Checkout POS, & E-Receipt
│       ├── tags.js                     # Pembuatan Tag, Filter Warna, & Penghapusan
│       └── todo.js                     # Checklist Tugas, Sub-steps, & Progres Semester
│
├── .env.example                        # Template Variabel Lingkungan Sensitif
├── .gitignore                          # Konfigurasi Pengabaian Berkas Git
├── README.md                           # Dokumentasi Komprehensif Proyek
├── requirements.txt                    # Daftar Dependensi Pustaka Python
└── run.py                              # Entry Point Runner Server Flask Utama
```

---

## 🛠️ Panduan Instalasi & Menjalankan

### 1. Prasyarat Sistem
* **Python**: Versi 3.10 atau lebih baru terpasang di sistem operasi.
* **MySQL Server**: Versi 8.0 atau MariaDB 10.4+ yang sedang aktif.
* **Git**: Terpasang untuk *cloning* repositori.

### 2. Kloning Repositori & Persiapan Lingkungan
```bash
# Kloning repositori proyek
git clone https://github.com/username/flownote-ippl-tubes.git
cd flownote-ippl-tubes

# Buat virtual environment Python
python -m venv .venv

# Aktifkan virtual environment
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# Pasang seluruh dependensi yang diperlukan
pip install -r requirements.txt
```

### 3. Konfigurasi Lingkungan (`.env`)
Salin berkas template `.env.example` menjadi `.env` di direktori *root*:
```bash
cp .env.example .env
```
Sesuaikan kredensial koneksi basis data MySQL lokal Anda pada `.env`:
```ini
FLASK_APP=run.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=flownote_secret_academic_key_2026

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=password_mysql_anda
DB_NAME=flownote_db
```

### 4. Setup Basis Data MySQL
Jalankan migrasi pembuatan tabel (DDL) dan penyisipan data awal (DML) ke dalam MySQL:
```bash
# Masuk ke MySQL CLI atau gunakan MySQL Workbench / phpMyAdmin:
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS flownote_db;"

# Impor struktur tabel (DDL)
mysql -u root -p flownote_db < database/migrations/01_create_tables.sql

# Impor data seed awal (DML)
mysql -u root -p flownote_db < database/seeds/01_seed_data.sql
```

### 5. Menjalankan Aplikasi Web
Eksekusi server lokal aplikasi:
```bash
python run.py
```
Akses aplikasi melalui peramban web pada alamat:  
👉 **http://127.0.0.1:5000**

---

### 🔑 Kredensial Uji Coba Bawaan

| Peran Akun | Alamat Email | Kata Sandi | Halaman Default |
| :--- | :--- | :--- | :--- |
| **Mahasiswa** | `ryan@telkomuniversity.ac.id` | `password123` | `/dashboard` (Beranda Ruang Kerja) |
| **Dosen** | `hafidh@telkomuniversity.ac.id` | `password123` | `/dashboard` (Beranda Ruang Kerja) |
| **Administrator** | `admin@flownote.ac.id` | `password123` | `/admin/database` (Panel Pemeliharaan) |

---

## 👥 Tim Pengembang

Proyek ini dikembangkan oleh **Kelompok 5 — Kelas S1IF-12-02**, Program Studi S1 Informatika, Fakultas Informatika, Telkom University:

<table>
  <thead>
    <tr>
      <th width="8%" align="center">No</th>
      <th width="35%">Nama Anggota</th>
      <th width="22%" align="center">NIM</th>
      <th width="35%">Fokus &amp; Peran Pengembangan</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">1</td>
      <td><b>Ryan Muhamad Saputra</b></td>
      <td align="center"><code>103112400109</code></td>
      <td>Full-Stack Architecture, BCE Controller, &amp; PoS Engine</td>
    </tr>
    <tr>
      <td align="center">2</td>
      <td><b>Rizky Al Kahfi</b></td>
      <td align="center"><code>103112400104</code></td>
      <td>Database DDL/DML, Entity Modeling, &amp; Backend Logic</td>
    </tr>
    <tr>
      <td align="center">3</td>
      <td><b>Dwi Rahayu Putra</b></td>
      <td align="center"><code>103112400094</code></td>
      <td>UI/UX Design System, High-Fidelity Mockup, &amp; Styling</td>
    </tr>
    <tr>
      <td align="center">4</td>
      <td><b>Rafael Aditya Nugroho</b></td>
      <td align="center"><code>103112400110</code></td>
      <td>Software Testing (Negative Testing IMK) &amp; QA Analysis</td>
    </tr>
    <tr>
      <td align="center">5</td>
      <td><b>Hafidh Nuruddin Akbar</b></td>
      <td align="center"><code>103112400117</code></td>
      <td>System Documentation, SKPL Analysis, &amp; Integration</td>
    </tr>
  </tbody>
</table>

<hr />

<div align="center">
  <sub>© 2026 FlowNote Development Team — Telkom University. All rights reserved.</sub>
</div>
