/**
 * FlowNote v2.0 - Modul Komunitas, Relasi Teman (UC-12) & Modal Bagikan Catatan (UC-13)
 * Client-Side Interactive State, Validasi Teman, & Akses Baca Terproteksi
 */

// Daftar teman valid di client-side (untuk validasi UC-13)
let activeFriendsDatabase = [
    { username: "@rizkyalkahfi", name: "Rizky Al Kahfi", email: "rizky@telkom.ac.id" },
    { username: "@hafidh_n", name: "Hafidh Nuruddin", email: "hafidh@telkom.ac.id" },
    { username: "@rafael_aditya", name: "Rafael Aditya", email: "rafael@telkom.ac.id" },
    { username: "@dwirhy", name: "Dwi Rahayu", email: "dwirhy@telkom.ac.id" }
];

document.addEventListener('DOMContentLoaded', function () {
    // Tutup popup menu pertemanan saat klik di luar
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.friend-actions-group')) {
            document.querySelectorAll('.friend-dropdown-menu.show').forEach(m => m.classList.remove('show'));
        }
    });

    // Escape key untuk modal
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeModalShareNote();
            closeModalAddFriend();
        }
    });
});

/* ==============================================================================
   BAGIAN 1: MODAL BAGIKAN CATATAN (UC-13) - Ref Desain Gambar 11.1
   ============================================================================== */

/**
 * Buka modal bagikan catatan
 */
function openModalShareNote(title, subtitle) {
    const modal = document.getElementById('modalShareNote');
    if (!modal) return;

    modal.style.display = 'flex';

    if (subtitle) {
        const subEl = document.getElementById('shareModalNoteSubtitle');
        if (subEl) subEl.textContent = subtitle;
    }

    const input = document.getElementById('inputShareFriendName');
    const errEl = document.getElementById('shareFriendErrorMsg');
    if (input) {
        input.value = '';
        setTimeout(() => input.focus(), 60);
    }
    if (errEl) errEl.style.display = 'none';
}

function openModalShareWithFriend(friendName) {
    openModalShareNote(null, `Berbagi dengan: ${friendName} • Izin Baca Online`);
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

/**
 * Tambah rekan akademik ke daftar akses dengan validasi ketat (SKPL UC-13)
 */
function inviteFriendToShare() {
    const input = document.getElementById('inputShareFriendName');
    const errEl = document.getElementById('shareFriendErrorMsg');
    if (!input || !input.value.trim()) return;

    const query = input.value.trim().toLowerCase();

    // Validasi apakah pengguna terdaftar dalam relasi pertemanan
    const matchingFriend = activeFriendsDatabase.find(f => 
        f.username.toLowerCase() === query ||
        f.email.toLowerCase() === query ||
        f.name.toLowerCase().includes(query)
    );

    if (!matchingFriend) {
        // Tampilkan pesan kesalahan baku sesuai dokumen SKPL UC-13
        if (errEl) {
            errEl.textContent = "Pengguna harus berada di daftar teman kamu sebelum dapat berbagi catatan";
            errEl.style.display = 'block';
        }
        input.focus();
        return;
    }

    // Cek apakah sudah memiliki akses
    const existingCard = document.querySelector(`.share-member-card[data-username="${matchingFriend.username}"]`);
    if (existingCard) {
        showToast(`${matchingFriend.name} sudah memiliki akses baca ke catatan ini.`);
        input.value = '';
        return;
    }

    // Tambahkan rekan ke daftar akses
    const container = document.getElementById('shareMembersContainer');
    if (container) {
        const initials = matchingFriend.name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();
        const memberCardId = 'shareMember-' + Math.random().toString(36).substring(2, 7);

        const card = document.createElement('div');
        card.className = 'share-member-card';
        card.id = memberCardId;
        card.setAttribute('data-username', matchingFriend.username);
        card.innerHTML = `
            <div class="share-member-left">
                <div class="share-member-avatar-box" style="background-color: #F8EDED; color: #7B3F4B;">${initials}</div>
                <div class="share-member-info">
                    <span class="share-member-name">${escapeHtml(matchingFriend.name)}</span>
                    <span class="share-member-role-mode">Mahasiswa Informatika • Hanya Lihat</span>
                </div>
            </div>
            <button type="button" class="btn-revoke-share" onclick="revokeShareAccess('${memberCardId}', '${escapeHtml(matchingFriend.name)}')">Cabut Akses</button>
        `;
        container.appendChild(card);
    }

    input.value = '';
    if (errEl) errEl.style.display = 'none';
    updateShareMembersCount();
    showToast(`Akses baca diberikan kepada ${matchingFriend.name}.`);
}

/**
 * Cabut akses teman dari catatan
 */
function revokeShareAccess(cardId, memberName) {
    const card = document.getElementById(cardId);
    if (card) {
        card.remove();
        updateShareMembersCount();
        showToast(`Akses baca untuk ${memberName} telah dicabut.`);
    }
}

function updateShareMembersCount() {
    const container = document.getElementById('shareMembersContainer');
    const count = container ? container.children.length : 0;
    const titleEl = document.getElementById('shareMembersCountTitle');
    if (titleEl) {
        titleEl.textContent = `REKAN YANG MEMILIKI AKSES (${count})`;
    }
}

/**
 * Salin tautan catatan ke clipboard
 */
function copyShareNoteLink() {
    const shareUrl = window.location.origin + '/notes/tugas-implementasi-ppl?share=read_only&ref=academic';
    
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(shareUrl).then(() => {
            showToast('Tautan catatan berhasil disalin ke clipboard!');
        }).catch(() => {
            prompt('Salin tautan catatan:', shareUrl);
        });
    } else {
        prompt('Salin tautan catatan:', shareUrl);
    }
}

/**
 * Kirim tautan catatan
 */
function submitShareNote() {
    closeModalShareNote();
    showToast('Tautan catatan berhasil dikirimkan ke seluruh rekan terdaftar!');
}


/* ==============================================================================
   BAGIAN 2: HALAMAN KOMUNITAS & TEMAN (UC-12) - Ref Desain Gambar 10.1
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

function handleAddFriendSubmit(event) {
    event.preventDefault();
    const input = document.getElementById('inputNewFriendIdentifier');
    if (!input || !input.value.trim()) return;

    const val = input.value.trim();
    closeModalAddFriend();
    input.value = '';
    showToast(`Permintaan pertemanan berhasil dikirim ke ${val}!`);
}

/**
 * Terima permintaan pertemanan (pindahkan ke list teman)
 */
function acceptFriendRequest(reqId, name, username, initials) {
    const card = document.getElementById(`requestCard-${reqId}`);
    if (card) {
        card.remove();
    }

    // Update badge permintaan masuk
    const pendingContainer = document.getElementById('pendingRequestsContainer');
    const badge = document.getElementById('pendingRequestCountBadge');
    const pendingCount = pendingContainer ? pendingContainer.children.length : 0;
    if (badge) badge.textContent = `${pendingCount} Baru`;

    // Tambahkan ke database lokal teman
    activeFriendsDatabase.push({
        username: username,
        name: name,
        email: username.replace('@', '') + '@telkom.ac.id'
    });

    // Masukkan ke daftar teman visual
    const friendsList = document.getElementById('friendsContainerList');
    if (friendsList) {
        const newFriendId = 'FR-' + Date.now();
        const row = document.createElement('div');
        row.className = 'friend-item-row';
        row.id = `friendRow-${newFriendId}`;
        row.setAttribute('data-name', name);
        row.setAttribute('data-online', 'true');
        row.innerHTML = `
            <div class="friend-item-left">
                <div class="friend-avatar-wrap" style="background-color: #F8EDED; color: #7B3F4B;">
                    ${initials}
                    <span class="friend-online-dot online"></span>
                </div>
                <div class="friend-info-group">
                    <span class="friend-display-name">${escapeHtml(name)}</span>
                    <span class="friend-role-status">
                        Mahasiswa Informatika • <span class="status-online-text">Online</span>
                    </span>
                </div>
            </div>
            <div class="friend-actions-group">
                <button type="button" class="btn-share-with-friend" onclick="openModalShareWithFriend('${escapeHtml(name)}')">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="18" cy="5" r="3"></circle>
                        <circle cx="6" cy="12" r="3"></circle>
                        <circle cx="18" cy="19" r="3"></circle>
                        <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"></line>
                        <line x1="15.41" y1="6.51" x2="8.59" y2="10.49"></line>
                    </svg>
                    <span>Bagikan Catatan</span>
                </button>
                <button type="button" class="btn-friend-menu-tool" onclick="toggleFriendMenu(event, '${newFriendId}')">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="1.5"></circle>
                        <circle cx="12" cy="5" r="1.5"></circle>
                        <circle cx="12" cy="19" r="1.5"></circle>
                    </svg>
                </button>
                <div class="friend-dropdown-menu" id="friendMenu-${newFriendId}">
                    <button type="button" class="friend-dropdown-item" onclick="removeFriend('${newFriendId}', '${escapeHtml(name)}')">Hapus Teman</button>
                </div>
            </div>
        `;
        friendsList.prepend(row);
    }

    updateFriendsCounters();
    showToast(`Permintaan pertemanan dari ${name} diterima!`);
}

function declineFriendRequest(reqId, name) {
    const card = document.getElementById(`requestCard-${reqId}`);
    if (card) card.remove();

    const pendingContainer = document.getElementById('pendingRequestsContainer');
    const badge = document.getElementById('pendingRequestCountBadge');
    const pendingCount = pendingContainer ? pendingContainer.children.length : 0;
    if (badge) badge.textContent = `${pendingCount} Baru`;

    showToast(`Permintaan pertemanan dari ${name} ditolak.`);
}

function toggleFriendMenu(event, friendId) {
    event.stopPropagation();
    document.querySelectorAll('.friend-dropdown-menu.show').forEach(m => {
        if (m.id !== `friendMenu-${friendId}`) m.classList.remove('show');
    });

    const menu = document.getElementById(`friendMenu-${friendId}`);
    if (menu) menu.classList.toggle('show');
}

function removeFriend(friendId, name) {
    if (confirm(`Hapus ${name} dari daftar teman?`)) {
        const row = document.getElementById(`friendRow-${friendId}`);
        if (row) row.remove();

        activeFriendsDatabase = activeFriendsDatabase.filter(f => f.name !== name);
        updateFriendsCounters();
        showToast(`${name} telah dihapus dari daftar teman.`);
    }
}

function filterCommunityFriendsClientSide() {
    const input = document.getElementById('inputSearchCommunityFriends');
    const query = input ? input.value.toLowerCase().trim() : '';
    const rows = document.querySelectorAll('#friendsContainerList .friend-item-row');

    rows.forEach(row => {
        const name = (row.getAttribute('data-name') || '').toLowerCase();
        if (!query || name.includes(query)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

function filterFriendsByTab(tabType, element) {
    document.querySelectorAll('.btn-friends-tab').forEach(b => b.classList.remove('active'));
    if (element) element.classList.add('active');

    const rows = document.querySelectorAll('#friendsContainerList .friend-item-row');
    rows.forEach(row => {
        const isOnline = row.getAttribute('data-online') === 'true';
        if (tabType === 'all' || tabType === 'recent') {
            row.style.display = '';
        } else if (tabType === 'online') {
            row.style.display = isOnline ? '' : 'none';
        }
    });
}

function updateFriendsCounters() {
    const friendsList = document.getElementById('friendsContainerList');
    const count = friendsList ? friendsList.querySelectorAll('.friend-item-row').length : 0;
    const header = document.getElementById('friendsCountHeader');
    const tabAll = document.getElementById('tabFriendsAll');
    const statAccess = document.getElementById('statSharedAccessVal');

    if (header) header.textContent = `Daftar Teman (${count} Teman Aktif)`;
    if (tabAll) tabAll.textContent = `Semua (${count})`;
    if (statAccess) statAccess.textContent = `${count} Rekan`;
}

function escapeHtml(text) {
    if (!text) return '';
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
