/**
 * FlowNote v2.0 - Modul Kelola Tag & Label (UC-05)
 * Manajemen Taksonomi, Pencarian Client-Side, Filter Tab, Peleburan Tag, & Statistik
 * Ref Desain: Gambar 6.1
 */

let activeTagTab = 'all';

document.addEventListener('DOMContentLoaded', function () {
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeModalMergeTags();
        }
    });
});

/**
 * Update preview warna tag pada color picker
 */
function updateTagColorPickerPreview(color) {
    const btn = document.getElementById('tagColorPickerBtn');
    if (btn) {
        btn.style.backgroundColor = color;
    }
}

/**
 * Tambah tag baru dari bar quick-input
 */
function handleQuickAddTag(event) {
    event.preventDefault();
    const input = document.getElementById('inputNewTagName');
    const colorInput = document.getElementById('inputNewTagColor');
    if (!input || !input.value.trim()) return;

    let tagName = input.value.trim();
    if (!tagName.startsWith('#')) {
        tagName = '#' + tagName;
    }

    const tagColor = colorInput ? colorInput.value : '#7B3F4B';
    const newId = 'TAG-' + String(Math.floor(Math.random() * 900) + 100);

    const tableBody = document.getElementById('tagsTableBody');
    if (tableBody) {
        const row = document.createElement('tr');
        row.id = `tagRow-${newId}`;
        row.setAttribute('data-name', tagName);
        row.setAttribute('data-count', '1');
        row.setAttribute('data-category', 'rare');
        row.innerHTML = `
            <td>
                <div class="tag-name-cell">
                    <span class="tag-row-color-dot" style="background-color: ${tagColor};"></span>
                    <div class="tag-name-info">
                        <span class="tag-label-name">${escapeHtml(tagName)}</span>
                        <span class="tag-notebook-source">Notebook: Kuliah Umum</span>
                    </div>
                </div>
            </td>
            <td>
                <span class="tag-usage-badge">1 catatan</span>
            </td>
            <td>
                <span class="tag-last-used-text">Baru saja</span>
            </td>
            <td>
                <div class="tag-row-actions">
                    <button type="button" class="btn-tag-row-tool" onclick="editTagInline('${newId}', '${tagName}')" title="Edit Tag">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M12 20h9"></path>
                            <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                        </svg>
                    </button>
                    <button type="button" class="btn-tag-row-tool danger" onclick="deleteTagRow('${newId}', '${tagName}')" title="Hapus Tag">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <polyline points="3 6 5 6 21 6"></polyline>
                            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                        </svg>
                    </button>
                </div>
            </td>
        `;
        tableBody.prepend(row);
    }

    input.value = '';
    showToast(`Tag baru "${tagName}" berhasil didaftarkan!`);
}

/**
 * Filter pencarian tag real-time
 */
function filterTagsClientSide() {
    const input = document.getElementById('inputSearchTags');
    const query = input ? input.value.toLowerCase().trim() : '';
    const rows = document.querySelectorAll('#tagsTableBody tr');

    rows.forEach(row => {
        const name = (row.getAttribute('data-name') || '').toLowerCase();
        const text = row.textContent.toLowerCase();
        if (!query || name.includes(query) || text.includes(query)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

/**
 * Urutkan tabel tag
 */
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
    showToast(`Tabel tag diurutkan berdasarkan: ${sortMode.toUpperCase()}.`);
}

/**
 * Filter tab kategori: Semua, Populer, Jarang Digunakan
 */
function setTagsTabFilter(tabType, element) {
    activeTagTab = tabType;
    document.querySelectorAll('.btn-tag-tab').forEach(tab => tab.classList.remove('active'));
    if (element) element.classList.add('active');

    const rows = document.querySelectorAll('#tagsTableBody tr');
    rows.forEach(row => {
        const count = parseInt(row.getAttribute('data-count') || '0', 10);
        if (tabType === 'all') {
            row.style.display = '';
        } else if (tabType === 'popular') {
            row.style.display = count >= 10 ? '' : 'none';
        } else if (tabType === 'rare') {
            row.style.display = count < 5 ? '' : 'none';
        }
    });
}

/**
 * Edit nama tag inline
 */
function editTagInline(tagId, currentName) {
    const newName = prompt(`Ubah nama tag untuk "${currentName}":`, currentName);
    if (!newName || !newName.trim() || newName.trim() === currentName) return;

    let formattedName = newName.trim();
    if (!formattedName.startsWith('#')) formattedName = '#' + formattedName;

    const row = document.getElementById(`tagRow-${tagId}`);
    if (row) {
        row.setAttribute('data-name', formattedName);
        const label = row.querySelector('.tag-label-name');
        if (label) label.textContent = formattedName;
    }

    showToast(`Nama tag diubah menjadi "${formattedName}".`);
}

/**
 * Hapus tag
 */
function deleteTagRow(tagId, tagName) {
    if (confirm(`Hapus tag "${tagName}"? Referensi tag akan dilepas dari seluruh catatan terkait.`)) {
        const row = document.getElementById(`tagRow-${tagId}`);
        if (row) {
            row.style.opacity = '0';
            row.style.transition = 'opacity 0.2s';
            setTimeout(() => row.remove(), 200);
        }
        showToast(`Tag "${tagName}" berhasil dihapus.`);
    }
}

/**
 * Modal Gabungkan Tag
 */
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

function handleMergeTagsSubmit(event) {
    event.preventDefault();
    const sourceSelect = document.getElementById('selectSourceTag');
    const targetSelect = document.getElementById('selectTargetTag');

    const sourceTag = sourceSelect ? sourceSelect.value : '';
    const targetTag = targetSelect ? targetSelect.value : '';

    if (!sourceTag || !targetTag) return;
    if (sourceTag === targetTag) {
        alert('Tag asal dan target tidak boleh sama.');
        return;
    }

    // Simulasi lebur: cari baris source tag dan hapus
    const rows = document.querySelectorAll('#tagsTableBody tr');
    rows.forEach(row => {
        if (row.getAttribute('data-name') === sourceTag) {
            row.remove();
        }
    });

    closeModalMergeTags();
    showToast(`Tag "${sourceTag}" berhasil dilebur ke dalam "${targetTag}". Seluruh catatan telah dimutasi.`);
}

function handleBulkEditTags() {
    showToast('Mode Edit Massal diaktifkan. Pilih beberapa kotak centang untuk memproses label.');
}

function handleApplyTagChanges() {
    showToast('Seluruh perubahan taksonomi tag & label berhasil diterapkan secara global!');
}

function changeTagsPage(pageNum) {
    document.querySelectorAll('.pag-page-num').forEach(p => p.classList.remove('active'));
    const clickedPage = Array.from(document.querySelectorAll('.pag-page-num')).find(p => p.textContent.trim() === String(pageNum));
    if (clickedPage) clickedPage.classList.add('active');

    const info = document.getElementById('tagsPaginationInfo');
    if (info) {
        if (pageNum === 1) info.textContent = 'Menampilkan 1 - 6 dari 18 tag terdaftar';
        if (pageNum === 2) info.textContent = 'Menampilkan 7 - 12 dari 18 tag terdaftar';
        if (pageNum === 3) info.textContent = 'Menampilkan 13 - 18 dari 18 tag terdaftar';
    }

    showToast(`Menampilkan halaman ${pageNum} dari 3.`);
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
