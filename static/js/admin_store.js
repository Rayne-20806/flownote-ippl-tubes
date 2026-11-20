/* ==============================================================================
   FlowNote v2.0 - Admin Digital Store JavaScript (admin_store.js)
   Mengelola CRUD data katalog admin, filter tab, pencarian,
   dan Validasi Defensive Error Form IMK (Pekan 9)
   ============================================================================== */

// Data Master Produk Awal (Sesuai Desain Gambar 13.2)
let ADMIN_PRODUCTS = [
    {
        id: "PRD-001",
        name: "Ultimate Student Planner",
        desc: "Modul Kuliah & Perencanaan Semester Genap",
        category: "Academic Planner",
        price: 149000,
        status: "Aktif",
        meta: "842 unduhan • Format: .notion, .fnote",
        fileName: "ultimate_student_planner_2026.notion"
    },
    {
        id: "PRD-002",
        name: "Minimalist Thesis Tracker",
        desc: "Manajemen Bab Skripsi & Sitasi Riset",
        category: "Research & Thesis",
        price: 45000,
        status: "Aktif",
        meta: "1.205 unduhan • Format: .markdown, .fnote",
        fileName: "thesis_tracker_pro.markdown"
    },
    {
        id: "PRD-003",
        name: "Academic Grant Proposal",
        desc: "Format Penulisan Hibah Penelitian Dikti/LPPM",
        category: "Research & Thesis",
        price: 189000,
        status: "Draft",
        meta: "Dalam Kurasi Tahap 2 • Format: .latex, .docx",
        fileName: "dikti_grant_proposal_template.latex"
    },
    {
        id: "PRD-004",
        name: "Laboratory Observation Journal",
        desc: "Praktikum Sains & Pengujian Data Eksperimen",
        category: "Lab Notebooks",
        price: 65000,
        status: "Aktif",
        meta: "430 unduhan • Format: .fnote, .pdf",
        fileName: "lab_observation_logbook.pdf"
    }
];

let currentFilter = 'all'; // 'all', 'Aktif', 'Draft'
let searchQuery = '';
let editingProductId = null; // null jika mode tambah, string jika mode edit

// Inisialisasi saat DOM siap
document.addEventListener('DOMContentLoaded', () => {
    initAdminStore();
});

function initAdminStore() {
    renderTable();
    updateStatCounts();
    setupEventListeners();
}

function formatRupiah(amount) {
    return 'Rp ' + Number(amount).toLocaleString('id-ID');
}

// 1. RENDER TABEL & STATISTIK
function renderTable() {
    const tbody = document.getElementById('adminTableBody');
    const tableInfo = document.getElementById('adminTableInfo');
    if (!tbody) return;

    tbody.innerHTML = '';

    // Filter berdasarkan status tab & search query
    const filtered = ADMIN_PRODUCTS.filter(p => {
        const matchesStatus = (currentFilter === 'all') || (p.status === currentFilter);
        const matchesSearch = !searchQuery || 
            p.id.toLowerCase().includes(searchQuery) ||
            p.name.toLowerCase().includes(searchQuery) ||
            p.desc.toLowerCase().includes(searchQuery);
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
                <td>
                    <span class="prod-id-badge">${p.id}</span>
                </td>
                <td>
                    <div class="prod-name-cell">
                        <span class="prod-main-title">${escapeHtml(p.name)}</span>
                        <span class="prod-sub-desc">${escapeHtml(p.desc)}</span>
                        <span class="prod-meta-info">
                            ${p.status === 'Aktif' ? '↓' : '📑'} ${escapeHtml(p.meta)}
                        </span>
                    </div>
                </td>
                <td>
                    <span class="prod-price-cell">${formatRupiah(p.price)}</span>
                </td>
                <td>
                    <span class="prod-status-badge ${p.status === 'Aktif' ? 'status-active' : 'status-draft'}">
                        • ${p.status}
                    </span>
                </td>
                <td>
                    <div class="prod-action-group">
                        <button type="button" class="btn-table-action btn-edit" title="Edit Produk" onclick="openEditModal('${p.id}')">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M12 20h9"></path>
                                <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                            </svg>
                        </button>
                        <button type="button" class="btn-table-action btn-delete" title="Hapus Produk" onclick="deleteProduct('${p.id}')">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <polyline points="3 6 5 6 21 6"></polyline>
                                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                            </svg>
                        </button>
                    </div>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }

    if (tableInfo) {
        tableInfo.textContent = `Menampilkan ${filtered.length} dari ${ADMIN_PRODUCTS.length} produk terdaftar`;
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

    // Sinkronisasi teks tombol tab
    const tabAll = document.querySelector('.admin-tab-btn[data-filter="all"]');
    const tabActive = document.querySelector('.admin-tab-btn[data-filter="Aktif"]');
    const tabDraft = document.querySelector('.admin-tab-btn[data-filter="Draft"]');

    if (tabAll) tabAll.textContent = `Semua Produk (${totalCount})`;
    if (tabActive) tabActive.textContent = `Aktif (${activeCount})`;
    if (tabDraft) tabDraft.textContent = `Draft (${draftCount})`;
}

// 2. SETUP EVENT LISTENERS
function setupEventListeners() {
    // Filter Tabs
    const tabs = document.querySelectorAll('.admin-tab-btn');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            currentFilter = tab.dataset.filter;
            renderTable();
        });
    });

    // Search Input
    const searchInput = document.getElementById('adminTableSearch');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchQuery = e.target.value.trim().toLowerCase();
            renderTable();
        });
    }

    // Tombol Buka Modal Tambah Produk Baru
    const btnOpenAdd = document.getElementById('btnOpenAddProduct');
    if (btnOpenAdd) {
        btnOpenAdd.addEventListener('click', openAddModal);
    }

    // Tombol Batal & Tutup Modal
    const btnCloseModal = document.getElementById('btnCloseModal');
    const btnCancelModal = document.getElementById('btnCancelModal');
    if (btnCloseModal) btnCloseModal.addEventListener('click', closeModal);
    if (btnCancelModal) btnCancelModal.addEventListener('click', closeModal);

    // Form Submit Handler (Defensive Validation)
    const form = document.getElementById('adminProductForm');
    if (form) {
        form.addEventListener('submit', handleFormSubmit);
    }
}

// 3. MODAL MANAGEMENT (TAMBAH & EDIT)
window.openAddModal = function() {
    editingProductId = null;
    resetFormErrors();
    const form = document.getElementById('adminProductForm');
    if (form) form.reset();

    document.getElementById('adminModalTitle').textContent = "Tambah Produk Digital Baru";
    document.getElementById('btnSubmitProduct').textContent = "Publikasikan";
    document.getElementById('fileUploadHintText').textContent = "Format: .pdf, .fnote, .notion, .markdown, .docx, .latex (Maks. 50 MB)";
    document.getElementById('fileRequiredStar').style.display = 'inline';

    document.getElementById('adminProductModal').style.display = 'flex';
};

window.openEditModal = function(id) {
    const product = ADMIN_PRODUCTS.find(p => p.id === id);
    if (!product) return;

    editingProductId = id;
    resetFormErrors();

    document.getElementById('adminModalTitle').textContent = `Edit Produk Digital (${product.id})`;
    document.getElementById('btnSubmitProduct').textContent = "Simpan Perubahan";

    // Isi field form dengan data yang sudah ada
    document.getElementById('adminProdName').value = product.name;
    document.getElementById('adminProdDesc').value = product.desc;
    document.getElementById('adminProdCategory').value = product.category || 'Academic Planner';
    document.getElementById('adminProdPrice').value = product.price;
    document.getElementById('adminProdStatus').value = product.status;
    
    // Informasi file yang telah diunggah sebelumnya
    document.getElementById('fileUploadHintText').textContent = `Berkas saat ini: ${product.fileName || 'template_resmi.pdf'} (Pilih berkas baru jika ingin mengganti)`;
    document.getElementById('fileRequiredStar').style.display = 'none';

    document.getElementById('adminProductModal').style.display = 'flex';
};

window.closeModal = function() {
    document.getElementById('adminProductModal').style.display = 'none';
    editingProductId = null;
    resetFormErrors();
};

function resetFormErrors() {
    const errorSpans = document.querySelectorAll('.form-error-msg');
    errorSpans.forEach(s => {
        s.textContent = '';
        s.classList.remove('visible');
    });

    const inputs = document.querySelectorAll('.admin-form-input, .admin-form-textarea, .admin-form-select');
    inputs.forEach(i => i.classList.remove('is-invalid'));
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

// 4. DEFENSIVE INPUT VALIDATION (PEKAN 9 - FORM IMK)
function handleFormSubmit(e) {
    e.preventDefault();
    resetFormErrors();

    let isValid = true;

    const nameVal = document.getElementById('adminProdName').value.trim();
    const descVal = document.getElementById('adminProdDesc').value.trim();
    const categoryVal = document.getElementById('adminProdCategory').value;
    const priceRaw = document.getElementById('adminProdPrice').value.trim();
    const statusVal = document.getElementById('adminProdStatus').value;
    const fileInput = document.getElementById('adminProdFile');

    // --- 1. Validasi Nama Template ---
    if (!nameVal || nameVal.length < 3) {
        showFieldError('adminProdName', 'errProdName', "Nama template wajib diisi (minimal 3 karakter).");
        isValid = false;
    }

    // --- 2. Validasi Deskripsi Singkat ---
    if (!descVal) {
        showFieldError('adminProdDesc', 'errProdDesc', "Deskripsi singkat produk tidak boleh kosong.");
        isValid = false;
    }

    // --- 3, 4, 5. Validasi Harga Produk ---
    if (!priceRaw) {
        showFieldError('adminProdPrice', 'errProdPrice', "Harga produk wajib diisi.");
        isValid = false;
    } else if (priceRaw.startsWith('-')) {
        // Deteksi nilai negatif
        showFieldError('adminProdPrice', 'errProdPrice', "Harga produk tidak boleh bernilai negatif.");
        isValid = false;
    } else if (!/^\d+$/.test(priceRaw)) {
        // Deteksi input teks huruf / simbol (contoh: "lima puluh ribu" atau "50rb")
        showFieldError('adminProdPrice', 'errProdPrice', "Format harga tidak valid. Masukkan angka nominal saja.");
        isValid = false;
    }

    // --- 6 & 7. Validasi Berkas Template Digital ---
    const allowedExtensions = ['.pdf', '.fnote', '.notion', '.markdown', '.docx', '.latex'];
    const hasNewFile = fileInput && fileInput.files && fileInput.files.length > 0;

    if (!editingProductId && !hasNewFile) {
        // Mode Tambah: Wajib ada berkas
        showFieldError('adminProdFile', 'errProdFile', "Berkas template digital wajib diunggah.");
        isValid = false;
    } else if (hasNewFile) {
        const uploadedFile = fileInput.files[0];
        const fileNameLower = uploadedFile.name.toLowerCase();
        const hasValidExt = allowedExtensions.some(ext => fileNameLower.endsWith(ext));

        if (!hasValidExt) {
            showFieldError('adminProdFile', 'errProdFile', "Format berkas tidak didukung. Gunakan format .pdf, .fnote, .notion, .markdown, .docx, atau .latex.");
            isValid = false;
        }
    }

    // Jika ada satu saja error, hentikan proses
    if (!isValid) return;

    const priceNum = parseInt(priceRaw, 10);

    if (editingProductId) {
        // --- MODE EDIT PRODUK ---
        const idx = ADMIN_PRODUCTS.findIndex(p => p.id === editingProductId);
        if (idx !== -1) {
            ADMIN_PRODUCTS[idx].name = nameVal;
            ADMIN_PRODUCTS[idx].desc = descVal;
            ADMIN_PRODUCTS[idx].category = categoryVal;
            ADMIN_PRODUCTS[idx].price = priceNum;
            ADMIN_PRODUCTS[idx].status = statusVal;
            if (hasNewFile) {
                ADMIN_PRODUCTS[idx].fileName = fileInput.files[0].name;
            }
        }
        showAdminToast(`Perubahan produk "${nameVal}" berhasil disimpan!`, 'success');
    } else {
        // --- MODE TAMBAH PRODUK BARU ---
        const nextNum = ADMIN_PRODUCTS.length + 1;
        const newId = `PRD-${String(nextNum).padStart(3, '0')}`;
        const uploadedName = hasNewFile ? fileInput.files[0].name : "template_baru.pdf";
        const fileExt = uploadedName.substring(uploadedName.lastIndexOf('.'));

        const newProduct = {
            id: newId,
            name: nameVal,
            desc: descVal,
            category: categoryVal,
            price: priceNum,
            status: statusVal,
            meta: `Baru ditambahkan • Format: ${fileExt}`,
            fileName: uploadedName
        };

        ADMIN_PRODUCTS.unshift(newProduct);
        showAdminToast(`Produk baru "${nameVal}" (${newId}) berhasil dipublikasikan!`, 'success');
    }

    closeModal();
    updateStatCounts();
    renderTable();
}

// 5. HAPUS PRODUK
window.deleteProduct = function(id) {
    const product = ADMIN_PRODUCTS.find(p => p.id === id);
    if (!product) return;

    if (confirm(`Apakah Anda yakin ingin menghapus produk "${product.name}" (${product.id}) dari katalog store?`)) {
        ADMIN_PRODUCTS = ADMIN_PRODUCTS.filter(p => p.id !== id);
        updateStatCounts();
        renderTable();
        showAdminToast(`Produk "${product.name}" berhasil dihapus dari katalog.`, 'success');
    }
};

// 6. TOAST NOTIFIKASI ADMIN
function showAdminToast(message, type = 'success') {
    let toast = document.getElementById('adminToast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'adminToast';
        document.body.appendChild(toast);
    }

    toast.className = `admin-toast toast-${type}`;
    toast.innerHTML = `
        <span style="font-size: 1.1rem; color: var(--color-burgundy);">${type === 'success' ? '✓' : '•'}</span>
        <span>${escapeHtml(message)}</span>
    `;

    setTimeout(() => toast.classList.add('show'), 10);
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3500);
}

function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
