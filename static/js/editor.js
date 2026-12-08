/**
 * FlowNote v2.0 - Notes & Text Editor JavaScript (editor.js)
 * Full-Stack MySQL Sync: Semua Catatan (UC-04), Text Editor Auto-Save (UC-02),
 * Tag Inline, Upload Lampiran Media, Pindah Notebook, & Ekspor PDF
 */

let autoSaveTimer = null;
let activeAllNotesFolder = 'all';

function getActiveNoteId() {
    const card = document.getElementById('editorCanvasCard');
    return card ? card.getAttribute('data-note-id') : '';
}

function isEditorReadOnly() {
    const card = document.getElementById('editorCanvasCard');
    return card ? card.getAttribute('data-read-only') === 'true' : false;
}

document.addEventListener('DOMContentLoaded', function () {
    document.addEventListener('click', function (e) {
        if (!e.target.closest('.note-dots-wrap')) {
            document.querySelectorAll('.all-note-menu-popup.show').forEach(m => m.classList.remove('show'));
        }
        if (!e.target.closest('.editor-extra-menu-wrap')) {
            const popup = document.getElementById('editorExtraPopup');
            if (popup) popup.classList.remove('show');
        }
    });

    const searchInput = document.getElementById('inputSmartSearch');
    if (searchInput) {
        const urlParams = new URLSearchParams(window.location.search);
        const query = urlParams.get('q');
        if (query && query.trim()) {
            searchInput.value = query.trim();
            filterAllNotesClientSide();
        }
    }

    // Shortcut Ctrl+S / Cmd+S untuk simpan segera di Editor
    if (getActiveNoteId()) {
        document.addEventListener('keydown', function (e) {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
                e.preventDefault();
                if (!isEditorReadOnly()) saveNoteToServer(true);
            }
        });
    }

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
    window.location.href = '/notes/export-summary';
}

function selectFolderChip(folderSlug, buttonElement) {
    activeAllNotesFolder = folderSlug;
    document.querySelectorAll('.folder-chip-btn').forEach(btn => btn.classList.remove('active'));
    if (buttonElement) buttonElement.classList.add('active');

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

        const matchesKeyword = !keyword || title.includes(keyword) || textContent.includes(keyword);
        let matchesFolder = true;
        if (selectedFolder !== 'semua') {
            matchesFolder = (folder === selectedFolder);
        } else if (activeAllNotesFolder !== 'all') {
            matchesFolder = (folder === activeAllNotesFolder);
        }
        const matchesTag = (selectedTag === 'semua') || textContent.includes(selectedTag.toLowerCase());

        if (matchesKeyword && matchesFolder && matchesTag) {
            card.style.display = 'flex';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });

    const countEl = document.getElementById('displayedNotesCount');
    if (countEl) countEl.textContent = `• ${visibleCount} Ditampilkan`;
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

async function togglePinNote(button, noteId) {
    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}/bookmark`, { method: 'POST' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memperbarui status.');
            return;
        }
        button.classList.toggle('starred', Boolean(payload.data && payload.data.bookmarked));
        showToast(payload.message);
    } catch (err) {
        showToast('Gagal menyimpan status catatan.');
    }
}

function toggleAllNoteMenu(event, noteId) {
    event.stopPropagation();
    const menu = document.getElementById(`allNoteMenu-${noteId}`);
    document.querySelectorAll('.all-note-menu-popup.show').forEach(m => {
        if (m !== menu) m.classList.remove('show');
    });
    if (menu) menu.classList.toggle('show');
}

async function deleteAllNoteCard(noteId) {
    if (!confirm('Apakah Anda yakin ingin menghapus catatan ini?')) return;
    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}`, { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus catatan.');
            return;
        }
        const card = document.querySelector(`.all-note-card[data-id="${noteId}"]`);
        if (card) {
            card.style.opacity = '0';
            card.style.transform = 'scale(0.95)';
            setTimeout(() => card.remove(), 200);
        }
        showToast(payload.message || 'Catatan berhasil dihapus dari database.');
    } catch (err) {
        showToast('Gagal terhubung ke server.');
    }
}

/* ==============================================================================
   2. LOGIKA TEXT EDITOR CATATAN (editor.html / UC-02)
   ============================================================================== */

async function saveNoteToServer(showFeedback = false) {
    const noteId = getActiveNoteId();
    if (!noteId || isEditorReadOnly()) return;

    const titleEl = document.getElementById('editorTitle');
    const bodyEl = document.getElementById('editorContent');
    const statusText = document.getElementById('editorSaveStatus');
    const dot = document.querySelector('.save-status-dot');

    const judul = titleEl ? titleEl.innerText.trim() : '';
    const isi = bodyEl ? bodyEl.innerHTML : '';

    if (!judul) {
        if (showFeedback) showToast('Judul catatan tidak boleh kosong.');
        return;
    }

    if (statusText) statusText.textContent = 'Menyimpan...';
    if (dot) dot.classList.add('saving');

    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                judulCatatan: judul,
                isiKonten: isi
            })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            if (statusText) statusText.textContent = 'Gagal Simpan';
            if (dot) dot.classList.remove('saving');
            if (showFeedback) showToast(payload.message || 'Gagal menyimpan catatan.');
            return;
        }
        if (statusText) statusText.textContent = 'Tersimpan';
        if (dot) dot.classList.remove('saving');
        if (showFeedback) showToast('Catatan berhasil disimpan ke MySQL!');
    } catch (err) {
        if (statusText) statusText.textContent = 'Offline';
        if (dot) dot.classList.remove('saving');
    }
}

function handleEditorContentChange() {
    if (isEditorReadOnly()) return;
    const statusText = document.getElementById('editorSaveStatus');
    const dot = document.querySelector('.save-status-dot');

    calculateWordAndCharCount();

    if (window.FLOWNOTE_AUTOSAVE === false) {
        if (statusText) statusText.textContent = 'Belum disimpan (Ctrl+S)';
        if (dot) dot.classList.add('saving');
        return;
    }

    if (statusText) statusText.textContent = 'Menyimpan...';
    if (dot) dot.classList.add('saving');

    clearTimeout(autoSaveTimer);
    autoSaveTimer = setTimeout(() => {
        saveNoteToServer(false);
    }, 900);
}

async function handleMoveNoteFolder(newNbId) {
    const noteId = getActiveNoteId();
    if (!noteId || !newNbId || isEditorReadOnly()) return;

    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}/move`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ idNotebook: newNbId })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memindahkan catatan.');
            return;
        }
        const sel = document.getElementById('editorNotebookSwitch');
        const txt = sel ? sel.options[sel.selectedIndex].text.replace('📁', '').trim() : '';
        const folderTxt = document.querySelector('.folder-name-text');
        if (folderTxt && txt) folderTxt.textContent = txt;
        showToast(payload.message);
    } catch (err) {
        showToast('Gagal memindahkan folder catatan.');
    }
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

/* --- MANAJEMEN TAG CATATAN (MYSQL) --- */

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

async function confirmAddTag() {
    const noteId = getActiveNoteId();
    const input = document.getElementById('inputNewTag');
    let tagVal = input ? input.value.trim() : '';

    if (!tagVal || !noteId) {
        hideInlineTagInput();
        return;
    }
    if (!tagVal.startsWith('#')) tagVal = '#' + tagVal;

    try {
        const res = await fetch('/api/tags', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ idCatatan: noteId, namaTag: tagVal })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menambah tag.');
            return;
        }
        const tagObj = payload.data.tag;
        const tagsList = document.getElementById('editorTagsList');
        if (tagsList) {
            const newTagPill = document.createElement('span');
            newTagPill.className = 'editor-tag-pill';
            newTagPill.setAttribute('data-tag-id', tagObj.idTag);
            newTagPill.innerHTML = `
                <span>${escapeHtml(tagObj.namaTag)}</span>
                <button type="button" class="btn-remove-tag" onclick="removeTagChip(this, '${tagObj.idTag}')" title="Hapus tag">&times;</button>
            `;
            tagsList.appendChild(newTagPill);
        }
        hideInlineTagInput();
        showToast(payload.message || `Tag ${tagObj.namaTag} ditambahkan.`);
    } catch (err) {
        showToast('Gagal menyimpan tag ke server.');
    }
}

async function removeTagChip(btn, tagId) {
    const pill = btn.closest('.editor-tag-pill');
    const resolvedId = tagId || (pill ? pill.getAttribute('data-tag-id') : '');
    if (!resolvedId) {
        if (pill) pill.remove();
        return;
    }

    try {
        const res = await fetch(`/api/tags/${encodeURIComponent(resolvedId)}?mode=single`, {
            method: 'DELETE'
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus tag.');
            return;
        }
        if (pill) pill.remove();
        showToast(payload.message || 'Tag dihapus.');
    } catch (err) {
        showToast('Gagal menghapus tag di database.');
    }
}

/* --- INTERAKTIF CHECKLIST & FORMATTING TOOLBAR --- */

function updateTaskProgress() {
    const items = document.querySelectorAll('#taskChecklistItems .task-checkbox-item input[type="checkbox"]');
    const badge = document.getElementById('taskProgressBadge');
    if (!items || items.length === 0 || !badge) return;

    let checkedCount = 0;
    items.forEach(inp => { if (inp.checked) checkedCount++; });
    const percent = Math.round((checkedCount / items.length) * 100);
    badge.textContent = `${percent}% Selesai`;
    handleEditorContentChange();
}

function copyCodeSnippet(button) {
    const codeEl = button.closest('.code-editor-block')?.querySelector('code') || document.getElementById('sampleCodeText');
    if (!codeEl) return;

    navigator.clipboard.writeText(codeEl.innerText).then(() => {
        const textSpan = button.querySelector('.copy-text');
        if (textSpan) {
            const originalText = textSpan.textContent;
            textSpan.textContent = 'Tersalin!';
            setTimeout(() => { textSpan.textContent = originalText; }, 2000);
        }
        showToast('Potongan kode berhasil disalin ke clipboard.');
    });
}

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
            <pre><code>def main():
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

/* --- DIALOG SISIP GAMBAR & VIDEO (UPLOAD NYATA + VALIDASI FORMAT) --- */

function openInsertMediaModal(type) {
    const modal = document.getElementById('modalInsertMedia');
    const title = document.getElementById('mediaModalTitle');
    const typeInp = document.getElementById('mediaInsertType');
    const errorMsg = document.getElementById('mediaErrorMsg');
    const urlInp = document.getElementById('inputMediaUrl');
    const fileInp = document.getElementById('inputMediaFile');

    if (!modal) return;
    modal.style.display = 'flex';
    if (typeInp) typeInp.value = type;
    if (title) title.textContent = type === 'image' ? 'Sisip Berkas Gambar' : 'Sisip Berkas Video';
    if (errorMsg) errorMsg.style.display = 'none';
    if (fileInp) fileInp.value = '';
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

async function handleInsertMediaSubmit(event) {
    event.preventDefault();
    const noteId = getActiveNoteId();
    const urlInp = document.getElementById('inputMediaUrl');
    const fileInp = document.getElementById('inputMediaFile');
    const typeInp = document.getElementById('mediaInsertType');
    const errorMsg = document.getElementById('mediaErrorMsg');

    const typeVal = typeInp ? typeInp.value : 'image';
    const hasFile = fileInp && fileInp.files && fileInp.files.length > 0;
    const rawUrl = urlInp ? urlInp.value.trim() : '';

    if (!hasFile && !rawUrl) {
        if (errorMsg) {
            errorMsg.textContent = 'Pilih file gambar/video lokal atau masukkan tautan URL yang valid.';
            errorMsg.style.display = 'block';
        }
        return;
    }

    try {
        let res;
        if (hasFile) {
            const fd = new FormData();
            fd.append('file', fileInp.files[0]);
            res = await fetch(`/api/notes/${encodeURIComponent(noteId)}/media`, {
                method: 'POST',
                body: fd
            });
        } else {
            res = await fetch(`/api/notes/${encodeURIComponent(noteId)}/media`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: rawUrl, type: typeVal })
            });
        }

        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.media) {
            if (errorMsg) {
                errorMsg.textContent = payload.message || 'Format berkas atau tautan tidak didukung.';
                errorMsg.style.display = 'block';
            }
            return;
        }

        const media = payload.data.media;
        closeInsertMediaModal();

        const editorBody = document.getElementById('editorContent');
        if (editorBody) {
            const targetSrc = media.PathLokasi;
            if (media.TipeFile === 'image') {
                const imgHtml = `<p><img src="${escapeHtml(targetSrc)}" alt="${escapeHtml(media.NamaFile)}" style="max-width: 100%; border-radius: 8px; margin: 1rem 0;"></p>`;
                editorBody.insertAdjacentHTML('beforeend', imgHtml);
            } else {
                const vidHtml = `<p><video controls style="max-width: 100%; border-radius: 8px; margin: 1rem 0;"><source src="${escapeHtml(targetSrc)}"></video></p>`;
                editorBody.insertAdjacentHTML('beforeend', vidHtml);
            }
            saveNoteToServer(false);
        }
        showToast(payload.message || 'Media berhasil diunggah & disisipkan.');
    } catch (err) {
        showToast('Gagal mengunggah lampiran media.');
    }
}

/* --- AKSI SUB-HEADER EDITOR --- */

function handleShareNote() {
    const noteId = getActiveNoteId();
    const title = document.querySelector('.editor-note-title')?.textContent?.trim() || 'Catatan FlowNote';
    const sub = document.querySelector('.folder-name-text')?.textContent?.trim() || 'Workspace';
    if (typeof openModalShareNote === 'function') {
        openModalShareNote(title, sub, noteId);
    }
}

function toggleEditorExtraMenu(event) {
    event.stopPropagation();
    const popup = document.getElementById('editorExtraPopup');
    if (popup) popup.classList.toggle('show');
}

function handleExportPDF() {
    const noteId = getActiveNoteId();
    if (!noteId) return;
    window.location.href = `/notes/${encodeURIComponent(noteId)}/export-pdf`;
}

function handlePrintNote() {
    window.print();
}

async function handleDeleteCurrentNote() {
    const noteId = getActiveNoteId();
    if (!noteId) return;
    if (!confirm('Apakah Anda yakin ingin menghapus lembar catatan ini?')) return;

    try {
        const res = await fetch(`/api/notes/${encodeURIComponent(noteId)}`, { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus catatan.');
            return;
        }
        showToast('Catatan telah dihapus dari database.');
        setTimeout(() => {
            window.location.href = '/notes';
        }, 500);
    } catch (err) {
        showToast('Gagal menghapus catatan.');
    }
}
