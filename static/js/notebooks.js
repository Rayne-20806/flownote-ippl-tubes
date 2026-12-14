/**
 * FlowNote v2.0 - Modul Notebook & Catatan (UC-01 & UC-02)
 * Terhubung ke MySQL melalui NotebookController & CatatanController REST API
 */

let activeSelectedTemplate = 'blank';
let activeTopicFilter = 'all';

document.addEventListener('DOMContentLoaded', function () {
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.folder-dropdown-wrap')) {
            document.querySelectorAll('.folder-menu-popup.show').forEach(el => el.classList.remove('show'));
        }
        if (!e.target.closest('.note-dropdown-wrap')) {
            document.querySelectorAll('.note-action-menu.show').forEach(el => el.classList.remove('show'));
        }
    });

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

function openModalCreateNote(folderIdOrSlug) {
    const modal = document.getElementById('modalCreateNote');
    if (!modal) return;

    modal.style.display = 'flex';

    const select = document.getElementById('selectNoteNotebook');
    if (select && folderIdOrSlug) {
        const key = String(folderIdOrSlug).toLowerCase();
        const opt = Array.from(select.options).find(
            o => o.value.toLowerCase() === key || (o.getAttribute('data-slug') || '').toLowerCase() === key
        );
        if (opt) select.value = opt.value;
    }

    const inputTitle = document.getElementById('inputNoteTitle');
    const errorMsg = document.getElementById('noteTitleError');
    const selectCat = document.getElementById('selectNoteCategory');
    const customCat = document.getElementById('inputNoteCategoryCustom');
    if (selectCat) selectCat.value = 'Catatan';
    if (customCat) {
        customCat.value = '';
        customCat.style.display = 'none';
    }
    if (inputTitle) {
        inputTitle.value = '';
        inputTitle.style.borderColor = '';
        setTimeout(() => inputTitle.focus(), 50);
    }
    if (errorMsg) errorMsg.style.display = 'none';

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

function toggleCustomNoteCategory(val) {
    const customInput = document.getElementById('inputNoteCategoryCustom');
    if (!customInput) return;
    if (val === '__custom__') {
        customInput.style.display = 'block';
        setTimeout(() => customInput.focus(), 30);
    } else {
        customInput.style.display = 'none';
        customInput.value = '';
    }
}

async function handleCreateNoteSubmit(event) {
    event.preventDefault();
    const inputTitle = document.getElementById('inputNoteTitle');
    const selectFolder = document.getElementById('selectNoteNotebook');
    const selectCat = document.getElementById('selectNoteCategory');
    const customCat = document.getElementById('inputNoteCategoryCustom');
    const errorMsg = document.getElementById('noteTitleError');

    const titleValue = inputTitle ? inputTitle.value.trim() : '';

    if (!titleValue || titleValue.length < 3) {
        if (inputTitle) inputTitle.style.borderColor = '#9E3B4D';
        if (errorMsg) errorMsg.style.display = 'block';
        return;
    }

    const idNotebook = selectFolder ? selectFolder.value : '';
    let selectedKategori = selectCat ? selectCat.value : 'Catatan';
    if (selectedKategori === '__custom__') {
        selectedKategori = customCat ? customCat.value.trim() : 'Catatan';
        if (!selectedKategori) selectedKategori = 'Catatan';
    }

    try {
        const res = await fetch('/api/notes', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                idNotebook: idNotebook,
                judulCatatan: titleValue,
                templateId: activeSelectedTemplate,
                kategori: selectedKategori
            })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.note) {
            showToast(payload.message || 'Gagal membuat catatan baru.');
            return;
        }

        closeModalCreateNote();
        const noteId = payload.data.note.idCatatan;
        showToast(`Catatan "${titleValue}" berhasil disimpan! Mengalihkan ke Text Editor...`);
        setTimeout(() => {
            window.location.href = `/notes/${encodeURIComponent(noteId)}`;
        }, 450);
    } catch (err) {
        showToast('Koneksi server gagal saat membuat catatan.');
    }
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

async function handleCreateFolderSubmit(event) {
    event.preventDefault();
    const inputName = document.getElementById('inputFolderName');
    const errorMsg = document.getElementById('folderNameError');
    const folderName = inputName ? inputName.value.trim() : '';

    if (!folderName || folderName.length < 2) {
        if (inputName) inputName.style.borderColor = '#9E3B4D';
        if (errorMsg) {
            errorMsg.textContent = 'Nama folder minimal 2 karakter.';
            errorMsg.style.display = 'block';
        }
        return;
    }

    try {
        const res = await fetch('/api/notebooks', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ namaNotebook: folderName })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.notebook) {
            if (errorMsg) {
                errorMsg.textContent = payload.message || 'Gagal membuat notebook.';
                errorMsg.style.display = 'block';
            } else {
                showToast(payload.message || 'Gagal membuat notebook.');
            }
            return;
        }

        const nb = payload.data.notebook;
        closeModalCreateFolder();

        // Tambahkan opsi ke dropdown modal buat catatan
        const select = document.getElementById('selectNoteNotebook');
        if (select) {
            const opt = document.createElement('option');
            opt.value = nb.idNotebook;
            opt.setAttribute('data-slug', nb.slug);
            opt.textContent = nb.NamaNotebook;
            select.appendChild(opt);
        }

        const gridContainer = document.getElementById('notebooksGridContainer');
        const dashedCard = document.querySelector('.folder-card-dashed');
        if (gridContainer && dashedCard) {
            const nowIso = nb.updated_ts || new Date().toISOString().slice(0, 19);
            const newFolderCard = document.createElement('div');
            newFolderCard.className = 'folder-card';
            newFolderCard.setAttribute('data-id', nb.idNotebook);
            newFolderCard.setAttribute('data-slug', nb.slug);
            newFolderCard.setAttribute('data-name', nb.NamaNotebook);
            newFolderCard.setAttribute('data-count', '0');
            newFolderCard.setAttribute('data-updated', nowIso);
            newFolderCard.innerHTML = `
                <div class="folder-card-top">
                    <div class="folder-icon-box">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
                        </svg>
                    </div>
                    <div class="folder-dropdown-wrap">
                        <button type="button" class="btn-folder-dots" onclick="toggleFolderMenu(event, '${nb.idNotebook}')" aria-label="Menu folder ${escapeHtml(nb.NamaNotebook)}">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="1.5"></circle>
                                <circle cx="12" cy="5" r="1.5"></circle>
                                <circle cx="12" cy="19" r="1.5"></circle>
                            </svg>
                        </button>
                        <div class="folder-menu-popup" id="menu-${nb.idNotebook}">
                            <button type="button" class="menu-action-btn" onclick="renameFolder('${nb.idNotebook}', '${escapeHtml(nb.NamaNotebook)}')">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path></svg>
                                <span>Ganti Nama</span>
                            </button>
                            <button type="button" class="menu-action-btn danger" onclick="deleteFolder('${nb.idNotebook}', '${escapeHtml(nb.NamaNotebook)}')">
                                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                                <span>Hapus</span>
                            </button>
                        </div>
                    </div>
                </div>
                <a href="/notebooks/${nb.slug}" class="folder-content-link">
                    <h2 class="folder-title">${escapeHtml(nb.NamaNotebook)}</h2>
                    <p class="folder-count-text">0 catatan</p>
                </a>
                <div class="folder-divider"></div>
                <div class="folder-footer-row">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
                    <span>Baru saja dibuat</span>
                </div>
            `;
            gridContainer.insertBefore(newFolderCard, dashedCard);
            sortFoldersClientSide();
        }

        const sidebarSub = document.getElementById('sidebarNotebookSubmenu');
        if (sidebarSub) {
            const link = document.createElement('a');
            link.href = `/notebooks/${nb.slug}`;
            link.className = 'submenu-item';
            link.innerHTML = `<span class="submenu-indicator"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path></svg></span><span>${escapeHtml(nb.NamaNotebook)}</span>`;
            sidebarSub.appendChild(link);
        }

        showToast(payload.message || `Folder "${nb.NamaNotebook}" berhasil disimpan!`);
    } catch (err) {
        showToast('Gagal terhubung ke server.');
    }
}

/* ==============================================================================
   3. AKSI FOLDER (MENU TITIK TIGA: RENAME & DELETE)
   ============================================================================== */

function toggleFolderMenu(event, idNotebook) {
    event.stopPropagation();
    const targetMenu = document.getElementById(`menu-${idNotebook}`);
    document.querySelectorAll('.folder-menu-popup.show').forEach(menu => {
        if (menu !== targetMenu) menu.classList.remove('show');
    });
    if (targetMenu) {
        targetMenu.classList.toggle('show');
    }
}

async function renameFolder(idNotebook, currentName) {
    const newName = await window.flowPrompt({
        title: 'Ganti Nama Notebook',
        message: `Ubah nama folder notebook "${currentName}" agar lebih mudah dikenali:`,
        label: 'Nama Notebook Baru',
        defaultValue: currentName,
        placeholder: 'Misal: Kuliah IPPL Semester 5',
        confirmText: 'Simpan Nama',
        validate: (v) => (!v || v.trim().length < 2 ? 'Nama notebook minimal 2 karakter.' : null),
    });
    if (!newName || !newName.trim() || newName.trim() === currentName) return;

    try {
        const res = await fetch(`/api/notebooks/${encodeURIComponent(idNotebook)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ namaBaru: newName.trim() })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal mengubah nama folder.');
            return;
        }
        const clean = payload.data.NamaNotebook;
        const newSlug = payload.data.slug;
        const card = document.querySelector(`.folder-card[data-id="${idNotebook}"]`);
        if (card) {
            const titleEl = card.querySelector('.folder-title');
            const linkEl = card.querySelector('.folder-content-link');
            if (titleEl) titleEl.textContent = clean;
            if (linkEl) linkEl.href = `/notebooks/${newSlug}`;
            card.setAttribute('data-name', clean);
            card.setAttribute('data-slug', newSlug);
        }
        showToast(payload.message || `Folder diubah menjadi "${clean}".`);
    } catch (err) {
        showToast('Gagal menyimpan perubahan nama folder.');
    }
}

async function deleteFolder(idNotebook, folderName) {
    const ok = await window.flowConfirm({
        title: 'Hapus Notebook',
        message: `Apakah Anda yakin ingin menghapus folder "${folderName}" beserta seluruh catatan di dalamnya? Tindakan ini tidak dapat dibatalkan.`,
        confirmText: 'Ya, Hapus Folder',
        danger: true,
    });
    if (!ok) {
        return;
    }
    try {
        const res = await fetch(`/api/notebooks/${encodeURIComponent(idNotebook)}`, {
            method: 'DELETE'
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus folder.');
            return;
        }
        const card = document.querySelector(`.folder-card[data-id="${idNotebook}"]`);
        if (card) {
            card.style.transition = 'opacity 0.2s, transform 0.2s';
            card.style.opacity = '0';
            card.style.transform = 'scale(0.95)';
            setTimeout(() => card.remove(), 200);
        }
        showToast(payload.message || `Folder "${folderName}" telah dihapus.`);
    } catch (err) {
        showToast('Gagal terhubung ke server saat menghapus folder.');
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
        card.style.display = name.includes(keyword) ? 'flex' : 'none';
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
        const aTime = a.getAttribute('data-updated') || '';
        const bTime = b.getAttribute('data-updated') || '';
        const aName = (a.getAttribute('data-name') || '').toLowerCase();
        const bName = (b.getAttribute('data-name') || '').toLowerCase();

        if (sortVal === 'nama-asc') {
            return aName.localeCompare(bName);
        } else if (sortVal === 'catatan-desc') {
            const diff = parseInt(b.getAttribute('data-count') || '0', 10) - parseInt(a.getAttribute('data-count') || '0', 10);
            return diff !== 0 ? diff : bTime.localeCompare(aTime);
        } else if (sortVal === 'terlama') {
            const diff = aTime.localeCompare(bTime);
            return diff !== 0 ? diff : aName.localeCompare(bName);
        }
        // Default: terbaru (diperbarui terakhir berada paling awal, akurat hingga menit/detik)
        const diff = bTime.localeCompare(aTime);
        return diff !== 0 ? diff : aName.localeCompare(bName);
    });

    cards.forEach(c => grid.appendChild(c));
    if (dashedCard) grid.appendChild(dashedCard);
}

/* ==============================================================================
   5. FILTER & SORTING HALAMAN CATATAN (/notebooks/<slug>)
   ============================================================================== */

function handleLabelDropdownChange(selectedVal) {
    const key = (!selectedVal || selectedVal === 'semua') ? 'all' : selectedVal.toLowerCase();
    activeTopicFilter = key;
    document.querySelectorAll('.topic-chip-pill').forEach(btn => {
        const chipKey = (btn.getAttribute('data-topic-key') || '').toLowerCase();
        btn.classList.toggle('active', chipKey === key);
    });
    filterNotesClientSide();
}

function filterByTopicChip(topicKey, buttonElement) {
    const key = (topicKey || 'all').toLowerCase();
    activeTopicFilter = key;
    document.querySelectorAll('.topic-chip-pill').forEach(btn => btn.classList.remove('active'));
    if (buttonElement) buttonElement.classList.add('active');

    const labelSelect = document.getElementById('selectLabelFilter');
    if (labelSelect) {
        const targetOpt = key === 'all' ? 'semua' : key;
        if (Array.from(labelSelect.options).some(o => o.value.toLowerCase() === targetOpt)) {
            labelSelect.value = targetOpt;
        }
    }
    filterNotesClientSide();
}

function filterNotesClientSide() {
    const searchInput = document.getElementById('inputSearchNotes');
    const labelSelect = document.getElementById('selectLabelFilter');

    const keyword = searchInput ? searchInput.value.toLowerCase().trim() : '';
    const dropdownVal = labelSelect ? labelSelect.value.toLowerCase() : 'semua';
    const effectiveLabel = (activeTopicFilter && activeTopicFilter !== 'all')
        ? activeTopicFilter
        : (dropdownVal !== 'semua' ? dropdownVal : 'all');

    const noteCards = document.querySelectorAll('.note-card-item');
    let visibleCount = 0;

    noteCards.forEach(card => {
        const title = (card.getAttribute('data-title') || '').toLowerCase();
        const category = (card.getAttribute('data-category') || '').toLowerCase();
        const tagsList = (card.getAttribute('data-tags') || '')
            .toLowerCase()
            .split(',')
            .map(s => s.trim())
            .filter(Boolean);
        const textContent = card.textContent.toLowerCase();

        const matchesKeyword = !keyword || title.includes(keyword) || textContent.includes(keyword);
        const matchesLabel = effectiveLabel === 'all' || category === effectiveLabel || tagsList.includes(effectiveLabel);

        if (matchesKeyword && matchesLabel) {
            card.style.display = 'flex';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });

    const emptyFilterEl = document.getElementById('notesFilterEmptyState');
    if (emptyFilterEl && noteCards.length > 0) {
        emptyFilterEl.style.display = visibleCount === 0 ? 'block' : 'none';
    }

    const paginationEl = document.getElementById('notebookPaginationText');
    if (paginationEl) {
        const total = parseInt(paginationEl.getAttribute('data-total') || String(noteCards.length), 10);
        const folderName = paginationEl.getAttribute('data-folder') || '';
        paginationEl.innerHTML = `Menampilkan ${visibleCount} dari ${total} catatan di folder <em>${escapeHtml(folderName)}</em>`;
    }
}

function resetNotebookNoteFilters() {
    const searchInput = document.getElementById('inputSearchNotes');
    const labelSelect = document.getElementById('selectLabelFilter');
    if (searchInput) searchInput.value = '';
    if (labelSelect) labelSelect.value = 'semua';
    const allChip = document.querySelector('.topic-chip-pill[data-topic-key="all"]');
    filterByTopicChip('all', allChip);
}

function sortNotesClientSide() {
    const select = document.getElementById('selectSortNotes');
    const sortVal = select ? select.value : 'bookmark';
    const container = document.getElementById('notesGridContainer');
    if (!container) return;

    const emptyFilterEl = document.getElementById('notesFilterEmptyState');
    const cards = Array.from(container.querySelectorAll('.note-card-item'));
    cards.sort((a, b) => {
        if (sortVal === 'bookmark') {
            const bmDiff = Number(b.getAttribute('data-bookmarked') || 0) - Number(a.getAttribute('data-bookmarked') || 0);
            if (bmDiff !== 0) return bmDiff;
            return (b.getAttribute('data-updated') || '').localeCompare(a.getAttribute('data-updated') || '');
        }
        if (sortVal === 'judul-asc') {
            return (a.getAttribute('data-title') || '').localeCompare(b.getAttribute('data-title') || '', 'id', { sensitivity: 'base' });
        } else if (sortVal === 'judul-desc') {
            return (b.getAttribute('data-title') || '').localeCompare(a.getAttribute('data-title') || '', 'id', { sensitivity: 'base' });
        } else if (sortVal === 'terlama') {
            return (a.getAttribute('data-updated') || '').localeCompare(b.getAttribute('data-updated') || '');
        }
        return (b.getAttribute('data-updated') || '').localeCompare(a.getAttribute('data-updated') || '');
    });
    cards.forEach(card => container.appendChild(card));
    if (emptyFilterEl) container.appendChild(emptyFilterEl);
}

async function changeNoteCategoryPrompt(noteId, currentCategory) {
    const curr = currentCategory || 'Catatan';
    const nextKat = await window.flowPrompt({
        title: 'Ubah Kategori Kartu Catatan',
        message: 'Pilih label kategori cepat di bawah atau ketik kategori kustom:',
        label: 'Kategori / Label Utama',
        defaultValue: curr,
        placeholder: 'Misal: Tugas Besar, Riset, Rangkuman',
        suggestions: ['Catatan', 'Tugas Besar', 'Rangkuman', 'Riset', 'Materi Kuliah'],
        confirmText: 'Simpan Kategori',
    });
    if (nextKat === null) return;
    const cleaned = nextKat.trim().replace(/^#+/, '');

    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}/category`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ kategori: cleaned || 'Catatan' })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memperbarui kategori catatan.');
            return;
        }
        showToast(payload.message || 'Kategori catatan berhasil diperbarui!');
        setTimeout(() => window.location.reload(), 350);
    } catch (err) {
        showToast('Gagal terhubung ke server saat mengubah kategori.');
    }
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
   6. AKSI CATATAN: BOOKMARK, MENU & HAPUS (MYSQL API)
   ============================================================================== */

async function toggleBookmarkNote(button, noteId) {
    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}/bookmark`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memperbarui bookmark.');
            return;
        }
        const isBookmarked = Boolean(payload.data && payload.data.bookmarked);
        button.classList.toggle('bookmarked', isBookmarked);
        button.title = isBookmarked ? 'Hapus Bookmark' : 'Tandai Bookmark';
        const svg = button.querySelector('svg');
        if (svg) svg.setAttribute('fill', isBookmarked ? 'currentColor' : 'none');
        const card = button.closest('.note-card-item');
        if (card) card.setAttribute('data-bookmarked', isBookmarked ? '1' : '0');
        const sortSelect = document.getElementById('selectSortNotes');
        if (!sortSelect || sortSelect.value === 'bookmark') {
            sortNotesClientSide();
        }
        showToast(payload.message);
    } catch (err) {
        showToast('Gagal menyimpan status bookmark.');
    }
}

function toggleNoteActionMenu(event, noteId) {
    event.stopPropagation();
    const menu = document.getElementById(`noteMenu-${noteId}`);
    document.querySelectorAll('.note-action-menu.show').forEach(m => {
        if (m !== menu) m.classList.remove('show');
    });
    if (menu) menu.classList.toggle('show');
}

async function deleteNoteCard(noteId) {
    const ok = await window.flowConfirm({
        title: 'Hapus Catatan',
        message: 'Apakah Anda yakin ingin menghapus catatan ini beserta lampiran terkait secara permanen?',
        confirmText: 'Ya, Hapus',
        danger: true,
    });
    if (!ok) return;
    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}`, { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus catatan.');
            return;
        }
        const card = document.querySelector(`.note-card-item[data-id="${noteId}"]`);
        if (card) {
            card.style.opacity = '0';
            card.style.transform = 'scale(0.95)';
            setTimeout(() => card.remove(), 200);
        }
        showToast(payload.message || 'Catatan berhasil dihapus.');
    } catch (err) {
        showToast('Koneksi server gagal saat menghapus catatan.');
    }
}

function handleImportDocument() {
    openModalCreateNote();
}

/* ==============================================================================
   7. HELPER NOTIFIKASI TOAST & SANITASI
   ============================================================================== */

let toastTimeout;
function showToast(message) {
    const toastBox = document.getElementById('flownoteToast');
    const toastMsg = document.getElementById('toastMessage');

    if (!toastBox || !toastMsg) {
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
    return String(text || '').replace(/[&<>"']/g, function (m) { return map[m]; });
}
