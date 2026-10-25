-- ==============================================================================
-- FlowNote v2.0 - DDL Script: CREATE TABLE (18 Tabel Basis Data)
-- Database Engine: MySQL / MariaDB
-- ==============================================================================

-- 1. Tabel Pengguna (Master Data Akun)
CREATE TABLE IF NOT EXISTS Pengguna (
    idPengguna VARCHAR(50) NOT NULL,
    namaLengkap VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    passwordHash VARCHAR(255) NOT NULL,
    tipeAkun VARCHAR(50) NOT NULL,
    PRIMARY KEY (idPengguna)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Tabel MahasiswaDosen (Inheritance dari Pengguna)
CREATE TABLE IF NOT EXISTS MahasiswaDosen (
    idPengguna VARCHAR(50) NOT NULL,
    idNotebook VARCHAR(50),
    prodi VARCHAR(100) NOT NULL,
    PRIMARY KEY (idPengguna),
    CONSTRAINT fk_mahasiswadosen_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Tabel Admin (Inheritance dari Pengguna)
CREATE TABLE IF NOT EXISTS Admin (
    idPengguna VARCHAR(50) NOT NULL,
    kodeAkses VARCHAR(50) NOT NULL,
    terakhirLogin DATETIME,
    PRIMARY KEY (idPengguna),
    CONSTRAINT fk_admin_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Tabel Konfigurasi (Pengaturan Preferensi Akun)
CREATE TABLE IF NOT EXISTS Konfigurasi (
    idConfig VARCHAR(50) NOT NULL,
    idPengguna VARCHAR(50) NOT NULL,
    modeTema VARCHAR(20) NOT NULL DEFAULT 'Light',
    bahasa VARCHAR(20) NOT NULL DEFAULT 'Indonesia',
    autoSaveAktif BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (idConfig),
    CONSTRAINT fk_konfigurasi_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Tabel Notebook (Folder Pengelompokan Catatan)
CREATE TABLE IF NOT EXISTS Notebook (
    idNotebook VARCHAR(50) NOT NULL,
    idPengguna VARCHAR(50) NOT NULL,
    NamaNotebook VARCHAR(100) NOT NULL,
    tanggalDibuat DATETIME NOT NULL,
    jumlahCatatan INT NOT NULL DEFAULT 0,
    PRIMARY KEY (idNotebook),
    CONSTRAINT fk_notebook_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Tabel Catatan (Lembar Dokumen Catatan)
CREATE TABLE IF NOT EXISTS Catatan (
    idCatatan VARCHAR(50) NOT NULL,
    idNotebook VARCHAR(50) NOT NULL,
    idPengguna VARCHAR(50) NOT NULL,
    judulCatatan VARCHAR(150) NOT NULL,
    isiKonten TEXT,
    tglDibuat DATETIME NOT NULL,
    tglDiubah DATETIME NOT NULL,
    statusSimpan VARCHAR(50) NOT NULL DEFAULT 'Tersimpan',
    PRIMARY KEY (idCatatan),
    CONSTRAINT fk_catatan_notebook FOREIGN KEY (idNotebook) 
        REFERENCES Notebook(idNotebook) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_catatan_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. Tabel EditorTeks (Konfigurasi Formatting Catatan)
CREATE TABLE IF NOT EXISTS EditorTeks (
    idEditor VARCHAR(50) NOT NULL,
    idCatatan VARCHAR(50) NOT NULL,
    jenisFont VARCHAR(50) NOT NULL DEFAULT 'Inter',
    ukuranFont INT NOT NULL DEFAULT 14,
    PRIMARY KEY (idEditor),
    CONSTRAINT fk_editorteks_catatan FOREIGN KEY (idCatatan) 
        REFERENCES Catatan(idCatatan) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. Tabel LampiranMedia (File Gambar / Video Catatan)
CREATE TABLE IF NOT EXISTS LampiranMedia (
    idMedia VARCHAR(50) NOT NULL,
    idCatatan VARCHAR(50) NOT NULL,
    NamaFile VARCHAR(255) NOT NULL,
    TipeFile VARCHAR(50) NOT NULL,
    PathLokasi VARCHAR(255) NOT NULL,
    ukuranFile FLOAT NOT NULL,
    PRIMARY KEY (idMedia),
    CONSTRAINT fk_lampiranmedia_catatan FOREIGN KEY (idCatatan) 
        REFERENCES Catatan(idCatatan) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9. Tabel Tag (Label Kategorisasi Catatan)
CREATE TABLE IF NOT EXISTS Tag (
    idTag VARCHAR(50) NOT NULL,
    idCatatan VARCHAR(50) NOT NULL,
    namaTag VARCHAR(50) NOT NULL,
    warnaLabel VARCHAR(20) NOT NULL DEFAULT '#7B3F4B',
    PRIMARY KEY (idTag),
    CONSTRAINT fk_tag_catatan FOREIGN KEY (idCatatan) 
        REFERENCES Catatan(idCatatan) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10. Tabel TugasTodo (Daftar Tugas Harian)
CREATE TABLE IF NOT EXISTS TugasTodo (
    idTugasTodo VARCHAR(50) NOT NULL,
    idPengguna VARCHAR(50) NOT NULL,
    isiTugas VARCHAR(255) NOT NULL,
    isSelesai BOOLEAN NOT NULL DEFAULT FALSE,
    tglDibuat DATETIME NOT NULL,
    PRIMARY KEY (idTugasTodo),
    CONSTRAINT fk_tugastodo_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 11. Tabel JadwalKalender (Agenda Kegiatan & Pengingat)
CREATE TABLE IF NOT EXISTS JadwalKalender (
    idJadwal VARCHAR(50) NOT NULL,
    idPengguna VARCHAR(50) NOT NULL,
    judulKegiatan VARCHAR(150) NOT NULL,
    tanggalJadwal DATETIME NOT NULL,
    pengingatAktif BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (idJadwal),
    CONSTRAINT fk_jadwalkalender_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 12. Tabel ProdukDigital (Katalog Template & Subscription)
CREATE TABLE IF NOT EXISTS ProdukDigital (
    idProduk VARCHAR(50) NOT NULL,
    namaProduk VARCHAR(150) NOT NULL,
    deskripsi TEXT,
    harga DOUBLE NOT NULL DEFAULT 0.0,
    statusTersedia BOOLEAN NOT NULL DEFAULT TRUE,
    fileTemplateUrl VARCHAR(255),
    PRIMARY KEY (idProduk)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 13. Tabel Keranjang (Cart Pembelian Produk Digital)
CREATE TABLE IF NOT EXISTS Keranjang (
    idKeranjang VARCHAR(50) NOT NULL,
    idPengguna VARCHAR(50) NOT NULL,
    totalItem INT NOT NULL DEFAULT 0,
    subtotalHarga DOUBLE NOT NULL DEFAULT 0.0,
    listIdProduk TEXT,
    PRIMARY KEY (idKeranjang),
    CONSTRAINT fk_keranjang_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 14. Tabel TransaksiPoS (Pemesanan & Pembayaran Kasir Digital)
CREATE TABLE IF NOT EXISTS TransaksiPoS (
    idTransaksi VARCHAR(50) NOT NULL,
    idPengguna VARCHAR(50) NOT NULL,
    idKeranjang VARCHAR(50) NOT NULL,
    tglTransaksi DATETIME NOT NULL,
    totalBiaya DOUBLE NOT NULL DEFAULT 0.0,
    metodePembayaran VARCHAR(50) NOT NULL,
    statusPembayaran VARCHAR(50) NOT NULL DEFAULT 'Menunggu Pembayaran',
    PRIMARY KEY (idTransaksi),
    CONSTRAINT fk_transaksipos_pengguna FOREIGN KEY (idPengguna) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_transaksipos_keranjang FOREIGN KEY (idKeranjang) 
        REFERENCES Keranjang(idKeranjang) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 15. Tabel Voucher (Kupon Diskon Promosi)
CREATE TABLE IF NOT EXISTS Voucher (
    idVoucher VARCHAR(50) NOT NULL,
    kodeVoucher VARCHAR(50) NOT NULL UNIQUE,
    persentaseDiskon DOUBLE NOT NULL,
    tglKadaluarsa DATETIME NOT NULL,
    isAktif BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (idVoucher)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 16. Tabel Pertemanan (Relasi Sosial Antar-Pengguna)
CREATE TABLE IF NOT EXISTS Pertemanan (
    idPertemanan VARCHAR(50) NOT NULL,
    idPengirim VARCHAR(50) NOT NULL,
    idPenerima VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'Pending',
    PRIMARY KEY (idPertemanan),
    CONSTRAINT fk_pertemanan_pengirim FOREIGN KEY (idPengirim) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_pertemanan_penerima FOREIGN KEY (idPenerima) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 17. Tabel AksesCatatanDibagi (Sharing Link Read-Only Catatan)
CREATE TABLE IF NOT EXISTS AksesCatatanDibagi (
    idAkses VARCHAR(50) NOT NULL,
    idCatatan VARCHAR(50) NOT NULL,
    idPenggunaPenerima VARCHAR(50) NOT NULL,
    hakAkses VARCHAR(50) NOT NULL DEFAULT 'Read-Only',
    tglDibagikan DATETIME NOT NULL,
    PRIMARY KEY (idAkses),
    CONSTRAINT fk_aksescatatan_catatan FOREIGN KEY (idCatatan) 
        REFERENCES Catatan(idCatatan) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_aksescatatan_penerima FOREIGN KEY (idPenggunaPenerima) 
        REFERENCES Pengguna(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 18. Tabel LogBackup (Riwayat Backup & Pemulihan Sistem)
CREATE TABLE IF NOT EXISTS LogBackup (
    idLog VARCHAR(50) NOT NULL,
    idAdmin VARCHAR(50) NOT NULL,
    waktuBackup DATETIME NOT NULL,
    lokasiFileBackup VARCHAR(255) NOT NULL,
    statusSukses BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (idLog),
    CONSTRAINT fk_logbackup_admin FOREIGN KEY (idAdmin) 
        REFERENCES Admin(idPengguna) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
