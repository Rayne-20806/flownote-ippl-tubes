/**
 * FlowNote v2.0 - Auth JavaScript (auth.js)
 * Menangani helper tampilan antarmuka autentikasi (toggle password & notifikasi SSO).
 */

function toggleInputVisibility(inputId) {
    const el = document.getElementById(inputId);
    if (!el) return;
    el.setAttribute('type', el.getAttribute('type') === 'password' ? 'text' : 'password');
}

function showSsoNotice(mode) {
    const box = document.getElementById('authSsoNotice');
    if (!box) return;
    const msg = mode === 'register'
        ? 'Gateway SSO Kampus (EduID / Google Workspace) sedang dalam mode pratinjau akademik. Silakan gunakan formulir pendaftaran email institusi (.ac.id / .edu) di atas.'
        : 'Gateway SSO Kampus (EduID / Google Workspace) memerlukan kredensial API instansi resmi. Silakan masuk menggunakan email kampus atau nama lengkap terdaftar & kata sandi.';
    box.innerHTML = '<span>ⓘ</span> <span>' + msg + '</span>';
    box.style.display = 'flex';
}
