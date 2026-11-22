/**
 * FlowNote v2.0 - Modul Notebook & Catatan (UC-01 & UC-02)
 * Client-Side State, Dynamic Filter/Sort, Modal Dialogs, & IMK Interactions
 */

let activeSelectedTemplate = 'blank';
let activeTopicFilter = 'all';

document.addEventListener('DOMContentLoaded', function () {
    // Tutup seluruh popup menu saat klik di luar elemen
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.folder-dropdown-wrap')) {
            document.querySelectorAll('.folder-menu-popup.show').forEach(el => el.classList.remove('show'));
        }
        if (!e.target.closest('.note-dropdown-wrap')) {
            document.querySelectorAll('.note-action-menu.show').forEach(el => el.classList.remove('show'));
        }
    });

    // Escape key untuk menutup seluruh modal aktif
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeModalCreateNote();
            closeModalCreateFolder();
        }
    });
});

/* ==============================================================================
   1. MODAL BUAT CATATAN BARU (UC-02.1)
   ============================================================================== */

function openModalCreateNote(folderSlug) {
    const modal = document.getElementById('modalCreateNote');
    if (!modal) return;

    modal.style.display = 'flex';

    // Set pilihan dropdown lokasi folder jika ada parameter yang diberikan
    const select = document.getElementById('selectNoteNotebook');
    if (select && folderSlug) {
        select.value = folderSlug.toLowerCase();
    }

    // Reset input dan pesan error
    const inputTitle = document.getElementById('inputNoteTitle');
    const errorMsg = document.getElementById('noteTitleError');
    if (inputTitle) {
        inputTitle.value = '';
        inputTitle.style.borderColor = '';
        setTimeout(() => inputTitle.focus(), 50);
    }
    if (errorMsg) errorMsg.style.display = 'none';

    // Kembalikan seleksi template ke 'blank' (Kertas Kosong)
    resetTemplateSelection();
}

function closeModalCreateNote() {
    const modal = document.getElementById('modalCreateNote');
    if (modal) modal.style.display = 'none';
}

function handleOverlayClick(event) {
    if (event.target && event.target.id === 'modalCreateNote') {
        closeModalCreateNote();
    }
}

function selectNoteTemplate(templateId, element) {
    activeSelectedTemplate = templateId;
    document.querySelectorAll('.template-choice-card').forEach(card => card.classList.remove('selected'));
    if (element) {
        element.classList.add('selected');
    }
}

function resetTemplateSelection() {
    activeSelectedTemplate = 'blank';
    document.querySelectorAll('.template-choice-card').forEach(card => {
        if (card.getAttribute('data-template-id') === 'blank') {
            card.classList.add('selected');
        } else {
            card.classList.remove('selected');
        }
    });
}

function handleCreateNoteSubmit(event) {
    event.preventDefault();
    const inputTitle = document.getElementById('inputNoteTitle');
    const selectFolder = document.getElementById('selectNoteNotebook');
    const errorMsg = document.getElementById('noteTitleError');

    const titleValue = inputTitle ? inputTitle.value.trim() : '';

    if (!titleValue || titleValue.length < 3) {
        if (inputTitle) inputTitle.style.borderColor = '#9E3B4D';
        if (errorMsg) errorMsg.style.display = 'block';
        return;
    }

    const folderSlug = selectFolder ? selectFolder.value : 'kuliah';
    const folderText = selectFolder ? selectFolder.options[selectFolder.selectedIndex].text.replace('📁', '').trim() : 'Kuliah';

    // Tutup modal
    closeModalCreateNote();

    // Jika sedang berada pada halaman detail folder yang cocok, masukkan kartu baru secara dinamis
    const notesContainer = document.getElementById('notesGridContainer');
    if (notesContainer) {
        const newNoteId = 'NOT-' + String(Math.floor(Math.random() * 900) + 100);
        const newCard = document.createElement('article');
        newCard.className = 'note-card-item';
        newCard.setAttribute('data-id', newNoteId);
        newCard.setAttribute('data-category', 'UMUM & RISET');
        newCard.setAttribute('data-title', titleValue);
        newCard.innerHTML = `
            <div class="note-card-header">
                <span class="note-category-tag">DRAF BARU</span>
                <div class="note-card-tools">
                    <button type="button" class="btn-note-tool btn-bookmark" onclick="toggleBookmarkNote(this, '${newNoteId}')" aria-label="Tandai Catatan">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"></path>
                        </svg>
                    </button>
                    <div class="note-dropdown-wrap">
                        <button type="button" class="btn-note-tool" onclick="toggleNoteActionMenu(event, '${newNoteId}')" aria-label="Aksi Catatan">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="1.5"></circle>
                                <circle cx="12" cy="5" r="1.5"></circle>
                                <circle cx="12" cy="19" r="1.5"></circle>
                            </svg>
                        </button>
                        <div class="note-action-menu" id="noteMenu-${newNoteId}">
                            <a href="#" class="note-menu-item" onclick="viewNoteDetail('${newNoteId}'); return false;">Buka Catatan</a>
                            <a href="#" class="note-menu-item" onclick="openModalShareNote('${newNoteId}'); return false;">Bagikan...</a>
                            <a href="#" class="note-menu-item item-danger" onclick="deleteNoteCard('${newNoteId}'); return false;">Hapus Catatan</a>
                        </div>
                    </div>
                </div>
            </div>
            <a href="#" class="note-card-body-link" onclick="viewNoteDetail('${newNoteId}'); return false;">
                <h2 class="note-item-title">${escapeHtml(titleValue)}</h2>
                <p class="note-item-excerpt">Lembar catatan baru dibuat dengan format template ${activeSelectedTemplate}. Siap untuk disunting...</p>
            </a>
            <div class="note-item-meta-row">
                <span class="meta-item">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
                    <span>Baru saja</span>
                </span>
                <span class="meta-item">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 14 14"></polyline><path d="M12 2v2"></path></svg>
                    <span>1 min baca</span>
                </span>
            </div>
            <div class="note-item-tags-row">
                <span class="note-tag-chip">#Baru</span>
                <span class="note-tag-chip">#Catatan</span>
            </div>
        `;
        notesContainer.prepend(newCard);
    }

    showToast(`Catatan "${titleValue}" berhasil dibuat! Mengalihkan ke Text Editor...`);
    setTimeout(() => {
        window.location.href = '/notes/tugas-implementasi-ppl';
    }, 700);
}


/* ==============================================================================
   2. MODAL TAMBAH FOLDER NOTEBOOK BARU (UC-01)
   ============================================================================== */

function openModalCreateFolder() {
    const modal = document.getElementById('modalCreateFolder');
    if (!modal) return;
    modal.style.display = 'flex';
    const inputName = document.getElementById('inputFolderName');
    const errorMsg = document.getElementById('folderNameError');
    if (inputName) {
        inputName.value = '';
        inputName.style.borderColor = '';
        setTimeout(() => inputName.focus(), 50);
    }
    if (errorMsg) errorMsg.style.display = 'none';
}

function closeModalCreateFolder() {
    const modal = document.getElementById('modalCreateFolder');
    if (modal) modal.style.display = 'none';
}

function handleOverlayClickFolder(event) {
    if (event.target && event.target.id === 'modalCreateFolder') {
        closeModalCreateFolder();
    }
}

function handleCreateFolderSubmit(event) {
    event.preventDefault();
    const inputName = document.getElementById('inputFolderName');
    const folderName = inputName ? inputName.value.trim() : '';

    if (!folderName) {
        if (inputName) inputName.style.borderColor = '#9E3B4D';
        return;
    }

    closeModalCreateFolder();

    const slug = folderName.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '') || 'folder-baru';

    // Jika pada halaman daftar notebook (/notebooks), tambahkan kartu baru secara dinamis
    const gridContainer = document.getElementById('notebooksGridContainer');
    const dashedCard = document.querySelector('.folder-card-dashed');

    if (gridContainer && dashedCard) {
        const newFolderCard = document.createElement('div');
        newFolderCard.className = 'folder-card';
        newFolderCard.setAttribute('data-slug', slug);
        newFolderCard.setAttribute('data-name', folderName);
        newFolderCard.setAttribute('data-count', '0');
        newFolderCard.innerHTML = `
            <div class="folder-card-top">
                <div class="folder-icon-box">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
                    </svg>
                </div>
                <div class="folder-dropdown-wrap">
                    <button type="button" class="btn-folder-dots" onclick="toggleFolderMenu(event, '${slug}')" aria-label="Menu folder ${escapeHtml(folderName)}">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="12" cy="12" r="1.5"></circle>
                            <circle cx="12" cy="5" r="1.5"></circle>
                            <circle cx="12" cy="19" r="1.5"></circle>
                        </svg>
                    </button>
                    <div class="folder-menu-popup" id="menu-${slug}">
                        <button type="button" class="menu-action-btn" onclick="renameFolder('${slug}', '${escapeHtml(folderName)}')">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path></svg>
                            <span>Ganti Nama</span>
                        </button>
                        <button type="button" class="menu-action-btn danger" onclick="deleteFolder('${slug}', '${escapeHtml(folderName)}')">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                            <span>Hapus</span>
                        </button>
                    </div>
                </div>
            </div>
            <a href="/notebooks/${slug}" class="folder-content-link">
                <h2 class="folder-title">${escapeHtml(folderName)}</h2>
                <p class="folder-count-text">0 catatan</p>
            </a>
            <div class="folder-divider"></div>
            <div class="folder-footer-row">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
                <span>Baru saja dibuat</span>
            </div>
        `;
        gridContainer.insertBefore(newFolderCard, dashedCard);
    }

    showToast(`Folder "${folderName}" berhasil ditambahkan!`);
}


/* ==============================================================================
   3. AKSI FOLDER (MENU TITIK TIGA: RENAME & DELETE)
   ============================================================================== */

function toggleFolderMenu(event, slug) {
    event.stopPropagation();
    const targetMenu = document.getElementById(`menu-${slug}`);
    document.querySelectorAll('.folder-menu-popup.show').forEach(menu => {
        if (menu !== targetMenu) menu.classList.remove('show');
    });
    if (targetMenu) {
        targetMenu.classList.toggle('show');
    }
}

function renameFolder(slug, currentName) {
    const newName = prompt(`Masukkan nama baru untuk folder "${currentName}":`, currentName);
    if (newName && newName.trim() && newName.trim() !== currentName) {
        const card = document.querySelector(`.folder-card[data-slug="${slug}"]`);
        if (card) {
            const titleEl = card.querySelector('.folder-title');
            if (titleEl) titleEl.textContent = newName.trim();
            card.setAttribute('data-name', newName.trim());
        }
        showToast(`Folder berhasil diubah menjadi "${newName.trim()}".`);
    }
}

function deleteFolder(slug, folderName) {
    if (confirm(`Apakah Anda yakin ingin menghapus folder "${folderName}" berserta seluruh catatan di dalamnya?`)) {
        const card = document.querySelector(`.folder-card[data-slug="${slug}"]`);
        if (card) {
            card.style.transition = 'opacity 0.2s, transform 0.2s';
            card.style.opacity = '0';
            card.style.transform = 'scale(0.95)';
            setTimeout(() => card.remove(), 200);
        }
        showToast(`Folder "${folderName}" telah dihapus.`);
    }
}


/* ==============================================================================
   4. PENCARIAN & SORTING CLIENT-SIDE HALAMAN FOLDER (/notebooks)
   ============================================================================== */

function filterFoldersClientSide() {
    const input = document.getElementById('inputSearchFolder');
    const keyword = input ? input.value.toLowerCase().trim() : '';
    const cards = document.querySelectorAll('.folder-card');

    cards.forEach(card => {
        const name = (card.getAttribute('data-name') || '').toLowerCase();
        if (name.includes(keyword)) {
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    });
}

function sortFoldersClientSide() {
    const select = document.getElementById('selectSortFolder');
    const sortVal = select ? select.value : 'terbaru';
    const grid = document.getElementById('notebooksGridContainer');
    const dashedCard = document.querySelector('.folder-card-dashed');
    if (!grid) return;

    const cards = Array.from(grid.querySelectorAll('.folder-card'));

    cards.sort((a, b) => {
        if (sortVal === 'nama-asc') {
            return (a.getAttribute('data-name') || '').localeCompare(b.getAttribute('data-name') || '');
        } else if (sortVal === 'catatan-desc') {
            return parseInt(b.getAttribute('data-count') || '0', 10) - parseInt(a.getAttribute('data-count') || '0', 10);
        }
        return 0; // Default: urutan semula
    });

    cards.forEach(c => grid.appendChild(c));
    if (dashedCard) grid.appendChild(dashedCard); // Selalu letakkan kartu dashed di akhir
}


/* ==============================================================================
   5. FILTER & SORTING CLIENT-SIDE HALAMAN CATATAN (/notebooks/<slug>)
   ============================================================================== */

function filterNotesClientSide() {
    const searchInput = document.getElementById('inputSearchNotes');
    const labelSelect = document.getElementById('selectLabelFilter');

    const keyword = searchInput ? searchInput.value.toLowerCase().trim() : '';
    const selectedLabel = labelSelect ? labelSelect.value : 'semua';

    const noteCards = document.querySelectorAll('.note-card-item');

    noteCards.forEach(card => {
        const title = (card.getAttribute('data-title') || '').toLowerCase();
        const category = (card.getAttribute('data-category') || '').toLowerCase();
        const textContent = card.textContent.toLowerCase();

        // 1. Cocokkan kata kunci
        const matchesKeyword = !keyword || title.includes(keyword) || textContent.includes(keyword);

        // 2. Cocokkan dropdown label
        let matchesLabel = true;
        if (selectedLabel === 'rpl') matchesLabel = category.includes('rekayasa');
        else if (selectedLabel === 'algoritma') matchesLabel = category.includes('algoritma');
        else if (selectedLabel === 'ai') matchesLabel = category.includes('kecerdasan') || category.includes('ai');
        else if (selectedLabel === 'db') matchesLabel = category.includes('basis data') || category.includes('database');
        else if (selectedLabel === 'os') matchesLabel = category.includes('operasi');
        else if (selectedLabel === 'jarkom') matchesLabel = category.includes('jaringan');

        // 3. Cocokkan filter chip topik
        let matchesTopic = true;
        if (activeTopicFilter === 'algoritma') matchesTopic = category.includes('algoritma');
        else if (activeTopicFilter === 'rpl') matchesTopic = category.includes('rekayasa');
        else if (activeTopicFilter === 'ai') matchesTopic = category.includes('kecerdasan');
        else if (activeTopicFilter === 'db') matchesTopic = category.includes('basis data');

        if (matchesKeyword && matchesLabel && matchesTopic) {
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    });
}

function filterByTopicChip(topicKey, buttonElement) {
    activeTopicFilter = topicKey;
    document.querySelectorAll('.topic-chip-pill').forEach(btn => btn.classList.remove('active'));
    if (buttonElement) {
        buttonElement.classList.add('active');
    }
    filterNotesClientSide();
}

function sortNotesClientSide() {
    const select = document.getElementById('selectSortNotes');
    const sortVal = select ? select.value : 'terbaru';
    const container = document.getElementById('notesGridContainer');
    if (!container) return;

    const cards = Array.from(container.querySelectorAll('.note-card-item'));

    cards.sort((a, b) => {
        if (sortVal === 'judul-asc') {
            return (a.getAttribute('data-title') || '').localeCompare(b.getAttribute('data-title') || '');
        } else if (sortVal === 'terlama') {
            return (a.getAttribute('data-id') || '').localeCompare(b.getAttribute('data-id') || '');
        }
        return (b.getAttribute('data-id') || '').localeCompare(a.getAttribute('data-id') || '');
    });

    cards.forEach(card => container.appendChild(card));
}

function setViewMode(mode) {
    const container = document.getElementById('notesGridContainer');
    const btnGrid = document.getElementById('btnViewGrid');
    const btnList = document.getElementById('btnViewList');

    if (!container) return;

    if (mode === 'list') {
        container.classList.add('list-view');
        if (btnList) btnList.classList.add('active');
        if (btnGrid) btnGrid.classList.remove('active');
    } else {
        container.classList.remove('list-view');
        if (btnGrid) btnGrid.classList.add('active');
        if (btnList) btnList.classList.remove('active');
    }
}


/* ==============================================================================
   6. AKSI CATATAN: BOOKMARK, MENU & INTERAKSI
   ============================================================================== */

function toggleBookmarkNote(button, noteId) {
    const isBookmarked = button.classList.toggle('bookmarked');
    const svg = button.querySelector('svg');
    if (svg) {
        svg.setAttribute('fill', isBookmarked ? 'currentColor' : 'none');
    }
    showToast(isBookmarked ? 'Catatan berhasil ditambahkan ke Bookmark.' : 'Tanda bookmark dilepaskan.');
}

function toggleNoteActionMenu(event, noteId) {
    event.stopPropagation();
    const menu = document.getElementById(`noteMenu-${noteId}`);
    document.querySelectorAll('.note-action-menu.show').forEach(m => {
        if (m !== menu) m.classList.remove('show');
    });
    if (menu) menu.classList.toggle('show');
}

function viewNoteDetail(noteId) {
    showToast(`Membuka lembar catatan #${noteId}...`);
}

function openModalShareNote(noteId) {
    showToast(`Membuka dialog bagikan tautan untuk catatan #${noteId}...`);
}

function deleteNoteCard(noteId) {
    if (confirm('Apakah Anda yakin ingin menghapus catatan ini?')) {
        const card = document.querySelector(`.note-card-item[data-id="${noteId}"]`);
        if (card) {
            card.style.opacity = '0';
            card.style.transform = 'scale(0.95)';
            setTimeout(() => card.remove(), 200);
        }
        showToast('Catatan berhasil dihapus.');
    }
}

function handleImportDocument() {
    showToast('Fitur Impor Dokumen (.md, .pdf, .docx) siap diintegrasikan.');
}

function handleNextPage() {
    showToast('Halaman berikutnya dimuat (demo client-side pagination).');
}


/* ==============================================================================
   7. HELPER NOTIFIKASI TOAST & SANITASI
   ============================================================================== */

let toastTimeout;
function showToast(message) {
    const toastBox = document.getElementById('flownoteToast');
    const toastMsg = document.getElementById('toastMessage');

    if (!toastBox || !toastMsg) {
        // Fallback jika elemen toast tidak ada
        console.log('[FlowNote Toast]:', message);
        return;
    }

    toastMsg.textContent = message;
    toastBox.style.display = 'flex';

    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => {
        toastBox.style.display = 'none';
    }, 3200);
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, function (m) { return map[m]; });
}
