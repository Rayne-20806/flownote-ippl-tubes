/**
 * FlowNote v2.0 - Topbar Global Controller (notifications.js)
 * Mengelola Popover Notifikasi, Popover Bantuan (?), Dropdown Profil, & Search Global Topbar.
 */

document.addEventListener('DOMContentLoaded', function() {
    initNotificationsSystem();
    initGlobalTopbarSearch();
});

function initNotificationsSystem() {
    // Tutup popover saat klik di luar elemen masing-masing
    document.addEventListener('click', function(e) {
        const notifWrap = document.getElementById('topbarNotifWrapper');
        const notifPop = document.getElementById('notificationsPopover');
        if (notifWrap && notifPop && notifPop.style.display === 'block' && !notifWrap.contains(e.target)) {
            closeNotificationsPopover();
        }

        const helpWrap = document.getElementById('topbarHelpWrapper');
        const helpPop = document.getElementById('helpPopover');
        if (helpWrap && helpPop && helpPop.style.display === 'block' && !helpWrap.contains(e.target)) {
            closeHelpPopover();
        }

        const profWrap = document.getElementById('topbarProfileWrapper');
        const profPop = document.getElementById('profilePopover');
        if (profWrap && profPop && profPop.style.display === 'block' && !profWrap.contains(e.target)) {
            closeProfilePopover();
        }
    });

    // Tutup semua popover saat Escape ditekan
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeNotificationsPopover();
            closeHelpPopover();
            closeProfilePopover();
        }
    });

    updateUnreadCounterDisplay();
}

function initGlobalTopbarSearch() {
    const topSearch = document.getElementById('topbarGlobalSearch');
    if (!topSearch) return;

    topSearch.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            const q = topSearch.value.trim();
            if (!q) {
                showFlowToast('Ketik kata kunci catatan atau tag untuk mencari.');
                return;
            }

            // Jika sedang berada di halaman /notes, sinkronkan langsung ke Smart Search lokal
            const smartSearch = document.getElementById('inputSmartSearch');
            if (smartSearch && typeof filterAllNotesClientSide === 'function') {
                smartSearch.value = q;
                filterAllNotesClientSide();
                return;
            }

            // Jika di halaman lain, arahkan langsung ke /notes?q=...
            window.location.href = '/notes?q=' + encodeURIComponent(q);
        }
    });
}

/* ==============================================================================
   1. POPOVER NOTIFIKASI
   ============================================================================== */
function toggleNotificationsPopover(e) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }
    closeHelpPopover();
    closeProfilePopover();

    const popover = document.getElementById('notificationsPopover');
    if (!popover) return;

    if (popover.style.display === 'none' || popover.style.display === '') {
        popover.style.display = 'block';
        popover.setAttribute('aria-hidden', 'false');
    } else {
        closeNotificationsPopover();
    }
}

function closeNotificationsPopover() {
    const popover = document.getElementById('notificationsPopover');
    const toggleBtn = document.getElementById('btnToggleNotifications');
    if (popover) {
        if (popover.contains(document.activeElement) && toggleBtn) {
            toggleBtn.focus();
        }
        popover.style.display = 'none';
        popover.setAttribute('aria-hidden', 'true');
    }
}

/* ==============================================================================
   2. POPOVER BANTUAN (?) & DROPDOWN PROFIL AVATAR
   ============================================================================== */
function toggleHelpPopover(e) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }
    closeNotificationsPopover();
    closeProfilePopover();

    const pop = document.getElementById('helpPopover');
    if (!pop) return;

    if (pop.style.display === 'none' || pop.style.display === '') {
        pop.style.display = 'block';
        pop.setAttribute('aria-hidden', 'false');
    } else {
        closeHelpPopover();
    }
}

function closeHelpPopover() {
    const pop = document.getElementById('helpPopover');
    const btn = document.getElementById('btnToggleHelp');
    if (pop) {
        if (pop.contains(document.activeElement) && btn) {
            btn.focus();
        }
        pop.style.display = 'none';
        pop.setAttribute('aria-hidden', 'true');
    }
}

function toggleProfilePopover(e) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }
    closeNotificationsPopover();
    closeHelpPopover();

    const pop = document.getElementById('profilePopover');
    if (!pop) return;

    if (pop.style.display === 'none' || pop.style.display === '') {
        pop.style.display = 'block';
        pop.setAttribute('aria-hidden', 'false');
    } else {
        closeProfilePopover();
    }
}

function closeProfilePopover() {
    const pop = document.getElementById('profilePopover');
    const btn = document.getElementById('btnToggleProfile');
    if (pop) {
        if (pop.contains(document.activeElement) && btn) {
            btn.focus();
        }
        pop.style.display = 'none';
        pop.setAttribute('aria-hidden', 'true');
    }
}

/* ==============================================================================
   3. FILTER & AKSI NOTIFIKASI
   ============================================================================== */
function filterNotifTab(filterType, buttonEl) {
    const tabBtns = document.querySelectorAll('.btn-notif-tab');
    tabBtns.forEach(btn => btn.classList.remove('active'));
    if (buttonEl) buttonEl.classList.add('active');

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

    if (emptyState) {
        emptyState.style.display = (visibleCount === 0) ? 'flex' : 'none';
    }
}

function markAllNotificationsAsRead() {
    const unreadRows = document.querySelectorAll('.notif-item-row.unread');
    unreadRows.forEach(row => {
        row.classList.remove('unread');
        const dot = row.querySelector('.notif-unread-dot');
        if (dot) dot.remove();
    });

    updateUnreadCounterDisplay();
    showFlowToast('Semua notifikasi telah ditandai dibaca.');
}

function markSingleNotifAsRead(rowEl, e) {
    if (!rowEl || !rowEl.classList.contains('unread')) return;

    rowEl.classList.remove('unread');
    const dot = rowEl.querySelector('.notif-unread-dot');
    if (dot) dot.remove();

    updateUnreadCounterDisplay();
}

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

    showFlowToast('Permintaan pertemanan dari Dwi Rahayu berhasil diterima.');
}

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

    showFlowToast('Permintaan pertemanan ditolak.');
}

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

/* ==============================================================================
   4. GLOBAL TOAST HELPER (FALLBACK AMAN DI SEMUA HALAMAN USER)
   ============================================================================== */
function showFlowToast(message) {
    if (typeof showToast === 'function') {
        showToast(message);
        return;
    }
    if (typeof showStoreNotification === 'function') {
        showStoreNotification(message, 'success');
        return;
    }

    let toast = document.getElementById('flowGlobalToast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'flowGlobalToast';
        toast.style.cssText = 'position:fixed;bottom:24px;right:24px;z-index:9999;background:#292525;color:#FFFCF8;padding:0.78rem 1.15rem;border-radius:10px;font-size:0.86rem;font-weight:500;box-shadow:0 8px 24px rgba(0,0,0,0.2);opacity:0;transform:translateY(8px);transition:all 0.2s ease;';
        document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.style.opacity = '1';
    toast.style.transform = 'translateY(0)';
    clearTimeout(window.__flowToastTimer);
    window.__flowToastTimer = setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(8px)';
    }, 3000);
}
