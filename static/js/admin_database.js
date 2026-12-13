/**
 * FlowNote v2.0 - Admin Database Management (admin_database.js)
 * Full-Stack MySQL Sync via AdminMaintenanceController REST API (UC-14)
 */

let currentSelectedRestoreFile = null;
let toastTimeout = null;

document.addEventListener('DOMContentLoaded', function() {
    updateBackupBadgeCount();
});

function triggerFileInput() {
    const fileInput = document.getElementById('restoreFileInput');
    if (fileInput) fileInput.click();
}

function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropzone = document.getElementById('restoreDropzone');
    if (dropzone) dropzone.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropzone = document.getElementById('restoreDropzone');
    if (dropzone) dropzone.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    const dropzone = document.getElementById('restoreDropzone');
    if (dropzone) dropzone.classList.remove('dragover');

    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
        processSelectedFile(e.dataTransfer.files[0]);
    }
}

function handleFileSelected(e) {
    if (e.target && e.target.files && e.target.files.length > 0) {
        processSelectedFile(e.target.files[0]);
    }
}

function processSelectedFile(file) {
    const errorAlert = document.getElementById('restoreErrorAlert');
    const selectedFileInfo = document.getElementById('selectedFileInfo');
    const selectedFileName = document.getElementById('selectedFileName');
    const selectedFileSize = document.getElementById('selectedFileSize');

    if (!file) return;

    const fileName = file.name || '';
    const isSql = fileName.toLowerCase().endsWith('.sql');

    if (!isSql) {
        currentSelectedRestoreFile = null;
        if (errorAlert) {
            errorAlert.textContent = 'Format berkas cadangan tidak valid';
            errorAlert.style.display = 'block';
        }
        if (selectedFileInfo) selectedFileInfo.style.display = 'none';
        const fileInput = document.getElementById('restoreFileInput');
        if (fileInput) fileInput.value = '';
        showAdminToast('Format berkas cadangan tidak valid (wajib .sql)', 'error');
        return;
    }

    currentSelectedRestoreFile = file;
    if (errorAlert) errorAlert.style.display = 'none';
    if (selectedFileInfo && selectedFileName && selectedFileSize) {
        selectedFileName.textContent = fileName;
        selectedFileSize.textContent = formatBytes(file.size);
        selectedFileInfo.style.display = 'flex';
    }
    showAdminToast('Berkas cadangan ' + fileName + ' siap dipulihkan', 'success');
}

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

async function handleGenerateBackup() {
    const btn = document.getElementById('btnGenerateBackup');
    const btnText = document.getElementById('btnGenerateBackupText');
    if (!btn || btn.disabled) return;

    btn.disabled = true;
    const originalText = btnText ? btnText.textContent : 'Generate Backup (.sql)';
    if (btnText) btnText.textContent = 'Mencadangkan Database...';

    try {
        const res = await fetch('/api/admin/database/backup', { method: 'POST' });
        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.backup) {
            showAdminToast(payload.message || 'Gagal mencadangkan database.', 'error');
            return;
        }

        const b = payload.data.backup;
        const tbody = document.getElementById('backupHistoryTableBody');
        if (tbody) {
            const tr = document.createElement('tr');
            tr.id = `backupRow-${b.idLog}`;
            tr.setAttribute('data-id', b.idLog);
            tr.setAttribute('data-file', b.filename);
            tr.style.backgroundColor = 'rgba(123, 63, 75, 0.05)';
            tr.innerHTML = `
                <td>${escapeHtml(b.waktuFormatted)}</td>
                <td>
                    <div class="admin-filename-cell">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
                        <span>${escapeHtml(b.filename)}</span>
                    </div>
                </td>
                <td>${escapeHtml(b.sizeFormatted)}</td>
                <td>
                    <span class="admin-badge-success"><span class="admin-badge-dot-green"></span><span>Berhasil</span></span>
                </td>
                <td style="text-align: center;">
                    <div style="display: inline-flex; gap: 0.35rem; align-items: center;">
                        <button type="button" class="btn-table-download" onclick="downloadBackupFile('${escapeHtml(b.idLog)}')" title="Unduh Berkas SQL">
                            <span>Unduh</span>
                        </button>
                        <button type="button" class="btn-table-download" style="color: var(--color-error);" onclick="deleteBackupLog('${escapeHtml(b.idLog)}', '${escapeHtml(b.filename)}')" title="Hapus Log Cadangan">
                            &times;
                        </button>
                    </div>
                </td>
            `;
            tbody.insertBefore(tr, tbody.firstChild);
            setTimeout(() => { tr.style.transition = 'background-color 1.5s ease'; tr.style.backgroundColor = ''; }, 900);
        }

        const bannerFilename = document.getElementById('bannerLastBackupFilename');
        if (bannerFilename) bannerFilename.textContent = `${b.bannerDate} — ${b.filename}`;

        updateBackupBadgeCount();
        showAdminToast(payload.message || `Backup Database Berhasil (${b.filename})`, 'success');
    } catch (err) {
        showAdminToast('Gagal terhubung ke server backup.', 'error');
    } finally {
        btn.disabled = false;
        if (btnText) btnText.textContent = originalText;
    }
}

async function handleRestoreDatabase() {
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
    const isConfirmed = await window.flowConfirm({
        title: 'Konfirmasi Pemulihan Database',
        message: `Apakah Anda yakin ingin mengeksekusi berkas "${fileName}" ke database MySQL? Data saat ini akan diperbarui sesuai snapshot tersebut.`,
        confirmText: 'Ya, Pulihkan Database',
        danger: true,
    });
    if (!isConfirmed) return;

    btn.disabled = true;
    const originalText = btnText ? btnText.textContent : 'Restore Database';
    if (btnText) btnText.textContent = 'Memulihkan Database...';

    try {
        const fd = new FormData();
        fd.append('file', currentSelectedRestoreFile);
        const res = await fetch('/api/admin/database/restore', { method: 'POST', body: fd });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            if (errorAlert) {
                errorAlert.textContent = payload.message || 'Gagal memulihkan database.';
                errorAlert.style.display = 'block';
            }
            showAdminToast(payload.message || 'Pemulihan database gagal.', 'error');
            return;
        }
        showAdminToast(payload.message || `Pemulihan Database Berhasil (${fileName})`, 'success');
        cancelSelectedFile();
        setTimeout(() => window.location.reload(), 600);
    } catch (err) {
        showAdminToast('Gagal menghubungi server restore.', 'error');
    } finally {
        btn.disabled = false;
        if (btnText) btnText.textContent = originalText;
    }
}

function downloadBackupFile(idLog) {
    window.location.href = `/api/admin/database/backups/${encodeURIComponent(idLog)}/download`;
}

async function deleteBackupLog(idLog, filename) {
    const ok = await window.flowConfirm({
        title: 'Hapus Arsip Backup',
        message: `Hapus arsip backup "${filename}" dari daftar log dan penyimpanan server?`,
        confirmText: 'Ya, Hapus',
        danger: true,
    });
    if (!ok) return;
    try {
        const res = await fetch(`/api/admin/database/backups/${encodeURIComponent(idLog)}`, { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showAdminToast(payload.message || 'Gagal menghapus backup.', 'error');
            return;
        }
        const row = document.getElementById(`backupRow-${idLog}`);
        if (row) row.remove();
        updateBackupBadgeCount();
        showAdminToast(payload.message || 'Riwayat backup dihapus.', 'success');
    } catch (err) {
        showAdminToast('Gagal menghapus arsip backup.', 'error');
    }
}

async function handleOptimizeTables() {
    try {
        const res = await fetch('/api/admin/database/optimize', { method: 'POST' });
        const payload = await res.json();
        showAdminToast(payload.message || 'Optimasi tabel selesai.', res.ok && payload.success ? 'success' : 'error');
    } catch (err) {
        showAdminToast('Gagal menjalankan OPTIMIZE TABLE.', 'error');
    }
}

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

    if (noResults) noResults.style.display = (visibleCount === 0 && filter !== '') ? 'block' : 'none';
}

function updateBackupBadgeCount() {
    const rows = document.querySelectorAll('#backupHistoryTableBody tr');
    const badge = document.getElementById('backupCountBadge');
    if (badge) badge.textContent = `${rows.length} Berkas Tersedia`;
}

function formatBytes(bytes) {
    if (!bytes || bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
}

function showAdminToast(message, type) {
    const toast = document.getElementById('adminDbToast');
    const textEl = document.getElementById('adminDbToastText');
    const iconEl = document.getElementById('toastIcon');
    if (!toast || !textEl) return;
    if (toastTimeout) clearTimeout(toastTimeout);

    textEl.textContent = message;
    toast.className = 'admin-toast';
    if (type === 'error') {
        toast.classList.add('toast-error');
        if (iconEl) iconEl.style.stroke = 'var(--color-error)';
    } else {
        toast.classList.add('toast-success');
        if (iconEl) iconEl.style.stroke = 'var(--color-burgundy)';
    }
    toast.classList.add('show');
    toastTimeout = setTimeout(() => toast.classList.remove('show'), 3500);
}

function escapeHtml(str) {
    return String(str || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}
