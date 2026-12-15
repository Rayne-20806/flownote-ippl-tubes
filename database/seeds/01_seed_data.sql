-- ==============================================================================
-- FlowNote v2.0 - DML Script: INSERT INTO (5 Record Dummy Relasional per Tabel)
-- Database Engine: MySQL / MariaDB
-- Total: Tepat 5 data dummy saling berelasi logis untuk ke-18 tabel
-- ==============================================================================

-- 1. Insert Data Dummy: Pengguna (5 Records)
-- CATATAN TESTING PEKAN 6: Seluruh akun dummy di bawah ini menggunakan password plaintext standar: "password123"
-- Hash Bcrypt valid (12 rounds): $2b$12$uUfFiXMZxp97NwlSwOLtiencZnbPQwfIlUqkahSWS2LijqecSKGMy
INSERT INTO Pengguna (idPengguna, namaLengkap, email, passwordHash, tipeAkun) VALUES
('ADM001', 'Administrator FlowNote', 'admin@flownote.ac.id', '$2b$12$uUfFiXMZxp97NwlSwOLtiencZnbPQwfIlUqkahSWS2LijqecSKGMy', 'Admin'),
('USR001', 'Ryan Muhamad Saputra', 'ryan@telkomuniversity.ac.id', '$2b$12$uUfFiXMZxp97NwlSwOLtiencZnbPQwfIlUqkahSWS2LijqecSKGMy', 'Mahasiswa'),
('USR002', 'Rizky Al Kahfi', 'rizky@telkomuniversity.ac.id', '$2b$12$uUfFiXMZxp97NwlSwOLtiencZnbPQwfIlUqkahSWS2LijqecSKGMy', 'Mahasiswa'),
('USR003', 'Dwi Rahayu Putra', 'dwi@telkomuniversity.ac.id', '$2b$12$uUfFiXMZxp97NwlSwOLtiencZnbPQwfIlUqkahSWS2LijqecSKGMy', 'Mahasiswa'),
('USR004', 'Rafael Aditya Nugroho', 'rafael@telkomuniversity.ac.id', '$2b$12$uUfFiXMZxp97NwlSwOLtiencZnbPQwfIlUqkahSWS2LijqecSKGMy', 'Mahasiswa'),
('USR005', 'Hafidh Nuruddin Akbar', 'hafidh@telkomuniversity.ac.id', '$2b$12$uUfFiXMZxp97NwlSwOLtiencZnbPQwfIlUqkahSWS2LijqecSKGMy', 'Dosen');

-- 2. Insert Data Dummy: MahasiswaDosen (5 Records, FK -> Pengguna.idPengguna)
INSERT INTO MahasiswaDosen (idPengguna, idNotebook, prodi) VALUES
('USR001', 'NB001', 'S1 Informatika'),
('USR002', 'NB002', 'S1 Informatika'),
('USR003', 'NB003', 'S1 Rekayasa Perangkat Lunak'),
('USR004', 'NB004', 'S1 Sistem Informasi'),
('USR005', 'NB005', 'S1 Informatika');

-- 3. Insert Data Dummy: Admin (FK -> Pengguna.idPengguna)
INSERT INTO Admin (idPengguna, kodeAkses, terakhirLogin) VALUES
('ADM001', 'ADM-ROOT-001', '2026-10-25 08:00:00'),
('USR001', 'ADM-KEY-109', '2026-10-25 08:30:00'),
('USR002', 'ADM-KEY-104', '2026-10-25 09:15:00'),
('USR003', 'ADM-KEY-094', '2026-10-24 14:20:00'),
('USR004', 'ADM-KEY-110', '2026-10-25 10:05:00'),
('USR005', 'ADM-KEY-117', '2026-10-25 11:45:00');

-- 4. Insert Data Dummy: Konfigurasi (5 Records, FK -> Pengguna.idPengguna)
INSERT INTO Konfigurasi (idConfig, idPengguna, modeTema, bahasa, autoSaveAktif) VALUES
('CFG001', 'USR001', 'Light', 'Indonesia', TRUE),
('CFG002', 'USR002', 'Light', 'Indonesia', TRUE),
('CFG003', 'USR003', 'Light', 'Indonesia', TRUE),
('CFG004', 'USR004', 'Light', 'Indonesia', TRUE),
('CFG005', 'USR005', 'Light', 'Indonesia', TRUE);

-- 5. Insert Data Dummy: Notebook (5 Records, FK -> Pengguna.idPengguna)
INSERT INTO Notebook (idNotebook, idPengguna, NamaNotebook, tanggalDibuat, jumlahCatatan) VALUES
('NB001', 'USR001', 'Kuliah IPPL Semester 5', '2026-09-01 08:00:00', 3),
('NB002', 'USR002', 'Pemrograman Web Lanjut', '2026-09-02 09:30:00', 2),
('NB003', 'USR003', 'Basis Data Relasional', '2026-09-03 10:15:00', 4),
('NB004', 'USR004', 'Desain UI/UX & Interaksi', '2026-09-04 13:00:00', 1),
('NB005', 'USR005', 'Riset Kecerdasan Buatan', '2026-09-05 15:45:00', 5);

-- 6. Insert Data Dummy: Catatan (5 Records, FK -> Notebook.idNotebook & Pengguna.idPengguna)
INSERT INTO Catatan (idCatatan, idNotebook, idPengguna, judulCatatan, isiKonten, tglDibuat, tglDiubah, statusSimpan) VALUES
('NOT001', 'NB001', 'USR001', 'Analisis SKPL FlowNote v2.0', 'Dokumen spesifikasi perangkat lunak mencakup 15 Use Case dan 18 tabel relasional.', '2026-09-10 10:00:00', '2026-09-10 11:30:00', 'Tersimpan'),
('NOT002', 'NB002', 'USR002', 'Arsitektur BCE Client Server', 'Boundary mengelola antarmuka, Controller menangani API logika, Entity memetakan data MySQL.', '2026-09-12 14:00:00', '2026-09-12 15:20:00', 'Tersimpan'),
('NOT003', 'NB003', 'USR003', 'Normalisasi Relasi Basis Data', 'Normalisasi 1NF hingga 3NF pada modul Point of Sale (PoS) dan Digital Store.', '2026-09-15 08:45:00', '2026-09-15 09:50:00', 'Tersimpan'),
('NOT004', 'NB004', 'USR004', 'Prinsip Desain Palet Warna UI', 'Penggunaan palet Burgundy (#7B3F4B), Cream (#F7F3ED), dan Card Background (#FFFCF8).', '2026-09-18 16:10:00', '2026-09-18 17:00:00', 'Tersimpan'),
('NOT005', 'NB005', 'USR005', 'Panduan Pengujian Blackbox & Whitebox', 'Rencana verifikasi fungsionalitas modul checkout, keranjang, dan autentikasi pengguna.', '2026-09-20 11:15:00', '2026-09-20 12:30:00', 'Draf');

-- 7. Insert Data Dummy: EditorTeks (5 Records, FK -> Catatan.idCatatan)
INSERT INTO EditorTeks (idEditor, idCatatan, jenisFont, ukuranFont) VALUES
('EDT001', 'NOT001', 'Inter', 14),
('EDT002', 'NOT002', 'Roboto', 16),
('EDT003', 'NOT003', 'Fira Code', 13),
('EDT004', 'NOT004', 'Outfit', 15),
('EDT005', 'NOT005', 'Segoe UI', 14);

-- 8. Insert Data Dummy: LampiranMedia (5 Records, FK -> Catatan.idCatatan)
INSERT INTO LampiranMedia (idMedia, idCatatan, NamaFile, TipeFile, PathLokasi, ukuranFile) VALUES
('MED001', 'NOT001', 'arsitektur_bce.png', 'image/png', '/static/images/uploads/arsitektur_bce.png', 1.45),
('MED002', 'NOT002', 'diagram_usecase.jpg', 'image/jpeg', '/static/images/uploads/diagram_usecase.jpg', 2.10),
('MED003', 'NOT003', 'skema_erd_fisik.png', 'image/png', '/static/images/uploads/skema_erd_fisik.png', 0.85),
('MED004', 'NOT004', 'mockup_dashboard.png', 'image/png', '/static/images/uploads/mockup_dashboard.png', 3.20),
('MED005', 'NOT005', 'demo_aplikasi.mp4', 'video/mp4', '/static/images/uploads/demo_aplikasi.mp4', 15.60);

-- 9. Insert Data Dummy: Tag (5 Records, FK -> Catatan.idCatatan)
INSERT INTO Tag (idTag, idCatatan, namaTag, warnaLabel) VALUES
('TAG001', 'NOT001', 'TugasBesar', '#7B3F4B'),
('TAG002', 'NOT002', 'SoftwareEngineering', '#2563EB'),
('TAG003', 'NOT003', 'Database', '#10B981'),
('TAG004', 'NOT004', 'UIUXDesign', '#F59E0B'),
('TAG005', 'NOT005', 'Akademik', '#8B5CF6');

-- 10. Insert Data Dummy: TugasTodo (5 Records, FK -> Pengguna.idPengguna)
INSERT INTO TugasTodo (idTugasTodo, idPengguna, isiTugas, isSelesai, tglDibuat) VALUES
('TODO001', 'USR001', 'Menyelesaikan DDL CREATE TABLE 18 tabel MySQL', TRUE, '2026-10-20 09:00:00'),
('TODO002', 'USR002', 'Menyusun Skeleton Code Controller dan Entity Python', FALSE, '2026-10-21 10:30:00'),
('TODO003', 'USR003', 'Mengintegrasikan UI Login HTML dengan REST API', FALSE, '2026-10-22 13:15:00'),
('TODO004', 'USR004', 'Membuat 5 data dummy relasional per tabel', TRUE, '2026-10-23 15:00:00'),
('TODO005', 'USR005', 'Review kelengkapan laporan bab perancangan SKPL', FALSE, '2026-10-24 16:45:00');

-- 11. Insert Data Dummy: JadwalKalender (5 Records, FK -> Pengguna.idPengguna)
INSERT INTO JadwalKalender (idJadwal, idPengguna, judulKegiatan, tanggalJadwal, pengingatAktif) VALUES
('CAL001', 'USR001', 'Asistensi Tugas Besar Pekan 5', '2026-10-27 10:00:00', TRUE),
('CAL002', 'USR002', 'Presentasi Progres Modul PoS', '2026-10-28 13:30:00', TRUE),
('CAL003', 'USR003', 'Review Code Class Diagram Pekan 6', '2026-11-03 09:00:00', TRUE),
('CAL004', 'USR004', 'Testing Integrasi Full-Stack Login', '2026-11-05 14:00:00', FALSE),
('CAL005', 'USR005', 'Batas Akhir Submit Laporan Akhir', '2026-11-15 23:59:00', TRUE);

-- 12. Insert Data Dummy: ProdukDigital (5 Records, Master Data Catalog)
INSERT INTO ProdukDigital (idProduk, namaProduk, deskripsi, harga, statusTersedia, fileTemplateUrl) VALUES
('PRD001', 'Academic Planner Template 2026', 'Template jadwal kuliah, pelacak IPK, dan target skripsi.', 25000.0, TRUE, '/templates/academic_planner_2026.fnt'),
('PRD002', 'Financial & Budgeting Notebook', 'Template pencatatan kas harian dan alokasi dana mahasiswa.', 30000.0, TRUE, '/templates/financial_notebook.fnt'),
('PRD003', 'Fitness & Habit Tracker', 'Template pencatat kebiasaan sehat harian dan target olahraga.', 20000.0, TRUE, '/templates/habit_tracker.fnt'),
('PRD004', 'Thesis & Research Organizer', 'Struktur folder catatan khusus bimbingan dan daftar pustaka tesis.', 35000.0, TRUE, '/templates/thesis_organizer.fnt'),
('PRD005', 'FlowNote Premium Subscription 1 Bulan', 'Akses unlimited cloud sync, export PDF tanpa watermark, dan storage 10GB.', 49000.0, TRUE, '/subscriptions/premium_monthly.fnt');

-- 13. Insert Data Dummy: Keranjang (5 Records, FK -> Pengguna.idPengguna)
INSERT INTO Keranjang (idKeranjang, idPengguna, totalItem, subtotalHarga, listIdProduk) VALUES
('CRT001', 'USR001', 2, 55000.0, '["PRD001", "PRD002"]'),
('CRT002', 'USR002', 1, 35000.0, '["PRD004"]'),
('CRT003', 'USR003', 1, 49000.0, '["PRD005"]'),
('CRT004', 'USR004', 2, 45000.0, '["PRD001", "PRD003"]'),
('CRT005', 'USR005', 1, 25000.0, '["PRD001"]');

-- 14. Insert Data Dummy: TransaksiPoS (5 Records, FK -> Pengguna.idPengguna & Keranjang.idKeranjang)
INSERT INTO TransaksiPoS (idTransaksi, idPengguna, idKeranjang, tglTransaksi, totalBiaya, metodePembayaran, statusPembayaran) VALUES
('TRX001', 'USR001', 'CRT001', '2026-10-24 11:20:00', 49500.0, 'QRIS', 'Lunas'),
('TRX002', 'USR002', 'CRT002', '2026-10-24 14:15:00', 35000.0, 'Bank Transfer', 'Lunas'),
('TRX003', 'USR003', 'CRT003', '2026-10-25 09:30:00', 44100.0, 'E-Wallet', 'Lunas'),
('TRX004', 'USR004', 'CRT004', '2026-10-25 10:45:00', 45000.0, 'QRIS', 'Menunggu Pembayaran'),
('TRX005', 'USR005', 'CRT005', '2026-10-25 12:10:00', 25000.0, 'Bank Transfer', 'Lunas');

-- 15. Insert Data Dummy: Voucher (5 Records, Master Data Voucher)
INSERT INTO Voucher (idVoucher, kodeVoucher, persentaseDiskon, tglKadaluarsa, isAktif) VALUES
('VCH001', 'FLOWMAHASISWA10', 10.0, '2026-12-31 23:59:59', TRUE),
('VCH002', 'TELKOMHEMAT20', 20.0, '2026-11-30 23:59:59', TRUE),
('VCH003', 'PROMORELEASE15', 15.0, '2026-10-31 23:59:59', TRUE),
('VCH004', 'SEMANGATIPPL25', 25.0, '2026-11-15 23:59:59', TRUE),
('VCH005', 'FLASHDEAL50', 50.0, '2026-10-26 23:59:59', FALSE);

-- 16. Insert Data Dummy: Pertemanan (5 Records, FK -> Pengguna.idPengguna)
INSERT INTO Pertemanan (idPertemanan, idPengirim, idPenerima, status) VALUES
('FRD001', 'USR001', 'USR002', 'Diterima'),
('FRD002', 'USR001', 'USR003', 'Diterima'),
('FRD003', 'USR002', 'USR004', 'Diterima'),
('FRD004', 'USR003', 'USR005', 'Pending'),
('FRD005', 'USR004', 'USR001', 'Diterima');

-- 17. Insert Data Dummy: AksesCatatanDibagi (5 Records, FK -> Catatan.idCatatan & Pengguna.idPengguna)
INSERT INTO AksesCatatanDibagi (idAkses, idCatatan, idPenggunaPenerima, hakAkses, tglDibagikan) VALUES
('SHR001', 'NOT001', 'USR002', 'Read-Only', '2026-09-11 08:30:00'),
('SHR002', 'NOT002', 'USR003', 'Read-Only', '2026-09-13 10:00:00'),
('SHR003', 'NOT003', 'USR001', 'Read-Only', '2026-09-16 11:15:00'),
('SHR004', 'NOT004', 'USR005', 'Read-Only', '2026-09-19 14:40:00'),
('SHR005', 'NOT005', 'USR004', 'Read-Only', '2026-09-21 09:20:00');

-- 18. Insert Data Dummy: LogBackup (5 Records, FK -> Admin.idPengguna)
INSERT INTO LogBackup (idLog, idAdmin, waktuBackup, lokasiFileBackup, statusSukses) VALUES
('BAK001', 'USR001', '2026-10-20 01:00:00', '/backups/flownote_backup_20261020.sql', TRUE),
('BAK002', 'USR002', '2026-10-21 01:00:00', '/backups/flownote_backup_20261021.sql', TRUE),
('BAK003', 'USR003', '2026-10-22 01:00:00', '/backups/flownote_backup_20261022.sql', TRUE),
('BAK004', 'USR004', '2026-10-23 01:00:00', '/backups/flownote_backup_20261023.sql', FALSE),
('BAK005', 'USR005', '2026-10-24 01:00:00', '/backups/flownote_backup_20261024.sql', TRUE);
