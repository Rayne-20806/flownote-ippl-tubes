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
    const wrap = document.getElementById('topbarSearchWrapper');
    const dropdown = document.getElementById('topbarSearchDropdown');
    if (!topSearch) return;

    let searchTimer = null;

    function closeDropdown() {
        if (dropdown) dropdown.style.display = 'none';
    }

    function renderGlobalResults(query, data) {
        if (!dropdown) return;
        const notes = Array.isArray(data.notes) ? data.notes.slice(0, 5) : [];
        const notebooks = Array.isArray(data.notebooks) ? data.notebooks.slice(0, 4) : [];
        const tags = Array.isArray(data.tags) ? data.tags.slice(0, 5) : [];
        const todos = Array.isArray(data.todos) ? data.todos.slice(0, 4) : [];

        const totalHits = notes.length + notebooks.length + tags.length + todos.length;
        if (totalHits === 0) {
            dropdown.innerHTML = `<div class="search-drop-empty">Tidak ditemukan catatan, folder, atau tag yang cocok untuk "<strong>${escapeNotifHtml(query)}</strong>".</div>`;
            dropdown.style.display = 'block';
            return;
        }

        let html = '';

        if (notes.length > 0) {
            html += '<div class="search-drop-group-label">Catatan</div>';
            notes.forEach(n => {
                html += `
                    <a class="search-drop-item" href="/notes/${encodeURIComponent(n.idCatatan)}">
                        <div class="search-drop-main">
                            <span class="search-drop-title">${escapeNotifHtml(n.judulCatatan)}</span>
                            <span class="search-drop-sub">${escapeNotifHtml(n.NamaNotebook || 'Notebook')} • ${escapeNotifHtml(n.cuplikan || '')}</span>
                        </div>
                        <span class="search-drop-badge">Catatan</span>
                    </a>
                `;
            });
        }

        if (notebooks.length > 0) {
            html += '<div class="search-drop-group-label">Notebook / Dokumen</div>';
            notebooks.forEach(nb => {
                html += `
                    <a class="search-drop-item" href="/notebooks/${encodeURIComponent(nb.slug)}">
                        <div class="search-drop-main">
                            <span class="search-drop-title">${escapeNotifHtml(nb.NamaNotebook)}</span>
                            <span class="search-drop-sub">${nb.totalCatatan} catatan tersimpan</span>
                        </div>
                        <span class="search-drop-badge">Folder</span>
                    </a>
                `;
            });
        }

        if (tags.length > 0) {
            html += '<div class="search-drop-group-label">Tag & Label</div>';
            tags.forEach(tg => {
                html += `
                    <a class="search-drop-item" href="${escapeNotifHtml(tg.url)}">
                        <div class="search-drop-main">
                            <span class="search-drop-title">${escapeNotifHtml(tg.namaTag)}</span>
                            <span class="search-drop-sub">${tg.totalCatatan} catatan menggunakan tag ini</span>
                        </div>
                        <span class="search-drop-badge">Tag</span>
                    </a>
                `;
            });
        }

        if (todos.length > 0) {
            html += '<div class="search-drop-group-label">Daftar Tugas (To-Do)</div>';
            todos.forEach(td => {
                html += `
                    <a class="search-drop-item" href="/todo">
                        <div class="search-drop-main">
                            <span class="search-drop-title">${escapeNotifHtml(td.title)}</span>
                            <span class="search-drop-sub">${td.isSelesai ? 'Selesai' : 'Aktif'} • To-Do List</span>
                        </div>
                        <span class="search-drop-badge">Tugas</span>
                    </a>
                `;
            });
        }

        html += `
            <div class="search-drop-footer">
                <a href="/notes?q=${encodeURIComponent(query)}">Lihat semua hasil di Catatan &rarr;</a>
                <span style="font-size:0.72rem;color:var(--color-muted-rose);">Tekan Enter untuk membuka</span>
            </div>
        `;
        dropdown.innerHTML = html;
        dropdown.style.display = 'block';
    }

    async function runLiveSearch(q) {
        if (!q) {
            closeDropdown();
            return;
        }
        try {
            const res = await fetch('/api/search?q=' + encodeURIComponent(q));
            const payload = await res.json();
            if (!res.ok || !payload.success || !payload.data) return;
            if (topSearch.value.trim() === q) {
                renderGlobalResults(q, payload.data);
            }
        } catch (err) {
            // Silent fail on transient typing cancel
        }
    }

    topSearch.addEventListener('input', function() {
        const q = topSearch.value.trim();
        clearTimeout(searchTimer);
        if (!q) {
            closeDropdown();
            return;
        }
        searchTimer = setTimeout(() => runLiveSearch(q), 160);
    });

    topSearch.addEventListener('focus', function() {
        const q = topSearch.value.trim();
        if (q && dropdown) {
            runLiveSearch(q);
        }
    });

    topSearch.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeDropdown();
            return;
        }
        if (e.key === 'Enter') {
            e.preventDefault();
            const q = topSearch.value.trim();
            if (!q) {
                showFlowToast('Ketik kata kunci catatan, notebook, atau tag untuk mencari.');
                return;
            }
            closeDropdown();

            const smartSearch = document.getElementById('inputSmartSearch');
            if (smartSearch && typeof filterAllNotesClientSide === 'function') {
                smartSearch.value = q;
                filterAllNotesClientSide();
                return;
            }

            window.location.href = '/notes?q=' + encodeURIComponent(q);
        }
    });

    document.addEventListener('click', function(e) {
        if (wrap && dropdown && !wrap.contains(e.target)) {
            closeDropdown();
        }
    });
}

/* ==============================================================================
   1. POPOVER NOTIFIKASI
   ============================================================================== */
function escapeNotifHtml(str) {
    return String(str || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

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
        fetchAndRenderNotifications();
    } else {
        closeNotificationsPopover();
    }
}

async function fetchAndRenderNotifications() {
    const container = document.getElementById('notifItemsContainer');
    if (!container) return;

    try {
        const res = await fetch('/api/notifications', { credentials: 'same-origin' });
        if (!res.ok) return;
        const json = await res.json();
        if (!json.success || !json.data) return;

        const items = json.data.notifications || [];
        renderNotificationItems(items);
    } catch (_) {
        // Pertahankan render SSR jika terjadi gangguan jaringan sementara
    }
}

function renderNotificationItems(items) {
    const container = document.getElementById('notifItemsContainer');
    if (!container) return;

    const existingRows = container.querySelectorAll('.notif-item-row');
    existingRows.forEach(r => r.remove());

    const emptyState = document.getElementById('notifEmptyState');

    items.forEach(notif => {
        const article = document.createElement('article');
        article.className = 'notif-item-row' + (notif.is_unread ? ' unread' : '');
        article.setAttribute('data-category', notif.category || 'store');
        article.setAttribute('data-id', notif.id || '');
        article.setAttribute('onclick', 'markSingleNotifAsRead(this, event)');

        const cat = notif.category || 'store';
        let iconHtml = '';
        let bodyHtml = '';

        if (cat === 'pertemanan') {
            iconHtml = `<div class="notif-avatar-circle">${escapeNotifHtml(notif.sender_initials || 'FN')}</div>`;
            const safeFid = escapeNotifHtml(notif.idPertemanan || '');
            const safeSender = escapeNotifHtml(notif.sender_name || notif.title || 'Pengguna');
            bodyHtml = `
                <p class="notif-text"><strong>${escapeNotifHtml(notif.title)}</strong> ${escapeNotifHtml(notif.message)}</p>
                <span class="notif-meta-sub">${escapeNotifHtml(notif.meta)}</span>
                <div class="notif-action-btn-row">
                    <button type="button" class="btn-notif-accept" data-fid="${safeFid}" data-sender="${safeSender}" onclick="acceptFriendRequestNotif(event, this)">
                        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
                        <span>Terima</span>
                    </button>
                    <button type="button" class="btn-notif-decline" data-fid="${safeFid}" onclick="declineFriendRequestNotif(event, this)">
                        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                        <span>Tolak</span>
                    </button>
                </div>
            `;
        } else if (cat === 'jadwal') {
            iconHtml = `
                <div class="notif-icon-frame">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                        <line x1="16" y1="2" x2="16" y2="6"></line>
                        <line x1="8" y1="2" x2="8" y2="6"></line>
                        <line x1="3" y1="10" x2="21" y2="10"></line>
                    </svg>
                </div>`;
            bodyHtml = `
                <p class="notif-text"><strong>${escapeNotifHtml(notif.title)}</strong> &mdash; ${escapeNotifHtml(notif.message)}</p>
                <span class="notif-meta-sub">${escapeNotifHtml(notif.meta)}</span>
                <a href="${escapeNotifHtml(notif.link || '/calendar')}" class="btn-notif-link" onclick="event.stopPropagation();">Buka Kalender &rarr;</a>
            `;
        } else if (cat === 'catatan') {
            iconHtml = `
                <div class="notif-icon-frame">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                        <polyline points="14 2 14 8 20 8"></polyline>
                        <line x1="16" y1="13" x2="8" y2="13"></line>
                        <line x1="16" y1="17" x2="8" y2="17"></line>
                    </svg>
                </div>`;
            bodyHtml = `
                <p class="notif-text"><strong>${escapeNotifHtml(notif.title)}</strong> ${escapeNotifHtml(notif.message)} <span class="notif-readonly-pill">(${escapeNotifHtml(notif.hak_akses || 'Read-Only')})</span></p>
                <span class="notif-meta-sub">${escapeNotifHtml(notif.meta)}</span>
                <a href="${escapeNotifHtml(notif.link || '/notes')}" class="btn-notif-link" onclick="event.stopPropagation();">Buka Catatan &rarr;</a>
            `;
        } else {
            iconHtml = `
                <div class="notif-icon-frame">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="1" y="4" width="22" height="16" rx="2" ry="2"></rect>
                        <line x1="1" y1="10" x2="23" y2="10"></line>
                    </svg>
                </div>`;
            bodyHtml = `
                <p class="notif-text"><strong>${escapeNotifHtml(notif.title)}</strong> &mdash; ${escapeNotifHtml(notif.message)}</p>
                <span class="notif-meta-sub">${escapeNotifHtml(notif.meta)}</span>
                <a href="${escapeNotifHtml(notif.link || '/store/receipt')}" class="btn-notif-link" onclick="event.stopPropagation();">Lihat E-Receipt</a>
            `;
        }

        article.innerHTML = `
            <div class="notif-item-left">
                ${iconHtml}
                <div class="notif-content-wrap">${bodyHtml}</div>
            </div>
            ${notif.is_unread ? '<span class="notif-unread-dot" title="Belum dibaca"></span>' : ''}
        `;

        if (emptyState) {
            container.insertBefore(article, emptyState);
        } else {
            container.appendChild(article);
        }
    });

    const tabAllBtn = document.querySelector('.btn-notif-tab[data-filter="all"]');
    if (tabAllBtn) {
        tabAllBtn.textContent = `Semua (${items.length})`;
    }

    updateUnreadCounterDisplay();
    const activeTab = document.querySelector('.btn-notif-tab.active');
    const activeFilter = activeTab ? activeTab.getAttribute('data-filter') : 'all';
    filterNotifTab(activeFilter, activeTab);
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

async function persistNotificationsRead(payload) {
    try {
        await fetch('/api/notifications/read', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'same-origin',
            body: JSON.stringify(payload),
        });
    } catch (_) {
        // Abaikan error jaringan latar belakang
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
    persistNotificationsRead({ all: true });
    showFlowToast('Semua notifikasi telah ditandai dibaca.');
}

function markSingleNotifAsRead(rowEl, e) {
    if (!rowEl || !rowEl.classList.contains('unread')) return;

    rowEl.classList.remove('unread');
    const dot = rowEl.querySelector('.notif-unread-dot');
    if (dot) dot.remove();

    updateUnreadCounterDisplay();
    const nid = rowEl.getAttribute('data-id');
    if (nid) {
        persistNotificationsRead({ ids: [nid] });
    }
}

async function acceptFriendRequestNotif(e, btn, friendshipId, senderName) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }
    const fid = friendshipId || (btn && btn.getAttribute('data-fid')) || '';
    const sender = senderName || (btn && btn.getAttribute('data-sender')) || 'pengguna';
    if (!fid) return;

    const row = btn ? btn.closest('.notif-item-row') : null;
    const actionRow = row ? row.querySelector('.notif-action-btn-row') : null;

    try {
        const res = await fetch(`/api/friends/${encodeURIComponent(fid)}/respond`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'same-origin',
            body: JSON.stringify({ terima: true, action: 'accept' }),
        });
        const data = await res.json();
        if (!res.ok || !data.success) {
            showFlowToast(data.message || 'Gagal menerima permintaan pertemanan.');
            return;
        }

        if (actionRow) {
            actionRow.innerHTML = '<span class="notif-badge-result accepted"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg> Permintaan Diterima</span>';
        }
        if (row && row.classList.contains('unread')) {
            row.classList.remove('unread');
            const dot = row.querySelector('.notif-unread-dot');
            if (dot) dot.remove();
            updateUnreadCounterDisplay();
        }
        if (typeof fetchAllCommunityData === 'function') {
            fetchAllCommunityData();
        }
        showFlowToast(data.message || `Permintaan pertemanan dari ${sender} berhasil diterima.`);
    } catch (_) {
        showFlowToast('Koneksi terganggu saat memproses permintaan pertemanan.');
    }
}

async function declineFriendRequestNotif(e, btn, friendshipId) {
    if (e) {
        e.preventDefault();
        e.stopPropagation();
    }
    const fid = friendshipId || (btn && btn.getAttribute('data-fid')) || '';
    if (!fid) return;

    const row = btn ? btn.closest('.notif-item-row') : null;
    const actionRow = row ? row.querySelector('.notif-action-btn-row') : null;

    try {
        const res = await fetch(`/api/friends/${encodeURIComponent(fid)}/respond`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'same-origin',
            body: JSON.stringify({ terima: false, action: 'decline' }),
        });
        const data = await res.json();
        if (!res.ok || !data.success) {
            showFlowToast(data.message || 'Gagal menolak permintaan pertemanan.');
            return;
        }

        if (actionRow) {
            actionRow.innerHTML = '<span class="notif-badge-result declined"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg> Permintaan Ditolak</span>';
        }
        if (row && row.classList.contains('unread')) {
            row.classList.remove('unread');
            const dot = row.querySelector('.notif-unread-dot');
            if (dot) dot.remove();
            updateUnreadCounterDisplay();
        }
        if (typeof fetchAllCommunityData === 'function') {
            fetchAllCommunityData();
        }
        showFlowToast(data.message || 'Permintaan pertemanan ditolak.');
    } catch (_) {
        showFlowToast('Koneksi terganggu saat menolak permintaan pertemanan.');
    }
}

function updateUnreadCounterDisplay() {
    const allRowsCount = document.querySelectorAll('.notif-item-row').length;
    const unreadCount = document.querySelectorAll('.notif-item-row.unread').length;
    const headerCounter = document.getElementById('notifUnreadBadgeCounter');
    const topbarBadge = document.getElementById('topbarNotifBadge');
    const tabAllBtn = document.querySelector('.btn-notif-tab[data-filter="all"]');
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

    if (tabAllBtn) {
        tabAllBtn.textContent = `Semua (${allRowsCount})`;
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
