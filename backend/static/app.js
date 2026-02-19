const API_URL = ""; // Relative path
let currentPage = 1;
let userId = localStorage.getItem("user_id");

if (!userId) {
    userId = "user_" + Math.random().toString(36).substr(2, 9);
    localStorage.setItem("user_id", userId);
}

// ===== Cart Helpers =====
function getCart() {
    return JSON.parse(localStorage.getItem("cart") || "[]");
}

function saveCart(cart) {
    localStorage.setItem("cart", JSON.stringify(cart));
}

function updateCartBadge() {
    const cart = getCart();
    const totalItems = cart.reduce((sum, item) => sum + item.qty, 0);
    document.querySelectorAll(".cart-btn").forEach(btn => {
        btn.innerText = `Cart (${totalItems})`;
    });
}

// Convert price to currency format
const formatPrice = (price) => {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0
    }).format(price);
};

// Create Product Card HTML
const createProductCard = (product) => {
    const div = document.createElement("div");
    div.className = "product-card";

    // Mock Star Rating
    const rating = (Math.random() * 1.5 + 3.5).toFixed(1); // 3.5 to 5.0
    const reviewCount = Math.floor(Math.random() * 5000 + 100);

    // Check if liked
    const isLiked = localStorage.getItem(`liked_${product.product_id}`);
    const liked = isLiked ? 'liked' : '';
    const heartIcon = isLiked ? 'heart' : 'heart-outline';

    // Price HTML
    let priceHtml = `<div class="card-price">${formatPrice(product.price_inr)}</div>`;
    if (product.is_deal) {
        priceHtml = `
            <div class="card-price">
                <span style="display: flex; align-items: baseline; gap: 5px;">
                    <span style="color: #B12704; font-size: 1.4rem;">${formatPrice(product.price_inr)}</span>
                    <span style="text-decoration: line-through; color: var(--text-secondary); font-size: 0.9em;">${formatPrice(product.original_price)}</span>
                </span>
            </div>
        `;
    }

    div.innerHTML = `
        <button class="like-btn ${liked}" onclick="toggleLike(event, ${product.product_id})">
            <ion-icon name="${heartIcon}"></ion-icon>
        </button>
        ${product.is_deal ? '<div style="position:absolute; top:10px; left:10px; background:var(--price-color); color:white; padding:4px 8px; border-radius:4px; font-size:0.8rem; font-weight:700; z-index:5;">FLASH SALE</div>' : ''}
        <img src="${product.image}" alt="${product.title}" class="card-image" loading="lazy">
        <div class="card-content">
            <h3 class="card-title" title="${product.title}">${product.title}</h3>
            
            <!-- Rating -->
            <div style="display: flex; align-items: center; margin-bottom: 5px; font-size: 0.9rem;">
                <span style="color: #f59e0b; margin-right: 5px;">★★★★☆</span>
                <span style="color: var(--text-secondary);">${reviewCount} reviews</span>
            </div>

            ${priceHtml}
            
            <div style="font-size: 0.8rem; color: var(--text-secondary); margin-top: 4px;">
                Free Delivery by <span style="font-weight: bold; color: var(--text-primary);">LuxeKart</span>
            </div>
        </div>
        <button class="add-to-cart" onclick="addToCart(event, ${product.product_id})">
            <ion-icon name="cart-outline"></ion-icon>
        </button>
    `;
    div.addEventListener("click", (e) => {
        // Only open modal if not clicking buttons
        if (!e.target.closest('button')) {
            logEvent(product.product_id, "view");
            openModal(product);
        }
    });
    return div;
};

// Toggle Like
window.toggleLike = (e, pid) => {
    e.stopPropagation(); // Prevent modal open
    const btn = e.currentTarget;
    const icon = btn.querySelector("ion-icon");

    if (btn.classList.contains("liked")) {
        btn.classList.remove("liked");
        icon.setAttribute("name", "heart-outline");
        localStorage.removeItem(`liked_${pid}`);
    } else {
        btn.classList.add("liked");
        icon.setAttribute("name", "heart");
        localStorage.setItem(`liked_${pid}`, "true");
        // Optional: Animate
    }
};

window.addToCart = (e, pid) => {
    e.stopPropagation(); // Prevent modal open
    logEvent(pid, "cart");

    // Save to localStorage cart
    const cart = getCart();
    const existing = cart.find(item => item.product_id === pid);
    if (existing) {
        existing.qty += 1;
    } else {
        cart.push({ product_id: pid, qty: 1 });
    }
    saveCart(cart);

    // Animate Cart Icon in Navbar
    const cartBtn = document.querySelector(".cart-btn");
    if (cartBtn) {
        cartBtn.classList.add("bump");
        setTimeout(() => cartBtn.classList.remove("bump"), 300);
    }

    updateCartBadge();

    // Show a brief toast notification
    showToast("Added to cart!");
};

// Toast notification
function showToast(message) {
    let toast = document.getElementById("toast-notification");
    if (!toast) {
        toast = document.createElement("div");
        toast.id = "toast-notification";
        toast.style.cssText = `
            position: fixed; bottom: 30px; left: 50%; transform: translateX(-50%) translateY(80px);
            background: linear-gradient(135deg, #0f766e 0%, #0e7490 100%); color: white;
            padding: 14px 28px; border-radius: 12px; font-size: 1rem; font-weight: 600;
            z-index: 10000; box-shadow: 0 8px 30px rgba(0,0,0,0.25);
            transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.4s;
            opacity: 0; pointer-events: none;
        `;
        document.body.appendChild(toast);
    }
    toast.innerText = message;
    toast.style.opacity = "1";
    toast.style.transform = "translateX(-50%) translateY(0)";
    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transform = "translateX(-50%) translateY(80px)";
    }, 2000);
}

// Open Modal
function openModal(product) {
    const modal = document.getElementById("product-modal");
    document.getElementById("modal-image").src = product.image;
    document.getElementById("modal-title").innerText = product.title;
    document.getElementById("modal-category").innerText = product.brand;
    document.getElementById("modal-price").innerText = formatPrice(product.price_inr);

    // Set Add to Cart button behavior
    const btn = document.getElementById("modal-add-to-cart");
    btn.onclick = (e) => {
        addToCart(e, product.product_id);
    };

    modal.classList.remove("hidden");
}

// Close Modal logic (moved to DOMContentLoaded to avoid null errors on pages without modal)
window.onclick = (event) => {
    const modal = document.getElementById("product-modal");
    if (modal && event.target == modal) {
        modal.classList.add("hidden");
    }
};

// Search Logic
// Filter by Category (Simulated Search)
function filterCategory(category) {
    const searchInput = document.querySelector(".search-bar input");
    searchInput.value = category; // Visual feedback

    // Scroll to products
    document.getElementById("product-container").scrollIntoView({ behavior: 'smooth' });

    // Reset and load
    document.getElementById("product-container").innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 2rem;">Loading ' + (category || 'all products') + '...</div>';
    page = 1;
    loadProducts(true, category);
}

// Search Logic
const searchInput = document.querySelector(".search-bar input");
const searchBtn = document.querySelector(".search-bar ion-icon"); // Assuming there's an icon, if not adding click listener to input enter is fine.

// Function to perform search
const performSearch = () => {
    const query = searchInput.value.trim();
    if (query) {
        // Save to local storage for history section
        localStorage.setItem("last_search", query);

        // Scroll to products
        document.getElementById("product-container").scrollIntoView({ behavior: 'smooth' });

        // Reset grid and load results
        document.getElementById("product-container").innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 2rem;">Searching for "' + query + '"...</div>';
        page = 1; // Reset page
        loadProducts(true, query); // Pass query to loadProducts

        // Update "Because you searched" section dynamically
        // loadSearchHistory(); // Removed as per request
    }
};

searchInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
        performSearch();
    }
});

function clearSearchHistory() {
    localStorage.removeItem("last_search");
    document.getElementById("search-history").classList.add("hidden");
}

// Load Search History Slot (Only Search)
async function loadSearchHistory() {
    const term = localStorage.getItem("last_search");
    if (term && term.trim() !== "") {
        const section = document.getElementById("search-history");
        const title = section.querySelector("h2");
        const container = document.getElementById("search-history-container");

        title.innerText = `Because you searched "${term}"`;
        section.classList.remove("hidden");
        section.style.display = "block"; // Ensure visibility

        try {
            const res = await fetch(`${API_URL}/products?limit=5&q=${encodeURIComponent(term)}`);
            const data = await res.json();

            container.innerHTML = "";
            if (data.products.length > 0) {
                data.products.forEach(p => {
                    container.appendChild(createProductCard(p));
                });
            } else {
                section.style.display = "none"; // Hide if no results for history
            }
        } catch (e) { console.error(e); }
    } else {
        // Hide if no term
        document.getElementById("search-history").style.display = "none";
    }
}

// Fetch Comprehensive Recommendations (Activity + Search Mix)
async function loadRecommendations() {
    try {
        // Get history from local storage
        const historyJSON = localStorage.getItem("viewed_products");
        const history = historyJSON ? JSON.parse(historyJSON) : [];
        const searchQuery = localStorage.getItem("last_search");

        const requestBody = { history: history };
        if (searchQuery && searchQuery.trim() !== "") {
            requestBody.search_query = searchQuery;
        }

        const res = await fetch(`${API_URL}/recommend/${userId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(requestBody)
        });
        const recs = await res.json();

        if (recs && recs.length > 0) {
            const container = document.getElementById("activity-container"); // Reuse or create new
            const section = document.getElementById("activity-recommendations");

            container.innerHTML = ""; // Clear
            recs.forEach(p => {
                container.appendChild(createProductCard(p));
            });
            section.classList.remove("hidden");
        }
    } catch (err) {
        console.error("Error fetching recs:", err);
    }
}

// Load Hot Deals (Mocking discounts)
async function loadDeals() {
    const container = document.getElementById("deals-container");
    if (!container) return;

    try {
        // Fetch more products for a fuller scrollable carousel
        const res = await fetch(`${API_URL}/products?limit=15&page=4`);
        const data = await res.json();

        container.innerHTML = "";
        data.products.forEach((p, index) => {
            // Mock a discount (10-35% off)
            const discountPercent = Math.floor(Math.random() * 25 + 10);
            const originalPrice = Math.floor(p.price_inr / (1 - discountPercent / 100));
            const discountP = {
                ...p,
                original_price: originalPrice,
                is_deal: true
            };
            const card = createProductCard(discountP);
            card.style.opacity = '0';
            card.style.animation = `fadeSlideUp 0.4s ease ${index * 0.05}s forwards`;
            container.appendChild(card);
        });
    } catch (e) { console.error(e); }
}

// Scroll the deals slider left or right
function scrollSlider(direction) {
    const slider = document.getElementById("deals-container");
    if (!slider) return;
    const scrollAmount = 280 * 3; // Scroll by ~3 cards
    slider.scrollBy({ left: direction * scrollAmount, behavior: 'smooth' });
}

// Navbar and Scroll Logic
function setupNavigation() {
    // Shop Now logic — only on pages with .cta-btn inside hero
    const ctaBtn = document.querySelector(".hero .cta-btn");
    if (ctaBtn) {
        ctaBtn.addEventListener("click", () => {
            const pc = document.getElementById("product-container");
            if (pc) pc.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    }

    // Deals link
    const dealsLink = document.getElementById("deals-link");
    if (dealsLink) {
        dealsLink.addEventListener("click", (e) => {
            e.preventDefault();
            const deals = document.getElementById("deals");
            if (deals) deals.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    }

    const links = document.querySelectorAll(".nav-links a");
    links.forEach(link => {
        if (link.id !== "deals-link") {
            link.addEventListener("click", (e) => {
                if (link.innerText === "Products") {
                    e.preventDefault();
                    const pc = document.getElementById("product-container");
                    if (pc) pc.scrollIntoView({ behavior: 'smooth' });
                } else if (link.innerText === "Home") {
                    if (link.getAttribute('href') === "#") {
                        e.preventDefault();
                        window.scrollTo({ top: 0, behavior: 'smooth' });
                    }
                }
            });
        }
    });
}

// Fetch Products from API
let page = 1;
let loading = false;
let currentQuery = ""; // Store current search query

async function loadProducts(reset = false, query = null) {
    if (loading) return;
    loading = true;

    if (reset) {
        page = 1;
        document.getElementById("product-container").innerHTML = "";
        currentQuery = query || ""; // Update global query
    }

    // Use the stored query if not provided explicitly (for "Load More" button)
    const activeQuery = query !== null ? query : currentQuery;

    try {
        const url = activeQuery
            ? `${API_URL}/products?page=${page}&limit=20&q=${encodeURIComponent(activeQuery)}`
            : `${API_URL}/products?page=${page}&limit=20`;

        const response = await fetch(url);
        const data = await response.json();

        const grid = document.getElementById("product-container");

        // Remove "Searching..." placeholder if it exists and we have results
        if (reset && data.products.length > 0) {
            grid.innerHTML = "";
        } else if (reset && data.products.length === 0) {
            grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 3rem; color: var(--text-secondary);">No products found matching "' + activeQuery + '"</div>';
        }

        data.products.forEach(product => {
            grid.appendChild(createProductCard(product));
        });

        page++;
    } catch (error) {
        console.error("Error loading products:", error);
    } finally {
        loading = false;
    }
}

// Log Event AND Save Locally
async function logEvent(pid, type) {
    console.log(`User ${type} product ${pid}`);

    // Save locally for immediate feedback loop
    if (type === 'view') {
        let viewed = JSON.parse(localStorage.getItem("viewed_products") || "[]");
        if (!viewed.includes(pid)) {
            viewed.unshift(pid);
            if (viewed.length > 10) viewed.pop(); // Keep last 10
            localStorage.setItem("viewed_products", JSON.stringify(viewed));
        }
    }

    try {
        await fetch(`${API_URL}/event`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                user_id: userId,
                product_id: pid,
                event_type: type
            })
        });
    } catch (e) { console.error(e); }
}

// Init
document.addEventListener("DOMContentLoaded", () => {
    // Sync cart badge on every page
    updateCartBadge();

    // Only run main page logic if on index page
    const productContainer = document.getElementById("product-container");
    if (productContainer) {
        loadProducts();
        loadDeals();
        setupNavigation();

        const loadMoreBtn = document.getElementById("load-more");
        if (loadMoreBtn) {
            loadMoreBtn.addEventListener("click", loadProducts);
        }
    }

    // Setup modal close on all pages that have the modal
    const closeModal = document.querySelector(".close-modal");
    if (closeModal) {
        closeModal.onclick = () => {
            document.getElementById("product-modal").classList.add("hidden");
        };
    }
});
