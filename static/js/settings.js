/**
 * FlowNote v2.0 - Modul Pengaturan & Konfigurasi (UC-03 & UC-09)
 * Theme Switcher (Light / Dark Mode), Profile Sync, & System Preferences
 * Ref Desain: Gambar 12.1
 */

document.addEventListener('DOMContentLoaded', function () {
    // 1. Inisialisasi Tampilan Pilihan Tema dari LocalStorage
    const currentTheme = localStorage.getItem('flownote_theme') || 'light';
    applyThemeUIState(currentTheme);

    // 2. Inisialisasi Preferensi Switch dari LocalStorage jika ada
    const savedAutosave = localStorage.getItem('flownote_autosave');
    if (savedAutosave !== null) {
        const switchAutosave = document.getElementById('switchAutosave');
        if (switchAutosave) switchAutosave.checked = (savedAutosave === 'true');
    }

    const savedNotifications = localStorage.getItem('flownote_notifications');
    if (savedNotifications !== null) {
        const switchNotif = document.getElementById('switchNotifications');
        if (switchNotif) switchNotif.checked = (savedNotifications === 'true');
    }

    // 3. Inisialisasi Nama Profil Tersimpan jika ada
    const savedName = localStorage.getItem('flownote_user_name');
    if (savedName) {
        const nameInput = document.getElementById('inputProfileName');
        if (nameInput) nameInput.value = savedName;
        updateAvatarInitials(savedName);
    }
});

/**
 * Ganti Tema Antarmuka (Light / Dark Mode) secara instan (SKPL NFR-002 & UC-03)
 */
function setAppTheme(theme) {
    if (theme === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
        localStorage.setItem('flownote_theme', 'dark');
        applyThemeUIState('dark');
        showToast('Mode Gelap (Dark Mode) diaktifkan.');
    } else {
        document.documentElement.removeAttribute('data-theme');
        localStorage.setItem('flownote_theme', 'light');
        applyThemeUIState('light');
        showToast('Mode Terang (Light Mode) diaktifkan.');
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
 * Simpan Data Profil Pengguna
 */
function handleSaveProfile(event) {
    if (event) event.preventDefault();

    const nameInput = document.getElementById('inputProfileName');
    const emailInput = document.getElementById('inputProfileEmail');
    const deptInput = document.getElementById('inputProfileDept');

    if (!nameInput || !nameInput.value.trim()) {
        showToast('Nama lengkap wajib diisi.');
        return;
    }

    const newName = nameInput.value.trim();
    localStorage.setItem('flownote_user_name', newName);
    if (emailInput) localStorage.setItem('flownote_user_email', emailInput.value.trim());
    if (deptInput) localStorage.setItem('flownote_user_dept', deptInput.value.trim());

    updateAvatarInitials(newName);
    showToast('Profil akun akademisi berhasil disimpan!');
}

function updateAvatarInitials(name) {
    const avatarEl = document.getElementById('profileAvatarDisplay');
    if (!avatarEl) return;

    const parts = name.trim().split(' ').filter(Boolean);
    let initials = 'U';
    if (parts.length >= 2) {
        initials = (parts[0][0] + parts[1][0]).toUpperCase();
    } else if (parts.length === 1) {
        initials = parts[0].substring(0, 2).toUpperCase();
    }
    avatarEl.textContent = initials;
}

function promptChangePhoto() {
    showToast('Fitur unggah avatar tersinkronisasi otomatis dengan portal SSO Telkom University.');
}

/**
 * Toggle Auto-save
 */
function handleToggleAutosave(isChecked) {
    localStorage.setItem('flownote_autosave', isChecked);
    showToast(`Auto-save catatan ${isChecked ? 'diaktifkan (interval 30 detik)' : 'dinonaktifkan'}.`);
}

/**
 * Toggle Notifikasi Pengingat Jadwal
 */
function handleToggleNotifications(isChecked) {
    localStorage.setItem('flownote_notifications', isChecked);
    showToast(`Notifikasi pengingat jadwal ${isChecked ? 'diaktifkan' : 'dinonaktifkan'}.`);
}
