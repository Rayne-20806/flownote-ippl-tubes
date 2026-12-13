/**
 * FlowNote v2.0 - Notes & Text Editor JavaScript (editor.js)
 * Full-Stack MySQL Sync: Semua Catatan (UC-04), Text Editor Auto-Save (UC-02),
 * Tag Inline, Upload Lampiran Media, Pindah Notebook, & Ekspor PDF
 */

let autoSaveTimer = null;
let activeAllNotesFolder = 'all';
let savedEditorRange = null;

function getActiveNoteId() {
    const card = document.getElementById('editorCanvasCard');
    return card ? card.getAttribute('data-note-id') : '';
}

function isEditorReadOnly() {
    const card = document.getElementById('editorCanvasCard');
    return card ? card.getAttribute('data-read-only') === 'true' : false;
}

function saveEditorSelection() {
    const bodyEl = document.getElementById('editorContent');
    if (!bodyEl) return;
    const sel = window.getSelection();
    if (sel && sel.rangeCount > 0) {
        const range = sel.getRangeAt(0);
        if (bodyEl.contains(range.commonAncestorContainer)) {
            savedEditorRange = range.cloneRange();
        }
    }
}

function restoreEditorSelection() {
    const bodyEl = document.getElementById('editorContent');
    if (!bodyEl) return null;
    bodyEl.focus();
    const sel = window.getSelection();
    if (savedEditorRange && bodyEl.contains(savedEditorRange.commonAncestorContainer)) {
        sel.removeAllRanges();
        sel.addRange(savedEditorRange);
    } else if (sel.rangeCount === 0 || !bodyEl.contains(sel.getRangeAt(0).commonAncestorContainer)) {
        const range = document.createRange();
        range.selectNodeContents(bodyEl);
        range.collapse(false);
        sel.removeAllRanges();
        sel.addRange(range);
        savedEditorRange = range.cloneRange();
    }
    return sel;
}

function unlockLegacyEditorBlocks() {
    if (isEditorReadOnly()) return;
    const bodyEl = document.getElementById('editorContent');
    if (!bodyEl) return;

    bodyEl.querySelectorAll('.callout-lecturer-quote').forEach(box => {
        if (box.getAttribute('contenteditable') === 'false') {
            box.removeAttribute('contenteditable');
        }
        const hdrSpan = box.querySelector('.callout-lecturer-header span');
        if (hdrSpan && hdrSpan.getAttribute('contenteditable') !== 'true') {
            hdrSpan.setAttribute('contenteditable', 'true');
        }
        const body = box.querySelector('.callout-lecturer-body, blockquote');
        if (body) body.setAttribute('contenteditable', 'true');
    });

    bodyEl.querySelectorAll('.code-editor-block').forEach(box => {
        if (box.getAttribute('contenteditable') === 'false') {
            box.removeAttribute('contenteditable');
        }
        const fname = box.querySelector('.code-filename-label');
        if (fname) fname.setAttribute('contenteditable', 'true');
        const codeEl = box.querySelector('code');
        if (codeEl) {
            codeEl.setAttribute('contenteditable', 'true');
            codeEl.setAttribute('spellcheck', 'false');
        }
        const preEl = box.querySelector('pre');
        if (preEl) preEl.classList.add('code-pre-editable');
    });

    bodyEl.querySelectorAll('.task-tracker-card').forEach(card => {
        if (card.getAttribute('contenteditable') === 'false') {
            card.removeAttribute('contenteditable');
        }
        const title = card.querySelector('.task-tracker-title');
        if (title) title.setAttribute('contenteditable', 'true');
        card.querySelectorAll('.task-text-title').forEach(t => t.setAttribute('contenteditable', 'true'));
    });
}

function updateToolbarActiveState() {
    if (isEditorReadOnly()) return;
    const bodyEl = document.getElementById('editorContent');
    if (!bodyEl) return;

    document.querySelectorAll('.btn-tool[data-cmd]').forEach(btn => {
        const cmd = btn.getAttribute('data-cmd');
        try {
            btn.classList.toggle('active', Boolean(document.queryCommandState(cmd)));
        } catch (_) {
            btn.classList.remove('active');
        }
    });

    const headingSel = document.getElementById('headingSelect');
    if (headingSel) {
        const sel = window.getSelection();
        if (sel && sel.rangeCount > 0 && bodyEl.contains(sel.anchorNode)) {
            let node = sel.anchorNode.nodeType === 3 ? sel.anchorNode.parentElement : sel.anchorNode;
            let foundTag = 'P';
            while (node && node !== bodyEl) {
                if (/^H[1-6]$/.test(node.tagName)) {
                    foundTag = node.tagName;
                    break;
                }
                node = node.parentElement;
            }
            headingSel.value = foundTag;
        }
    }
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

    // Shortcut Ctrl+S / Cmd+S & editor event bindings
    if (getActiveNoteId()) {
        unlockLegacyEditorBlocks();

        document.addEventListener('keydown', function (e) {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
                e.preventDefault();
                if (!isEditorReadOnly()) saveNoteToServer(true);
            }
        });

        const bodyEl = document.getElementById('editorContent');
        if (bodyEl && !isEditorReadOnly()) {
            document.addEventListener('selectionchange', function () {
                saveEditorSelection();
            });
            bodyEl.addEventListener('keyup', function () {
                saveEditorSelection();
                updateToolbarActiveState();
            });
            bodyEl.addEventListener('mouseup', function () {
                saveEditorSelection();
                updateToolbarActiveState();
            });
            bodyEl.addEventListener('keydown', function (e) {
                const sel = window.getSelection();
                const anchor = sel && sel.rangeCount ? sel.anchorNode : null;
                const el = anchor ? (anchor.nodeType === 3 ? anchor.parentElement : anchor) : null;
                const inCode = el ? el.closest('pre, code') : null;
                const inBlock = el ? el.closest('.callout-lecturer-quote, .code-editor-block, .task-tracker-card') : null;

                // Tab di dalam blok kode menyisipkan 4 spasi
                if (e.key === 'Tab' && inCode) {
                    e.preventDefault();
                    document.execCommand('insertText', false, '    ');
                    handleEditorContentChange();
                    return;
                }

                // Enter di dalam code block menyisipkan baris baru tanpa keluar/rusak DOM
                if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey && inCode) {
                    e.preventDefault();
                    document.execCommand('insertText', false, '\n');
                    handleEditorContentChange();
                    return;
                }

                // Ctrl+Enter keluar dari blok kutipan / kode / checklist menuju paragraf normal baru
                if (e.key === 'Enter' && (e.ctrlKey || e.metaKey) && inBlock) {
                    e.preventDefault();
                    const p = document.createElement('p');
                    p.innerHTML = '<br>';
                    inBlock.insertAdjacentElement('afterend', p);
                    const r = document.createRange();
                    r.setStart(p, 0);
                    r.collapse(true);
                    sel.removeAllRanges();
                    sel.addRange(r);
                    saveEditorSelection();
                    handleEditorContentChange();
                }
            });
        }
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
        const tagsList = (card.getAttribute('data-tags') || '')
            .toLowerCase()
            .split(',')
            .map(s => s.trim())
            .filter(Boolean);
        const textContent = card.textContent.toLowerCase();

        const matchesKeyword = !keyword || title.includes(keyword) || textContent.includes(keyword);
        let matchesFolder = true;
        if (selectedFolder !== 'semua') {
            matchesFolder = (folder === selectedFolder);
        } else if (activeAllNotesFolder !== 'all') {
            matchesFolder = (folder === activeAllNotesFolder);
        }
        const tagKey = selectedTag.toLowerCase();
        const matchesTag = (selectedTag === 'semua') || tagsList.includes(tagKey) || textContent.includes(tagKey);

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
    const sortVal = select ? select.value : 'bookmark';
    const container = document.getElementById('allNotesGridContainer');
    if (!container) return;

    const cards = Array.from(container.querySelectorAll('.all-note-card'));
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
        } else if (sortVal === 'kata-desc') {
            const wordsA = parseInt((a.getAttribute('data-words') || '0').replace(/\D/g, ''), 10);
            const wordsB = parseInt((b.getAttribute('data-words') || '0').replace(/\D/g, ''), 10);
            return wordsB - wordsA;
        } else if (sortVal === 'terlama') {
            return (a.getAttribute('data-updated') || '').localeCompare(b.getAttribute('data-updated') || '');
        }
        return (b.getAttribute('data-updated') || '').localeCompare(a.getAttribute('data-updated') || '');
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
        const isBookmarked = Boolean(payload.data && payload.data.bookmarked);
        button.classList.toggle('bookmarked', isBookmarked);
        button.classList.remove('starred', 'pinned');
        button.title = isBookmarked ? 'Hapus Bookmark' : 'Tandai Bookmark';
        const svg = button.querySelector('svg');
        if (svg) svg.setAttribute('fill', isBookmarked ? 'currentColor' : 'none');
        const card = button.closest('.all-note-card');
        if (card) card.setAttribute('data-bookmarked', isBookmarked ? '1' : '0');
        const sortSelect = document.getElementById('selectSortAllNotes');
        if (!sortSelect || sortSelect.value === 'bookmark') {
            sortAllNotesClientSide();
        }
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
    const ok = await window.flowConfirm({
        title: 'Hapus Catatan',
        message: 'Apakah Anda yakin ingin menghapus catatan ini secara permanen?',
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
        if (showFeedback) showToast('Catatan berhasil disimpan!');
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

function updateTaskProgress(checkboxEl) {
    if (checkboxEl) {
        if (checkboxEl.checked) {
            checkboxEl.setAttribute('checked', 'checked');
        } else {
            checkboxEl.removeAttribute('checked');
        }
    }
    const card = checkboxEl ? checkboxEl.closest('.task-tracker-card') : document.querySelector('.task-tracker-card');
    if (!card) {
        handleEditorContentChange();
        return;
    }

    const items = card.querySelectorAll('.task-checkbox-item input[type="checkbox"]');
    const badge = card.querySelector('.task-progress-badge') || document.getElementById('taskProgressBadge');
    if (items && items.length > 0 && badge) {
        let checkedCount = 0;
        items.forEach(inp => { if (inp.checked) checkedCount++; });
        const percent = Math.round((checkedCount / items.length) * 100);
        badge.textContent = `${percent}% Selesai`;
    }
    handleEditorContentChange();
}

function addChecklistItem(btn) {
    const card = btn ? btn.closest('.task-tracker-card') : null;
    const list = card ? card.querySelector('.task-checklist-items') : null;
    if (!list) return;
    const item = document.createElement('div');
    item.className = 'task-checkbox-item';
    item.innerHTML = `
        <label style="display:inline-flex;align-items:center;cursor:pointer;" contenteditable="false">
            <input type="checkbox" onchange="updateTaskProgress(this)">
            <span class="custom-checkbox-box"></span>
        </label>
        <div class="task-checkbox-label" style="flex:1;">
            <span class="task-text-title" contenteditable="true">Item tugas baru...</span>
        </div>
    `;
    list.appendChild(item);
    updateTaskProgress(item.querySelector('input[type="checkbox"]'));
}

function removeParentEditorBlock(btn) {
    const block = btn ? btn.closest('.callout-lecturer-quote, .code-editor-block, .task-tracker-card') : null;
    if (!block || isEditorReadOnly()) return;
    block.remove();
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
    if (isEditorReadOnly()) return;
    restoreEditorSelection();
    document.execCommand(command, false, null);
    saveEditorSelection();
    updateToolbarActiveState();
    handleEditorContentChange();
}

function execFormatBlock(format) {
    if (isEditorReadOnly()) return;
    restoreEditorSelection();
    document.execCommand('formatBlock', false, `<${format}>`);
    saveEditorSelection();
    updateToolbarActiveState();
    handleEditorContentChange();
}

function toggleColorPicker() {
    if (isEditorReadOnly()) return;
    restoreEditorSelection();
    const currentColor = document.queryCommandValue('foreColor');
    const newColor = currentColor === 'rgb(123, 63, 75)' ? '#292525' : '#7B3F4B';
    document.execCommand('foreColor', false, newColor);
    saveEditorSelection();
    handleEditorContentChange();
}

function insertHtmlBlockAtSelection(blockHtml) {
    if (isEditorReadOnly()) return;
    const bodyEl = document.getElementById('editorContent');
    const sel = restoreEditorSelection();

    // Hindari menyisipkan blok besar (Quote/Code/Checklist) ke dalam tag Heading H1-H6
    if (bodyEl && sel && sel.rangeCount > 0) {
        let node = sel.anchorNode;
        let el = node && node.nodeType === 3 ? node.parentElement : node;
        const headingWrap = el ? el.closest('h1, h2, h3, h4, h5, h6') : null;
        if (headingWrap && bodyEl.contains(headingWrap)) {
            headingWrap.insertAdjacentHTML('afterend', blockHtml);
            const afterP = headingWrap.nextElementSibling?.nextElementSibling || headingWrap.nextElementSibling;
            if (afterP) {
                const range = document.createRange();
                range.selectNodeContents(afterP);
                range.collapse(true);
                sel.removeAllRanges();
                sel.addRange(range);
            }
            saveEditorSelection();
            handleEditorContentChange();
            return;
        }
    }

    document.execCommand('insertHTML', false, blockHtml);
    saveEditorSelection();
    handleEditorContentChange();
}

function insertChecklistBlock() {
    const checklistHtml = `
        <div class="task-tracker-card">
            <div class="task-tracker-header">
                <h4 class="task-tracker-title" contenteditable="true">Daftar Agenda Baru</h4>
                <div style="display:flex;align-items:center;gap:0.4rem;" contenteditable="false">
                    <span class="task-progress-badge">0% Selesai</span>
                    <button type="button" class="btn-block-remove" onclick="addChecklistItem(this)" title="Tambah item" style="font-size:0.85rem;">+ Item</button>
                    <button type="button" class="btn-block-remove" onclick="removeParentEditorBlock(this)" title="Hapus daftar checklist">&times;</button>
                </div>
            </div>
            <div class="task-checklist-items">
                <div class="task-checkbox-item">
                    <label style="display:inline-flex;align-items:center;cursor:pointer;" contenteditable="false">
                        <input type="checkbox" onchange="updateTaskProgress(this)">
                        <span class="custom-checkbox-box"></span>
                    </label>
                    <div class="task-checkbox-label" style="flex:1;">
                        <span class="task-text-title" contenteditable="true">Tugas atau deliverable baru...</span>
                    </div>
                </div>
            </div>
        </div><p><br></p>
    `;
    insertHtmlBlockAtSelection(checklistHtml);
}

function insertQuoteBlock() {
    const quoteHtml = `
        <div class="callout-lecturer-quote">
            <div class="callout-lecturer-header">
                <span class="callout-title-editable" contenteditable="true">Catatan Penting / Kutipan</span>
                <button type="button" class="btn-block-remove" contenteditable="false" onclick="removeParentEditorBlock(this)" title="Hapus blok kutipan">&times;</button>
            </div>
            <blockquote class="callout-lecturer-body" contenteditable="true">Tuliskan kutipan, definisi, atau ringkasan penting di sini...</blockquote>
        </div><p><br></p>
    `;
    insertHtmlBlockAtSelection(quoteHtml);
}

function insertCodeSnippet() {
    const codeHtml = `
        <div class="code-editor-block">
            <div class="code-editor-topbar">
                <div style="display:flex;align-items:center;gap:0.7rem;">
                    <div class="mac-window-dots" contenteditable="false">
                        <span class="dot-red"></span>
                        <span class="dot-yellow"></span>
                        <span class="dot-green"></span>
                    </div>
                    <span class="code-filename-label" contenteditable="true">snippet.py</span>
                </div>
                <div class="code-block-actions" contenteditable="false">
                    <button type="button" class="btn-copy-code" onclick="copyCodeSnippet(this)">
                        <span class="copy-text">Salin</span>
                    </button>
                    <button type="button" class="btn-block-remove" onclick="removeParentEditorBlock(this)" title="Hapus blok kode" style="color:#9CA3AF;">&times;</button>
                </div>
            </div>
            <pre class="code-pre-editable"><code contenteditable="true" spellcheck="false">def main():
    print("FlowNote Clean Architecture")</code></pre>
        </div><p><br></p>
    `;
    insertHtmlBlockAtSelection(codeHtml);
}

async function insertLinkDialog() {
    if (isEditorReadOnly()) return;
    const url = await window.flowPrompt({
        title: 'Sisipkan Tautan URL',
        message: 'Masukkan alamat web atau referensi eksternal untuk teks yang dipilih:',
        label: 'Alamat URL',
        defaultValue: 'https://',
        placeholder: 'https://telkomuniversity.ac.id',
        confirmText: 'Sisipkan Tautan',
        validate: (v) => (!v || v.trim() === 'https://' ? 'Masukkan URL tujuan yang valid.' : null),
    });
    if (url && url.trim() && url.trim() !== 'https://') {
        restoreEditorSelection();
        document.execCommand('createLink', false, url.trim());
        saveEditorSelection();
        handleEditorContentChange();
    }
}

async function handleUpdateNoteCategoryPrompt(btn) {
    const noteId = getActiveNoteId();
    if (!noteId || isEditorReadOnly()) return;
    const curr = (btn && btn.getAttribute('data-current-category')) || 'Catatan';
    const nextKat = await window.flowPrompt({
        title: 'Ubah Kategori Kartu Catatan',
        message: 'Pilih kategori cepat di bawah atau masukkan label kategori baru:',
        label: 'Kategori Catatan',
        defaultValue: curr,
        placeholder: 'Misal: Catatan, Tugas Besar, Rangkuman, Riset',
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
            showToast(payload.message || 'Gagal memperbarui kategori.');
            return;
        }
        const badge = document.getElementById('editorCategoryBadge');
        if (badge && payload.data) badge.textContent = payload.data.kategori;
        if (btn && payload.data) btn.setAttribute('data-current-category', payload.data.kategori_raw);
        showToast(payload.message || 'Kategori diperbarui!');
    } catch (_) {
        showToast('Gagal menyimpan kategori catatan.');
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
    const ok = await window.flowConfirm({
        title: 'Hapus Lembar Catatan',
        message: 'Apakah Anda yakin ingin menghapus lembar catatan ini secara permanen? Lampiran lokal yang tersimpan juga ikut dibersihkan.',
        confirmText: 'Ya, Hapus Catatan',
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
        showToast('Catatan telah dihapus dari database.');
        setTimeout(() => {
            window.location.href = '/notes';
        }, 500);
    } catch (err) {
        showToast('Gagal menghapus catatan.');
    }
}
