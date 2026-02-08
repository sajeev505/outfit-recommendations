// ============================================
// RECOMMENDATION HOOKS - React Query
// ============================================

import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useState, useCallback, useMemo } from 'react';
import { searchProducts, getRecommendations, getAIReasoning, getAllProducts } from '../services/api';
import type { FilterState, SavedOutfit, Outfit } from '../types';

// ============================================
// PRODUCT HOOKS
// ============================================

export function useProductSearch(query: string) {
    return useQuery({
        queryKey: ['products', 'search', query],
        queryFn: () => searchProducts(query),
        enabled: query.length >= 2,
        staleTime: 1000 * 60 * 5, // 5 minutes
    });
}

export function useAllProducts() {
    return useQuery({
        queryKey: ['products', 'all'],
        queryFn: getAllProducts,
        staleTime: 1000 * 60 * 10, // 10 minutes
    });
}

// ============================================
// RECOMMENDATION HOOKS
// ============================================

export function useRecommendations(productId: string | null, filters: FilterState) {
    return useQuery({
        queryKey: ['recommendations', productId, filters],
        queryFn: () => getRecommendations(productId!, filters),
        enabled: !!productId,
        staleTime: 1000 * 60 * 2, // 2 minutes
        gcTime: 1000 * 60 * 10, // Keep in cache for 10 mins
    });
}

export function useAIReasoning(outfitId: string, enabled: boolean = true) {
    return useQuery({
        queryKey: ['reasoning', outfitId],
        queryFn: () => getAIReasoning(outfitId),
        enabled,
        staleTime: 1000 * 60 * 30, // 30 minutes (AI reasoning doesn't change)
    });
}

// ============================================
// FILTER STATE HOOK
// ============================================

const DEFAULT_FILTERS: FilterState = {
    maxPrice: 1000,
    occasion: null,
    seasons: [],
    styles: [],
};

export function useFilters() {
    const [filters, setFilters] = useState<FilterState>(DEFAULT_FILTERS);

    const updateFilter = useCallback(<K extends keyof FilterState>(
        key: K,
        value: FilterState[K]
    ) => {
        setFilters(prev => ({ ...prev, [key]: value }));
    }, []);

    const resetFilters = useCallback(() => {
        setFilters(DEFAULT_FILTERS);
    }, []);

    const hasActiveFilters = useMemo(() => {
        return (
            filters.maxPrice < 1000 ||
            filters.occasion !== null ||
            filters.seasons.length > 0 ||
            filters.styles.length > 0
        );
    }, [filters]);

    return {
        filters,
        updateFilter,
        resetFilters,
        hasActiveFilters,
    };
}

// ============================================
// FAVORITES HOOK (localStorage)
// ============================================

const FAVORITES_KEY = 'culture-circle-favorites';

function loadFavorites(): SavedOutfit[] {
    try {
        const stored = localStorage.getItem(FAVORITES_KEY);
        return stored ? JSON.parse(stored) : [];
    } catch {
        return [];
    }
}

function saveFavorites(favorites: SavedOutfit[]): void {
    localStorage.setItem(FAVORITES_KEY, JSON.stringify(favorites));
}

export function useFavorites() {
    const [favorites, setFavorites] = useState<SavedOutfit[]>(loadFavorites);
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    const queryClient = useQueryClient();

    const addFavorite = useCallback((outfit: Outfit) => {
        const newFavorite: SavedOutfit = {
            outfitId: outfit.id,
            products: outfit.products,
            savedAt: new Date().toISOString(),
        };

        setFavorites(prev => {
            const updated = [newFavorite, ...prev.filter(f => f.outfitId !== outfit.id)];
            saveFavorites(updated);
            return updated;
        });
    }, []);

    const removeFavorite = useCallback((outfitId: string) => {
        setFavorites(prev => {
            const updated = prev.filter(f => f.outfitId !== outfitId);
            saveFavorites(updated);
            return updated;
        });
    }, []);

    const isFavorite = useCallback((outfitId: string) => {
        return favorites.some(f => f.outfitId === outfitId);
    }, [favorites]);

    const toggleFavorite = useCallback((outfit: Outfit) => {
        if (isFavorite(outfit.id)) {
            removeFavorite(outfit.id);
        } else {
            addFavorite(outfit);
        }
    }, [isFavorite, addFavorite, removeFavorite]);

    return {
        favorites,
        addFavorite,
        removeFavorite,
        isFavorite,
        toggleFavorite,
    };
}

// ============================================
// SHARE HOOK
// ============================================

export function useShareOutfit() {
    const [copied, setCopied] = useState(false);

    const shareOutfit = useCallback(async (outfit: Outfit) => {
        const productIds = outfit.products.map(p => p.id).join(',');
        const shareUrl = `${window.location.origin}/outfit?products=${productIds}`;

        try {
            await navigator.clipboard.writeText(shareUrl);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
            return true;
        } catch {
            return false;
        }
    }, []);

    return { shareOutfit, copied };
}

// ============================================
// PREFETCHING
// ============================================

export function usePrefetchRecommendations() {
    const queryClient = useQueryClient();

    return useCallback((productId: string, filters: FilterState) => {
        queryClient.prefetchQuery({
            queryKey: ['recommendations', productId, filters],
            queryFn: () => getRecommendations(productId, filters),
            staleTime: 1000 * 60 * 2,
        });
    }, [queryClient]);
}
