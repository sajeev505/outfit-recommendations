// ============================================
// API SERVICE - Mock Data & Client
// ============================================

import type { Product, Outfit, FilterState, RecommendationResponse, SearchResponse, OutfitScore } from '../types';

// API Base URL (configure for production)
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// ============================================
// MOCK DATA
// ============================================

const MOCK_PRODUCTS: Product[] = [
    // TOPS
    {
        id: 'top-1',
        title: 'Classic White Oxford Shirt',
        price: 89,
        image: 'https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=400',
        category: 'TOPS',
        color: 'white',
        style: ['classic', 'formal', 'minimal'],
        tags: ['cotton', 'business', 'versatile'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'top-2',
        title: 'Black Oversized Hoodie',
        price: 120,
        image: 'https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=400',
        category: 'TOPS',
        color: 'black',
        style: ['streetwear', 'casual', 'urban'],
        tags: ['comfort', 'layering', 'essential'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'top-3',
        title: 'Navy Crew Neck Sweater',
        price: 145,
        image: 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=400',
        category: 'TOPS',
        color: 'navy',
        style: ['classic', 'casual', 'preppy'],
        tags: ['wool', 'layering', 'fall'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'top-4',
        title: 'Striped Breton T-Shirt',
        price: 65,
        image: 'https://images.unsplash.com/photo-1523381210434-271e8be1f52b?w=400',
        category: 'TOPS',
        color: 'blue',
        style: ['casual', 'nautical', 'classic'],
        tags: ['cotton', 'summer', 'weekend'],
        vendor: 'Culture Circle',
        available: true,
    },
    // BOTTOMS
    {
        id: 'bottom-1',
        title: 'Slim Fit Dark Jeans',
        price: 135,
        image: 'https://images.unsplash.com/photo-1542272604-787c3835535d?w=400',
        category: 'BOTTOMS',
        color: 'indigo',
        style: ['casual', 'classic', 'versatile'],
        tags: ['denim', 'essential', 'everyday'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'bottom-2',
        title: 'Tailored Chinos - Khaki',
        price: 110,
        image: 'https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=400',
        category: 'BOTTOMS',
        color: 'khaki',
        style: ['business casual', 'classic', 'smart'],
        tags: ['cotton', 'office', 'versatile'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'bottom-3',
        title: 'Black Cargo Pants',
        price: 125,
        image: 'https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=400',
        category: 'BOTTOMS',
        color: 'black',
        style: ['streetwear', 'utility', 'urban'],
        tags: ['functional', 'layering', 'statement'],
        vendor: 'Culture Circle',
        available: true,
    },
    // FOOTWEAR
    {
        id: 'shoe-1',
        title: 'White Minimalist Sneakers',
        price: 180,
        image: 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=400',
        category: 'FOOTWEAR',
        color: 'white',
        style: ['minimal', 'casual', 'clean'],
        tags: ['leather', 'everyday', 'essential'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'shoe-2',
        title: 'Black Chelsea Boots',
        price: 275,
        image: 'https://images.unsplash.com/photo-1638247025967-b4e38f787b76?w=400',
        category: 'FOOTWEAR',
        color: 'black',
        style: ['classic', 'elegant', 'versatile'],
        tags: ['leather', 'dressy', 'fall'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'shoe-3',
        title: 'Retro Running Sneakers',
        price: 150,
        image: 'https://images.unsplash.com/photo-1552346154-21d32810aba3?w=400',
        category: 'FOOTWEAR',
        color: 'multi',
        style: ['streetwear', 'retro', 'sporty'],
        tags: ['comfort', 'statement', 'casual'],
        vendor: 'Culture Circle',
        available: true,
    },
    // ACCESSORIES
    {
        id: 'acc-1',
        title: 'Leather Minimalist Watch',
        price: 220,
        image: 'https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=400',
        category: 'ACCESSORIES',
        color: 'brown',
        style: ['minimal', 'classic', 'elegant'],
        tags: ['leather', 'timepiece', 'essential'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'acc-2',
        title: 'Canvas Tote Bag',
        price: 85,
        image: 'https://images.unsplash.com/photo-1544816155-12df9643f363?w=400',
        category: 'ACCESSORIES',
        color: 'beige',
        style: ['casual', 'minimal', 'sustainable'],
        tags: ['canvas', 'everyday', 'practical'],
        vendor: 'Culture Circle',
        available: true,
    },
    {
        id: 'acc-3',
        title: 'Silver Chain Necklace',
        price: 95,
        image: 'https://images.unsplash.com/photo-1599643478518-a784e5dc4c8f?w=400',
        category: 'ACCESSORIES',
        color: 'silver',
        style: ['streetwear', 'edgy', 'statement'],
        tags: ['jewelry', 'layering', 'accent'],
        vendor: 'Culture Circle',
        available: true,
    },
];

// Generate outfit combinations
function generateOutfits(baseProduct: Product, filters: FilterState): Outfit[] {
    const categories: Record<string, Product[]> = {
        TOPS: MOCK_PRODUCTS.filter(p => p.category === 'TOPS'),
        BOTTOMS: MOCK_PRODUCTS.filter(p => p.category === 'BOTTOMS'),
        FOOTWEAR: MOCK_PRODUCTS.filter(p => p.category === 'FOOTWEAR'),
        ACCESSORIES: MOCK_PRODUCTS.filter(p => p.category === 'ACCESSORIES'),
    };

    const outfits: Outfit[] = [];

    // Generate 5 outfit combinations
    for (let i = 0; i < 5; i++) {
        const products: Product[] = [baseProduct];

        // Add one product from each missing category
        for (const [cat, prods] of Object.entries(categories)) {
            if (cat !== baseProduct.category && prods.length > 0) {
                const randomIdx = (i + Math.floor(Math.random() * prods.length)) % prods.length;
                products.push(prods[randomIdx]);
            }
        }

        const totalPrice = products.reduce((sum, p) => sum + p.price, 0);

        // Skip if over budget
        if (filters.maxPrice > 0 && totalPrice > filters.maxPrice) {
            continue;
        }

        const score = generateScore();

        outfits.push({
            id: `outfit-${baseProduct.id}-${i}`,
            products,
            score,
            totalPrice,
        });
    }

    // Sort by overall score
    return outfits.sort((a, b) => b.score.overall - a.score.overall).slice(0, 5);
}

function generateScore(): OutfitScore {
    const color = 70 + Math.random() * 30;
    const style = 65 + Math.random() * 35;
    const occasion = 60 + Math.random() * 40;
    const budget = 75 + Math.random() * 25;
    const overall = (color * 0.3 + style * 0.3 + occasion * 0.25 + budget * 0.15);

    return {
        overall: Math.round(overall),
        color: Math.round(color),
        style: Math.round(style),
        occasion: Math.round(occasion),
        budget: Math.round(budget),
    };
}

const AI_REASONINGS = [
    "This outfit creates a sophisticated balance between casual comfort and refined style. The color harmony draws from complementary tones, while the silhouettes create visual interest through layered proportions.",
    "A versatile ensemble perfect for transitional weather. The neutral base allows for easy accessorizing, and the structured pieces elevate the overall look from casual to smart-casual.",
    "This combination leans into modern minimalism with clean lines and a restrained palette. The monochromatic approach creates a cohesive, intentional aesthetic.",
    "Street-inspired styling meets elevated basics. The mix of relaxed fits with refined details creates an effortlessly cool look suitable for weekend outings.",
    "Classic pieces with contemporary proportions. This outfit prioritizes timeless style over trend-driven choices, ensuring longevity in your wardrobe.",
];

// ============================================
// API CLIENT
// ============================================

export async function searchProducts(query: string): Promise<SearchResponse> {
    // Simulate network delay
    await new Promise(r => setTimeout(r, 300));

    const filtered = MOCK_PRODUCTS.filter(p =>
        p.title.toLowerCase().includes(query.toLowerCase()) ||
        p.style.some(s => s.toLowerCase().includes(query.toLowerCase())) ||
        p.tags.some(t => t.toLowerCase().includes(query.toLowerCase()))
    );

    return {
        products: filtered,
        total: filtered.length,
    };
}

export async function getRecommendations(
    productId: string,
    filters: FilterState
): Promise<RecommendationResponse> {
    const startTime = performance.now();

    // Simulate network delay
    await new Promise(r => setTimeout(r, 800 + Math.random() * 400));

    const baseProduct = MOCK_PRODUCTS.find(p => p.id === productId);
    if (!baseProduct) {
        throw new Error('Product not found');
    }

    const outfits = generateOutfits(baseProduct, filters);
    const loadTime = performance.now() - startTime;

    return {
        outfits,
        loadTime: Math.round(loadTime),
        cached: false,
    };
}

export async function getAIReasoning(outfitId: string): Promise<string> {
    // Simulate AI generation delay
    await new Promise(r => setTimeout(r, 500 + Math.random() * 500));

    const idx = Math.abs(outfitId.split('').reduce((a, c) => a + c.charCodeAt(0), 0)) % AI_REASONINGS.length;
    return AI_REASONINGS[idx];
}

export async function getAllProducts(): Promise<Product[]> {
    await new Promise(r => setTimeout(r, 200));
    return MOCK_PRODUCTS;
}

// Real API calls (for future backend integration)
export async function fetchFromAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const response = await fetch(`${API_BASE}${endpoint}`, {
        headers: {
            'Content-Type': 'application/json',
        },
        ...options,
    });

    if (!response.ok) {
        throw new Error(`API Error: ${response.status}`);
    }

    return response.json();
}
