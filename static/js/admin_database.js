/**
 * FlowNote v2.0 - Admin Database Management (admin_database.js)
 * Logika interaksi antarmuka client-side untuk Backup & Restore Database MySQL (UC-14)
 * Sesuai panduan SKPL: UC-14, AD-14, SQ-14
 */

// State internal client-side
let currentSelectedRestoreFile = null;
let toastTimeout = null;

document.addEventListener('DOMContentLoaded', function() {
    updateBackupBadgeCount();
});

/**
 * Memicu dialog pemilihan berkas saat dropzone diklik
 */
function triggerFileInput() {
    const fileInput = document.getElementById('restoreFileInput');
    if (fileInput) {
        fileInput.click();
    }
}

/**
 * Menangani event Drag & Drop pada Dropzone
 */
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropzone = document.getElementById('restoreDropzone');
    if (dropzone) {
        dropzone.classList.add('dragover');
    }
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropzone = document.getElementById('restoreDropzone');
    if (dropzone) {
        dropzone.classList.remove('dragover');
    }
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropzone = document.getElementById('restoreDropzone');
    if (dropzone) {
        dropzone.classList.remove('dragover');
    }

    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
        processSelectedFile(e.dataTransfer.files[0]);
    }
}

/**
 * Menangani pemilihan berkas via input standar
 */
function handleFileSelected(e) {
    if (e.target && e.target.files && e.target.files.length > 0) {
        processSelectedFile(e.target.files[0]);
    }
}

/**
 * Validasi ekstensi berkas wajib .sql sesuai standar SKPL UC-14
 */
function processSelectedFile(file) {
    const errorAlert = document.getElementById('restoreErrorAlert');
    const selectedFileInfo = document.getElementById('selectedFileInfo');
    const selectedFileName = document.getElementById('selectedFileName');
    const selectedFileSize = document.getElementById('selectedFileSize');

    if (!file) return;

    const fileName = file.name || '';
    const isSql = fileName.toLowerCase().endsWith('.sql');

    if (!isSql) {
        // Validasi Negatif: Ekstensi bukan .sql
        currentSelectedRestoreFile = null;
        if (errorAlert) {
            errorAlert.textContent = 'Format berkas cadangan tidak valid';
            errorAlert.style.display = 'block';
        }
        if (selectedFileInfo) {
            selectedFileInfo.style.display = 'none';
        }
        const fileInput = document.getElementById('restoreFileInput');
        if (fileInput) fileInput.value = '';
        showAdminToast('Format berkas cadangan tidak valid (wajib .sql)', 'error');
        return;
    }

    // Validasi Sukses: Berkas .sql valid
    currentSelectedRestoreFile = file;
    if (errorAlert) {
        errorAlert.style.display = 'none';
    }

    if (selectedFileInfo && selectedFileName && selectedFileSize) {
        selectedFileName.textContent = fileName;
        selectedFileSize.textContent = formatBytes(file.size);
        selectedFileInfo.style.display = 'flex';
    }

    showAdminToast('Berkas cadangan ' + fileName + ' siap dipulihkan', 'success');
}

/**
 * Batalkan berkas yang telah dipilih
 */
function cancelSelectedFile(e) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }
    currentSelectedRestoreFile = null;
    const errorAlert = document.getElementById('restoreErrorAlert');
    const selectedFileInfo = document.getElementById('selectedFileInfo');
    const fileInput = document.getElementById('restoreFileInput');

    if (errorAlert) errorAlert.style.display = 'none';
    if (selectedFileInfo) selectedFileInfo.style.display = 'none';
    if (fileInput) fileInput.value = '';
}

/**
 * Eksekusi Generate Backup Database MySQL (.sql)
 */
function handleGenerateBackup() {
    const btn = document.getElementById('btnGenerateBackup');
    const btnText = document.getElementById('btnGenerateBackupText');
    if (!btn || btn.disabled) return;

    btn.disabled = true;
    const originalText = btnText ? btnText.textContent : 'Generate Backup (.sql)';
    if (btnText) btnText.textContent = 'Mencadangkan Database...';

    // Simulasi proses kompresi & dump database MySQL selama 800ms
    setTimeout(function() {
        const now = new Date();
        const months = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
        const fullMonths = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];

        const dateNum = now.getDate();
        const monthShort = months[now.getMonth()];
        const monthFull = fullMonths[now.getMonth()];
        const year = now.getFullYear();
        const hours = String(now.getHours()).padStart(2, '0');
        const mins = String(now.getMinutes()).padStart(2, '0');

        const displayTime = `${dateNum} ${monthShort} ${year}, ${hours}:${mins} WIB`;
        const bannerDate = `${dateNum} ${monthFull} ${year}`;
        const padMonth = String(now.getMonth() + 1).padStart(2, '0');
        const padDate = String(dateNum).padStart(2, '0');
        const filename = `flownote_backup_snapshot_${padDate}${padMonth}.sql`;
        const fileSize = (412 + (Math.random() * 5)).toFixed(1) + ' MB';

        // Tambah entri baris baru ke baris teratas tabel
        const tbody = document.getElementById('backupHistoryTableBody');
        if (tbody) {
            const tr = document.createElement('tr');
            tr.setAttribute('data-file', filename);
            tr.style.backgroundColor = 'rgba(123, 63, 75, 0.05)';
            tr.innerHTML = `
                <td>${displayTime}</td>
                <td>
                    <div class="admin-filename-cell">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                            <polyline points="14 2 14 8 20 8"></polyline>
                        </svg>
                        <span>${filename}</span>
                    </div>
                </td>
                <td>${fileSize}</td>
                <td>
                    <span class="admin-badge-success">
                        <span class="admin-badge-dot-green"></span>
                        <span>Berhasil</span>
                    </span>
                </td>
                <td style="text-align: center;">
                    <button type="button" class="btn-table-download" onclick="downloadBackupFile('${filename}')" title="Unduh Berkas SQL">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                            <polyline points="7 10 12 15 17 10"></polyline>
                            <line x1="12" y1="15" x2="12" y2="3"></line>
                        </svg>
                        <span>Unduh</span>
                    </button>
                </td>
            `;
            tbody.insertBefore(tr, tbody.firstChild);

            // Transisi highlight baris baru
            setTimeout(function() {
                tr.style.transition = 'background-color 1.5s ease';
                tr.style.backgroundColor = '';
            }, 1000);
        }

        // Perbarui banner pencadangan terakhir
        const bannerFilename = document.getElementById('bannerLastBackupFilename');
        if (bannerFilename) {
            bannerFilename.textContent = `${bannerDate} — ${filename}`;
        }

        // Perbarui badge jumlah berkas
        updateBackupBadgeCount();

        // Tampilkan notifikasi sukses
        showAdminToast('Backup Database Berhasil (' + filename + ')', 'success');

        // Kembalikan status tombol
        btn.disabled = false;
        if (btnText) btnText.textContent = originalText;
    }, 800);
}

/**
 * Eksekusi Pemulihan Database (Restore)
 */
function handleRestoreDatabase() {
    const errorAlert = document.getElementById('restoreErrorAlert');
    const btn = document.getElementById('btnRestoreDatabase');
    const btnText = document.getElementById('btnRestoreDatabaseText');

    if (!currentSelectedRestoreFile) {
        if (errorAlert) {
            errorAlert.textContent = 'Format berkas cadangan tidak valid';
            errorAlert.style.display = 'block';
        }
        showAdminToast('Pilih berkas cadangan .sql yang valid terlebih dahulu', 'error');
        return;
    }

    if (!btn || btn.disabled) return;

    const fileName = currentSelectedRestoreFile.name;
    const isConfirmed = confirm(`Konfirmasi Pemulihan Database:\n\nApakah Anda yakin ingin memulihkan skema & data basis data menggunakan berkas "${fileName}"?\n\nPerhatian: Operasi ini akan menimpa data sistem saat ini dengan snapshot yang dipilih.`);

    if (!isConfirmed) return;

    btn.disabled = true;
    const originalText = btnText ? btnText.textContent : 'Restore Database';
    if (btnText) btnText.textContent = 'Memulihkan Database...';

    // Simulasi pemulihan dump SQL ke 18 tabel InnoDB
    setTimeout(function() {
        btn.disabled = false;
        if (btnText) btnText.textContent = originalText;

        showAdminToast('Pemulihan Database Berhasil (' + fileName + ')', 'success');
        cancelSelectedFile();
    }, 1200);
}

/**
 * Simulasi Unduh Berkas Cadangan SQL
 */
function downloadBackupFile(filename) {
    showAdminToast('Mengunduh berkas cadangan: ' + filename, 'success');

    // Membuat file dummy blob SQL untuk trigger browser download
    const dummySqlContent = `-- FlowNote v2.0 - Backup Database Dump
-- Server Version: MariaDB 10.4.32 / MySQL 8.0.36
-- Backup Timestamp: ${new Date().toISOString()}
-- Total Tables: 18 (Pengguna, Catatan, Kategori, Tag, dll.)

SET FOREIGN_KEY_CHECKS=0;
-- Schema and Table dump ready.
SET FOREIGN_KEY_CHECKS=1;
`;

    const blob = new Blob([dummySqlContent], { type: 'application/sql' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

/**
 * Filter tabel riwayat backup dari search bar topbar
 */
function filterBackupHistoryTable() {
    const searchInput = document.getElementById('adminDatabaseSearch');
    const filter = (searchInput ? searchInput.value : '').toLowerCase().trim();
    const rows = document.querySelectorAll('#backupHistoryTableBody tr');
    const noResults = document.getElementById('noBackupResults');

    let visibleCount = 0;

    rows.forEach(function(row) {
        const text = row.textContent.toLowerCase();
        if (text.includes(filter)) {
            row.style.display = '';
            visibleCount++;
        } else {
            row.style.display = 'none';
        }
    });

    if (noResults) {
        noResults.style.display = (visibleCount === 0 && filter !== '') ? 'block' : 'none';
    }
}

/**
 * Perbarui teks badge jumlah berkas
 */
function updateBackupBadgeCount() {
    const rows = document.querySelectorAll('#backupHistoryTableBody tr');
    const badge = document.getElementById('backupCountBadge');
    if (badge) {
        badge.textContent = `${rows.length} Berkas Tersedia`;
    }
}

/**
 * Format bytes ke string ukuran memori yang ramah dibaca
 */
function formatBytes(bytes) {
    if (!bytes || bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
}

/**
 * Tampilkan Toast Notifikasi Admin
 */
function showAdminToast(message, type) {
    const toast = document.getElementById('adminDbToast');
    const textEl = document.getElementById('adminDbToastText');
    const iconEl = document.getElementById('toastIcon');

    if (!toast || !textEl) return;

    if (toastTimeout) {
        clearTimeout(toastTimeout);
    }

    textEl.textContent = message;
    toast.className = 'admin-toast';

    if (type === 'error') {
        toast.classList.add('toast-error');
        if (iconEl) {
            iconEl.innerHTML = '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>';
            iconEl.style.stroke = 'var(--color-error)';
        }
    } else {
        toast.classList.add('toast-success');
        if (iconEl) {
            iconEl.innerHTML = '<polyline points="20 6 9 17 4 12"></polyline>';
            iconEl.style.stroke = 'var(--color-burgundy)';
        }
    }

    toast.classList.add('show');

    toastTimeout = setTimeout(function() {
        toast.classList.remove('show');
    }, 3500);
}
