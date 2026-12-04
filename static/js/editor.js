/**
 * FlowNote v2.0 - Notes & Text Editor JavaScript (editor.js)
 * Modul Catatan: Halaman Semua Catatan (UC-04) & Text Editor Catatan (UC-02)
 */

let autoSaveTimer = null;
let activeAllNotesFolder = 'all';

document.addEventListener('DOMContentLoaded', function () {
    // Tutup popup menu saat klik di luar elemen
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.note-dots-wrap')) {
            document.querySelectorAll('.all-note-menu-popup.show').forEach(m => m.classList.remove('show'));
        }
        if (!e.target.closest('.editor-extra-menu-wrap')) {
            const popup = document.getElementById('editorExtraPopup');
            if (popup) popup.classList.remove('show');
        }
    });

    // Jika halaman /notes dibuka dengan ?q= dari Search Global Topbar
    const searchInput = document.getElementById('inputSmartSearch');
    if (searchInput) {
        const urlParams = new URLSearchParams(window.location.search);
        const query = urlParams.get('q');
        if (query && query.trim()) {
            searchInput.value = query.trim();
            filterAllNotesClientSide();
        }
    }

    // Inisialisasi hitungan kata dan karakter di editor
    calculateWordAndCharCount();
});


/* ==============================================================================
   1. LOGIKA HALAMAN SEMUA CATATAN (all_notes.html / UC-04)
   ============================================================================== */

function setNotesViewMode(mode) {
    const grid = document.getElementById('allNotesGridContainer');
    const btnGrid = document.getElementById('btnNotesGrid');
    const btnList = document.getElementById('btnNotesList');

    if (!grid) return;

    if (mode === 'list') {
        grid.classList.add('list-view');
        if (btnList) btnList.classList.add('active');
        if (btnGrid) btnGrid.classList.remove('active');
    } else {
        grid.classList.remove('list-view');
        if (btnGrid) btnGrid.classList.add('active');
        if (btnList) btnList.classList.remove('active');
    }
}

function handleExportSummary() {
    showToast('Ringkasan 45 catatan berhasil disiapkan untuk diunduh (PDF / JSON).');
}

function selectFolderChip(folderSlug, buttonElement) {
    activeAllNotesFolder = folderSlug;
    document.querySelectorAll('.folder-chip-btn').forEach(btn => btn.classList.remove('active'));
    if (buttonElement) {
        buttonElement.classList.add('active');
    }

    const selectFolder = document.getElementById('selectFolderFilter');
    if (selectFolder) {
        selectFolder.value = folderSlug === 'all' ? 'semua' : folderSlug;
    }

    filterAllNotesClientSide();
}

function filterAllNotesClientSide() {
    const searchInput = document.getElementById('inputSmartSearch');
    const folderSelect = document.getElementById('selectFolderFilter');
    const tagSelect = document.getElementById('selectTagFilter');

    const keyword = searchInput ? searchInput.value.toLowerCase().trim() : '';
    const selectedFolder = folderSelect ? folderSelect.value : 'semua';
    const selectedTag = tagSelect ? tagSelect.value : 'semua';

    const cards = document.querySelectorAll('.all-note-card');

    let visibleCount = 0;
    cards.forEach(card => {
        const title = (card.getAttribute('data-title') || '').toLowerCase();
        const folder = (card.getAttribute('data-folder') || '').toLowerCase();
        const textContent = card.textContent.toLowerCase();

        // 1. Keyword match
        const matchesKeyword = !keyword || title.includes(keyword) || textContent.includes(keyword);

        // 2. Folder match (Chip or Select)
        let matchesFolder = true;
        if (selectedFolder !== 'semua') {
            matchesFolder = (folder === selectedFolder);
        } else if (activeAllNotesFolder !== 'all') {
            matchesFolder = (folder === activeAllNotesFolder);
        }

        // 3. Tag match
        let matchesTag = true;
        if (selectedTag !== 'semua') {
            matchesTag = textContent.includes(selectedTag);
        }

        if (matchesKeyword && matchesFolder && matchesTag) {
            card.style.display = 'flex';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });

    const countEl = document.getElementById('displayedNotesCount');
    if (countEl) {
        countEl.textContent = `• ${visibleCount} Ditampilkan`;
    }
}

function sortAllNotesClientSide() {
    const select = document.getElementById('selectSortAllNotes');
    const sortVal = select ? select.value : 'terbaru';
    const container = document.getElementById('allNotesGridContainer');
    if (!container) return;

    const cards = Array.from(container.querySelectorAll('.all-note-card'));

    cards.sort((a, b) => {
        if (sortVal === 'judul-asc') {
            return (a.getAttribute('data-title') || '').localeCompare(b.getAttribute('data-title') || '');
        } else if (sortVal === 'kata-desc') {
            const wordsA = parseInt((a.getAttribute('data-words') || '0').replace(/\D/g, ''), 10);
            const wordsB = parseInt((b.getAttribute('data-words') || '0').replace(/\D/g, ''), 10);
            return wordsB - wordsA;
        } else if (sortVal === 'terlama') {
            return (a.getAttribute('data-id') || '').localeCompare(b.getAttribute('data-id') || '');
        }
        return (b.getAttribute('data-id') || '').localeCompare(a.getAttribute('data-id') || '');
    });

    cards.forEach(c => container.appendChild(c));
}

function togglePinNote(button, noteId) {
    const isPinned = button.classList.toggle('pinned');
    showToast(isPinned ? 'Catatan disematkan ke baris teratas.' : 'Sematkan catatan dilepas.');
}

function toggleAllNoteMenu(event, noteId) {
    event.stopPropagation();
    const menu = document.getElementById(`allNoteMenu-${noteId}`);
    document.querySelectorAll('.all-note-menu-popup.show').forEach(m => {
        if (m !== menu) m.classList.remove('show');
    });
    if (menu) menu.classList.toggle('show');
}

function deleteAllNoteCard(noteId) {
    if (confirm('Apakah Anda yakin ingin menghapus catatan ini?')) {
        const card = document.querySelector(`.all-note-card[data-id="${noteId}"]`);
        if (card) {
            card.style.opacity = '0';
            card.style.transform = 'scale(0.95)';
            setTimeout(() => card.remove(), 200);
        }
        showToast('Catatan berhasil dihapus dari sistem.');
    }
}

function handleGoToPage(pageNum) {
    document.querySelectorAll('.page-num-btn').forEach(btn => {
        btn.classList.toggle('active', btn.textContent.trim() === String(pageNum));
    });
    showToast(`Menampilkan daftar catatan pada halaman ${pageNum} dari 5.`);
}


/* ==============================================================================
   2. LOGIKA TEXT EDITOR CATATAN (editor.html / UC-02)
   ============================================================================== */

function handleEditorContentChange() {
    // 1. Ubah status menjadi 'Menyimpan...' dengan animasi dot kuning
    const statusText = document.getElementById('editorSaveStatus');
    const dot = document.querySelector('.save-status-dot');

    if (statusText) statusText.textContent = 'Menyimpan...';
    if (dot) dot.classList.add('saving');

    // 2. Debounce auto-save 800ms
    clearTimeout(autoSaveTimer);
    autoSaveTimer = setTimeout(() => {
        if (statusText) statusText.textContent = 'Tersimpan';
        if (dot) dot.classList.remove('saving');
    }, 800);

    // 3. Perbarui hitungan kata & karakter
    calculateWordAndCharCount();
}

function calculateWordAndCharCount() {
    const titleEl = document.getElementById('editorTitle');
    const bodyEl = document.getElementById('editorContent');
    const counterEl = document.getElementById('wordCharCounter');

    if (!counterEl) return;

    const titleText = titleEl ? titleEl.innerText : '';
    const bodyText = bodyEl ? bodyEl.innerText : '';
    const fullText = (titleText + ' ' + bodyText).trim();

    const words = fullText ? fullText.split(/\s+/).filter(w => w.length > 0).length : 0;
    const chars = fullText.length;

    counterEl.textContent = `${words} kata • ${chars.toLocaleString('id-ID')} karakter`;
}

/* --- MANAJEMEN TAG CATATAN --- */

function showInlineTagInput() {
    const triggerBtn = document.getElementById('btnAddTagTrigger');
    const inputBox = document.getElementById('inlineTagBox');
    const input = document.getElementById('inputNewTag');

    if (triggerBtn) triggerBtn.style.display = 'none';
    if (inputBox) {
        inputBox.style.display = 'inline-flex';
        if (input) {
            input.value = '';
            input.focus();
        }
    }
}

function hideInlineTagInput() {
    const triggerBtn = document.getElementById('btnAddTagTrigger');
    const inputBox = document.getElementById('inlineTagBox');

    if (triggerBtn) triggerBtn.style.display = 'inline-block';
    if (inputBox) inputBox.style.display = 'none';
}

function handleTagInputKey(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        confirmAddTag();
    } else if (e.key === 'Escape') {
        hideInlineTagInput();
    }
}

function confirmAddTag() {
    const input = document.getElementById('inputNewTag');
    let tagVal = input ? input.value.trim() : '';

    if (!tagVal) {
        hideInlineTagInput();
        return;
    }

    if (!tagVal.startsWith('#')) {
        tagVal = '#' + tagVal;
    }

    const tagsList = document.getElementById('editorTagsList');
    if (tagsList) {
        const newTagPill = document.createElement('span');
        newTagPill.className = 'editor-tag-pill';
        newTagPill.innerHTML = `
            <span>${escapeHtml(tagVal)}</span>
            <button type="button" class="btn-remove-tag" onclick="removeTagChip(this)" title="Hapus tag">&times;</button>
        `;
        tagsList.appendChild(newTagPill);
    }

    hideInlineTagInput();
    handleEditorContentChange();
    showToast(`Tag ${tagVal} berhasil ditambahkan.`);
}

function removeTagChip(btn) {
    const pill = btn.closest('.editor-tag-pill');
    if (pill) {
        pill.remove();
        handleEditorContentChange();
    }
}

/* --- INTERAKTIF CHECKLIST TARGET PENGERJAAN --- */

function updateTaskProgress() {
    const items = document.querySelectorAll('#taskChecklistItems .task-checkbox-item input[type="checkbox"]');
    const badge = document.getElementById('taskProgressBadge');
    if (!items || items.length === 0 || !badge) return;

    const total = items.length;
    let checkedCount = 0;
    items.forEach(inp => {
        if (inp.checked) checkedCount++;
    });

    const percent = Math.round((checkedCount / total) * 100);
    badge.textContent = `${percent}% Selesai`;

    handleEditorContentChange();
}

/* --- SALIN BLOK KODE --- */

function copyCodeSnippet(button) {
    const codeEl = document.getElementById('sampleCodeText');
    if (!codeEl) return;

    navigator.clipboard.writeText(codeEl.innerText).then(() => {
        const textSpan = button.querySelector('.copy-text');
        if (textSpan) {
            const originalText = textSpan.textContent;
            textSpan.textContent = 'Tersalin!';
            setTimeout(() => {
                textSpan.textContent = originalText;
            }, 2000);
        }
        showToast('Potongan kode berhasil disalin ke clipboard.');
    });
}

/* --- FORMATTING TOOLBAR PERINTAH --- */

function execEditorCommand(command) {
    document.execCommand(command, false, null);
    handleEditorContentChange();
}

function execFormatBlock(format) {
    document.execCommand('formatBlock', false, format);
    handleEditorContentChange();
}

function toggleColorPicker() {
    const currentColor = document.queryCommandValue('foreColor');
    const newColor = currentColor === 'rgb(123, 63, 75)' ? '#292525' : '#7B3F4B';
    document.execCommand('foreColor', false, newColor);
    handleEditorContentChange();
}

function insertChecklistBlock() {
    const checklistHtml = `
        <div class="task-tracker-card" contenteditable="false">
            <div class="task-tracker-header">
                <h4 class="task-tracker-title">Daftar Agenda Baru</h4>
                <span class="task-progress-badge">0% Selesai</span>
            </div>
            <div class="task-checklist-items">
                <label class="task-checkbox-item">
                    <input type="checkbox" onchange="updateTaskProgress()">
                    <span class="custom-checkbox-box"></span>
                    <div class="task-checkbox-label">
                        <span class="task-text-title">Tugas atau deliverable baru...</span>
                    </div>
                </label>
            </div>
        </div><p></p>
    `;
    document.execCommand('insertHTML', false, checklistHtml);
    handleEditorContentChange();
}

function insertQuoteBlock() {
    const quoteHtml = `
        <div class="callout-lecturer-quote" contenteditable="false">
            <div class="callout-lecturer-header">
                <span>Catatan Penting</span>
            </div>
            <p class="callout-lecturer-body">"Tuliskan sintesis atau kutipan penting di sini..."</p>
        </div><p></p>
    `;
    document.execCommand('insertHTML', false, quoteHtml);
    handleEditorContentChange();
}

function insertCodeSnippet() {
    const codeHtml = `
        <div class="code-editor-block" contenteditable="false">
            <div class="code-editor-topbar">
                <div class="mac-window-dots">
                    <span class="dot-red"></span>
                    <span class="dot-yellow"></span>
                    <span class="dot-green"></span>
                </div>
                <span class="code-filename-label">snippet.py</span>
            </div>
            <pre><code># Tuliskan kode Anda di sini
def main():
    print("FlowNote Clean Architecture")</code></pre>
        </div><p></p>
    `;
    document.execCommand('insertHTML', false, codeHtml);
    handleEditorContentChange();
}

function insertLinkDialog() {
    const url = prompt('Masukkan tautan URL tujuan:', 'https://');
    if (url && url !== 'https://') {
        document.execCommand('createLink', false, url);
        handleEditorContentChange();
    }
}

/* --- DIALOG SISIP GAMBAR & VIDEO --- */

function openInsertMediaModal(type) {
    const modal = document.getElementById('modalInsertMedia');
    const title = document.getElementById('mediaModalTitle');
    const typeInp = document.getElementById('mediaInsertType');
    const errorMsg = document.getElementById('mediaErrorMsg');
    const urlInp = document.getElementById('inputMediaUrl');

    if (!modal) return;

    modal.style.display = 'flex';
    if (typeInp) typeInp.value = type;
    if (title) title.textContent = type === 'image' ? 'Sisip Berkas Gambar' : 'Sisip Berkas Video';
    if (errorMsg) errorMsg.style.display = 'none';
    if (urlInp) {
        urlInp.value = '';
        setTimeout(() => urlInp.focus(), 50);
    }
}

function closeInsertMediaModal() {
    const modal = document.getElementById('modalInsertMedia');
    if (modal) modal.style.display = 'none';
}

function handleOverlayClickMedia(event) {
    if (event.target && event.target.id === 'modalInsertMedia') {
        closeInsertMediaModal();
    }
}

function handleInsertMediaSubmit(event) {
    event.preventDefault();
    const urlInp = document.getElementById('inputMediaUrl');
    const typeInp = document.getElementById('mediaInsertType');
    const errorMsg = document.getElementById('mediaErrorMsg');

    const urlVal = urlInp ? urlInp.value.trim().toLowerCase() : '';
    const typeVal = typeInp ? typeInp.value : 'image';

    let isValid = false;

    if (typeVal === 'image') {
        // Validasi ekstensi .jpg, .jpeg, .png, .webp, .svg atau URL gambar
        if (urlVal.endsWith('.jpg') || urlVal.endsWith('.jpeg') || urlVal.endsWith('.png') || urlVal.endsWith('.webp') || urlVal.endsWith('.svg') || urlVal.startsWith('http')) {
            isValid = true;
        }
    } else {
        // Validasi video .mp4, .webm atau tautan YouTube
        if (urlVal.endsWith('.mp4') || urlVal.endsWith('.webm') || urlVal.includes('youtube.com') || urlVal.includes('youtu.be')) {
            isValid = true;
        }
    }

    if (!isValid) {
        if (errorMsg) errorMsg.style.display = 'block';
        return;
    }

    closeInsertMediaModal();

    // Sisipkan media ke dalam kanvas editor
    const editorBody = document.getElementById('editorContent');
    if (editorBody) {
        if (typeVal === 'image') {
            const imgHtml = `<p><img src="${escapeHtml(urlInp.value)}" alt="Lampiran Catatan" style="max-width: 100%; border-radius: 8px; margin: 1rem 0;"></p>`;
            document.execCommand('insertHTML', false, imgHtml);
        } else {
            const vidHtml = `<p><video controls style="max-width: 100%; border-radius: 8px; margin: 1rem 0;"><source src="${escapeHtml(urlInp.value)}">Browser Anda tidak mendukung tag video.</video></p>`;
            document.execCommand('insertHTML', false, vidHtml);
        }
        handleEditorContentChange();
    }

    showToast(`Media ${typeVal} berhasil disisipkan ke dalam catatan.`);
}

/* --- AKSI SUB-HEADER EDITOR --- */

function handleShareNote() {
    const title = document.querySelector('.editor-note-title')?.textContent?.trim() || 'Tugas Implementasi PPL - Refactoring Arsitektur Bersih';
    const sub = document.querySelector('.crumb-leaf')?.textContent?.trim() || 'Kuliah Semester 5 • Dokumentasi Arsitektur';
    if (typeof openModalShareNote === 'function') {
        openModalShareNote(title, `${title} • ${sub}`);
    } else {
        showToast('Tautan berbagi catatan telah disalin ke clipboard.');
    }
}

function toggleEditorExtraMenu(event) {
    event.stopPropagation();
    const popup = document.getElementById('editorExtraPopup');
    if (popup) popup.classList.toggle('show');
}

function handleExportPDF() {
    showToast('Mengonversi lembar catatan ke format dokumen PDF...');
}

function handlePrintNote() {
    window.print();
}

function handleDeleteCurrentNote() {
    if (confirm('Apakah Anda yakin ingin menghapus lembar catatan ini?')) {
        showToast('Catatan telah dihapus.');
        setTimeout(() => {
            window.location.href = '/notes';
        }, 800);
    }
}
