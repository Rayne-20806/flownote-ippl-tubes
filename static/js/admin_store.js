/* ==============================================================================
   FlowNote v2.0 - Admin Digital Store JavaScript (admin_store.js)
   Full-Stack MySQL CRUD via AdminController REST API (/api/admin/store/products)
   Mempertahankan Validasi Defensive IMK lengkap
   ============================================================================== */

let ADMIN_PRODUCTS = (typeof window !== 'undefined' && Array.isArray(window.FLOWNOTE_ADMIN_PRODUCTS))
    ? window.FLOWNOTE_ADMIN_PRODUCTS
    : [];

let currentFilter = 'all';
let searchQuery = '';
let editingProductId = null;

document.addEventListener('DOMContentLoaded', () => {
    renderTable();
    updateStatCounts();
    setupEventListeners();
});

function formatRupiah(amount) {
    return 'Rp ' + Math.round(Number(amount || 0)).toLocaleString('id-ID');
}

function renderTable() {
    const tbody = document.getElementById('adminTableBody');
    const tableInfo = document.getElementById('adminTableInfo');
    if (!tbody) return;

    tbody.innerHTML = '';

    const filtered = ADMIN_PRODUCTS.filter(p => {
        const matchesStatus = (currentFilter === 'all') || (p.status === currentFilter);
        const matchesSearch = !searchQuery ||
            p.id.toLowerCase().includes(searchQuery) ||
            p.name.toLowerCase().includes(searchQuery) ||
            (p.desc || '').toLowerCase().includes(searchQuery);
        return matchesStatus && matchesSearch;
    });

    if (filtered.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" style="text-align: center; padding: 3rem 1rem; color: var(--color-muted-rose);">
                    <div style="font-size: 2.2rem; margin-bottom: 0.5rem;">🔍</div>
                    <strong style="color: var(--color-text);">Tidak ada produk yang sesuai.</strong>
                    <p style="font-size: 0.85rem; margin-top: 0.25rem;">Coba periksa kata kunci pencarian atau ubah tab filter.</p>
                </td>
            </tr>
        `;
    } else {
        filtered.forEach(p => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><span class="prod-id-badge">${escapeHtml(p.id)}</span></td>
                <td>
                    <div class="prod-name-cell">
                        <span class="prod-main-title">${escapeHtml(p.name)}</span>
                        <span class="prod-sub-desc">${escapeHtml(p.desc)}</span>
                        <span class="prod-meta-info">${p.status === 'Aktif' ? '✓' : '📑'} ${escapeHtml(p.meta || '')}</span>
                    </div>
                </td>
                <td><span class="prod-price-cell">${formatRupiah(p.price)}</span></td>
                <td>
                    <span class="prod-status-badge ${p.status === 'Aktif' ? 'status-active' : 'status-draft'}">• ${escapeHtml(p.status)}</span>
                </td>
                <td>
                    <div class="prod-action-group">
                        <button type="button" class="btn-table-action btn-edit" title="Edit Produk" onclick="openEditModal('${escapeHtml(p.id)}')">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"></path><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path></svg>
                        </button>
                        <button type="button" class="btn-table-action btn-delete" title="Hapus Produk" onclick="deleteProduct('${escapeHtml(p.id)}')">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                        </button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }

    if (tableInfo) {
        tableInfo.textContent = `Menampilkan ${filtered.length} dari ${ADMIN_PRODUCTS.length} produk terdaftar di MySQL`;
    }
}

function updateStatCounts() {
    const totalCount = ADMIN_PRODUCTS.length;
    const activeCount = ADMIN_PRODUCTS.filter(p => p.status === 'Aktif').length;
    const draftCount = ADMIN_PRODUCTS.filter(p => p.status === 'Draft').length;

    const elTotal = document.getElementById('statTotalTemplates');
    const elActive = document.getElementById('statActiveTemplates');
    const elDraft = document.getElementById('statDraftTemplates');

    if (elTotal) elTotal.textContent = totalCount;
    if (elActive) elActive.textContent = activeCount;
    if (elDraft) elDraft.textContent = draftCount;

    const tabAll = document.querySelector('.admin-tab-btn[data-filter="all"]');
    const tabActive = document.querySelector('.admin-tab-btn[data-filter="Aktif"]');
    const tabDraft = document.querySelector('.admin-tab-btn[data-filter="Draft"]');

    if (tabAll) tabAll.textContent = `Semua Produk (${totalCount})`;
    if (tabActive) tabActive.textContent = `Aktif (${activeCount})`;
    if (tabDraft) tabDraft.textContent = `Draft (${draftCount})`;
}

function setupEventListeners() {
    const tabs = document.querySelectorAll('.admin-tab-btn');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            currentFilter = tab.dataset.filter;
            renderTable();
        });
    });

    const searchInput = document.getElementById('adminTableSearch');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchQuery = e.target.value.trim().toLowerCase();
            renderTable();
        });
    }

    const globalSearch = document.getElementById('adminGlobalStoreSearch');
    if (globalSearch) {
        globalSearch.addEventListener('input', (e) => {
            searchQuery = e.target.value.trim().toLowerCase();
            if (searchInput) searchInput.value = e.target.value;
            renderTable();
        });
    }

    const btnOpenAdd = document.getElementById('btnOpenAddProduct');
    if (btnOpenAdd) btnOpenAdd.addEventListener('click', openAddModal);

    const btnCloseModal = document.getElementById('btnCloseModal');
    const btnCancelModal = document.getElementById('btnCancelModal');
    if (btnCloseModal) btnCloseModal.addEventListener('click', closeModal);
    if (btnCancelModal) btnCancelModal.addEventListener('click', closeModal);

    const form = document.getElementById('adminProductForm');
    if (form) form.addEventListener('submit', handleFormSubmit);
}

window.openAddModal = function() {
    editingProductId = null;
    resetFormErrors();
    const form = document.getElementById('adminProductForm');
    if (form) form.reset();

    document.getElementById('adminModalTitle').textContent = 'Tambah Produk Digital Baru';
    document.getElementById('btnSubmitProduct').textContent = 'Publikasikan';
    document.getElementById('fileUploadHintText').textContent = 'Format: .pdf, .fnote, .notion, .markdown, .docx, .latex (Maks. 50 MB)';
    document.getElementById('fileRequiredStar').style.display = 'inline';

    document.getElementById('adminProductModal').style.display = 'flex';
};

window.openEditModal = function(id) {
    const product = ADMIN_PRODUCTS.find(p => p.id === id);
    if (!product) return;

    editingProductId = id;
    resetFormErrors();

    document.getElementById('adminModalTitle').textContent = `Edit Produk Digital (${product.id})`;
    document.getElementById('btnSubmitProduct').textContent = 'Simpan Perubahan';
    document.getElementById('adminProdName').value = product.name;
    document.getElementById('adminProdDesc').value = product.desc;
    document.getElementById('adminProdCategory').value = product.category || 'Academic Planner';
    document.getElementById('adminProdPrice').value = product.price;
    document.getElementById('adminProdStatus').value = product.status;
    document.getElementById('fileUploadHintText').textContent = `Berkas saat ini: ${product.fileName || 'template_resmi.pdf'} (Opsional pilih baru)`;
    document.getElementById('fileRequiredStar').style.display = 'none';

    document.getElementById('adminProductModal').style.display = 'flex';
};

window.closeModal = function() {
    document.getElementById('adminProductModal').style.display = 'none';
    editingProductId = null;
    resetFormErrors();
};

function resetFormErrors() {
    document.querySelectorAll('.form-error-msg').forEach(s => {
        s.textContent = '';
        s.classList.remove('visible');
    });
    document.querySelectorAll('.admin-form-input, .admin-form-textarea, .admin-form-select').forEach(i => i.classList.remove('is-invalid'));
}

function showFieldError(fieldId, errorSpanId, message) {
    const field = document.getElementById(fieldId);
    const span = document.getElementById(errorSpanId);
    if (field) field.classList.add('is-invalid');
    if (span) {
        span.textContent = message;
        span.classList.add('visible');
    }
}

async function handleFormSubmit(e) {
    e.preventDefault();
    resetFormErrors();

    let isValid = true;
    const nameVal = document.getElementById('adminProdName').value.trim();
    const descVal = document.getElementById('adminProdDesc').value.trim();
    const priceRaw = document.getElementById('adminProdPrice').value.trim();
    const statusVal = document.getElementById('adminProdStatus').value;
    const fileInput = document.getElementById('adminProdFile');

    if (!nameVal || nameVal.length < 3) {
        showFieldError('adminProdName', 'errProdName', 'Nama template wajib diisi (minimal 3 karakter).');
        isValid = false;
    }
    if (!descVal) {
        showFieldError('adminProdDesc', 'errProdDesc', 'Deskripsi singkat produk tidak boleh kosong.');
        isValid = false;
    }
    if (!priceRaw) {
        showFieldError('adminProdPrice', 'errProdPrice', 'Harga produk wajib diisi.');
        isValid = false;
    } else if (priceRaw.startsWith('-')) {
        showFieldError('adminProdPrice', 'errProdPrice', 'Harga produk tidak boleh bernilai negatif.');
        isValid = false;
    } else if (!/^\d+$/.test(priceRaw)) {
        showFieldError('adminProdPrice', 'errProdPrice', 'Format harga tidak valid. Masukkan angka nominal saja.');
        isValid = false;
    }

    const allowedExtensions = ['.pdf', '.fnote', '.notion', '.markdown', '.docx', '.latex'];
    const hasNewFile = fileInput && fileInput.files && fileInput.files.length > 0;
    if (!editingProductId && !hasNewFile) {
        showFieldError('adminProdFile', 'errProdFile', 'Berkas template digital wajib diunggah.');
        isValid = false;
    } else if (hasNewFile) {
        const fileNameLower = fileInput.files[0].name.toLowerCase();
        if (!allowedExtensions.some(ext => fileNameLower.endsWith(ext))) {
            showFieldError('adminProdFile', 'errProdFile', 'Format berkas tidak didukung. Gunakan format .pdf, .fnote, .notion, .markdown, .docx, atau .latex.');
            isValid = false;
        }
    }

    if (!isValid) return;

    const fd = new FormData();
    fd.append('namaProduk', nameVal);
    fd.append('deskripsi', descVal);
    fd.append('harga', priceRaw);
    fd.append('status', statusVal);
    if (hasNewFile) {
        fd.append('file', fileInput.files[0]);
    }

    try {
        const url = editingProductId
            ? `/api/admin/store/products/${encodeURIComponent(editingProductId)}`
            : '/api/admin/store/products';
        const method = editingProductId ? 'PUT' : 'POST';

        const res = await fetch(url, { method: method, body: fd });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showAdminToast(payload.message || 'Gagal menyimpan produk ke MySQL.', 'error');
            return;
        }

        if (payload.data && Array.isArray(payload.data.products)) {
            ADMIN_PRODUCTS = payload.data.products;
        }
        closeModal();
        updateStatCounts();
        renderTable();
        showAdminToast(payload.message || 'Produk berhasil disimpan ke database!', 'success');
    } catch (err) {
        showAdminToast('Gagal terhubung ke server admin store.', 'error');
    }
}

window.deleteProduct = async function(id) {
    const product = ADMIN_PRODUCTS.find(p => p.id === id);
    if (!product) return;

    const ok = await window.flowConfirm({
        title: 'Hapus Produk Store',
        message: `Apakah Anda yakin ingin menghapus produk "${product.name}" (${product.id}) dari katalog Digital Store?`,
        confirmText: 'Ya, Hapus Produk',
        danger: true,
    });
    if (!ok) return;

    try {
        const res = await fetch(`/api/admin/store/products/${encodeURIComponent(id)}`, { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showAdminToast(payload.message || 'Gagal menghapus produk.', 'error');
            return;
        }
        if (payload.data && Array.isArray(payload.data.products)) {
            ADMIN_PRODUCTS = payload.data.products;
        } else {
            ADMIN_PRODUCTS = ADMIN_PRODUCTS.filter(p => p.id !== id);
        }
        updateStatCounts();
        renderTable();
        showAdminToast(payload.message || `Produk "${product.name}" dihapus.`, 'success');
    } catch (err) {
        showAdminToast('Gagal menghapus produk di server.', 'error');
    }
};

function showAdminToast(message, type = 'success') {
    let toast = document.getElementById('adminToast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'adminToast';
        document.body.appendChild(toast);
    }
    toast.className = `admin-toast toast-${type}`;
    toast.innerHTML = `<span style="font-size: 1.1rem; color: var(--color-burgundy);">${type === 'success' ? '✓' : '•'}</span><span>${escapeHtml(message)}</span>`;
    setTimeout(() => toast.classList.add('show'), 10);
    setTimeout(() => toast.classList.remove('show'), 3500);
}

function escapeHtml(str) {
    return String(str || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}
