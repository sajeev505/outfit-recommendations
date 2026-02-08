// ============================================
// CULTURE CIRCLE - TYPE DEFINITIONS
// ============================================

// Product Types
export interface Product {
    id: string;
    title: string;
    price: number;
    image: string;
    category: ProductCategory;
    color: string;
    style: string[];
    tags: string[];
    vendor: string;
    available: boolean;
}

export type ProductCategory = 'TOPS' | 'BOTTOMS' | 'FOOTWEAR' | 'ACCESSORIES';

// Outfit Types
export interface Outfit {
    id: string;
    products: Product[];
    score: OutfitScore;
    totalPrice: number;
    reasoning?: string;
}

export interface OutfitScore {
    overall: number;
    color: number;
    style: number;
    occasion: number;
    budget: number;
}

// Filter Types
export interface FilterState {
    maxPrice: number;
    occasion: Occasion | null;
    seasons: Season[];
    styles: string[];
}

export type Occasion = 'casual' | 'formal' | 'party' | 'work' | 'date' | 'athletic';
export type Season = 'spring' | 'summer' | 'fall' | 'winter';

// API Response Types
export interface RecommendationResponse {
    outfits: Outfit[];
    loadTime: number;
    cached: boolean;
}

export interface SearchResponse {
    products: Product[];
    total: number;
}

// Favorites (localStorage)
export interface SavedOutfit {
    outfitId: string;
    products: Product[];
    savedAt: string;
}
