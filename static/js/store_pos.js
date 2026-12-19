/* ==============================================================================
   FlowNote v2.0 - Digital Store & PoS JavaScript (store_pos.js)
   Full-Stack MySQL Sync via StoreController & TransactionPoSController APIs
   Zero localStorage shadow carts, atomic double-submit guard, & IMK validations
   ============================================================================== */

const STORE_FALLBACK_IMG = "data:image/svg+xml;charset=UTF-8," + encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400"><rect width="600" height="400" fill="#F1E9DF"/><rect x="230" y="130" width="140" height="140" rx="22" fill="#7B3F4B"/><text x="300" y="218" text-anchor="middle" font-family="Georgia,serif" font-size="64" font-weight="bold" fill="#FFFCF8">F</text></svg>'
);

function formatRupiah(amount) {
    return 'Rp ' + Math.round(Number(amount || 0)).toLocaleString('id-ID');
}

function escapeHtml(text) {
    return String(text || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

const FlowNoteCartAPI = {
    async fetchCart() {
        const res = await fetch('/api/store/cart');
        const payload = await res.json();
        if (res.ok && payload.success && payload.data && payload.data.cart) {
            window.FLOWNOTE_ACTIVE_CART = payload.data.cart;
            this.updateHeaderWidgets(payload.data.cart);
            return payload.data.cart;
        }
        return window.FLOWNOTE_ACTIVE_CART || { items: [], totalItem: 0, subtotalHarga: 0, subtotalFormatted: 'Rp 0' };
    },

    updateHeaderWidgets(cart) {
        const c = cart || window.FLOWNOTE_ACTIVE_CART || { totalItem: 0, subtotalHarga: 0 };
        const badgeEl = document.getElementById('cartWidgetCount');
        const textEl = document.getElementById('cartWidgetText');
        if (badgeEl) badgeEl.textContent = c.totalItem || 0;
        if (textEl) textEl.textContent = `${c.totalItem || 0} Template • ${formatRupiah(c.subtotalHarga || 0)}`;
    }
};

/* ==============================================================================
   1. HALAMAN KATALOG DIGITAL STORE (catalog.html)
   ============================================================================== */

function initCatalogPage() {
    FlowNoteCartAPI.updateHeaderWidgets();

    const gridEl = document.getElementById('productCatalogGrid');
    const searchInput = document.getElementById('storeSearchInput');
    const categorySelect = document.getElementById('categoryFilterSelect');
    const sortSelect = document.getElementById('sortFilterSelect');
    const chips = document.querySelectorAll('.filter-chip');
    const searchErrorBanner = document.getElementById('searchDefensiveError');

    const masterProducts = Array.isArray(window.FLOWNOTE_STORE_PRODUCTS) ? window.FLOWNOTE_STORE_PRODUCTS : [];
    let currentCategory = 'all';
    let currentSearch = '';
    let currentSort = 'popular';

    function renderProducts(list) {
        if (!gridEl) return;
        gridEl.innerHTML = '';

        if (!list || list.length === 0) {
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
            card.setAttribute('data-id', p.idProduk);
            let actionBtnHtml = '';
            if (p.isOwned) {
                actionBtnHtml = `<a href="/notes" class="btn-download-template" style="text-decoration: none;"><span>✓ Dimiliki</span></a>`;
            } else if (p.isFree) {
                actionBtnHtml = `<button type="button" class="btn-download-template" onclick="downloadFreeTemplate('${p.idProduk}')"><span>Klaim Gratis</span></button>`;
            } else {
                actionBtnHtml = `
                    <button type="button" class="btn-add-cart" onclick="addToCartHandler('${p.idProduk}')">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="21" r="1"></circle><circle cx="20" cy="21" r="1"></circle><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path></svg>
                        <span>+ Tambah</span>
                    </button>`;
            }

            card.innerHTML = `
                <div class="product-thumb-wrapper" onclick="openProductDetailModal('${p.idProduk}')">
                    <img src="${escapeHtml(p.image)}" alt="${escapeHtml(p.namaProduk)}" class="product-img" loading="lazy" onerror="this.onerror=null;this.src=STORE_FALLBACK_IMG;">
                    <span class="product-badge badge-${escapeHtml(p.badgeType)}">${escapeHtml(p.badge)}</span>
                </div>
                <div class="product-body">
                    <div class="product-author-row">
                        <span class="product-author">${escapeHtml(p.author)}</span>
                        <div class="product-rating">
                            <span class="star-icon">★</span>
                            <span class="rating-num">${escapeHtml(p.rating)}</span>
                            <span class="review-count">(${escapeHtml(p.reviews)})</span>
                        </div>
                    </div>
                    <h3 class="product-title" onclick="openProductDetailModal('${p.idProduk}')" title="${escapeHtml(p.namaProduk)}">${escapeHtml(p.shortTitle)}</h3>
                    <p class="product-desc">${escapeHtml(p.desc)}</p>
                    <div class="product-footer">
                        <div class="product-price-box">
                            <span class="price-label">HARGA</span>
                            <span class="price-value ${p.isFree ? 'price-free' : ''}">${p.isFree ? 'Gratis' : formatRupiah(p.harga)}</span>
                        </div>
                        ${actionBtnHtml}
                    </div>
                </div>
            `;
            gridEl.appendChild(card);
        });
    }

    function applyFilterAndRender() {
        const rawInput = searchInput ? searchInput.value : '';
        if (searchErrorBanner) searchErrorBanner.style.display = 'none';

        const maliciousRegex = /(<script|<iframe|javascript:|('|")\s*OR\s*|--|;|union\s+select)/i;
        if (maliciousRegex.test(rawInput)) {
            if (searchErrorBanner) {
                searchErrorBanner.textContent = 'Input pencarian mengandung karakter tidak diizinkan.';
                searchErrorBanner.style.display = 'block';
            }
            renderProducts([]);
            return;
        }

        currentSearch = rawInput.trim().toLowerCase();
        let filtered = masterProducts.filter(p => {
            const matchCat = (currentCategory === 'all') || (p.category === currentCategory);
            const matchText = !currentSearch ||
                p.namaProduk.toLowerCase().includes(currentSearch) ||
                p.desc.toLowerCase().includes(currentSearch) ||
                p.category.toLowerCase().includes(currentSearch);
            return matchCat && matchText;
        });

        if (currentSort === 'price-low') {
            filtered.sort((a, b) => a.harga - b.harga);
        } else if (currentSort === 'price-high') {
            filtered.sort((a, b) => b.harga - a.harga);
        } else if (currentSort === 'rating') {
            filtered.sort((a, b) => parseFloat(b.rating) - parseFloat(a.rating));
        }

        renderProducts(filtered);
    }

    if (searchInput) searchInput.addEventListener('input', applyFilterAndRender);
    if (categorySelect) {
        categorySelect.addEventListener('change', (e) => {
            currentCategory = e.target.value;
            chips.forEach(c => c.classList.toggle('active', c.dataset.category === currentCategory));
            applyFilterAndRender();
        });
    }
    if (sortSelect) {
        sortSelect.addEventListener('change', (e) => {
            currentSort = e.target.value;
            applyFilterAndRender();
        });
    }
    chips.forEach(chip => {
        chip.addEventListener('click', () => {
            chips.forEach(c => c.classList.remove('active'));
            chip.classList.add('active');
            currentCategory = chip.dataset.category;
            if (categorySelect) categorySelect.value = currentCategory;
            applyFilterAndRender();
        });
    });

    window.resetCatalogFilters = function () {
        if (searchInput) searchInput.value = '';
        currentCategory = 'all';
        if (categorySelect) categorySelect.value = 'all';
        chips.forEach(c => c.classList.toggle('active', c.dataset.category === 'all'));
        applyFilterAndRender();
    };
}

window.openProductDetailModal = function (productId) {
    const list = Array.isArray(window.FLOWNOTE_STORE_PRODUCTS) ? window.FLOWNOTE_STORE_PRODUCTS : [];
    const p = list.find(item => item.idProduk === productId);
    if (!p) return;

    const modal = document.getElementById('productDetailModal');
    if (!modal) return;

    const imgEl = document.getElementById('modalProductImg');
    if (imgEl) {
        imgEl.src = p.image || STORE_FALLBACK_IMG;
        imgEl.onerror = function () { this.onerror = null; this.src = STORE_FALLBACK_IMG; };
    }
    document.getElementById('modalProductTitle').textContent = p.namaProduk;
    document.getElementById('modalProductCategory').textContent = p.category;
    document.getElementById('modalProductRating').textContent = `★ ${p.rating} (${p.reviews} ulasan)`;
    document.getElementById('modalProductAuthor').textContent = `Oleh: ${p.author}`;
    document.getElementById('modalProductDesc').textContent = p.desc;
    document.getElementById('modalProductPrice').textContent = p.isFree ? 'Gratis' : formatRupiah(p.harga);

    const actionBtn = document.getElementById('modalAddToCartBtn');
    if (actionBtn) {
        if (p.isOwned) {
            actionBtn.textContent = '✓ Sudah Dimiliki — Buat Catatan';
            actionBtn.onclick = () => { window.location.href = '/notes'; };
        } else if (p.isFree) {
            actionBtn.textContent = 'Klaim Template Gratis';
            actionBtn.onclick = () => { closeProductModal(); downloadFreeTemplate(p.idProduk); };
        } else {
            actionBtn.textContent = '+ Tambah ke Keranjang';
            actionBtn.onclick = () => { closeProductModal(); addToCartHandler(p.idProduk); };
        }
    }
    modal.classList.add('show');
};

window.closeProductModal = function () {
    const modal = document.getElementById('productDetailModal');
    if (modal) modal.classList.remove('show');
};

window.addToCartHandler = async function (productId) {
    try {
        const res = await fetch('/api/store/cart', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ idProduk: productId })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showStoreNotification(payload.message || 'Tidak dapat menambah produk ke keranjang.', 'warning');
            return;
        }
        if (payload.data && payload.data.cart) {
            window.FLOWNOTE_ACTIVE_CART = payload.data.cart;
            FlowNoteCartAPI.updateHeaderWidgets(payload.data.cart);
        }
        showStoreNotification(payload.message || 'Ditambahkan ke keranjang!', 'success');
    } catch (err) {
        showStoreNotification('Gagal menghubungi server keranjang.', 'error');
    }
};

window.downloadFreeTemplate = async function (productId) {
    await addToCartHandler(productId);
    setTimeout(() => window.location.reload(), 600);
};

/* ==============================================================================
   2. HALAMAN KERANJANG BELANJA (cart.html)
   ============================================================================== */

function renderCartDOM(cart) {
    const items = (cart && Array.isArray(cart.items)) ? cart.items : [];
    const tbody = document.getElementById('cartTableBody');
    const tableCard = document.getElementById('cartTableCard');
    const emptyState = document.getElementById('cartEmptyState');
    const subCountEl = document.getElementById('cartTotalItemsSubtitle');
    const summaryLabelEl = document.getElementById('summaryItemCountLabel');
    const summarySubEl = document.getElementById('summarySubtotalPrice');
    const summaryTotalEl = document.getElementById('summaryTotalPrice');

    if (subCountEl) subCountEl.textContent = `Kamu memiliki ${items.length} item dalam keranjang.`;
    if (summaryLabelEl) summaryLabelEl.textContent = `Total Harga (${items.length} item):`;
    const subFmt = formatRupiah(cart.subtotalHarga || 0);
    if (summarySubEl) summarySubEl.textContent = subFmt;
    if (summaryTotalEl) summaryTotalEl.textContent = subFmt;

    if (items.length === 0) {
        if (tableCard) tableCard.style.display = 'none';
        if (emptyState) emptyState.style.display = 'flex';
        return;
    }

    if (tableCard) tableCard.style.display = 'block';
    if (emptyState) emptyState.style.display = 'none';
    if (tbody) {
        tbody.innerHTML = items.map(item => `
            <tr class="cart-item-row" data-id="${escapeHtml(item.idProduk)}">
                <td class="col-product">
                    <div class="cart-product-cell">
                        <img src="${escapeHtml(item.image || STORE_FALLBACK_IMG)}" alt="${escapeHtml(item.namaProduk)}" class="cart-product-thumb" onerror="this.onerror=null;this.src=STORE_FALLBACK_IMG;">
                        <div class="cart-product-info">
                            <h4 class="cart-product-title">${escapeHtml(item.namaProduk)}</h4>
                            <span class="cart-product-author">by ${escapeHtml(item.author || 'FlowNote Official')}</span>
                        </div>
                    </div>
                </td>
                <td class="col-category"><span class="cart-cat-badge">${escapeHtml(item.cartBadge || 'Digital')}</span></td>
                <td class="col-price"><span class="cart-price-num">${formatRupiah(item.harga)}</span></td>
                <td class="col-action">
                    <button type="button" class="btn-remove-item" onclick="removeCartItem('${escapeHtml(item.idProduk)}')" title="Hapus dari keranjang">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                    </button>
                </td>
            </tr>
        `).join('');
    }
}

function initCartPage() {
    const checkoutBtn = document.getElementById('btnProceedCheckout');
    if (checkoutBtn) {
        checkoutBtn.addEventListener('click', () => {
            const cart = window.FLOWNOTE_ACTIVE_CART || { totalItem: 0 };
            if (!cart.totalItem || cart.totalItem === 0) {
                showStoreNotification('Keranjang belanja kosong. Tambahkan produk sebelum checkout.', 'warning');
                return;
            }
            window.location.href = '/store/checkout';
        });
    }
}

window.removeCartItem = async function (productId) {
    try {
        const res = await fetch(`/api/store/cart/${encodeURIComponent(productId)}`, { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showStoreNotification(payload.message || 'Gagal menghapus item.', 'error');
            return;
        }
        window.FLOWNOTE_ACTIVE_CART = payload.data.cart;
        renderCartDOM(payload.data.cart);
        showStoreNotification('Produk dihapus dari keranjang.', 'info');
    } catch (err) {
        showStoreNotification('Gagal menghapus produk dari database.', 'error');
    }
};

/* ==============================================================================
   3. HALAMAN CHECKOUT & TRANSAKSI POS ATOMIK (checkout.html)
   ============================================================================== */

function initCheckoutPage() {
    let selectedPaymentMethod = 'qris';
    let appliedVoucherCode = '';
    let appliedDiscountAmount = 0;
    let isSubmittingCheckout = false;
    let lastReceiptId = '';

    let sessionExpired = false;
    const SESSION_KEY = 'flownote_pos_session_end';
    const DURATION_SECONDS = 600;
    let savedEnd = parseInt(sessionStorage.getItem(SESSION_KEY) || '0', 10);
    if (!savedEnd || savedEnd <= Date.now()) {
        savedEnd = Date.now() + DURATION_SECONDS * 1000;
        sessionStorage.setItem(SESSION_KEY, savedEnd);
    }
    let sessionEndTime = savedEnd;

    const timerBadge = document.getElementById('checkoutTimerBadge');
    const timerText = document.getElementById('checkoutTimerText');
    const paymentMethods = document.querySelectorAll('.payment-option-card');
    const voucherInput = document.getElementById('voucherCodeInput');
    const voucherBtn = document.getElementById('btnApplyVoucher');
    const voucherMsg = document.getElementById('voucherFeedbackMessage');
    const checkoutErrorBox = document.getElementById('checkoutDefensiveError');
    const btnPayNow = document.getElementById('btnPayNow');

    const subtotalEl = document.getElementById('checkoutSubtotal');
    const discountRow = document.getElementById('checkoutDiscountRow');
    const discountValEl = document.getElementById('checkoutDiscountValue');
    const totalTagihanEl = document.getElementById('checkoutTotalTagihan');
    const orderItemsContainer = document.getElementById('checkoutOrderItemsList');
    const badgeFileCountEl = document.getElementById('badgeFileCount');

    function buildQrisSvgHtml(seedStr, sizePx) {
        const dim = 21;
        let hash = 2166136261;
        for (let i = 0; i < seedStr.length; i++) {
            hash ^= seedStr.charCodeAt(i);
            hash = Math.imul(hash, 16777619);
        }
        const isFinder = (r, c) =>
            (r < 7 && c < 7) || (r < 7 && c >= dim - 7) || (r >= dim - 7 && c < 7);
        const finderBit = (r, c) => {
            const lr = r >= dim - 7 ? r - (dim - 7) : r;
            const lc = c >= dim - 7 ? c - (dim - 7) : c;
            if (lr === 0 || lr === 6 || lc === 0 || lc === 6) return 1;
            if (lr >= 2 && lr <= 4 && lc >= 2 && lc <= 4) return 1;
            return 0;
        };
        let rects = '';
        for (let r = 0; r < dim; r++) {
            for (let c = 0; c < dim; c++) {
                let dark = false;
                if (isFinder(r, c)) {
                    dark = finderBit(r, c) === 1;
                } else if (r === 6 || c === 6) {
                    dark = (r + c) % 2 === 0;
                } else {
                    hash ^= (r * 31 + c * 17);
                    hash = Math.imul(hash, 16777619);
                    dark = ((hash >>> 0) % 10) < 5;
                }
                if (dark) {
                    rects += `<rect x="${c + 2}" y="${r + 2}" width="1" height="1" fill="#292525"/>`;
                }
            }
        }
        return `<svg xmlns="http://www.w3.org/2000/svg" width="${sizePx}" height="${sizePx}" viewBox="0 0 ${dim + 4} ${dim + 4}" shape-rendering="crispEdges"><rect width="${dim + 4}" height="${dim + 4}" rx="2" fill="#FFFFFF"/>${rects}</svg>`;
    }

    function syncPaymentPanelsAndQris(totalAmount) {
        const seed = `QRIS-FLOWNOTE-${Math.round(Number(totalAmount || 0))}`;
        const fmt = formatRupiah(totalAmount || 0);
        const inlineSvgEl = document.getElementById('qrisInlineSvg');
        const inlineAmtEl = document.getElementById('qrisInlineAmount');
        const modalSvgEl = document.getElementById('qrisModalSvg');
        const modalAmtEl = document.getElementById('qrisModalAmount');
        if (inlineSvgEl) inlineSvgEl.innerHTML = buildQrisSvgHtml(seed, 92);
        if (inlineAmtEl) inlineAmtEl.textContent = fmt;
        if (modalSvgEl) modalSvgEl.innerHTML = buildQrisSvgHtml(seed, 196);
        if (modalAmtEl) modalAmtEl.textContent = fmt;
    }

    const VA_PREFIX_MAP = {
        BCA: '8808 • 0051 • 2026 • 01',
        Mandiri: '8901 • 0051 • 2026 • 02',
        BNI: '8810 • 0051 • 2026 • 03',
        BRI: '8881 • 0051 • 2026 • 04',
        Permata: '8985 • 0051 • 2026 • 05',
    };
    const bankProvSel = document.getElementById('bankProviderSelect');
    const bankVaPreviewEl = document.getElementById('bankVaPreview');
    if (bankProvSel && bankVaPreviewEl) {
        bankProvSel.addEventListener('change', () => {
            bankVaPreviewEl.textContent = VA_PREFIX_MAP[bankProvSel.value] || VA_PREFIX_MAP.BCA;
        });
    }

    function updateTotalsUI() {
        const cart = window.FLOWNOTE_ACTIVE_CART || { items: [], subtotalHarga: 0 };
        const sub = Number(cart.subtotalHarga || 0);
        const disc = Math.min(sub, Number(appliedDiscountAmount || 0));
        const total = Math.max(0, sub - disc);

        if (subtotalEl) subtotalEl.textContent = formatRupiah(sub);
        if (discountRow) discountRow.style.display = disc > 0 ? 'flex' : 'none';
        if (discountValEl) discountValEl.textContent = `-${formatRupiah(disc)}`;
        if (totalTagihanEl) totalTagihanEl.textContent = formatRupiah(total);
        syncPaymentPanelsAndQris(total);

        const btnUp = document.getElementById('btnUpgradeMembership');
        if (btnUp) {
            const hasPremium = (cart.items || []).some(it => it.idProduk === 'PRD005');
            btnUp.disabled = hasPremium;
            btnUp.textContent = hasPremium ? '✓ Sudah di Keranjang' : 'Tambah ke Keranjang';
        }
    }

    function renderCheckoutCart(cart) {
        const items = (cart && Array.isArray(cart.items)) ? cart.items : [];
        if (badgeFileCountEl) badgeFileCountEl.textContent = `${items.length} Berkas Digital`;
        if (orderItemsContainer) {
            if (items.length === 0) {
                orderItemsContainer.innerHTML = `<div style="padding: 1rem; border: 1px dashed var(--color-border); border-radius: 10px; text-align: center; color: var(--color-text-muted); font-size: 0.88rem;">Keranjang kosong. <a href="/store" style="color: var(--color-accent-primary); font-weight: 600;">Pilih produk di Digital Store</a>.</div>`;
            } else {
                orderItemsContainer.innerHTML = items.map(item => `
                    <div class="checkout-item-row">
                        <div class="checkout-item-icon">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
                        </div>
                        <div class="checkout-item-details">
                            <span class="checkout-item-tag">${escapeHtml((item.cartBadge || 'DIGITAL').toUpperCase())}</span>
                            <h4 class="checkout-item-name">${escapeHtml(item.namaProduk)}</h4>
                            <div class="checkout-item-pricing">
                                <span class="checkout-item-qty">Kuantitas: 1x</span>
                                <span class="checkout-item-price">${formatRupiah(item.harga)}</span>
                            </div>
                        </div>
                    </div>
                `).join('');
            }
        }
        updateTotalsUI();
    }

    updateTotalsUI();

    function getRemainingSeconds() {
        return Math.max(0, Math.ceil((sessionEndTime - Date.now()) / 1000));
    }

    function updateTimerUI(seconds) {
        if (seconds <= 0) {
            sessionExpired = true;
            if (timerBadge) timerBadge.classList.add('expired');
            if (timerText) timerText.textContent = '00:00 (KADALUARSA)';
        } else {
            sessionExpired = false;
            if (timerBadge) timerBadge.classList.remove('expired');
            const m = String(Math.floor(seconds / 60)).padStart(2, '0');
            const s = String(seconds % 60).padStart(2, '0');
            if (timerText) timerText.textContent = `${m}:${s}`;
        }
    }
    updateTimerUI(getRemainingSeconds());
    const timerInterval = setInterval(() => {
        const rem = getRemainingSeconds();
        updateTimerUI(rem);
        if (rem <= 0) clearInterval(timerInterval);
    }, 1000);

    if (timerBadge) {
        timerBadge.addEventListener('click', () => {
            if (!sessionExpired) {
                sessionEndTime = Date.now() - 1000;
                sessionStorage.setItem(SESSION_KEY, sessionEndTime);
                updateTimerUI(0);
                showStoreNotification('Sesi checkout disimulasikan KADALUARSA (00:00).', 'warning');
            } else {
                sessionEndTime = Date.now() + DURATION_SECONDS * 1000;
                sessionStorage.setItem(SESSION_KEY, sessionEndTime);
                updateTimerUI(DURATION_SECONDS);
                showStoreNotification('Sesi checkout di-reset 1 menit normal kembali.', 'info');
            }
        });
    }

    paymentMethods.forEach(card => {
        card.addEventListener('click', () => {
            const method = card.dataset.method;
            if (checkoutErrorBox) checkoutErrorBox.style.display = 'none';
            if (selectedPaymentMethod === method) {
                selectedPaymentMethod = null;
                card.classList.remove('selected');
                const r = card.querySelector('input[type="radio"]');
                if (r) r.checked = false;
                const d = card.querySelector('.payment-detail-panel');
                if (d) d.style.display = 'none';
            } else {
                paymentMethods.forEach(c => {
                    c.classList.remove('selected');
                    const r = c.querySelector('input[type="radio"]');
                    if (r) r.checked = false;
                    const d = c.querySelector('.payment-detail-panel');
                    if (d) d.style.display = 'none';
                });
                selectedPaymentMethod = method;
                card.classList.add('selected');
                const r = card.querySelector('input[type="radio"]');
                if (r) r.checked = true;
                const activePanel = card.querySelector('.payment-detail-panel');
                if (activePanel) activePanel.style.display = 'block';
            }
        });
    });

    if (voucherBtn && voucherInput) {
        voucherBtn.addEventListener('click', async () => {
            const trimmed = voucherInput.value.trim();
            if (voucherMsg) {
                voucherMsg.className = 'voucher-feedback-msg';
                voucherMsg.style.display = 'block';
            }

            // Jika kolom dikosongkan lalu klik Gunakan -> batalkan voucher aktif dengan sengaja
            if (!trimmed) {
                appliedVoucherCode = '';
                appliedDiscountAmount = 0;
                if (voucherMsg) {
                    voucherMsg.classList.add('msg-error');
                    voucherMsg.textContent = 'Masukkan kode voucher promo terlebih dahulu (voucher aktif dibatalkan).';
                }
                updateTotalsUI();
                return;
            }

            try {
                const res = await fetch('/api/store/voucher/validate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ kodeVoucher: trimmed })
                });
                const payload = await res.json();
                if (!res.ok || !payload.success) {
                    // Pertahankan voucher valid yang sebelumnya sudah aktif agar potongan tidak ikut ter-reset
                    const errBase = payload.message || 'Voucher tidak valid.';
                    if (voucherMsg) {
                        voucherMsg.classList.add('msg-error');
                        voucherMsg.textContent = appliedVoucherCode
                            ? `${errBase} Voucher aktif (${appliedVoucherCode}) tetap dipertahankan.`
                            : errBase;
                    }
                    updateTotalsUI();
                    return;
                }
                appliedVoucherCode = payload.data.kodeVoucher;
                appliedDiscountAmount = Number(payload.data.nominalDiskon || 0);
                if (voucherMsg) {
                    voucherMsg.classList.add('msg-success');
                    voucherMsg.textContent = payload.message;
                }
                updateTotalsUI();
            } catch (err) {
                if (voucherMsg) {
                    voucherMsg.classList.add('msg-error');
                    voucherMsg.textContent = 'Gagal memvalidasi voucher ke server.';
                }
            }
        });
    }

    const btnUpgrade = document.getElementById('btnUpgradeMembership');
    if (btnUpgrade) {
        btnUpgrade.addEventListener('click', async () => {
            try {
                const res = await fetch('/api/store/cart', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ idProduk: 'PRD005' })
                });
                const payload = await res.json();
                if (!res.ok || !payload.success) {
                    showStoreNotification(payload.message || 'Gagal menambah FlowNote Premium.', 'warning');
                    return;
                }
                window.FLOWNOTE_ACTIVE_CART = payload.data.cart;
                appliedVoucherCode = '';
                appliedDiscountAmount = 0;
                if (voucherInput) voucherInput.value = '';
                if (voucherMsg) voucherMsg.style.display = 'none';
                renderCheckoutCart(payload.data.cart);
                showStoreNotification('FlowNote Premium (PRD005) ditambahkan ke ringkasan checkout!', 'info');
            } catch (err) {
                showStoreNotification('Gagal menambahkan membership.', 'error');
            }
        });
    }

    function showCheckoutError(msg) {
        if (checkoutErrorBox) {
            checkoutErrorBox.textContent = msg;
            checkoutErrorBox.style.display = 'block';
        }
        showStoreNotification(msg, 'error');
    }

    function validateAndCollectPaymentDetails() {
        if (selectedPaymentMethod === 'qris') {
            return { ok: true, details: { channel: 'QRIS', nmid: 'ID102026000512' } };
        }
        if (selectedPaymentMethod === 'bank') {
            const provider = (document.getElementById('bankProviderSelect')?.value || '').trim();
            const acctEl = document.getElementById('bankAccountNumber');
            const nameEl = document.getElementById('bankAccountName');
            const digits = (acctEl ? acctEl.value : '').replace(/\D/g, '');
            const ownerName = (nameEl ? nameEl.value : '').trim();
            if (!provider) {
                return { ok: false, msg: 'Pilih bank Virtual Account terlebih dahulu.', focusEl: document.getElementById('bankProviderSelect') };
            }
            if (digits.length < 6) {
                return { ok: false, msg: 'Masukkan nomor rekening pengirim minimal 6 digit angka.', focusEl: acctEl };
            }
            if (ownerName.length < 2) {
                return { ok: false, msg: 'Masukkan nama pemilik rekening pengirim.', focusEl: nameEl };
            }
            return { ok: true, details: { provider, accountNumber: digits, accountName: ownerName } };
        }
        if (selectedPaymentMethod === 'ewallet') {
            const provider = (document.getElementById('ewalletProviderSelect')?.value || '').trim();
            const phoneEl = document.getElementById('ewalletPhoneInput');
            const nameEl = document.getElementById('ewalletAccountName');
            const phoneDigits = (phoneEl ? phoneEl.value : '').replace(/\D/g, '');
            const ownerName = (nameEl ? nameEl.value : '').trim();
            if (!provider) {
                return { ok: false, msg: 'Pilih penyedia E-Wallet terlebih dahulu.', focusEl: document.getElementById('ewalletProviderSelect') };
            }
            if (phoneDigits.length < 9 || phoneDigits.length > 15) {
                return { ok: false, msg: 'Masukkan nomor HP E-Wallet yang valid (9–15 digit angka).', focusEl: phoneEl };
            }
            return { ok: true, details: { provider, phoneNumber: phoneDigits, accountName: ownerName } };
        }
        return { ok: false, msg: 'Metode pembayaran tidak valid.' };
    }

    async function executeCheckoutRequest(paymentDetails) {
        if (isSubmittingCheckout) return;
        isSubmittingCheckout = true;
        if (btnPayNow) btnPayNow.disabled = true;
        const origText = btnPayNow ? btnPayNow.innerHTML : '';
        if (btnPayNow) btnPayNow.textContent = 'Memproses Transaksi...';

        try {
            const res = await fetch('/api/store/checkout', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    metodePembayaran: selectedPaymentMethod,
                    kodeVoucher: appliedVoucherCode,
                    paymentDetails: paymentDetails || {}
                })
            });
            const payload = await res.json();
            if (!res.ok || !payload.success || !payload.data || !payload.data.receipt) {
                showCheckoutError(payload.message || 'Checkout gagal diproses.');
                return;
            }

            const rec = payload.data.receipt;
            lastReceiptId = rec.idTransaksi;
            sessionStorage.removeItem(SESSION_KEY);
            window.FLOWNOTE_ACTIVE_CART = { items: [], totalItem: 0, subtotalHarga: 0 };

            const idEl = document.getElementById('receiptInvoiceId');
            const paidEl = document.getElementById('receiptTotalPaid');
            const methodEl = document.getElementById('receiptPaymentMethod');
            const pdfBtn = document.getElementById('modalDownloadPdfBtn');
            const goBtn = document.getElementById('modalGoReceiptBtn');

            if (idEl) idEl.textContent = rec.idTransaksi;
            if (paidEl) paidEl.textContent = rec.totalFormatted;
            if (methodEl) methodEl.textContent = rec.metodePembayaran;
            if (pdfBtn) pdfBtn.onclick = () => handleDownloadInvoicePDF(rec.idTransaksi);
            if (goBtn) goBtn.onclick = () => { window.location.href = `/store/receipt/${encodeURIComponent(rec.idTransaksi)}`; };

            const modal = document.getElementById('successPaymentModal');
            if (modal) {
                modal.classList.add('show');
            } else {
                window.location.href = `/store/receipt/${encodeURIComponent(rec.idTransaksi)}`;
            }
        } catch (err) {
            showCheckoutError('Koneksi ke server terputus saat memproses pembayaran.');
        } finally {
            isSubmittingCheckout = false;
            if (btnPayNow) {
                btnPayNow.disabled = false;
                btnPayNow.innerHTML = origText;
            }
        }
    }

    const qrisModalEl = document.getElementById('qrisScanModal');
    const btnCancelQris = document.getElementById('btnCancelQrisScan');
    const btnConfirmQris = document.getElementById('btnConfirmQrisPaid');
    if (btnCancelQris && qrisModalEl) {
        btnCancelQris.addEventListener('click', () => qrisModalEl.classList.remove('show'));
    }
    if (qrisModalEl) {
        qrisModalEl.addEventListener('click', (e) => {
            if (e.target === qrisModalEl) qrisModalEl.classList.remove('show');
        });
    }
    if (btnConfirmQris && qrisModalEl) {
        btnConfirmQris.addEventListener('click', async () => {
            qrisModalEl.classList.remove('show');
            await executeCheckoutRequest({ channel: 'QRIS', nmid: 'ID102026000512' });
        });
    }

    if (btnPayNow) {
        btnPayNow.addEventListener('click', async () => {
            if (isSubmittingCheckout) return;
            if (checkoutErrorBox) checkoutErrorBox.style.display = 'none';

            if (!selectedPaymentMethod) {
                showCheckoutError('Silakan pilih metode pembayaran terlebih dahulu sebelum melanjutkan.');
                return;
            }
            const cart = window.FLOWNOTE_ACTIVE_CART || { items: [] };
            if (!cart.items || cart.items.length === 0) {
                showCheckoutError('Transaksi tidak dapat diproses karena keranjang belanja kosong.');
                return;
            }
            if (sessionExpired || getRemainingSeconds() <= 0) {
                showCheckoutError('Pembayaran Gagal: Sesi transaksi telah kadaluarsa. Klik badge timer untuk mereset sesi.');
                return;
            }

            const collected = validateAndCollectPaymentDetails();
            if (!collected.ok) {
                showCheckoutError(collected.msg);
                if (collected.focusEl) collected.focusEl.focus();
                return;
            }

            if (selectedPaymentMethod === 'qris' && qrisModalEl) {
                updateTotalsUI();
                qrisModalEl.classList.add('show');
                return;
            }

            await executeCheckoutRequest(collected.details);
        });
    }

    window.closeSuccessPaymentModal = function () {
        if (lastReceiptId) {
            window.location.href = `/store/receipt/${encodeURIComponent(lastReceiptId)}`;
        } else {
            window.location.href = '/store/receipt';
        }
    };
}

/* ==============================================================================
   4. HELPER E-RECEIPT PDF, EMAIL RESEND & TOAST NOTIFICATION
   ============================================================================== */

window.handleDownloadInvoicePDF = function (trxId) {
    const resolvedId = trxId || (document.getElementById('receiptMetaTrxId')?.textContent?.trim() || '');
    if (!resolvedId) {
        showStoreNotification('ID Transaksi tidak ditemukan.', 'error');
        return;
    }
    window.location.href = `/store/receipt/${encodeURIComponent(resolvedId)}/pdf`;
};

window.handleResendEmail = async function (trxId) {
    const resolvedId = trxId || (document.getElementById('receiptMetaTrxId')?.textContent?.trim() || '');
    if (!resolvedId) return;
    try {
        const res = await fetch(`/api/store/receipt/${encodeURIComponent(resolvedId)}/resend-email`, { method: 'POST' });
        const payload = await res.json();
        showStoreNotification(payload.message || 'Status pengiriman E-Receipt diperiksa.', payload.success ? 'success' : 'warning');
    } catch (err) {
        showStoreNotification('Gagal memproses pengiriman ulang email.', 'error');
    }
};

window.showStoreNotification = function (message, type = 'info') {
    const existing = document.getElementById('storeFloatingToast');
    if (existing) existing.remove();

    const bgColors = {
        success: '#1B5E20',
        error: '#9E3B4D',
        warning: '#B45309',
        info: '#2D2726'
    };
    const toast = document.createElement('div');
    toast.id = 'storeFloatingToast';
    toast.style.cssText = `
        position: fixed; bottom: 24px; right: 24px; z-index: 99999;
        background: ${bgColors[type] || bgColors.info}; color: #fff;
        padding: 0.85rem 1.25rem; border-radius: 10px;
        font-size: 0.9rem; font-weight: 600; box-shadow: 0 8px 24px rgba(0,0,0,0.2);
        max-width: 420px; line-height: 1.4;
    `;
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => { if (toast.parentNode) toast.remove(); }, 3500);
};

function bootStoreModule() {
    if (document.getElementById('productCatalogGrid')) initCatalogPage();
    if (document.getElementById('cartTableBody')) initCartPage();
    if (document.getElementById('btnPayNow')) initCheckoutPage();
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootStoreModule);
} else {
    bootStoreModule();
}
