/**
 * FlowNote v2.0 - Notifications Popover Controller (notifications.js)
 * Mengelola interaksi floating popover notifikasi topbar, filter kategori,
 * status belum dibaca, dan aksi pertemanan/jadwal secara client-side.
 */

document.addEventListener('DOMContentLoaded', function() {
    initNotificationsSystem();
});

function initNotificationsSystem() {
    // Tutup popover saat klik di luar area popover
    document.addEventListener('click', function(e) {
        const wrapper = document.getElementById('topbarNotifWrapper');
        const popover = document.getElementById('notificationsPopover');
        if (wrapper && popover && popover.style.display === 'block') {
            if (!wrapper.contains(e.target)) {
                closeNotificationsPopover();
            }
        }
    });

    // Tutup popover saat tombol Escape ditekan
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeNotificationsPopover();
        }
    });

    updateUnreadCounterDisplay();
}

/**
 * Buka / Tutup Popover Notifikasi Topbar
 */
function toggleNotificationsPopover(e) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }

    const popover = document.getElementById('notificationsPopover');
    if (!popover) return;

    if (popover.style.display === 'none' || popover.style.display === '') {
        popover.style.display = 'block';
        popover.setAttribute('aria-hidden', 'false');
    } else {
        closeNotificationsPopover();
    }
}

/**
 * Tutup Popover Notifikasi Topbar
 */
function closeNotificationsPopover() {
    const popover = document.getElementById('notificationsPopover');
    if (popover) {
        popover.style.display = 'none';
        popover.setAttribute('aria-hidden', 'true');
    }
}

/**
 * Filter Notifikasi berdasarkan Tab (Semua, Belum Dibaca, Pertemanan, Jadwal)
 */
function filterNotifTab(filterType, buttonEl) {
    // 1. Update status aktif tombol tab
    const tabBtns = document.querySelectorAll('.btn-notif-tab');
    tabBtns.forEach(btn => btn.classList.remove('active'));
    if (buttonEl) buttonEl.classList.add('active');

    // 2. Filter item-item notifikasi
    const rows = document.querySelectorAll('.notif-item-row');
    const emptyState = document.getElementById('notifEmptyState');
    let visibleCount = 0;

    rows.forEach(row => {
        const isUnread = row.classList.contains('unread');
        const category = row.getAttribute('data-category');

        let show = false;
        if (filterType === 'all') {
            show = true;
        } else if (filterType === 'unread') {
            show = isUnread;
        } else if (filterType === 'pertemanan') {
            show = (category === 'pertemanan');
        } else if (filterType === 'jadwal') {
            show = (category === 'jadwal');
        }

        if (show) {
            row.style.display = 'flex';
            visibleCount++;
        } else {
            row.style.display = 'none';
        }
    });

    // 3. Tampilkan empty state jika hasil filter kosong
    if (emptyState) {
        emptyState.style.display = (visibleCount === 0) ? 'flex' : 'none';
    }
}

/**
 * Tandai Semua Notifikasi sebagai Sudah Dibaca
 */
function markAllNotificationsAsRead() {
    const unreadRows = document.querySelectorAll('.notif-item-row.unread');
    unreadRows.forEach(row => {
        row.classList.remove('unread');
        const dot = row.querySelector('.notif-unread-dot');
        if (dot) dot.remove();
    });

    updateUnreadCounterDisplay();

    // Beri notifikasi toast jika fungsi toast tersedia
    if (typeof showStoreNotification === 'function') {
        showStoreNotification('Semua notifikasi telah ditandai dibaca.', 'success');
    }
}

/**
 * Tandai 1 Notifikasi Tertentu sebagai Sudah Dibaca saat Diklik
 */
function markSingleNotifAsRead(rowEl, e) {
    if (!rowEl || !rowEl.classList.contains('unread')) return;

    rowEl.classList.remove('unread');
    const dot = rowEl.querySelector('.notif-unread-dot');
    if (dot) dot.remove();

    updateUnreadCounterDisplay();
}

/**
 * Aksi Menerima Permintaan Pertemanan dari Notifikasi
 */
function acceptFriendRequestNotif(e, btn) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }

    const actionRow = document.getElementById('friendRequestActions');
    if (actionRow) {
        actionRow.innerHTML = '<span class="notif-badge-result accepted"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg> Permintaan Diterima</span>';
    }

    const row = btn ? btn.closest('.notif-item-row') : null;
    if (row && row.classList.contains('unread')) {
        row.classList.remove('unread');
        const dot = row.querySelector('.notif-unread-dot');
        if (dot) dot.remove();
        updateUnreadCounterDisplay();
    }

    if (typeof showStoreNotification === 'function') {
        showStoreNotification('Permintaan pertemanan dari Dwi Rahayu berhasil diterima.', 'success');
    }
}

/**
 * Aksi Menolak Permintaan Pertemanan dari Notifikasi
 */
function declineFriendRequestNotif(e, btn) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }

    const actionRow = document.getElementById('friendRequestActions');
    if (actionRow) {
        actionRow.innerHTML = '<span class="notif-badge-result declined"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg> Permintaan Ditolak</span>';
    }

    const row = btn ? btn.closest('.notif-item-row') : null;
    if (row && row.classList.contains('unread')) {
        row.classList.remove('unread');
        const dot = row.querySelector('.notif-unread-dot');
        if (dot) dot.remove();
        updateUnreadCounterDisplay();
    }

    if (typeof showStoreNotification === 'function') {
        showStoreNotification('Permintaan pertemanan ditolak.', 'info');
    }
}

/**
 * Sinkronisasi Angka Counter Belum Dibaca pada Badge Topbar & Header Popover
 */
function updateUnreadCounterDisplay() {
    const unreadCount = document.querySelectorAll('.notif-item-row.unread').length;
    const headerCounter = document.getElementById('notifUnreadBadgeCounter');
    const topbarBadge = document.getElementById('topbarNotifBadge');
    const tabUnreadBtn = document.querySelector('.btn-notif-tab[data-filter="unread"]');

    if (headerCounter) {
        headerCounter.textContent = unreadCount > 0 ? `${unreadCount} Baru` : '0 Baru';
    }

    if (topbarBadge) {
        if (unreadCount > 0) {
            topbarBadge.textContent = unreadCount;
            topbarBadge.style.display = 'flex';
        } else {
            topbarBadge.style.display = 'none';
        }
    }

    if (tabUnreadBtn) {
        tabUnreadBtn.textContent = `Belum Dibaca (${unreadCount})`;
    }
}
