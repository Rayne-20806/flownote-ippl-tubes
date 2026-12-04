/* ==============================================================================
   FlowNote v2.0 - Digital Store & PoS JavaScript (store_pos.js)
   Mengelola state keranjang belanja (localStorage), kalkulasi PoS,
   timer sesi checkout, dan validasi defensif input (Defensive Programming).
   ============================================================================== */

// Fallback gambar lokal SVG agar katalog & keranjang tetap rapi walau sedang offline
const STORE_FALLBACK_IMG = "data:image/svg+xml;charset=UTF-8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400"><rect width="600" height="400" fill="#F1E9DF"/><rect x="230" y="130" width="140" height="140" rx="22" fill="#7B3F4B"/><text x="300" y="218" text-anchor="middle" font-family="Georgia,serif" font-size="64" font-weight="bold" fill="#FFFCF8">F</text></svg>');

// --- DATA PRODUK MASTER (KATALOG STORE) ---
const STORE_PRODUCTS = [
    {
        id: "PRD001",
        title: "Ultimate Student Planner 2026",
        shortTitle: "Ultimate Student Planner...",
        author: "FlowNote Official",
        rating: "4.9",
        reviews: "142",
        price: 45000,
        isFree: false,
        badge: "Terlaris #1",
        badgeType: "hot",
        category: "Academic Planner",
        cartBadge: "Academic",
        image: "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=600&q=80",
        desc: "Sistem manajemen perkuliahan terintegrasi: jadwal mata kuliah, target IPK, pelacak tugas, dan kalender ujian terpadu."
    },
    {
        id: "PRD002",
        title: "Sistem Manajemen Skripsi & Riset",
        shortTitle: "Sistem Manajemen Skripsi &...",
        author: "Riset Lab Civitas",
        rating: "4.8",
        reviews: "89",
        price: 35000,
        isFree: false,
        badge: "Akademik",
        badgeType: "academic",
        category: "Research & Thesis",
        cartBadge: "Riset & Skripsi",
        image: "https://images.unsplash.com/photo-1499750310107-5fef28a66643?auto=format&fit=crop&w=600&q=80",
        desc: "Kanban penulisan Bab 1–5, database sitasi Mendeley/Zotero terpadu, tracker revisi pembimbing, dan draft naskah."
    },
    {
        id: "PRD003",
        title: "Cornell Note-Taking System Pro",
        shortTitle: "Cornell Note-Taking System...",
        author: "FlowNote Community",
        rating: "4.7",
        reviews: "310",
        price: 0,
        isFree: true,
        badge: "Gratis",
        badgeType: "free",
        category: "Academic Planner",
        cartBadge: "Catatan Umum",
        image: "https://images.unsplash.com/photo-1455390582262-044cdead277a?auto=format&fit=crop&w=600&q=80",
        desc: "Template metode Cornell digital dengan auto-summary index, blok kata kunci terstandar, dan review mingguan."
    },
    {
        id: "PRD004",
        title: "Deep Work & Focus Routine Hub",
        shortTitle: "Deep Work & Focus Routine...",
        author: "FlowNote Official",
        rating: "4.9",
        reviews: "67",
        price: 24000,
        isFree: false,
        badge: "Rekomendasi",
        badgeType: "recommend",
        category: "Habit & Productivity",
        cartBadge: "Riset & Skripsi",
        image: "https://images.unsplash.com/photo-1517842645767-c639042777db?auto=format&fit=crop&w=600&q=80",
        desc: "Optimalkan sesi belajar maraton dengan time-blocking 90 menit, log distraksi, analisis energi harian, dan statistik."
    },
    {
        id: "PRD005",
        title: "Lab Logbook & Scientific Notebook",
        shortTitle: "Lab Logbook & Scientific...",
        author: "Dr. Hendra & Team",
        rating: "4.6",
        reviews: "45",
        price: 30000,
        isFree: false,
        badge: "Sains & Riset",
        badgeType: "science",
        category: "Lab Notebooks",
        cartBadge: "Laboratorium",
        image: "https://images.unsplash.com/photo-1532094349884-543bc11b234d?auto=format&fit=crop&w=600&q=80",
        desc: "Protokol eksperimen terstandar, lembar observasi data kuantitatif, kalkulasi error statistik, dan catatan reagen."
    },
    {
        id: "PRD006",
        title: "Master Scholarship & Grant Tracker",
        shortTitle: "Master Scholarship & Grant...",
        author: "EduAmbassador",
        rating: "4.8",
        reviews: "112",
        price: 29000,
        isFree: false,
        badge: "Beasiswa",
        badgeType: "scholarship",
        category: "Financial Tracker",
        cartBadge: "Beasiswa & Hibah",
        image: "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=600&q=80",
        desc: "Database beasiswa internasional (LPDP, Chevening, Fulbright), matrik esai, jadwal deadline, dan formulir aplikasi."
    }
];

// --- INITIAL DEFAULT CART ITEMS (SESUAI DESAIN GAMBAR 8.1) ---
const INITIAL_CART = [
    {
        id: "PRD001",
        title: "Ultimate Student Planner 2026",
        author: "FlowNote Official",
        categoryBadge: "Academic",
        price: 45000,
        qty: 1,
        image: "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=300&q=80"
    },
    {
        id: "PRD004",
        title: "Minimalist Thesis Tracker",
        author: "FlowNote Official",
        categoryBadge: "Riset & Skripsi",
        price: 24000,
        qty: 1,
        image: "https://images.unsplash.com/photo-1517842645767-c639042777db?auto=format&fit=crop&w=300&q=80"
    }
];

// --- HELPER FORMAT RUPIAH ---
function formatRupiah(amount) {
    return 'Rp ' + Number(amount).toLocaleString('id-ID');
}

// --- PENGELOLA STATE KERANJANG (localStorage) ---
const FlowNoteCart = {
    KEY: 'flownote_cart_items',

    init() {
        if (!localStorage.getItem(this.KEY)) {
            localStorage.setItem(this.KEY, JSON.stringify(INITIAL_CART));
        }
    },

    getItems() {
        this.init();
        try {
            return JSON.parse(localStorage.getItem(this.KEY)) || [];
        } catch (e) {
            return [];
        }
    },

    saveItems(items) {
        localStorage.setItem(this.KEY, JSON.stringify(items));
        this.updateHeaderWidgets();
    },

    addItem(product) {
        const items = this.getItems();
        const exists = items.some(item => item.id === product.id);
        if (exists) {
            return { success: false, message: 'Produk ini sudah ada di dalam keranjang belanja Anda.' };
        }
        items.push({
            id: product.id,
            title: product.title,
            author: product.author,
            categoryBadge: product.cartBadge || product.category,
            price: product.price,
            qty: 1,
            image: product.image
        });
        this.saveItems(items);
        return { success: true, message: `"${product.title}" berhasil ditambahkan ke keranjang!` };
    },

    removeItem(id) {
        let items = this.getItems();
        items = items.filter(item => item.id !== id);
        this.saveItems(items);
        return items;
    },

    clear() {
        localStorage.removeItem(this.KEY);
        this.saveItems([]);
    },

    getCount() {
        return this.getItems().length;
    },

    getSubtotal() {
        return this.getItems().reduce((acc, item) => acc + (item.price || 0), 0);
    },

    updateHeaderWidgets() {
        const count = this.getCount();
        const total = this.getSubtotal();

        const badgeEl = document.getElementById('cartWidgetCount');
        const textEl = document.getElementById('cartWidgetText');
        if (badgeEl) badgeEl.textContent = count;
        if (textEl) textEl.textContent = `${count} Template • ${formatRupiah(total)}`;
    }
};

// ==============================================================================
// 1. LOGIKA HALAMAN KATALOG STORE (catalog.html)
// ==============================================================================
function initCatalogPage() {
    FlowNoteCart.init();
    FlowNoteCart.updateHeaderWidgets();

    const gridEl = document.getElementById('productCatalogGrid');
    const searchInput = document.getElementById('storeSearchInput');
    const categorySelect = document.getElementById('categoryFilterSelect');
    const sortSelect = document.getElementById('sortFilterSelect');
    const chips = document.querySelectorAll('.filter-chip');
    const searchErrorBanner = document.getElementById('searchDefensiveError');

    let currentCategory = 'all';
    let currentSearch = '';
    let currentSort = 'popular';

    function renderProducts(list) {
        if (!gridEl) return;
        gridEl.innerHTML = '';

        if (list.length === 0) {
            gridEl.innerHTML = `
                <div class="empty-catalog-state" style="grid-column: 1 / -1;">
                    <div class="empty-icon">🔍</div>
                    <h3>Template yang Anda cari tidak ditemukan.</h3>
                    <p>Coba gunakan kata kunci lain seperti "planner", "skripsi", atau pilih kategori lain.</p>
                    <button type="button" class="btn-reset-filter" onclick="resetCatalogFilters()">Reset Semua Filter</button>
                </div>
            `;
            return;
        }

        list.forEach(p => {
            const card = document.createElement('article');
            card.className = 'product-card';
            card.innerHTML = `
                <div class="product-thumb-wrapper" onclick="openProductDetailModal('${p.id}')">
                    <img src="${p.image}" alt="${p.title}" class="product-img" loading="lazy" onerror="this.onerror=null;this.src=STORE_FALLBACK_IMG;">
                    <span class="product-badge badge-${p.badgeType}">${p.badge}</span>
                </div>
                <div class="product-body">
                    <div class="product-author-row">
                        <span class="product-author">${p.author}</span>
                        <div class="product-rating">
                            <span class="star-icon">★</span>
                            <span class="rating-num">${p.rating}</span>
                            <span class="review-count">(${p.reviews})</span>
                        </div>
                    </div>
                    <h3 class="product-title" onclick="openProductDetailModal('${p.id}')" title="${p.title}">${p.shortTitle}</h3>
                    <p class="product-desc">${p.desc}</p>
                    <div class="product-footer">
                        <div class="product-price-box">
                            <span class="price-label">HARGA</span>
                            <span class="price-value ${p.isFree ? 'price-free' : ''}">${p.isFree ? 'Gratis' : formatRupiah(p.price)}</span>
                        </div>
                        ${p.isFree ? `
                            <button type="button" class="btn-download-template" onclick="downloadFreeTemplate('${p.id}')">
                                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
                                <span>Unduh Template</span>
                            </button>
                        ` : `
                            <button type="button" class="btn-add-cart" onclick="addToCartHandler('${p.id}')">
                                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="21" r="1"></circle><circle cx="20" cy="21" r="1"></circle><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path></svg>
                                <span>+ Tambah</span>
                            </button>
                        `}
                    </div>
                </div>
            `;
            gridEl.appendChild(card);
        });
    }

    // --- DEFENSIVE SEARCH VALIDATION (Negative Testing Skenario) ---
    function sanitizeAndFilter() {
        const rawInput = searchInput ? searchInput.value : '';
        if (searchErrorBanner) searchErrorBanner.style.display = 'none';

        // Deteksi serangan XSS / SQLi / Malformed Tag
        const maliciousRegex = /(<script|<iframe|javascript:|('|")\s*OR\s*|--|;|union\s+select)/i;
        if (maliciousRegex.test(rawInput)) {
            if (searchErrorBanner) {
                searchErrorBanner.textContent = "Input pencarian mengandung karakter tidak diizinkan.";
                searchErrorBanner.style.display = 'block';
            }
            renderProducts([]);
            return;
        }

        currentSearch = rawInput.trim().toLowerCase();

        let filtered = STORE_PRODUCTS.filter(p => {
            const matchesCategory = (currentCategory === 'all' || p.category === currentCategory);
            const matchesSearch = !currentSearch ||
                p.title.toLowerCase().includes(currentSearch) ||
                p.desc.toLowerCase().includes(currentSearch) ||
                p.author.toLowerCase().includes(currentSearch);
            return matchesCategory && matchesSearch;
        });

        // Urutkan
        if (currentSort === 'price-low') {
            filtered.sort((a, b) => a.price - b.price);
        } else if (currentSort === 'price-high') {
            filtered.sort((a, b) => b.price - a.price);
        } else if (currentSort === 'rating') {
            filtered.sort((a, b) => parseFloat(b.rating) - parseFloat(a.rating));
        }

        renderProducts(filtered);
    }

    if (searchInput) {
        searchInput.addEventListener('input', sanitizeAndFilter);
    }

    if (categorySelect) {
        categorySelect.addEventListener('change', (e) => {
            currentCategory = e.target.value;
            // Sinkronkan chip filter
            chips.forEach(c => {
                if (c.dataset.category === currentCategory) {
                    c.classList.add('active');
                } else {
                    c.classList.remove('active');
                }
            });
            sanitizeAndFilter();
        });
    }

    if (sortSelect) {
        sortSelect.addEventListener('change', (e) => {
            currentSort = e.target.value;
            sanitizeAndFilter();
        });
    }

    chips.forEach(chip => {
        chip.addEventListener('click', () => {
            chips.forEach(c => c.classList.remove('active'));
            chip.classList.add('active');
            currentCategory = chip.dataset.category || 'all';
            if (categorySelect) categorySelect.value = currentCategory;
            sanitizeAndFilter();
        });
    });

    window.resetCatalogFilters = function() {
        if (searchInput) searchInput.value = '';
        currentSearch = '';
        currentCategory = 'all';
        currentSort = 'popular';
        if (categorySelect) categorySelect.value = 'all';
        if (sortSelect) sortSelect.value = 'popular';
        chips.forEach(c => c.classList.remove('active'));
        const allChip = document.querySelector('.filter-chip[data-category="all"]');
        if (allChip) allChip.classList.add('active');
        if (searchErrorBanner) searchErrorBanner.style.display = 'none';
        sanitizeAndFilter();
    };

    // Pagination Katalog Interaktif
    const pageBtns = document.querySelectorAll('.pagination-ctrls .page-btn');
    pageBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const label = btn.textContent.trim();
            if (label === '<' || label === '>') {
                showStoreNotification('Menavigasi halaman katalog template...', 'info');
                return;
            }
            pageBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            showStoreNotification(`Menampilkan halaman katalog ${label} dari 4.`, 'info');
        });
    });

    // Render Awal
    sanitizeAndFilter();
}

// Handlers Global Katalog
window.addToCartHandler = function(id) {
    const product = STORE_PRODUCTS.find(p => p.id === id);
    if (!product) return;
    const result = FlowNoteCart.addItem(product);
    showStoreNotification(result.message, result.success ? 'success' : 'warning');
};

window.downloadFreeTemplate = function(id) {
    showStoreNotification("Template gratis berhasil diunduh dan dipasang ke ruang kerja Notebook Anda!", "success");
};

window.openProductDetailModal = function(id) {
    const p = STORE_PRODUCTS.find(item => item.id === id);
    if (!p) return;
    const modal = document.getElementById('productDetailModal');
    if (!modal) return;

    document.getElementById('modalProductTitle').textContent = p.title;
    document.getElementById('modalProductAuthor').textContent = `Diterbitkan oleh: ${p.author}`;
    document.getElementById('modalProductDesc').textContent = p.desc;
    document.getElementById('modalProductCategory').textContent = p.category;
    document.getElementById('modalProductPrice').textContent = p.isFree ? 'Gratis' : formatRupiah(p.price);
    document.getElementById('modalProductRating').textContent = `★ ${p.rating} (${p.reviews} ulasan)`;
    const modalImg = document.getElementById('modalProductImg');
    if (modalImg) {
        modalImg.onerror = function() { this.onerror = null; this.src = STORE_FALLBACK_IMG; };
        modalImg.src = p.image || STORE_FALLBACK_IMG;
    }

    const actionBtn = document.getElementById('modalAddToCartBtn');
    if (actionBtn) {
        if (p.isFree) {
            actionBtn.textContent = "Unduh Template Sekarang";
            actionBtn.onclick = function() {
                downloadFreeTemplate(p.id);
                closeProductModal();
            };
        } else {
            actionBtn.textContent = "+ Tambah ke Keranjang";
            actionBtn.onclick = function() {
                addToCartHandler(p.id);
                closeProductModal();
            };
        }
    }

    modal.style.display = 'flex';
};

window.closeProductModal = function() {
    const modal = document.getElementById('productDetailModal');
    if (modal) modal.style.display = 'none';
};

// ==============================================================================
// 2. LOGIKA HALAMAN KERANJANG BELANJA (cart.html)
// ==============================================================================
function initCartPage() {
    FlowNoteCart.init();
    renderCartTable();

    function renderCartTable() {
        const items = FlowNoteCart.getItems();
        const tbody = document.getElementById('cartTableBody');
        const emptyState = document.getElementById('cartEmptyState');
        const tableCard = document.getElementById('cartTableCard');
        const checkoutBtn = document.getElementById('btnProceedCheckout');
        const totalItemsCountEl = document.getElementById('cartTotalItemsSubtitle');
        const summaryItemCountEl = document.getElementById('summaryItemCountLabel');
        const summarySubtotalEl = document.getElementById('summarySubtotalPrice');
        const summaryTotalEl = document.getElementById('summaryTotalPrice');

        const totalCount = items.length;
        const subtotal = FlowNoteCart.getSubtotal();

        if (totalItemsCountEl) totalItemsCountEl.textContent = `Kamu memiliki ${totalCount} item dalam keranjang.`;
        if (summaryItemCountEl) summaryItemCountEl.textContent = `Total Harga (${totalCount} item):`;
        if (summarySubtotalEl) summarySubtotalEl.textContent = formatRupiah(subtotal);
        if (summaryTotalEl) summaryTotalEl.textContent = formatRupiah(subtotal);

        if (totalCount === 0) {
            if (tableCard) tableCard.style.display = 'none';
            if (emptyState) emptyState.style.display = 'flex';
            if (checkoutBtn) {
                checkoutBtn.classList.add('disabled');
                checkoutBtn.setAttribute('disabled', 'disabled');
                checkoutBtn.onclick = function(e) {
                    e.preventDefault();
                    showStoreNotification("Keranjang belanja kosong. Silakan pilih produk terlebih dahulu.", "warning");
                };
            }
            return;
        }

        if (tableCard) tableCard.style.display = 'block';
        if (emptyState) emptyState.style.display = 'none';
        if (checkoutBtn) {
            checkoutBtn.classList.remove('disabled');
            checkoutBtn.removeAttribute('disabled');
            checkoutBtn.onclick = function() {
                // Pertahankan sesi jika masih berjalan, jangan reset timer jika kembali ke keranjang
                const sessionKey = 'flownote_pos_session_end';
                const existingEnd = sessionStorage.getItem(sessionKey);
                const now = Date.now();
                if (!existingEnd || now >= parseInt(existingEnd, 10)) {
                    // Mulai sesi baru 1 menit (60 detik)
                    sessionStorage.setItem(sessionKey, now + 60 * 1000);
                }
                window.location.href = '/store/checkout';
            };
        }

        if (tbody) {
            tbody.innerHTML = '';
            items.forEach(item => {
                const tr = document.createElement('tr');
                tr.className = 'cart-item-row';
                tr.innerHTML = `
                    <td class="col-product">
                        <div class="cart-product-cell">
                            <img src="${item.image}" alt="${item.title}" class="cart-product-thumb" onerror="this.onerror=null;this.src=STORE_FALLBACK_IMG;">
                            <div class="cart-product-info">
                                <h4 class="cart-product-title">${item.title}</h4>
                                <span class="cart-product-author">by ${item.author}</span>
                            </div>
                        </div>
                    </td>
                    <td class="col-category">
                        <span class="cart-cat-badge">${item.categoryBadge || 'Academic'}</span>
                    </td>
                    <td class="col-price">
                        <span class="cart-price-num">${formatRupiah(item.price)}</span>
                    </td>
                    <td class="col-action">
                        <button type="button" class="btn-remove-item" onclick="removeCartItem('${item.id}')" title="Hapus dari keranjang" aria-label="Hapus item">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <polyline points="3 6 5 6 21 6"></polyline>
                                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                            </svg>
                        </button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        }
    }

    window.removeCartItem = function(id) {
        FlowNoteCart.removeItem(id);
        renderCartTable();
        showStoreNotification("Item telah dihapus dari keranjang.", "info");
    };
}

// ==============================================================================
// 3. LOGIKA HALAMAN TRANSAKSI POS & CHECKOUT (checkout.html)
// ==============================================================================
function initCheckoutPage() {
    FlowNoteCart.init();

    // Timer Sesi 1 Menit (60 detik) persisten via sessionStorage (tidak reset saat back/forward)
    const SESSION_KEY = 'flownote_pos_session_end';
    const DURATION_SECONDS = 60; // 1 Menit sesuai instruksi testing

    let now = Date.now();
    let storedEndTime = sessionStorage.getItem(SESSION_KEY);
    let sessionEndTime;

    if (!storedEndTime) {
        sessionEndTime = now + DURATION_SECONDS * 1000;
        sessionStorage.setItem(SESSION_KEY, sessionEndTime);
    } else {
        sessionEndTime = parseInt(storedEndTime, 10);
    }

    let sessionExpired = false;
    let selectedPaymentMethod = 'qris'; // default qris
    let appliedDiscountPercent = 0;
    let appliedVoucherCode = null;

    const timerBadge = document.getElementById('checkoutTimerBadge');
    const timerText = document.getElementById('checkoutTimerText');
    const paymentMethods = document.querySelectorAll('.payment-option-card');
    const voucherInput = document.getElementById('voucherCodeInput');
    const voucherBtn = document.getElementById('btnApplyVoucher');
    const voucherMsg = document.getElementById('voucherFeedbackMessage');
    const checkoutErrorBox = document.getElementById('checkoutDefensiveError');
    const btnPayNow = document.getElementById('btnPayNow');

    // Rincian Tagihan
    const subtotalEl = document.getElementById('checkoutSubtotal');
    const discountRow = document.getElementById('checkoutDiscountRow');
    const discountValEl = document.getElementById('checkoutDiscountValue');
    const totalTagihanEl = document.getElementById('checkoutTotalTagihan');
    const orderItemsContainer = document.getElementById('checkoutOrderItemsList');
    const badgeFileCountEl = document.getElementById('badgeFileCount');

    // 1. Render Daftar Item dari Keranjang
    let cartItems = FlowNoteCart.getItems();
    // Jika diakses langsung tanpa keranjang, gunakan default 1 template untuk test visual
    if (cartItems.length === 0) {
        cartItems = [
            {
                id: "PRD001",
                title: "Ultimate Student Planner 2026",
                categoryBadge: "Academic",
                price: 45000,
                qty: 1
            }
        ];
    }

    if (badgeFileCountEl) {
        badgeFileCountEl.textContent = `${cartItems.length} Berkas Digital`;
    }

    if (orderItemsContainer) {
        orderItemsContainer.innerHTML = '';
        cartItems.forEach(item => {
            const itemDiv = document.createElement('div');
            itemDiv.className = 'checkout-item-row';
            itemDiv.innerHTML = `
                <div class="checkout-item-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                        <polyline points="14 2 14 8 20 8"></polyline>
                        <line x1="16" y1="13" x2="8" y2="13"></line>
                        <line x1="16" y1="17" x2="8" y2="17"></line>
                    </svg>
                </div>
                <div class="checkout-item-details">
                    <span class="checkout-item-tag">INTERACTIVE NOTION / PDF</span>
                    <h4 class="checkout-item-name">${item.title}</h4>
                    <div class="checkout-item-pricing">
                        <span class="checkout-item-qty">Kuantitas: 1x</span>
                        <span class="checkout-item-price">${formatRupiah(item.price)}</span>
                    </div>
                </div>
            `;
            orderItemsContainer.appendChild(itemDiv);
        });
    }

    function calculateTotal() {
        const subtotal = cartItems.reduce((acc, item) => acc + (item.price || 0), 0);
        let discountAmount = 0;
        if (appliedDiscountPercent > 0) {
            discountAmount = subtotal * (appliedDiscountPercent / 100);
            if (discountRow) discountRow.style.display = 'flex';
            if (discountValEl) discountValEl.textContent = `-${formatRupiah(discountAmount)} (${appliedDiscountPercent}%)`;
        } else {
            if (discountRow) discountRow.style.display = 'none';
        }

        const total = Math.max(0, subtotal - discountAmount);
        if (subtotalEl) subtotalEl.textContent = formatRupiah(subtotal);
        if (totalTagihanEl) totalTagihanEl.textContent = formatRupiah(total);
        return { subtotal, discountAmount, total };
    }

    calculateTotal();

    // 2. Timer Countdown Berjalan Mundur (1 Menit Persisten)
    function getRemainingSeconds() {
        return Math.max(0, Math.ceil((sessionEndTime - Date.now()) / 1000));
    }

    function updateTimerUI(seconds) {
        if (seconds <= 0) {
            sessionExpired = true;
            if (timerBadge) {
                timerBadge.classList.add('expired');
                timerBadge.title = "Sesi telah berakhir! Klik untuk reset sesi testing.";
            }
            if (timerText) timerText.textContent = "00:00 (KADALUARSA)";
        } else {
            sessionExpired = false;
            if (timerBadge) {
                timerBadge.classList.remove('expired');
                timerBadge.title = "Klik untuk menguji simulasi Sesi Kadaluarsa (00:00) / Reset";
            }
            const m = Math.floor(seconds / 60).toString().padStart(2, '0');
            const s = (seconds % 60).toString().padStart(2, '0');
            if (timerText) timerText.textContent = `${m}:${s}`;
        }
    }

    // Jalankan update tampilan seketika saat halaman dimuat
    updateTimerUI(getRemainingSeconds());

    const timerInterval = setInterval(() => {
        const rem = getRemainingSeconds();
        updateTimerUI(rem);
        if (rem <= 0) {
            clearInterval(timerInterval);
        }
    }, 1000);

    // Shortcut Testing: Klik badge timer untuk mensimulasikan sesi kadaluarsa / reset
    if (timerBadge) {
        timerBadge.addEventListener('click', () => {
            if (!sessionExpired) {
                sessionEndTime = Date.now() - 1000;
                sessionStorage.setItem(SESSION_KEY, sessionEndTime);
                updateTimerUI(0);
                showStoreNotification("Mode Uji Coba: Sesi checkout telah disimulasikan KADALUARSA (00:00).", "warning");
            } else {
                sessionEndTime = Date.now() + DURATION_SECONDS * 1000;
                sessionStorage.setItem(SESSION_KEY, sessionEndTime);
                updateTimerUI(DURATION_SECONDS);
                showStoreNotification("Mode Uji Coba: Sesi checkout telah di-RESET 1 menit normal kembali.", "info");
            }
        });
    }

    // 3. Pemilihan Metode Pembayaran (Radio Card + Toggle Unselect)
    paymentMethods.forEach(card => {
        card.addEventListener('click', (e) => {
            const method = card.dataset.method;
            if (selectedPaymentMethod === method) {
                // Unselect (untuk memudahkan testing skenario tanpa metode pembayaran)
                selectedPaymentMethod = null;
                card.classList.remove('selected');
                const radio = card.querySelector('input[type="radio"]');
                if (radio) radio.checked = false;
                const dynamicBox = card.querySelector('.qris-dynamic-box');
                if (dynamicBox) dynamicBox.style.display = 'none';
            } else {
                paymentMethods.forEach(c => {
                    c.classList.remove('selected');
                    const r = c.querySelector('input[type="radio"]');
                    if (r) r.checked = false;
                    const d = c.querySelector('.qris-dynamic-box');
                    if (d) d.style.display = 'none';
                });
                selectedPaymentMethod = method;
                card.classList.add('selected');
                const radio = card.querySelector('input[type="radio"]');
                if (radio) radio.checked = true;
                if (method === 'qris') {
                    const dynamicBox = card.querySelector('.qris-dynamic-box');
                    if (dynamicBox) dynamicBox.style.display = 'block';
                }
            }
        });
    });

    // 4. DEFENSIVE VOUCHER VALIDATION (Uji Pekan 9)
    if (voucherBtn && voucherInput) {
        voucherBtn.addEventListener('click', () => {
            const rawVoucher = voucherInput.value;
            const trimmed = rawVoucher.trim();

            if (voucherMsg) {
                voucherMsg.className = 'voucher-feedback-msg';
                voucherMsg.style.display = 'block';
            }

            // Skenario 1: Input Kosong / Spasi Saja
            if (!trimmed) {
                voucherMsg.classList.add('msg-error');
                voucherMsg.textContent = "Kode voucher tidak boleh kosong.";
                return;
            }

            // Skenario 2: Format Tidak Valid / Mengandung Simbol / SQL Injection
            // Hanya izinkan alfanumerik 3-20 karakter
            const voucherPattern = /^[A-Za-z0-9_-]{3,20}$/;
            if (!voucherPattern.test(trimmed)) {
                voucherMsg.classList.add('msg-error');
                voucherMsg.textContent = "Format kode voucher tidak valid. Hanya karakter alfanumerik yang diperbolehkan.";
                return;
            }

            const codeUpper = trimmed.toUpperCase();

            // Skenario 3: Simulasi Voucher Kedaluwarsa
            if (codeUpper === 'EXPIRED2025' || codeUpper === 'PROMOLAMA') {
                voucherMsg.classList.add('msg-error');
                voucherMsg.textContent = "Kode voucher sudah kedaluwarsa dan tidak dapat digunakan.";
                appliedDiscountPercent = 0;
                appliedVoucherCode = null;
                calculateTotal();
                return;
            }

            // Skenario 4: Kode Voucher Valid (Mendukung kode SKPL & katalog demo)
            if (codeUpper === 'TELKOM20' || codeUpper === 'TELKOMHEMAT20') {
                appliedDiscountPercent = 20;
                appliedVoucherCode = codeUpper;
                voucherMsg.classList.add('msg-success');
                voucherMsg.textContent = `Voucher ${codeUpper} berhasil diterapkan! Potongan 20% telah dihitung.`;
                calculateTotal();
                return;
            } else if (codeUpper === 'FLOWNOTE10' || codeUpper === 'FLOWMAHASISWA10') {
                appliedDiscountPercent = 10;
                appliedVoucherCode = codeUpper;
                voucherMsg.classList.add('msg-success');
                voucherMsg.textContent = `Voucher ${codeUpper} berhasil diterapkan! Potongan 10% telah dihitung.`;
                calculateTotal();
                return;
            }

            // Skenario 5: Kode Tidak Terdaftar / Tidak Aktif
            voucherMsg.classList.add('msg-error');
            voucherMsg.textContent = "Kode voucher tidak ditemukan atau tidak aktif.";
            appliedDiscountPercent = 0;
            appliedVoucherCode = null;
            calculateTotal();
        });
    }

    // 5. Upgrade Membership Button Handler
    const btnUpgrade = document.getElementById('btnUpgradeMembership');
    if (btnUpgrade) {
        btnUpgrade.addEventListener('click', () => {
            cartItems = [
                {
                    id: "PRD-SUB-PREMIUM",
                    title: "FlowNote Premium Membership (1 Tahun)",
                    categoryBadge: "Membership Edu",
                    price: 149000,
                    qty: 1
                }
            ];
            appliedDiscountPercent = 0;
            if (voucherInput) voucherInput.value = '';
            if (voucherMsg) voucherMsg.style.display = 'none';
            if (badgeFileCountEl) badgeFileCountEl.textContent = "1 Akses Lisensi Edu";
            calculateTotal();
            showStoreNotification("Paket dialihkan ke FlowNote Premium Membership seharga Rp 149.000/bln.", "info");
        });
    }

    // 6. DEFENSIVE SUBMIT CHECKOUT (Tombol "Bayar Sekarang ->")
    if (btnPayNow) {
        btnPayNow.addEventListener('click', () => {
            if (checkoutErrorBox) checkoutErrorBox.style.display = 'none';

            // Uji 1: Metode Pembayaran Kosong
            if (!selectedPaymentMethod) {
                showCheckoutError("Silakan pilih metode pembayaran terlebih dahulu sebelum melanjutkan.");
                return;
            }

            // Uji 2: Keranjang Belanja Kosong / Total <= 0
            if (!cartItems || cartItems.length === 0) {
                showCheckoutError("Transaksi tidak dapat diproses karena keranjang belanja kosong.");
                return;
            }

            // Uji 3: Sesi Waktu Habis / Expired
            if (sessionExpired || getRemainingSeconds() <= 0) {
                showCheckoutError("Pembayaran Gagal: Sesi transaksi telah berakhir/kadaluarsa. Silakan ulangi dari keranjang.");
                return;
            }

            // VALIDASI LOLOS -> Proses Transaksi Berhasil
            const invoiceNumber = 'INV-FN-' + new Date().getFullYear() + '-' + Math.floor(100 + Math.random() * 900);
            const trxId = 'TRX' + Math.floor(100 + Math.random() * 900);
            const totalData = calculateTotal();
            
            // Simpan detail order ke localStorage untuk halaman E-Receipt (UC-11)
            const shortDateStr = new Date().toLocaleDateString('id-ID', { day: '2-digit', month: 'short', year: 'numeric' });
            const orderRecord = {
                trxId: trxId,
                invoiceNumber: invoiceNumber,
                dateStr: shortDateStr + ', ' + new Date().toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' }) + ' WIB',
                shortDate: shortDateStr,
                paymentMethod: (selectedPaymentMethod || 'qris').toUpperCase() + ' (Instan)',
                paymentMethodShort: (selectedPaymentMethod || 'QRIS').toUpperCase(),
                items: cartItems.map(item => ({
                    id: item.id,
                    name: item.title,
                    desc: item.desc || 'Modul Digital Akademik Terpadu • FlowNote Official',
                    category: item.categoryBadge || item.category || 'Academic',
                    access: 'Aktif Permanen',
                    price: item.price
                })),
                subtotal: totalData.subtotal,
                discount: totalData.discountAmount,
                total: totalData.total,
                voucherCode: totalData.discountAmount > 0 ? (appliedVoucherCode || 'FLOWMAHASISWA10') : null
            };
            localStorage.setItem('flownote_last_order', JSON.stringify(orderRecord));

            // Tambahkan ke riwayat transaksi lokal agar tampil di tabel riwayat E-Receipt
            try {
                const histRaw = localStorage.getItem('flownote_order_history');
                const histArr = histRaw ? JSON.parse(histRaw) : [];
                histArr.unshift(orderRecord);
                localStorage.setItem('flownote_order_history', JSON.stringify(histArr.slice(0, 10)));
            } catch (e) {}

            FlowNoteCart.clear();
            sessionStorage.removeItem(SESSION_KEY);

            // Arahkan langsung ke Halaman E-Receipt Resmi
            window.location.href = '/store/receipt';
        });
    }

    function showCheckoutError(msg) {
        if (checkoutErrorBox) {
            checkoutErrorBox.textContent = msg;
            checkoutErrorBox.style.display = 'block';
            checkoutErrorBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } else {
            alert(msg);
        }
    }
}

// Modal Konfirmasi Pembayaran Berhasil
window.openSuccessPaymentModal = function(invoiceId, totalAmount, method) {
    const modal = document.getElementById('successPaymentModal');
    if (!modal) return;
    document.getElementById('receiptInvoiceId').textContent = invoiceId;
    document.getElementById('receiptTotalPaid').textContent = formatRupiah(totalAmount);
    document.getElementById('receiptPaymentMethod').textContent = (method || 'QRIS').toUpperCase();
    modal.style.display = 'flex';
};

window.closeSuccessPaymentModal = function() {
    const modal = document.getElementById('successPaymentModal');
    if (modal) modal.style.display = 'none';
    window.location.href = '/store';
};

// Global Toast Notification Helper
function showStoreNotification(message, type = 'info') {
    let container = document.getElementById('storeToastContainer');
    if (!container) {
        container = document.createElement('div');
        container.id = 'storeToastContainer';
        container.className = 'store-toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `store-toast toast-${type}`;
    toast.innerHTML = `
        <span class="toast-dot"></span>
        <span class="toast-text">${message}</span>
    `;
    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('show');
    }, 10);

    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// ==============================================================================
// 4. LOGIKA HALAMAN E-RECEIPT (receipt.html - Ref Gambar 11.1)
// ==============================================================================
function initReceiptPage() {
    const rawOrder = localStorage.getItem('flownote_last_order');
    if (!rawOrder) return;

    try {
        const order = JSON.parse(rawOrder);
        if (!order || !order.items) return;

        // 1. Update Header & Metadata Strip
        const badgeEl = document.getElementById('receiptInvoiceBadge');
        if (badgeEl && order.invoiceNumber) badgeEl.textContent = order.invoiceNumber;

        const trxEl = document.getElementById('receiptMetaTrxId');
        if (trxEl && order.trxId) trxEl.textContent = order.trxId;

        const waktuEl = document.getElementById('receiptMetaWaktu');
        if (waktuEl && order.dateStr) waktuEl.textContent = order.dateStr;

        const methodEl = document.getElementById('receiptMethodText');
        if (methodEl && order.paymentMethod) methodEl.textContent = order.paymentMethod;

        // 2. Render Tabel Item Pembelian
        const tbody = document.getElementById('receiptItemsTbody');
        if (tbody && order.items.length > 0) {
            tbody.innerHTML = '';
            order.items.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>
                        <div class="invoice-item-cell">
                            <div class="invoice-item-icon">
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
                                    <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
                                </svg>
                            </div>
                            <div class="invoice-item-meta">
                                <h4 class="invoice-item-name">${item.name}</h4>
                                <span class="invoice-item-desc">${item.desc}</span>
                            </div>
                        </div>
                    </td>
                    <td><span class="cart-cat-badge">${item.category}</span></td>
                    <td><span class="receipt-access-badge"><span class="receipt-dot-green"></span> ${item.access}</span></td>
                    <td class="invoice-price-cell">${formatRupiah(item.price)}</td>
                `;
                tbody.appendChild(tr);
            });
        }

        // 3. Update Kalkulasi Invoice
        const subtotalLabel = document.getElementById('receiptSubtotalLabel');
        if (subtotalLabel) subtotalLabel.textContent = `Subtotal Produk (${order.items.length} Item)`;

        const subtotalVal = document.getElementById('receiptSubtotalVal');
        if (subtotalVal) subtotalVal.textContent = formatRupiah(order.subtotal);

        const discountRow = document.getElementById('receiptDiscountRow');
        const discountVal = document.getElementById('receiptDiscountVal');
        const voucherTag = document.getElementById('receiptVoucherCodeTag');

        if (order.discount && order.discount > 0) {
            if (discountRow) discountRow.style.display = 'flex';
            if (discountVal) discountVal.textContent = `- ${formatRupiah(order.discount)}`;
            if (voucherTag) voucherTag.textContent = order.voucherCode || 'FLOWMAHASISWA10';
        } else {
            if (discountRow) discountRow.style.display = 'none';
        }

        const grandTotalVal = document.getElementById('receiptGrandTotalVal');
        if (grandTotalVal) grandTotalVal.textContent = formatRupiah(order.total);

        // 4. Update Sidebar Unlocked Modules
        const readyBadge = document.getElementById('badgeReadyModulesCount');
        if (readyBadge) readyBadge.textContent = `${order.items.length} Modul Siap Pakai`;

        const unlockedList = document.getElementById('unlockedTemplatesList');
        if (unlockedList && order.items.length > 0) {
            unlockedList.innerHTML = '';
            order.items.forEach(item => {
                const a = document.createElement('a');
                a.href = '/notebooks';
                a.className = 'unlocked-template-item';
                a.title = 'Buka di Folder Notebook';
                a.innerHTML = `
                    <div class="template-item-left">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
                            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
                        </svg>
                        <span class="template-name-truncate">${item.name}</span>
                    </div>
                    <span class="btn-open-workspace">Buka &rarr;</span>
                `;
                unlockedList.appendChild(a);
            });
        }

        // 5. Render Riwayat Transaksi Tambahan dari localStorage
        const histTbody = document.getElementById('receiptHistoryTbody');
        const histCountEl = document.getElementById('receiptHistoryCount');
        const histRaw = localStorage.getItem('flownote_order_history');
        if (histTbody && histRaw) {
            const histArr = JSON.parse(histRaw);
            if (Array.isArray(histArr) && histArr.length > 0) {
                [...histArr].reverse().forEach(h => {
                    if (!h || !h.trxId || !h.items || h.items.length === 0) return;
                    const firstName = h.items[0].name;
                    const extraText = h.items.length > 1 ? `(+${h.items.length - 1} modul lainnya)` : '(Baru dibeli)';
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td><span class="trx-id-mono">${h.trxId}</span></td>
                        <td>${h.shortDate || 'Hari ini'}</td>
                        <td>
                            <div class="trx-item-text">
                                <span class="trx-item-title">${firstName}</span>
                                <span class="trx-item-extra">${extraText}</span>
                            </div>
                        </td>
                        <td><span class="trx-method-tag">${h.paymentMethodShort || 'QRIS'}</span></td>
                        <td class="trx-price-bold">${formatRupiah(h.total)}</td>
                        <td>
                            <span class="receipt-pill-success">
                                <span class="receipt-dot-green"></span> Lunas
                            </span>
                        </td>
                        <td style="text-align: center;">
                            <button type="button" class="btn-history-download" onclick="handleDownloadInvoicePDF('${h.trxId}')">
                                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                                    <polyline points="7 10 12 15 17 10"></polyline>
                                    <line x1="12" y1="15" x2="12" y2="3"></line>
                                </svg>
                                <span>Unduh PDF</span>
                            </button>
                        </td>
                    `;
                    histTbody.prepend(row);
                });
                const totalRows = histTbody.querySelectorAll('tr').length;
                if (histCountEl) {
                    histCountEl.textContent = `Menampilkan ${totalRows} dari ${totalRows} total transaksi resmi FlowNote`;
                }
            }
        }
    } catch (e) {
        console.warn('Gagal membaca data pesanan terakhir:', e);
    }
}

// Handler Aksi E-Receipt
window.handleDownloadInvoicePDF = function() {
    window.print();
};

window.handleResendEmail = function() {
    showStoreNotification('Salinan resmi E-Receipt (PDF) dan kode lisensi berhasil dikirim ulang ke email sivitas akademika Anda.', 'success');
};

// Inisialisasi Otomatis Berdasarkan Elemen yang Ada di Halaman
function bootStoreModule() {
    if (document.getElementById('productCatalogGrid')) {
        initCatalogPage();
    }
    if (document.getElementById('cartTableBody')) {
        initCartPage();
    }
    if (document.getElementById('btnPayNow')) {
        initCheckoutPage();
    }
    if (document.getElementById('receiptInvoiceContainer')) {
        initReceiptPage();
    }
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootStoreModule);
} else {
    bootStoreModule();
}
