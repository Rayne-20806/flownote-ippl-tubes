<div align="center">

  <h1>📖 FlowNote Web Application (v2.0)</h1>
  <p><b>Web-Based Smart Academic Note-Taking, Planner, & Point of Sale (PoS) Digital Store</b></p>

  <p>
    <a href="#-tentang-proyek">Tentang Proyek</a> •
    <a href="#-arsitektur-sistem-bce">Arsitektur Sistem</a> •
    <a href="#-fitur-utama--use-case">Fitur &amp; Use Case</a> •
    <a href="#%EF%B8%8F-skema-basis-data-mysql">Basis Data</a> •
    <a href="#-pengujian-imk-negative-testing">Pengujian IMK</a> •
    <a href="#-desain-antarmuka--figma">Desain &amp; Dokumen</a> •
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

**FlowNote v2.0** adalah platform *smart academic workspace* terintegrasi berbasis web yang dirancang khusus untuk memfasilitasi sivitas akademika (Mahasiswa dan Dosen) dalam mencatat materi riset/kuliah, mengelola jadwal tugas harian, serta berkolaborasi dalam jaringan akademik kampus.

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

---

## 🚀 Fitur Utama & Use Case (SKPL-FN-V2.0)

Aplikasi mencakup **15 Use Cases (UC-01 s.d. UC-15)** yang dipetakan sebagai berikut:

| Use Case ID | Nama Use Case | Aktor | Rincian Fungsionalitas |
| :--- | :--- | :--- | :--- |
| **UC-01** | Mengelola Notebook | Mahasiswa, Dosen | Pengelompokan catatan ke dalam folder/buku catatan tematik dengan badge prodi dan deskripsi. |
| **UC-02** | Mengelola Catatan | Mahasiswa, Dosen | Pembuatan naskah catatan, pengeditan rich-text, pratinjau markdown, dan penghapusan catatan. |
| **UC-03** | Konfigurasi Sistem | Mahasiswa, Dosen | Pengaturan tema visual (*Light/Dark Mode*), preferensi bahasa, dan fitur auto-save naskah. |
| **UC-04** | Pencarian Catatan | Mahasiswa, Dosen | Pencarian cerdas teks catatan, filter notebook, dan pengurutan berkas. |
| **UC-05** | Mengelola Tag & Label | Mahasiswa, Dosen | Pengelompokan catatan dengan label warna kustom, pencarian berbasis tag, dan filter kategori. |
| **UC-06** | Mengelola To-Do List | Mahasiswa, Dosen | Manajemen daftar tugas akademik, sub-langkah pengerjaan, deadline, dan progress bar semester. |
| **UC-07** | Mengelola Kalender Agenda | Mahasiswa, Dosen | Penjadwalan perkuliahan mingguan, tenggat tugas riset, dan rekapitulasi agenda bulanan. |
| **UC-08** | Autentikasi Pengguna | Semua Aktor | Pendaftaran akun (Register), Login terenkripsi Bcrypt, Session Guard, dan Role-based Redirect. |
| **UC-09** | Katalog Digital Store | Mahasiswa, Dosen | Penjelajahan etalase template akademik, detail produk, dan lisensi modul berbayar. |
| **UC-10** | Keranjang Belanja (Cart) | Mahasiswa, Dosen | Penampung daftar template pilihan, modifikasi item keranjang, dan kalkulasi otomatis. |
| **UC-11** | Transaksi PoS & E-Receipt | Mahasiswa, Dosen | Validasi checkout, voucher promo, simulasi multi-kanal bayar, dan unduh bukti *E-Receipt* PDF. |
| **UC-12** | Komunitas & Teman | Mahasiswa, Dosen | Jaringan pertemanan sesama sivitas kampus terverifikasi SSO, permintaan teman, dan status online. |
| **UC-13** | Berbagi Catatan | Mahasiswa, Dosen | Pembagian hak baca catatan (*Read-Only*) antar rekan mahasiswa atau dosen pembimbing. |
| **UC-14** | Manajemen Database MySQL | Admin | Pembuatan arsip pencadangan instan `.sql` dan pemulihan skema basis data produksi MySQL. |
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
10. `TugasTodo`: Item daftar tugas akademik dilengkapi tenggat waktu, prioritas, dan status penyelesaian.
11. `JadwalKalender`: Agenda kegiatan akademik berbasis tanggal dan waktu pelaksanaan.
12. `ProdukDigital`: Katalog template akademik dan lisensi modul berbayar di Digital Store.
13. `Keranjang`: Penampung item belanja sementara pengguna sebelum sesi checkout PoS.
14. `TransaksiPoS`: Rekam jejak transaksi pembayaran digital, kanal bayar, dan status lunas.
15. `Voucher`: Kode kupon promosi dan persentase potongan harga belanja.
16. `Pertemanan`: Relasi jaringan sosial pertemanan antar pengguna berstatus verifikasi.
17. `AksesCatatanDibagi`: Hak akses izin membaca catatan yang dibagikan ke pengguna lain.
18. `LogBackup`: Catatan riwayat eksekusi pencadangan basis data yang dilakukan Administrator.

> Berkas DDL: `database/migrations/01_create_tables.sql`  
> Berkas DML (Seed Data): `database/seeds/01_seed_data.sql`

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

## 🎨 Desain Antarmuka & Dokumen

Desain antarmuka FlowNote v2.0 dirancang menggunakan filosofi **Editorial & Academic Minimalism** yang mengedepankan keterbacaan tinggi (*readability*), kenyamanan penulisan jangka panjang, dan konsistensi visual:

* **Palet Warna Utama**:
  * *Burgundy Rose* (`#7B3F4B`): Aksen primer institusional, tombol aksi utama, dan elemen aktif.
  * *Warm Cream Background* (`#F7F3ED`): Latar belakang editorial yang lembut bagi mata pengguna.
  * *Pure Card Canvas* (`#FFFCF8`): Latar belakang kartu modul dan panel navigasi.
  * *Muted Border* (`#E8DFD8`): Batas kontur pembatas yang halus dan bersih.
  * *Dark Mode Canvas* (`#1E1C24`): Ruang kerja gelap kontras tinggi untuk penulisan malam hari.
* **Tipografi**:
  * **Inter**: Font sans-serif modern untuk navigasi, tombol, tabel, dan form antarmuka.
  * **Newsreader**: Font serif klasik editorial untuk judul dokumen, kartu invoice, dan naskah catatan.
* **Direktori Dokumen Pendukung**:
  * 📁 **`docs/figma/`**: Tangkapan layar desain antarmuka (*High-Fidelity Mockup*) dari Figma.
  * 📁 **`docs/tugas/`**: Arsip berkas laporan tugas mingguan perkuliahan IPPL.
  * 📄 **`docs/SKPL_Kelompok-5_PerancanganSoftware.docx (FINAL RESULT).pdf`**: Dokumen SKPL resmi acuan sistem.

---

## 📁 Struktur Direktori

```text
flownote-ippl-tubes/
├── app/
│   ├── boundary/          # Template Jinja2 antarmuka web (UI)
│   ├── controllers/       # Logika bisnis & routing (Flask Blueprints)
│   ├── entities/          # Representasi objek domain basis data (OOP)
│   └── utils/             # Helper fungsi & utilitas keamanan Bcrypt
├── config/                # Konfigurasi aplikasi & database
├── database/
│   ├── migrations/        # Skrip DDL pembuatan 18 tabel relasional MySQL
│   ├── seeds/             # Skrip DML data awal seeder
│   └── connection.py      # Pengelola koneksi PyMySQL (DictCursor)
├── docs/
│   ├── figma/             # Tangkapan layar mockup desain UI Figma
│   ├── tugas/             # Arsip berkas laporan tugas pekanan
│   └── SKPL_...pdf        # Dokumen SKPL resmi kelompok
├── static/
│   ├── css/               # Lembar gaya tampilan (Design System)
│   └── js/                # Logika interaktivitas client-side (Vanilla JS)
├── .env.example           # Template variabel lingkungan sensitif
├── .gitignore             # Konfigurasi pengabaian berkas Git
├── README.md              # Dokumentasi utama proyek
├── requirements.txt       # Daftar dependensi pustaka Python
└── run.py                 # Entry point server Flask utama
```

---

## 🛠️ Panduan Instalasi & Menjalankan

### 1. Kloning Repositori & Persiapan Lingkungan
```powershell
# Kloning repositori proyek
git clone https://github.com/Rayne-20806/flownote-ippl-tubes.git
cd flownote-ippl-tubes

# Buat virtual environment Python
python -m venv .venv

# Pasang dependensi (Windows PowerShell — aman tanpa terkendala ExecutionPolicy)
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
> *Catatan Linux / macOS*: Aktifkan venv via `source .venv/bin/activate`, lalu jalankan `pip install -r requirements.txt`.

### 2. Konfigurasi Lingkungan (`.env`)
Salin berkas template `.env.example` menjadi `.env` di direktori *root*:
```powershell
# Windows (PowerShell):
Copy-Item .env.example .env
```
```bash
# Git Bash / Linux / macOS:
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
DB_PASSWORD=        # Kosongkan jika memakai XAMPP / Laragon bawaan tanpa password
DB_NAME=flownote_db
```

### 3. Setup Basis Data MySQL
Pastikan layanan MySQL aktif (XAMPP / Laragon / MySQL Server), lalu pilih salah satu cara berikut:

* **Opsi A — Melalui GUI (phpMyAdmin / MySQL Workbench — Paling Praktis)**:
  1. Buat database baru bernama `flownote_db`.
  2. Buka tab **Import**, pilih dan jalankan **`database/migrations/01_create_tables.sql`**.
  3. Ulangi **Import** untuk **`database/seeds/01_seed_data.sql`**.

* **Opsi B — Melalui Terminal**:
```powershell
# Windows (PowerShell — menggunakan pipe | karena PowerShell tidak mendukung <)
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS flownote_db;"
Get-Content database/migrations/01_create_tables.sql | mysql -u root -p flownote_db
Get-Content database/seeds/01_seed_data.sql | mysql -u root -p flownote_db
```
```bash
# Git Bash / CMD / Linux / macOS:
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS flownote_db;"
mysql -u root -p flownote_db < database/migrations/01_create_tables.sql
mysql -u root -p flownote_db < database/seeds/01_seed_data.sql
```

### 4. Menjalankan Aplikasi Web
Eksekusi server lokal aplikasi menggunakan interpreter Python di dalam `.venv`:
```powershell
# Windows (PowerShell)
.\.venv\Scripts\python.exe run.py
```
```bash
# Linux / macOS (atau jika .venv sudah aktif)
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
      <th width="10%" align="center">NO</th>
      <th width="55%">NAMA ANGGOTA</th>
      <th width="35%" align="center">NIM</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">1</td>
      <td>Ryan Muhamad Saputra</td>
      <td align="center">103112400109</td>
    </tr>
    <tr>
      <td align="center">2</td>
      <td>Rizky Al Kahfi</td>
      <td align="center">103112400104</td>
    </tr>
    <tr>
      <td align="center">3</td>
      <td>Dwi Rahayu Putra</td>
      <td align="center">103112400094</td>
    </tr>
    <tr>
      <td align="center">4</td>
      <td>Rafael Aditya Nugroho</td>
      <td align="center">103112400110</td>
    </tr>
    <tr>
      <td align="center">5</td>
      <td>Hafidh Nuruddin Akbar</td>
      <td align="center">103112400117</td>
    </tr>
  </tbody>
</table>

<hr />

<div align="center">
  <sub>© 2026 FlowNote Development Team — Telkom University. All rights reserved.</sub>
</div>
