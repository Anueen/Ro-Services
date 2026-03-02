document.addEventListener('DOMContentLoaded', () => {
    const productGrid = document.getElementById('product-grid');
    const searchInput = document.getElementById('search-input');
    const sortSelect = document.getElementById('sort-select');
    const brandSelect = document.getElementById('brand-select');
    const productCountLabel = document.getElementById('product-count');

    // Paths
    const DATA_URL = '/data/products.json';
    const IMG_PATH = '/assets/images/';

    let products = [];

    // 1. Fetch Data
    fetch(DATA_URL)
        .then(res => res.json())
        .then(data => {
            products = data;
            renderProducts(products);
            updateCount(products.length);
        })
        .catch(err => console.error("Error loading products:", err));

    // 2. Render Function
    function renderProducts(data) {
        productGrid.innerHTML = '';

        if (data.length === 0) {
            productGrid.innerHTML = `<div class="col-span-full text-center py-10 text-gray-500">No products found matching your criteria.</div>`;
            return;
        }

        data.forEach(item => {
            // --- CRITICAL STEP: Create the Link ---
            // This creates a link like: detail.html?id=1471
            const detailLink = `detail.html?id=${item.id}`;

            // Calculate Discount
            let discountHtml = '';
            if (item.old_price && item.old_price > item.price) {
                const saveAmount = item.old_price - item.price;
                discountHtml = `
                    <span class="md:text-sm text-[12px] text-gray-400 line-through">₹${item.old_price}</span>
                    <span class="md:text-xs text-[10px] font-semibold text-green-600 bg-green-50 px-2 py-1 rounded-full">Save ₹${saveAmount}</span>
                `;
            }

            const imgUrl = item.image ? `${IMG_PATH}${item.image}` : `${IMG_PATH}brand_292.png`;

            const card = document.createElement('div');
            card.className = "bg-white rounded-2xl shadow-sm hover:shadow-xl transition-all duration-300 overflow-hidden group transform hover:-translate-y-2 relative";

            card.innerHTML = `
                <!-- Hover Actions -->
                <div class="absolute top-4 right-4 flex flex-col gap-2 opacity-0 group-hover:opacity-100 transition-all duration-300 transform translate-x-2 group-hover:translate-x-0 z-10">
                    <button class="p-2 bg-white rounded-full shadow-md hover:bg-red-50 hover:text-red-500 transition-colors" title="Add to Wishlist">
                        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="w-4 h-4"><path d="M2 9.5a5.5 5.5 0 0 1 9.591-3.676.56.56 0 0 0 .818 0A5.49 5.49 0 0 1 22 9.5c0 2.29-1.5 4-3 5.5l-5.492 5.313a2 2 0 0 1-3 .019L5 15c-1.5-1.5-3-3.2-3-5.5"></path></svg>
                    </button>
                    <!-- Quick View Link -->
                    <a href="${detailLink}" class="p-2 bg-white rounded-full shadow-md hover:bg-blue-50 hover:text-blue-500 transition-colors" title="Quick View">
                        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="w-4 h-4"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"></path><circle cx="12" cy="12" r="3"></circle></svg>
                    </a>
                </div>

                <!-- CLICKABLE IMAGE -->
                <div class="relative overflow-hidden h-48 p-4 flex items-center justify-center bg-white">
                    <a href="${detailLink}" class="w-full h-full flex items-center justify-center">
                        <img alt="${item.name}" class="object-contain max-h-full group-hover:scale-110 transition-transform duration-500" src="${imgUrl}">
                    </a>
                    <div class="absolute inset-0 bg-gradient-to-t from-black/5 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none"></div>
                </div>

                <!-- Content -->
                <div class="md:p-5 p-3 flex-1">
                    <div class="flex items-center justify-between md:mb-3 mb-1.5">
                        <span class="text-xs font-medium text-blue-600 bg-blue-50 px-2 py-1 rounded-full">${item.brand}</span>
                    </div>
                    
                    <!-- CLICKABLE TITLE -->
                    <h3 class="font-semibold md:text-sm text-[13px] text-gray-900 md:mb-3 mb-1.5 md:line-clamp-2 line-clamp-1 leading-snug hover:text-blue-600 cursor-pointer">
                        <a href="${detailLink}">${item.name}</a>
                    </h3>
                    
                    <div class="flex flex-wrap items-center gap-2 mb-4">
                        <span class="md:text-lg text-sm font-bold text-gray-900">₹${item.price}</span>
                        ${discountHtml}
                    </div>

                    <!-- Badge -->
                    <div class="absolute top-4 left-2 pointer-events-none">
                         ${item.badge ? `<div class="bg-green-100 border border-green-200 rounded-md px-2 py-0.5 text-[10px] font-bold text-green-700 uppercase tracking-wide shadow-sm">${item.badge}</div>` : ''}
                    </div>

                    <!-- Shipping Info -->
                    <div class="flex items-center gap-2 mb-4 text-xs text-gray-500">
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-green-600"><path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z"></path><path d="M12 22V12"></path><polyline points="3.29 7 12 12 20.71 7"></polyline><path d="m7.5 4.27 9 5.15"></path></svg>
                        <span>Ships in 1-2 days</span>
                    </div>

                    <!-- Buttons -->
                    <div class="flex gap-2">
                        <button class="flex-1 py-2.5 px-4 rounded-xl font-medium text-sm flex items-center justify-center gap-2 transition-all duration-200 bg-gradient-to-r from-blue-600 to-blue-700 text-white hover:from-blue-700 hover:to-blue-800 hover:shadow-lg transform hover:-translate-y-0.5">
                            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="21" r="1"></circle><circle cx="19" cy="21" r="1"></circle><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"></path></svg>
                            Add
                        </button>
                        
                        <!-- CLICKABLE VIEW BUTTON -->
                        <a href="${detailLink}" class="md:block hidden px-4 py-2.5 border-2 border-blue-600 text-blue-600 rounded-xl font-medium text-sm hover:bg-blue-600 hover:text-white transition-all duration-200">
                            View
                        </a>
                    </div>
                </div>
            `;
            productGrid.appendChild(card);
        });
    }

    // 3. Search & Sort Logic
    function filterAndRender() {
        const searchTerm = searchInput.value.toLowerCase();
        const brandTerm = brandSelect.value;
        const sortValue = sortSelect.value;

        let filtered = products.filter(p => {
            const matchesSearch = p.name.toLowerCase().includes(searchTerm);
            const matchesBrand = brandTerm === 'all' || p.brand === brandTerm;
            return matchesSearch && matchesBrand;
        });

        if (sortValue === 'price-low') {
            filtered.sort((a, b) => a.price - b.price);
        } else if (sortValue === 'price-high') {
            filtered.sort((a, b) => b.price - a.price);
        }

        renderProducts(filtered);
        updateCount(filtered.length);
    }

    function updateCount(count) {
        if (productCountLabel) productCountLabel.textContent = `${count} products`;
    }

    // Event Listeners
    searchInput.addEventListener('input', filterAndRender);
    sortSelect.addEventListener('change', filterAndRender);
    brandSelect.addEventListener('change', filterAndRender);
});