/**
 * FlowNote v2.0 - Modul Komunitas, Relasi Teman (UC-12) & Modal Bagikan Catatan (UC-13)
 * Full-Stack MySQL Sync via FriendController & ShareNotesController REST API
 */

let currentShareNoteId = '';

document.addEventListener('DOMContentLoaded', function () {
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.friend-actions-group')) {
            document.querySelectorAll('.friend-dropdown-menu.show').forEach(m => m.classList.remove('show'));
        }
    });

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeModalShareNote();
            closeModalAddFriend();
        }
    });
});

/* ==============================================================================
   BAGIAN 1: MODAL BAGIKAN CATATAN (UC-13)
   ============================================================================== */

async function loadShareMembers(noteId) {
    const container = document.getElementById('shareMembersContainer');
    const titleEl = document.getElementById('shareMembersCountTitle');
    if (!container) return;

    if (!noteId) {
        container.innerHTML = '<div style="font-size: 0.85rem; color: var(--color-text-muted); padding: 0.5rem 0;">Pilih catatan untuk melihat daftar akses rekan.</div>';
        if (titleEl) titleEl.textContent = 'REKAN YANG MEMILIKI AKSES (0)';
        return;
    }

    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}/shares`);
        const payload = await res.json();
        const members = (res.ok && payload.success && payload.data) ? (payload.data.members || []) : [];

        if (titleEl) titleEl.textContent = `REKAN YANG MEMILIKI AKSES (${members.length})`;
        if (members.length === 0) {
            container.innerHTML = '<div style="font-size: 0.85rem; color: var(--color-text-muted); padding: 0.5rem 0;">Belum ada rekan dengan akses catatan ini.</div>';
            return;
        }

        container.innerHTML = members.map(m => `
            <div class="share-member-card" id="shareMember-${m.idAkses}">
                <div class="share-member-left">
                    <div class="share-member-avatar-box" style="background-color: #F8EDED; color: #7B3F4B;">${escapeHtml(m.initials || 'FN')}</div>
                    <div class="share-member-info">
                        <span class="share-member-name">${escapeHtml(m.namaLengkap)}</span>
                        <span class="share-member-role-mode">${escapeHtml(m.prodi || 'Mahasiswa')} • ${escapeHtml(m.hakAkses || 'Read-Only')}</span>
                    </div>
                </div>
                <button type="button" class="btn-revoke-share" onclick="revokeShareAccess('${m.idAkses}', '${escapeHtml(m.namaLengkap)}')">Cabut Akses</button>
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = '<div style="font-size: 0.85rem; color: #9E3B4D;">Gagal memuat daftar akses dari server.</div>';
    }
}

function openModalShareNote(title, subtitle, noteId) {
    const modal = document.getElementById('modalShareNote');
    if (!modal) return;
    modal.style.display = 'flex';

    const selectorWrap = document.getElementById('shareNoteSelectorWrap');
    const selector = document.getElementById('shareSelectNoteDropdown');

    currentShareNoteId = noteId || '';

    if (!currentShareNoteId && Array.isArray(window.FLOWNOTE_USER_NOTES) && window.FLOWNOTE_USER_NOTES.length > 0 && selector && selectorWrap) {
        selectorWrap.style.display = 'block';
        selector.innerHTML = window.FLOWNOTE_USER_NOTES.map(n =>
            `<option value="${escapeHtml(n.idCatatan)}">${escapeHtml(n.judulCatatan)}</option>`
        ).join('');
        currentShareNoteId = window.FLOWNOTE_USER_NOTES[0].idCatatan;
    } else if (selectorWrap) {
        selectorWrap.style.display = 'none';
    }

    const subEl = document.getElementById('shareModalNoteSubtitle');
    if (subEl) {
        subEl.textContent = subtitle || title || 'Bagikan akses baca online (Read-Only) ke teman';
    }

    const input = document.getElementById('inputShareFriendName');
    const errEl = document.getElementById('shareFriendErrorMsg');
    if (input) {
        input.value = '';
        setTimeout(() => input.focus(), 60);
    }
    if (errEl) errEl.style.display = 'none';

    loadShareMembers(currentShareNoteId);
}

function openModalShareWithFriend(friendName, friendEmail) {
    openModalShareNote(null, `Berbagi dengan: ${friendName} • Izin Baca Online`, '');
    const input = document.getElementById('inputShareFriendName');
    if (input && (friendEmail || friendName)) {
        input.value = friendEmail || friendName;
    }
}

function onShareTargetNoteChanged(newNoteId) {
    currentShareNoteId = newNoteId;
    loadShareMembers(currentShareNoteId);
}

function closeModalShareNote() {
    const modal = document.getElementById('modalShareNote');
    if (modal) modal.style.display = 'none';
}

function handleShareOverlayClick(event) {
    if (event.target && event.target.id === 'modalShareNote') {
        closeModalShareNote();
    }
}

function handleShareInputKey(event) {
    const errEl = document.getElementById('shareFriendErrorMsg');
    if (errEl) errEl.style.display = 'none';

    if (event.key === 'Enter') {
        event.preventDefault();
        inviteFriendToShare();
    }
}

async function inviteFriendToShare() {
    const input = document.getElementById('inputShareFriendName');
    const errEl = document.getElementById('shareFriendErrorMsg');
    if (!input || !input.value.trim()) return;

    if (!currentShareNoteId) {
        if (errEl) {
            errEl.textContent = 'Anda belum memiliki catatan untuk dibagikan.';
            errEl.style.display = 'block';
        }
        return;
    }

    const recipient = input.value.trim();

    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(currentShareNoteId)}/share`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ recipient: recipient, hakAkses: 'Read-Only' })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            if (errEl) {
                errEl.textContent = payload.message || 'Pengguna harus berada di daftar teman kamu sebelum dapat berbagi catatan';
                errEl.style.display = 'block';
            }
            input.focus();
            return;
        }

        input.value = '';
        if (errEl) errEl.style.display = 'none';
        await loadShareMembers(currentShareNoteId);
        showToast(payload.message || 'Akses baca diberikan.');
    } catch (err) {
        showToast('Gagal menghubungi server saat membagikan catatan.');
    }
}

async function revokeShareAccess(idAkses, memberName) {
    try {
        const res = await fetch(`/api/shares/${encodeURIComponent(idAkses)}`, {
            method: 'DELETE'
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal mencabut akses.');
            return;
        }
        await loadShareMembers(currentShareNoteId);
        showToast(payload.message || `Akses baca untuk ${memberName} dicabut.`);
    } catch (err) {
        showToast('Gagal mencabut akses catatan.');
    }
}

function copyShareNoteLink() {
    if (!currentShareNoteId) {
        showToast('Pilih catatan terlebih dahulu.');
        return;
    }
    const shareUrl = `${window.location.origin}/notes/${encodeURIComponent(currentShareNoteId)}`;
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(shareUrl).then(() => {
            showToast('Tautan catatan berhasil disalin ke clipboard!');
        }).catch(() => window.flowPrompt({
            title: 'Salin Tautan Catatan',
            message: 'Salin tautan baca (Read-Only) di bawah untuk dibagikan:',
            label: 'Tautan Catatan',
            defaultValue: shareUrl,
            readOnly: true,
            confirmText: 'Tutup',
        }));
    } else {
        window.flowPrompt({
            title: 'Salin Tautan Catatan',
            message: 'Salin tautan baca (Read-Only) di bawah untuk dibagikan:',
            label: 'Tautan Catatan',
            defaultValue: shareUrl,
            readOnly: true,
            confirmText: 'Tutup',
        });
    }
}

function submitShareNote() {
    closeModalShareNote();
    showToast('Pengaturan berbagi catatan telah tersimpan di database.');
}

/* ==============================================================================
   BAGIAN 2: HALAMAN KOMUNITAS & TEMAN (UC-12)
   ============================================================================== */

function openModalAddFriend() {
    const modal = document.getElementById('modalAddFriend');
    if (modal) modal.style.display = 'flex';
}

function closeModalAddFriend() {
    const modal = document.getElementById('modalAddFriend');
    if (modal) modal.style.display = 'none';
}

function handleAddFriendOverlayClick(event) {
    if (event.target && event.target.id === 'modalAddFriend') {
        closeModalAddFriend();
    }
}

async function handleAddFriendSubmit(event) {
    event.preventDefault();
    const input = document.getElementById('inputNewFriendIdentifier');
    if (!input || !input.value.trim()) return;

    const val = input.value.trim();
    try {
        const res = await fetch('/api/friends/request', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ identifier: val })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal mengirim permintaan pertemanan.');
            return;
        }
        closeModalAddFriend();
        input.value = '';
        showToast(payload.message || `Permintaan pertemanan dikirim ke ${val}!`);
    } catch (err) {
        showToast('Gagal terhubung ke server.');
    }
}

async function acceptFriendRequest(reqId, name) {
    try {
        const res = await fetch(`/api/friends/${encodeURIComponent(reqId)}/respond`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ terima: true })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menerima permintaan.');
            return;
        }
        showToast(payload.message || `Permintaan pertemanan dari ${name} diterima!`);
        setTimeout(() => window.location.reload(), 350);
    } catch (err) {
        showToast('Gagal memproses permintaan pertemanan.');
    }
}

async function declineFriendRequest(reqId, name) {
    try {
        const res = await fetch(`/api/friends/${encodeURIComponent(reqId)}/respond`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ terima: false })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menolak permintaan.');
            return;
        }
        const card = document.getElementById(`requestCard-${reqId}`);
        if (card) card.remove();

        const pendingContainer = document.getElementById('pendingRequestsContainer');
        const badge = document.getElementById('pendingRequestCountBadge');
        const pendingCount = pendingContainer ? pendingContainer.querySelectorAll('.request-item-card').length : 0;
        if (badge) badge.textContent = `${pendingCount} Baru`;

        showToast(payload.message || `Permintaan pertemanan dari ${name} ditolak.`);
    } catch (err) {
        showToast('Gagal menolak permintaan pertemanan.');
    }
}

function toggleFriendMenu(event, friendId) {
    event.stopPropagation();
    document.querySelectorAll('.friend-dropdown-menu.show').forEach(m => {
        if (m.id !== `friendMenu-${friendId}`) m.classList.remove('show');
    });
    const menu = document.getElementById(`friendMenu-${friendId}`);
    if (menu) menu.classList.toggle('show');
}

async function removeFriend(friendId, name) {
    const ok = await window.flowConfirm({
        title: 'Hapus Teman',
        message: `Hapus ${name} dari daftar teman kolaborasi Anda?`,
        confirmText: 'Ya, Hapus',
        danger: true,
    });
    if (!ok) return;
    try {
        const res = await fetch(`/api/friends/${encodeURIComponent(friendId)}`, { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus teman.');
            return;
        }
        const row = document.getElementById(`friendRow-${friendId}`);
        if (row) row.remove();
        updateFriendsCounters();
        showToast(payload.message || `${name} dihapus dari daftar teman.`);
    } catch (err) {
        showToast('Gagal menghubungi server.');
    }
}

function filterCommunityFriendsClientSide() {
    const input = document.getElementById('inputSearchCommunityFriends');
    const query = input ? input.value.toLowerCase().trim() : '';
    const rows = document.querySelectorAll('#friendsContainerList .friend-item-row');
    rows.forEach(row => {
        const name = (row.getAttribute('data-name') || '').toLowerCase();
        row.style.display = (!query || name.includes(query)) ? '' : 'none';
    });
}

function filterFriendsByTab(tabType, element) {
    document.querySelectorAll('.btn-friends-tab').forEach(b => b.classList.remove('active'));
    if (element) element.classList.add('active');

    const rows = document.querySelectorAll('#friendsContainerList .friend-item-row');
    rows.forEach(row => {
        const isOnline = row.getAttribute('data-online') === 'true';
        row.style.display = (tabType === 'all' || tabType === 'recent' || isOnline) ? '' : 'none';
    });
}

function updateFriendsCounters() {
    const friendsList = document.getElementById('friendsContainerList');
    const count = friendsList ? friendsList.querySelectorAll('.friend-item-row').length : 0;
    const header = document.getElementById('friendsCountHeader');
    const tabAll = document.getElementById('tabFriendsAll');
    if (header) header.textContent = `Daftar Teman (${count} Teman Aktif)`;
    if (tabAll) tabAll.textContent = `Semua (${count})`;
}

function escapeHtml(text) {
    if (!text) return '';
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
