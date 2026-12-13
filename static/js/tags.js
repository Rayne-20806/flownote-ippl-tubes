/**
 * FlowNote v2.0 - Modul Kelola Tag & Label (UC-05)
 * Full-Stack MySQL Sync via TagController REST API (/api/tags/*)
 */

let activeTagTab = 'all';

document.addEventListener('DOMContentLoaded', function () {
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeModalMergeTags();
        }
    });
});

function updateTagColorPickerPreview(color) {
    const btn = document.getElementById('tagColorPickerBtn');
    if (btn) btn.style.backgroundColor = color;
}

async function handleQuickAddTag(event) {
    event.preventDefault();
    const input = document.getElementById('inputNewTagName');
    const colorInput = document.getElementById('inputNewTagColor');
    const noteSelect = document.getElementById('selectTagTargetNote');

    if (!input || !input.value.trim()) return;
    const idCatatan = noteSelect ? noteSelect.value : '';
    if (!idCatatan) {
        showToast('Buat minimal 1 catatan terlebih dahulu untuk memasang tag.');
        return;
    }

    let tagName = input.value.trim();
    if (!tagName.startsWith('#')) tagName = '#' + tagName;
    const tagColor = colorInput ? colorInput.value : '#7B3F4B';

    try {
        const res = await fetch('/api/tags', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                idCatatan: idCatatan,
                namaTag: tagName,
                warnaLabel: tagColor
            })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menambah tag.');
            return;
        }
        showToast(payload.message || `Tag "${tagName}" berhasil didaftarkan!`);
        setTimeout(() => window.location.reload(), 350);
    } catch (err) {
        showToast('Gagal menyimpan tag ke server.');
    }
}

function filterTagsClientSide() {
    const input = document.getElementById('inputSearchTags');
    const query = input ? input.value.toLowerCase().trim() : '';
    const rows = document.querySelectorAll('#tagsTableBody tr');

    rows.forEach(row => {
        const name = (row.getAttribute('data-name') || '').toLowerCase();
        const text = row.textContent.toLowerCase();
        row.style.display = (!query || name.includes(query) || text.includes(query)) ? '' : 'none';
    });
}

function sortTagsClientSide(sortMode) {
    const tbody = document.getElementById('tagsTableBody');
    if (!tbody) return;

    const rows = Array.from(tbody.querySelectorAll('tr'));
    rows.sort((a, b) => {
        const nameA = a.getAttribute('data-name') || '';
        const nameB = b.getAttribute('data-name') || '';
        const countA = parseInt(a.getAttribute('data-count') || '0', 10);
        const countB = parseInt(b.getAttribute('data-count') || '0', 10);

        if (sortMode === 'az') return nameA.localeCompare(nameB);
        if (sortMode === 'za') return nameB.localeCompare(nameA);
        if (sortMode === 'popular') return countB - countA;
        if (sortMode === 'recent') return nameB.localeCompare(nameA);
        return 0;
    });
    rows.forEach(row => tbody.appendChild(row));
}

function setTagsTabFilter(tabType, element) {
    activeTagTab = tabType;
    document.querySelectorAll('.btn-tag-tab').forEach(tab => tab.classList.remove('active'));
    if (element) element.classList.add('active');

    const rows = document.querySelectorAll('#tagsTableBody tr');
    rows.forEach(row => {
        const count = parseInt(row.getAttribute('data-count') || '0', 10);
        if (tabType === 'all') row.style.display = '';
        else if (tabType === 'popular') row.style.display = count >= 3 ? '' : 'none';
        else if (tabType === 'rare') row.style.display = count < 3 ? '' : 'none';
    });
}

async function editTagInline(tagId, currentName) {
    const newName = await window.flowPrompt({
        title: 'Ubah Nama Tag',
        message: `Perbarui label untuk tag "${currentName}" di seluruh catatan terkait:`,
        label: 'Nama Tag Baru',
        defaultValue: currentName,
        confirmText: 'Simpan Tag',
        validate: (v) => (!v || v.trim().replace(/^#+/, '').length < 1 ? 'Nama tag tidak boleh kosong.' : null),
    });
    if (!newName || !newName.trim() || newName.trim() === currentName) return;

    let formattedName = newName.trim();
    if (!formattedName.startsWith('#')) formattedName = '#' + formattedName;

    try {
        const res = await fetch(`/api/tags/${encodeURIComponent(currentName)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ oldName: currentName, newName: formattedName })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal mengubah nama tag.');
            return;
        }
        showToast(payload.message || `Nama tag diubah menjadi "${formattedName}".`);
        setTimeout(() => window.location.reload(), 350);
    } catch (err) {
        showToast('Gagal menyimpan perubahan tag.');
    }
}

async function deleteTagRow(tagId, tagName) {
    const ok = await window.flowConfirm({
        title: 'Hapus Tag',
        message: `Hapus tag "${tagName}"? Referensi tag akan dilepas dari seluruh catatan Anda.`,
        confirmText: 'Ya, Hapus Tag',
        danger: true,
    });
    if (!ok) return;
    try {
        const res = await fetch(`/api/tags/${encodeURIComponent(tagName)}?mode=group&name=${encodeURIComponent(tagName)}`, {
            method: 'DELETE'
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus tag.');
            return;
        }
        showToast(payload.message || `Tag "${tagName}" berhasil dihapus.`);
        setTimeout(() => window.location.reload(), 350);
    } catch (err) {
        showToast('Gagal menghapus tag dari database.');
    }
}

function openModalMergeTags() {
    const modal = document.getElementById('modalMergeTags');
    if (modal) modal.style.display = 'flex';
}

function closeModalMergeTags() {
    const modal = document.getElementById('modalMergeTags');
    if (modal) modal.style.display = 'none';
}

function handleMergeOverlayClick(event) {
    if (event.target && event.target.id === 'modalMergeTags') {
        closeModalMergeTags();
    }
}

async function handleMergeTagsSubmit(event) {
    event.preventDefault();
    const sourceSelect = document.getElementById('selectSourceTag');
    const targetSelect = document.getElementById('selectTargetTag');

    const sourceTag = sourceSelect ? sourceSelect.value : '';
    const targetTag = targetSelect ? targetSelect.value : '';

    if (!sourceTag || !targetTag) return;
    if (sourceTag.toLowerCase() === targetTag.toLowerCase()) {
        showToast('Tag asal dan target tidak boleh sama.');
        return;
    }

    try {
        const res = await fetch('/api/tags/merge', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sourceTag: sourceTag, targetTag: targetTag })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menggabungkan tag.');
            return;
        }
        closeModalMergeTags();
        showToast(payload.message || `Tag "${sourceTag}" dilebur ke "${targetTag}".`);
        setTimeout(() => window.location.reload(), 350);
    } catch (err) {
        showToast('Gagal menggabungkan tag di server.');
    }
}

function handleBulkEditTags() {
    showToast('Gunakan tombol Edit / Hapus pada setiap baris atau Gabungkan Tag untuk konsolidasi massal.');
}

function handleApplyTagChanges() {
    window.location.reload();
}
