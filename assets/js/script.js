// script.js

document.addEventListener('DOMContentLoaded', function () {

    // 1. NAVBAR SCROLL
    const navbar = document.getElementById('navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) navbar.classList.add('scrolled');
        else navbar.classList.remove('scrolled');
    });

    // 2. FADE ANIMATIONS
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.2 });

    document.querySelectorAll('.fade-in-left, .fade-in-right').forEach(el => observer.observe(el));

    // 3. POPULAR BRANDS SLIDER
    const track = document.getElementById('brand-track');
    const prevBtn = document.getElementById('brand-prev');
    const nextBtn = document.getElementById('brand-next');
    const pauseBtn = document.getElementById('auto-scroll-toggle');
    const pauseIcon = document.getElementById('pause-icon');
    const playIcon = document.getElementById('play-icon');
    const toggleText = document.getElementById('toggle-text');

    if (track && prevBtn && nextBtn) {
        let currentIndex = 0;
        let isPlaying = true;

        function getItemsPerView() {
            if (window.innerWidth >= 1024) return 6;
            if (window.innerWidth >= 768) return 4;
            if (window.innerWidth >= 640) return 3;
            return 2;
        }

        function updateSlider() {
            const itemsPerView = getItemsPerView();
            const totalItems = track.children.length;
            const maxIndex = totalItems - itemsPerView;

            if (currentIndex > maxIndex) currentIndex = 0;
            if (currentIndex < 0) currentIndex = maxIndex;

            const percentage = (currentIndex * (100 / itemsPerView));
            track.style.transform = `translateX(-${percentage}%)`;
        }

        function nextSlide() {
            currentIndex++;
            updateSlider();
        }


        window.addEventListener('resize', updateSlider);

    }
    const spareSection = document.getElementById('spare-parts-section');

    if (spareSection) {
        // Set initial state for animation
        spareSection.style.transform = "translateY(20px)";

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    // Add class to reveal section
                    entry.target.classList.add('fade-in-visible');
                    // Stop observing once visible
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.2 }); // Trigger when 20% visible

        observer.observe(spareSection);
    }
    fetch('/data/products.json')
        .then(response => {
            if (!response.ok) {
                throw new Error("HTTP error " + response.status);
            }
            return response.json();
        })
        .then(data => {
            // 1. Shuffle
            const shuffled = data.sort(() => 0.5 - Math.random());
            // 2. Slice first 6
            const selectedProducts = shuffled.slice(0, 6);
            // 3. Render
            renderProducts(selectedProducts);
        })
        .catch(error => {
            console.error('Error fetching data.json:', error);
        });

    function renderProducts(products) {
        const grid = document.getElementById('product-grid');
        grid.innerHTML = '';

        products.forEach(product => {

            // --- NEW: Generate the Detail Link ---
            const detailUrl = `/Product/detail.html?id=${product.id}`;

            // Safely extract specs
            const specs = product.specifications || {};
            const storageVal = specs['Storage'] || specs['Storage Tank'] || specs['Capacity'] || 'Standard';
            const capacityVal = specs['Purification Capacity'] || specs['Heating Capacity'] || product.badge || 'High Perf.';

            // Format Price
            const price = product.price
                ? `₹ ${product.price.toLocaleString('en-IN')}`
                : 'Contact for Price';

            const card = document.createElement('div');
            card.className = "bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 overflow-hidden border border-gray-100 flex flex-col group hover:-translate-y-2";

            card.innerHTML = `
            <div class="relative h-64 overflow-hidden bg-gray-100 p-4 flex items-center justify-center">
                <img src="/assets/images/${product.image}" 
                     alt="${product.name}" 
                     class="h-full w-auto object-contain transition-transform duration-500 group-hover:scale-110"
                     onerror="this.src='https://placehold.co/300x300?text=No+Image'">
                
                <div class="absolute top-3 right-3 bg-white/90 backdrop-blur-sm px-3 py-1 rounded-full text-sm font-bold text-gray-800 shadow-sm border border-gray-200">
                    ${price}
                </div>
            </div>

            <div class="p-6 flex flex-col flex-grow">
                <div class="flex flex-wrap gap-2 mb-3">
                     <span class="bg-green-50 text-green-600 text-xs px-2 py-1 rounded-md font-medium border border-green-100 flex items-center gap-1">
                        ${capacityVal}
                     </span>
                     <span class="bg-blue-50 text-blue-600 text-xs px-2 py-1 rounded-md font-medium border border-blue-100 flex items-center gap-1">
                        ${storageVal}
                     </span>
                </div>

                <h3 class="text-lg font-bold text-gray-800 mb-2 group-hover:text-blue-600 transition-colors">
                    <a href="${detailUrl}">${product.name}</a>
                </h3>
                
                <p class="text-gray-500 text-sm mb-6 line-clamp-2 flex-grow border-l-2 border-blue-100 pl-3">
                    ${product.description}
                </p>

                <div class="mt-auto">
                    <!-- LINK UPDATED HERE -->
                    <a href="${detailUrl}" class="w-full py-3 rounded-xl bg-gray-50 text-gray-700 font-semibold text-center border border-gray-200 hover:bg-blue-600 hover:text-white hover:border-blue-600 transition-all duration-300 flex items-center justify-center gap-2">
                        View Details
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
                    </a>
                </div>
            </div>
        `;

            grid.appendChild(card);
        });
    }
});
