# 🧪 Laporan Uji Coba, Live E2E Browser QA, & Kesiapan Integrasi — FlowNote v2.0

* **Tanggal Audit**: 28 November 2026
* **Lingkungan Uji**:
  1. **Live Interactive Browser E2E** via Chrome DevTools pada `http://127.0.0.1:5000`
  2. **Backend Flask Test Client & MySQL Lokal** (`app.test_client()`)
  3. **Node.js CLI Syntax Audit** (`node --check`)
* **Status Sistem**: **Full GUI Client-Side (15 Use Case)** + **Autentikasi Full-Stack MySQL (`UC-08`)**
* **Tujuan Dokumen**: Menemukan bug runtime JS, kecacatan visual (*Dark Mode*/kontras/layout), link mati, dan kesenjangan integrasi database sebelum **Presentasi UI** dan fase **Full Integrasi MySQL**.

---

## 📊 1. Ringkasan Hasil Pengujian Otomatis

### A. Live Interactive Browser E2E (`http://127.0.0.1:5000`)

| Skenario Uji Browser | Status | Temuan Kunci Langsung |
| :--- | :---: | :--- |
| **1. Auth (`/login`) & Favicon** | **PARTIAL PASS** | Favicon `.svg` & `.ico` termuat `200`/`304`; negative login `401` tampil; login Mahasiswa redirect ke `/dashboard`. *Celah*: `Lupa password?` (`href="#"`) mati, SSO memakai `alert()` bawaan. |
| **2. Dashboard & Navbar Global** | **PARTIAL PASS** | Popover Notifikasi (4 tab filter + *Tandai semua dibaca*) & modal `+ Catatan Baru` berjalan baik. *Celah*: tombol `?` dan *Search Global* topbar mati di dashboard; link `Lihat Semua` & `Buka` masih `#`; `+ Tambah Tugas` memanggil `alert()`. |
| **3. Workspace Catatan & Notebook** | **PARTIAL PASS** | `/notebooks`, `/notebooks/kuliah` (Grid/List toggle), dan `/notes/<slug>` (Editor + Modal Share) berjalan lancar. **BUG KRITIS di `/notes`**: Search, filter chip, dan sort melempar `Uncaught ReferenceError` karena `editor.js` belum dimuat di `all_notes.html`. |
| **4. Planner & Tag (`/todo`, `/calendar`, `/tags`)** | **PASS** | Tambah/centang tugas, ubah tanggal agenda + modal jadwal, filter/tambah tag berjalan mulus. *Catatan minor*: bar progres `/todo` tidak langsung update saat menambah item baru (baru update saat item dicentang). |
| **5. Alur Digital Store E2E & E-Receipt** | **PARTIAL PASS** | Gambar katalog, modal detail, keranjang, checkout timer & validasi error `POS`, serta halaman `/store/receipt` (single-line email & harga rapi) berhasil. *Celah*: voucher default `FLOWMAHASISWA10` ditolak (`store_pos.js` pakai `FLOWNOTE10`), baris diskon tidak tampil di `/store/receipt` (`discount` vs `discountAmount`), tabel riwayat tetap statis. |
| **6. Komunitas, Pengaturan, & Uji Dark Mode** | **FAIL (Dark Mode)** | Fitur Komunitas (`Terima` Dwi Rahayu, filter `Online`, modal Share) lulus. **BUG KRITIS Dark Mode**: di 9 halaman, sidebar/topbar tetap krem terang, teks heading gelap di atas background gelap (kontras `1.04–1.22`), & input `/notes` menjadi teks hitam di atas hitam. |
| **7. Panel Admin (`/admin/database`, `/admin/store`)** | **PASS** | Login Admin redirect ke `/admin/database`; Generate Backup (`.sql`), filter log, validasi negatif `ADM` (harga negatif, nama pendek, file kosong), dan Logout berjalan sempurna tanpa error konsol. |

### B. Backend, Aset, & Validasi Kode

| Kategori Pengujian | Cakupan | Hasil | Rincian |
| :--- | :--- | :---: | :--- |
| **Ketersediaan Rute & Aset Statis** | 18 rute utama + 5 ikon favicon | **LULUS (23/23)** | Seluruh rute GET dan seluruh gambar/CSS/JS statis merespons `200 OK` (0 broken images, 0 horizontal overflow `scrollWidth === clientWidth`). |
| **Session Guard & Role RBAC** | Akses Guest & Mahasiswa ke rute Admin | **LULUS (8/8)** | Guest ke rute privat redirect `302 /login`; Mahasiswa ke `/admin/*` ditolak `302 /dashboard`. |
| **Uji Auth Live MySQL (`AUTH 01–06`)** | `POST /login` & `POST /register` | **LULUS (6/6)** | Validasi password kosong/salah (`401`), duplikat email & sandi &lt; 8 karakter (`400`), redirect role valid (`302`). |
| **Sintaksis JS (`node --check`)** | Seluruh 13 berkas `.js` | **LULUS (13/13)** | 0 galat sintaksis pada seluruh berkas JavaScript. |

---

## 🐛 2. Daftar Bug & Celah Terkonfirmasi (Lengkap dengan Root Cause)

### 🔴 A. Prioritas KRITIS / TINGGI (Wajib Perbaikan Sebelum Presentasi UI)

| Kode | Lokasi Persis | Deskripsi Bug & Bukti Konsol / Browser | Root Cause Teknis | Saran Perbaikan |
| :--- | :--- | :--- | :--- | :--- |
| **BUG-01** | **Halaman Semua Catatan (`/notes`)**<br>`app/boundary/notes/all_notes.html` | Ketik di search, klik chip (`Kuliah`, `Tugas`), dan ganti dropdown sort di `/notes` gagal total dengan konsol error:<br>• `Uncaught ReferenceError: filterAllNotesClientSide is not defined`<br>• `Uncaught ReferenceError: selectFolderChip is not defined`<br>• `Uncaught ReferenceError: sortAllNotesClientSide is not defined` | Ketiga fungsi JS tersebut berada di `static/js/editor.js` (baris 52–108), namun `all_notes.html` tidak menyertakan `{% block extra_js %}<script src="/static/js/editor.js"></script>{% endblock %}`. | Tambahkan `<script src="/static/js/editor.js"></script>` di `{% block extra_js %}` pada `all_notes.html` (atau pindahkan ke skrip khusus daftar catatan). |
| **BUG-02** | **Mode Gelap (*Dark Mode*) Lintas 9 Halaman**<br>`static/css/layout.css` L7–20 & CSS modul | Saat *Mode Gelap* diaktifkan:<br>1) Sidebar & topbar tetap terang (`rgb(255, 252, 248)`).<br>2) Heading `H1`/`H2` & isi kartu E-Receipt bertabrakan warna gelap di atas gelap (**rasio kontras `1.04–1.22`**, nyaris tak terbaca).<br>3) Di `/notes`, background tetap krem tetapi `<input>` & `<select>` menjadi **teks hitam di atas background hitam**.<br>4) 131 aturan latar terang *hardcoded* tersebar di 9 file CSS modul. | 1) `base.html` memuat `layout.css` **setelah** `theme.css`. Di `layout.css` baris 7–20 terdapat blok `:root` dengan spesifisitas `(0,1,0)` yang menimpa balik `[data-theme="dark"]` dari `theme.css` ke warna terang.<br>2) `store.css` L2548 ada spasi `[data-theme= dark]` dan belum men-style teks/heading saat gelap.<br>3) 9 CSS modul belum memiliki aturan `[data-theme="dark"]`. | Pindahkan/hapus deklarasi `:root` duplikat di `layout.css` agar `[data-theme="dark"]` di `theme.css` menang, perbaiki warna teks heading & `<select>` pada mode gelap, dan tambahkan override gelap di `store.css` & CSS modul. |
| **BUG-03** | **Voucher & Baris Diskon E-Receipt**<br>`static/js/store_pos.js` L631, L768, L851–853 | 1) Input voucher `flowmahasiswa10` ditolak (`Kode voucher tidak ditemukan`), padahal kode tersebut tampil sebagai referensi di UI E-Receipt (`FLOWMAHASISWA10`). Kode aktif di JS adalah `FLOWNOTE10` / `TELKOM20`.<br>2) Setelah checkout pakai `FLOWNOTE10`, **baris potongan harga di `/store/receipt` tersembunyi** (`height: 0`), sehingga tampil Subtotal `Rp 45.000` dan Total `Rp 40.500` tanpa keterangan diskon. | 1) Ketidaksinkronan nama kode promo di `receipt.html` vs `store_pos.js` L768.<br>2) Fungsi `calculateTotal()` mengembalikan key **`discountAmount`**, sedangkan `orderRecord` (L851) membaca **`totalData.discount`** (`undefined`). | Dukung `FLOWMAHASISWA10` sebagai alias `FLOWNOTE10` (diskon 10%) dan perbaiki `discount: totalData.discountAmount` pada `orderRecord` di `store_pos.js` L851. |
| **BUG-04** | **Link & Tombol Mati di Dashboard**<br>`app/boundary/dashboard/dashboard.html` L56, L95, L129, L165, L240 | Link `Lihat Semua →` dan ke-3 tombol `Buka` di *Catatan Terakhir* masih `href="#"` (hanya mengubah URL ke `/dashboard#`). Tombol `+ Tambah Tugas Baru` memanggil `alert()` native. | Belum diarahkan ke rute halaman modul yang sudah selesai. | Arahkan `Lihat Semua →` ke `/notes`, tombol `Buka` ke `/notes/tugas-implementasi-ppl` (atau slug masing-masing), dan `+ Tambah Tugas` ke `/todo`. |
| **BUG-05** | **Navbar Topbar Global**<br>`app/boundary/components/navbar.html` L12, L18, L41 | 1) Ikon **`?` (`Bantuan`)** mati saat diklik.<br>2) Kotak **Search Global** di topbar menerima ketikan & `Enter` tanpa efek apa pun di mayoritas halaman.<br>3) Klik **Avatar** langsung eksekusi `/logout` tanpa menu dropdown/konfirmasi. | Belum dipasang handler JS global pada `navbar.html` dan avatar langsung dibungkus `<a href="/logout">`. | Tambahkan popover/modal Bantuan di `?`, arahkan submit *Enter* search topbar ke `/notes?q=...`, dan ganti klik Avatar menjadi dropdown menu (*Pengaturan* & *Keluar*). |

### 🟡 B. Prioritas MENENGAH & MINOR (Polishing & Ketahanan Demo)

| Kode | Lokasi Persis | Deskripsi Temuan | Rekomendasi Perbaikan |
| :--- | :--- | :--- | :--- |
| **BUG-06** | **Riwayat Transaksi E-Receipt Statis**<br>`app/boundary/store/receipt.html`, `store_pos.js` | Transaksi baru yang berhasil dibayar (`TRX...`) muncul di invoice utama, namun belum masuk ke tabel *Riwayat Transaksi Akademik Anda* di bagian bawah (tetap statis 3 baris `TRX001–TRX003`). | Simpan riwayat order ke array `localStorage` (`flownote_order_history`) dan render baris teratas pada tabel riwayat di `initReceiptPage()`. |
| **BUG-07** | **Default Pilihan Radio Checkout & Alert Modal Lama**<br>`app/boundary/store/checkout.html` L293, L145 | 1) Opsi `QRIS` sudah terpilih default saat masuk halaman (untuk memicu error metode kosong, user harus men-deselect terlebih dahulu).<br>2) Link `Kepatuhan Lisensi` (`href="#"`) mati & modal lama `#successPaymentModal` masih berisi `alert()`. | Konsistensikan status awal pembayaran atau sediakan toast konfirmasi lisensi tanpa `alert()`. |
| **BUG-08** | **Progres Semester `/todo` Tidak Real-Time saat Tambah Item**<br>`static/js/todo.js` | Menambah tugas baru memperbarui label jumlah tugas (`4 Aktif • 3 Selesai`), tetapi persentase progress bar tetap `60% Selesai (3/5 Topik)` hingga salah satu checkbox dicentang (`57% Selesai (4/7 Topik)`). | Panggil ulang fungsi `recalculateProgress()` segera setelah tugas baru ditambahkan. |
| **BUG-09** | **Dialog `alert()` Bawaan Browser**<br>`login.html`, `register.html`, `admin_dashboard.html` | Tombol SSO Kampus (`login.html`, `register.html`) dan ekspor laporan katalog (`admin_dashboard.html`) masih memakai `alert()` bawaan Chrome. | Ganti dengan komponen toast/modal notifikasi FlowNote agar konsisten secara visual. |
| **BUG-10** | **Tautan `Lupa password?` & Placeholder Gambar Store Offline**<br>`login.html` L82, `store/catalog.html` L342 | 1) Link `Lupa password?` di `/login` mati (`href="#"`).<br>2) Foto produk `/store` memakai URL eksternal `images.unsplash.com` (berisiko broken image bila presentasi tanpa internet). | Tambahkan modal info reset password institusi dan simpan cadangan gambar produk secara lokal di `static/images/`. |
| **BUG-11** | **Peringatan Aksesibilitas & DOM Console**<br>`notifications.js`, `notebooks/kuliah`, `login.html` | 1) Console `[warn]` saat menutup popover notifikasi: *`Blocked aria-hidden on an element because its descendant retained focus`* (elemen fokus masih di dalam `#notificationsPopover`).<br>2) Di `/notebooks/kuliah`, seluruh 6 kartu catatan mengarah ke slug yang sama (`/notes/tugas-implementasi-ppl`).<br>3) Peringatan ringan Chromium untuk atribut `autocomplete`/`id`/`name` pada beberapa input form. | Pindahkan fokus ke `#btnToggleNotifications` sebelum menyetel `aria-hidden="true"` pada popover; lengkapi slug dummy variatif pada kartu folder & atribut `autocomplete`. |

---

## 🗄️ 3. Peta Celah Arsitektur (Fase Statis &rarr; Full Integrasi MySQL)

| Status Integrasi | Controller Terkait | Kondisi Saat Ini | Target Saat Fase Integrasi Full-Stack |
| :--- | :--- | :--- | :--- |
| **Full-Stack MySQL (Aktif)** | `auth_controller.py` | Terhubung penuh ke tabel `Pengguna`, `MahasiswaDosen`, & `Admin` (PyMySQL + Bcrypt + Session Guard + Role Redirect). | Tambahkan update `terakhirLogin` pada tabel `Admin` saat login berhasil. |
| **GUI Statis (`GET` Only)** | `catatan_controller.py`, `notebook_controller.py`, `todo_controller.py`, `calendar_controller.py`, `tag_controller.py`, `friend_controller.py`, `config_controller.py`, `store_controller.py`, `admin_controller.py` | Belum ada endpoint `POST`/`PUT`/`DELETE` maupun koneksi `get_db_connection()`. Seluruh mutasi data saat ini hidup di DOM / `localStorage`. Selain itu, slug tidak dikenal (`/notes/tidak-ada`) masih membalikkan `200 OK` alih-alih `404`. | Implementasikan CRUD backend ke masing-masing 18 tabel Entity; validasi slug ke database (`404` jika tidak ada); sinkronkan `/settings` ke tabel `Pengguna` & `Konfigurasi`. |
| **Controller Belum Terhubung ke Flask (`0 Routes`)** | `admin_maintenance_controller.py`, `search_controller.py`, `share_notes_controller.py`, `transaction_pos_controller.py` | Kelas logika sudah tersedia sejak Pekan 6, namun belum didaftarkan di `app/__init__.py` maupun rute Flask. | Sambungkan ke blueprint Flask untuk menggantikan simulasi JS pada fitur Search Global, Share Notes, Checkout PoS, & Dump Backup SQL nyata. |

---

## 📋 4. Panduan & Checklist Uji Coba Manual (*Manual QA Presenter*)

Gunakan daftar cek ini untuk verifikasi ulang sebelum presentasi UI minggu depan (`.\.venv\Scripts\python.exe run.py` &rarr; `http://127.0.0.1:5000`):

- [ ] **Favicon & Cache**: Tekan `Ctrl + Shift + R` di `/login` dan pastikan logo Burgundy **`F`** FlowNote muncul tajam di tab browser.
- [ ] **Auth & Role Redirect**: Demo `AUTH 01–06` (login salah/kosong -> error; login Mahasiswa -> `/dashboard`; coba buka `/admin/database` lewat URL -> otomatis tertolak ke `/dashboard`).
- [ ] **Alur Workspace**: Demo `+ Tambah Catatan` di sidebar, `/notebooks` -> `/notebooks/kuliah` (Grid/List toggle), `/notes`, dan `/notes/tugas-implementasi-ppl` (Toolbar + `Bagikan Catatan`).
- [ ] **Alur Planner & Komunitas**: Demo tambah/centang item di `/todo`, ganti tanggal & modal di `/calendar`, filter warna di `/tags`, terima permintaan teman `Dwi Rahayu` di `/community`, serta Popover Notifikasi di topbar.
- [ ] **Alur Store E2E & Uji Negatif `POS`**: `/store` (modal detail + keranjang) &rarr; `/store/cart` &rarr; `/store/checkout` (deselect metode -> error; voucher salah -> error; kode `FLOWNOTE10` -> diskon 10%; bayar QRIS) &rarr; `/store/receipt` (unduh PDF print layout & toast kirim ulang email).
- [ ] **Panel Admin**: Login `admin@flownote.ac.id` / `password123` &rarr; masuk ke `/admin/database` (`Generate Backup` & filter log), lanjut `/admin/store` (`+ Tambah Produk` dengan uji negatif `ADM`: harga minus/judul pendek/file tidak valid) &rarr; Logout.
- [ ] **Responsivitas & Zoom**: Uji zoom `80%`, `100%`, `125%` (`Ctrl +` / `Ctrl -`) pada Store, Checkout, E-Receipt, Komunitas, dan Pengaturan untuk memastikan layout tetap simetris.
