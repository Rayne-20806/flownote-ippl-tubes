/**
 * FlowNote v2.0 - Modul Pengaturan & Konfigurasi (UC-03 & UC-09)
 * Terhubung penuh ke MySQL melalui ConfigController REST API (/api/settings/*)
 */

document.addEventListener('DOMContentLoaded', function () {
    const serverTheme = (window.FLOWNOTE_USER_THEME || localStorage.getItem('flownote_theme') || 'light').toLowerCase();
    applyThemeUIState(serverTheme);
});

/**
 * Ganti Tema Antarmuka (Light / Dark Mode) dan simpan ke MySQL (Konfigurasi.modeTema)
 */
async function setAppTheme(theme) {
    const normalized = theme === 'dark' ? 'dark' : 'light';
    if (normalized === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
    } else {
        document.documentElement.removeAttribute('data-theme');
    }
    localStorage.setItem('flownote_theme', normalized);
    window.FLOWNOTE_USER_THEME = normalized;
    applyThemeUIState(normalized);

    try {
        const res = await fetch('/api/settings/theme', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ theme: normalized })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menyimpan tema ke server.');
            return;
        }
        showToast(normalized === 'dark'
            ? 'Mode Gelap (Dark Mode) diaktifkan & disimpan.'
            : 'Mode Terang (Light Mode) diaktifkan & disimpan.');
    } catch (err) {
        showToast('Koneksi server gagal saat menyimpan tema.');
    }
}

/**
 * Update status visual kartu pilihan tema pada halaman Pengaturan
 */
function applyThemeUIState(theme) {
    const cardLight = document.getElementById('themeOptionLight');
    const cardDark = document.getElementById('themeOptionDark');
    const badgeLight = document.getElementById('badgeThemeLight');
    const badgeDark = document.getElementById('badgeThemeDark');

    if (theme === 'dark') {
        if (cardLight) cardLight.classList.remove('active');
        if (cardDark) cardDark.classList.add('active');
        if (badgeLight) {
            badgeLight.className = 'theme-badge-status inactive';
            badgeLight.textContent = 'Tersedia';
        }
        if (badgeDark) {
            badgeDark.className = 'theme-badge-status active';
            badgeDark.textContent = '✓ Aktif';
        }
    } else {
        if (cardDark) cardDark.classList.remove('active');
        if (cardLight) cardLight.classList.add('active');
        if (badgeDark) {
            badgeDark.className = 'theme-badge-status inactive';
            badgeDark.textContent = 'Tersedia';
        }
        if (badgeLight) {
            badgeLight.className = 'theme-badge-status active';
            badgeLight.textContent = '✓ Aktif';
        }
    }
}

/**
 * Simpan Data Profil Pengguna ke MySQL (Pengguna & MahasiswaDosen)
 */
async function handleSaveProfile(event) {
    if (event) event.preventDefault();

    const nameInput = document.getElementById('inputProfileName');
    const emailInput = document.getElementById('inputProfileEmail');
    const deptInput = document.getElementById('inputProfileDept');

    const newName = nameInput ? nameInput.value.trim() : '';
    const newEmail = emailInput ? emailInput.value.trim() : '';
    const newDept = deptInput ? deptInput.value.trim() : '';

    if (!newName || newName.length < 2) {
        showToast('Nama lengkap wajib diisi minimal 2 karakter.');
        return;
    }

    try {
        const res = await fetch('/api/settings/profile', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                namaLengkap: newName,
                email: newEmail,
                prodi: newDept
            })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menyimpan profil.');
            return;
        }

        updateAvatarInitials(newName);
        const topName = document.querySelector('.profile-pop-name');
        if (topName) topName.textContent = newName;

        showToast(payload.message || 'Profil akun akademisi berhasil disimpan ke database!');
    } catch (err) {
        showToast('Koneksi bermasalah saat menyimpan profil.');
    }
}

function updateAvatarInitials(name) {
    const avatarEl = document.getElementById('profileAvatarDisplay');
    const parts = (name || '').trim().split(' ').filter(Boolean);
    let initials = 'FN';
    if (parts.length >= 2) {
        initials = (parts[0][0] + parts[1][0]).toUpperCase();
    } else if (parts.length === 1) {
        initials = parts[0].substring(0, 2).toUpperCase();
    }
    if (avatarEl) {
        avatarEl.setAttribute('data-initials', initials);
        if (!avatarEl.querySelector('img')) {
            avatarEl.innerHTML = `<span>${initials}</span>`;
        }
    }
    const topBtn = document.getElementById('btnToggleProfile');
    if (topBtn && !topBtn.querySelector('img')) {
        topBtn.innerHTML = `<span class="topbar-avatar-initials">${initials}</span>`;
    }
}

function applyAvatarToUI(avatarUrl, fallbackInitials) {
    const avatarEl = document.getElementById('profileAvatarDisplay');
    const removeBtn = document.getElementById('btnRemoveAvatar');
    const topBtn = document.getElementById('btnToggleProfile');
    const initials = fallbackInitials || (avatarEl && avatarEl.getAttribute('data-initials')) || 'FN';

    if (avatarUrl) {
        if (avatarEl) {
            avatarEl.innerHTML = `<img src="${avatarUrl}" alt="Foto Profil" class="profile-avatar-photo">`;
        }
        if (removeBtn) removeBtn.style.display = 'inline-block';
        if (topBtn) {
            topBtn.classList.add('has-photo');
            topBtn.innerHTML = `<img src="${avatarUrl}" alt="Foto Profil" class="topbar-avatar-img">`;
        }
    } else {
        if (avatarEl) {
            avatarEl.innerHTML = `<span>${initials}</span>`;
        }
        if (removeBtn) removeBtn.style.display = 'none';
        if (topBtn) {
            topBtn.classList.remove('has-photo');
            topBtn.innerHTML = `<span class="topbar-avatar-initials">${initials}</span>`;
        }
    }
}

function promptChangePhoto() {
    const fileInput = document.getElementById('inputAvatarFile');
    if (fileInput) {
        fileInput.value = '';
        fileInput.click();
    }
}

async function handleAvatarFileSelected(event) {
    const input = event && event.target;
    const file = input && input.files && input.files[0];
    if (!file) return;

    const allowedExt = ['.png', '.jpg', '.jpeg', '.webp'];
    const lowerName = (file.name || '').toLowerCase();
    if (!allowedExt.some(ext => lowerName.endsWith(ext))) {
        showToast('Format foto harus .png, .jpg, .jpeg, atau .webp.');
        input.value = '';
        return;
    }
    if (file.size > 2 * 1024 * 1024) {
        showToast('Ukuran foto profil maksimal 2 MB.');
        input.value = '';
        return;
    }

    const fd = new FormData();
    fd.append('avatar', file);
    try {
        const res = await fetch('/api/settings/avatar', { method: 'POST', body: fd });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal mengunggah foto profil.');
            return;
        }
        const url = payload.data && payload.data.avatar_url;
        applyAvatarToUI(url);
        showToast(payload.message || 'Foto profil berhasil diperbarui!');
    } catch (err) {
        showToast('Gagal mengunggah foto profil ke server.');
    } finally {
        input.value = '';
    }
}

async function handleRemoveAvatar() {
    const ok = typeof window.flowConfirm === 'function'
        ? await window.flowConfirm({
            title: 'Hapus Foto Profil',
            message: 'Kembalikan avatar akun ke tampilan inisial nama?',
            confirmText: 'Ya, Hapus Foto',
            danger: true
        })
        : true;
    if (!ok) return;

    try {
        const res = await fetch('/api/settings/avatar', { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus foto profil.');
            return;
        }
        const initials = payload.data && payload.data.initials;
        applyAvatarToUI(null, initials);
        showToast(payload.message || 'Foto profil dihapus.');
    } catch (err) {
        showToast('Gagal menghapus foto profil.');
    }
}

/**
 * Toggle Auto-save (Konfigurasi.autoSaveAktif)
 */
async function handleToggleAutosave(isChecked) {
    try {
        const res = await fetch('/api/settings/preferences', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ autoSaveAktif: Boolean(isChecked) })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memperbarui auto-save.');
            return;
        }
        window.FLOWNOTE_AUTOSAVE = Boolean(isChecked);
        showToast(`Auto-save catatan ${isChecked ? 'diaktifkan' : 'dinonaktifkan'}.`);
    } catch (err) {
        showToast('Gagal menyimpan preferensi auto-save.');
    }
}

/**
 * Toggle Notifikasi Pengingat Jadwal (JadwalKalender.pengingatAktif)
 */
async function handleToggleNotifications(isChecked) {
    try {
        const res = await fetch('/api/settings/preferences', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ notifications_enabled: Boolean(isChecked) })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memperbarui notifikasi.');
            return;
        }
        showToast(`Notifikasi pengingat jadwal ${isChecked ? 'diaktifkan' : 'dinonaktifkan'}.`);
    } catch (err) {
        showToast('Gagal menyimpan preferensi notifikasi.');
    }
}
