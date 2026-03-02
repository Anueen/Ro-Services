document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('spare-parts-grid');
    const filterButtons = document.querySelectorAll('.filter-btn');

    // Path to your JSON file (Relative to the HTML file location)
    const DATA_URL = '/data/spare-parts.json';

    // Path prefix for images (Relative to the HTML file location)
    const IMG_PATH = '/data/images/';

    let allProducts = [];

    // 1. Fetch Data
    fetch(DATA_URL)
        .then(response => response.json())
        .then(data => {
            allProducts = data;
            renderProducts(allProducts); // Show all initially
        })
        .catch(error => console.error('Error loading spare parts:', error));

    // 2. Render Function
    function renderProducts(products) {
        grid.innerHTML = ''; // Clear existing content

        if (products.length === 0) {
            grid.innerHTML = '<p class="col-span-full text-center text-gray-500 py-10">No parts found in this category.</p>';
            return;
        }

        products.forEach(product => {
            // Check if image exists, otherwise use a placeholder or one of your existing images
            const imageSrc = product.image ? `${IMG_PATH}${product.image}` : `${IMG_PATH}brand_292.png`;

            const card = document.createElement('div');
            card.className = 'bg-white rounded-xl shadow-sm hover:shadow-lg transition-shadow duration-300 overflow-hidden border border-gray-100 group flex flex-col';

            card.innerHTML = `
                <div class="relative h-48 bg-gray-50 p-4 flex items-center justify-center overflow-hidden">
                    <img src="${imageSrc}" class="max-h-full max-w-full object-contain transform group-hover:scale-110 transition-transform duration-500" alt="${product.name}">
                    ${product.badge ? `<span class="absolute top-2 left-2 bg-blue-600 text-white text-[10px] font-bold px-2 py-1 rounded uppercase tracking-wider">${product.badge}</span>` : ''}
                </div>
                <div class="p-4 flex flex-col flex-grow">
                    <p class="text-xs text-gray-400 mb-1 uppercase tracking-wide font-semibold">${product.category}</p>
                    <h3 class="font-bold text-gray-800 text-sm mb-2 leading-snug hover:text-blue-600 transition-colors">${product.name}</h3>
                    <p class="text-xs text-gray-500 mb-4 line-clamp-2">${product.description}</p>
                    
                    <div class="mt-auto flex items-center justify-between pt-3 border-t border-gray-100">
                        <div class="flex flex-col">
                            <span class="text-lg font-bold text-blue-600">₹${product.price}</span>
                            <span class="text-xs text-gray-400 line-through">₹${product.old_price}</span>
                        </div>
                        <a href="https://wa.me/9311587744?text=I want to buy ${product.name}" target="_blank" class="p-2 bg-green-50 text-green-600 rounded-full hover:bg-green-600 hover:text-white transition-colors" title="Buy on WhatsApp">
                            <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 24 24"><path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946.003-6.556 5.338-11.891 11.893-11.891 3.181.001 6.167 1.24 8.413 3.488 2.245 2.248 3.481 5.236 3.48 8.414-.003 6.557-5.338 11.892-11.893 11.892-1.99-.001-3.951-.5-5.688-1.448l-6.305 1.654zm6.597-3.807c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881-9.892-5.452 0-9.887 4.434-9.889 9.884-.001 2.225.651 3.891 1.746 5.634l-.999 3.648 3.742-.981zm11.387-5.464c-.074-.124-.686-1.018-1.412-2.006-.705-.96-1.727-1.44-2.791-1.313-.406.048-1.289.243-1.636.34-.336.094-.653.257-1.011.516-.543.392-1.523 1.347-1.523 2.768 0 1.42 1.053 2.73 1.205 2.924.152.193 2.053 3.125 4.965 4.364 2.91 1.24 3.529.988 4.19.866.662-.123 2.126-.867 2.428-1.705.302-.838.302-1.565.212-1.706z"/></svg>
                        </a>
                    </div>
                </div>
            `;
            grid.appendChild(card);
        });
    }

    // 3. Filter Logic
    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            // Remove active class from all
            filterButtons.forEach(b => {
                b.classList.remove('bg-blue-600', 'text-white');
                b.classList.add('bg-gray-100', 'text-gray-600');
            });
            // Add active class to clicked
            btn.classList.remove('bg-gray-100', 'text-gray-600');
            btn.classList.add('bg-blue-600', 'text-white');

            const category = btn.getAttribute('data-category');

            if (category === 'all') {
                renderProducts(allProducts);
            } else {
                const filtered = allProducts.filter(p => p.category === category);
                renderProducts(filtered);
            }
        });
    });
});