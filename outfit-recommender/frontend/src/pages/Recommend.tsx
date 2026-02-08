// ============================================
// RECOMMEND PAGE
// ============================================

import { useState, useCallback } from 'react';
import {
    useRecommendations,
    useFilters,
    useFavorites,
    useShareOutfit
} from '../hooks/useRecommendations';
import { ProductSearch } from '../components/recommend/ProductSearch';
import { OutfitCard, OutfitCardSkeleton } from '../components/recommend/OutfitCard';
import { FilterSidebar, MobileFilters } from '../components/recommend/FilterSidebar';
import { H1, H2, Body, Small, Button, Badge, Card } from '../components/ui';
import type { Product, Outfit } from '../types';

export function Recommend() {
    const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
    const [showMobileFilters, setShowMobileFilters] = useState(false);
    const [productDetailModal, setProductDetailModal] = useState<Product | null>(null);

    const { filters, updateFilter, resetFilters, hasActiveFilters } = useFilters();
    const { data: recommendations, isLoading, refetch } = useRecommendations(
        selectedProduct?.id ?? null,
        filters
    );
    const { isFavorite, toggleFavorite, favorites } = useFavorites();
    const { shareOutfit, copied } = useShareOutfit();

    const handleRegenerateClick = useCallback(() => {
        refetch();
    }, [refetch]);

    const handleProductClick = useCallback((product: Product) => {
        setProductDetailModal(product);
    }, []);

    return (
        <div className="min-h-screen bg-surface-dark">
            {/* Header */}
            <header className="border-b border-white/10 bg-surface-darker sticky top-0 z-40">
                <div className="container-swiss py-4">
                    <div className="flex items-center justify-between">
                        <div>
                            <H1 className="text-xl md:text-2xl">Outfit Recommender</H1>
                            <Small>Find your perfect outfit combination</Small>
                        </div>
                        <div className="flex items-center gap-3">
                            {favorites.length > 0 && (
                                <Badge variant="primary" dot>
                                    {favorites.length} Saved
                                </Badge>
                            )}
                            <Button
                                variant="outline"
                                size="sm"
                                className="lg:hidden"
                                onClick={() => setShowMobileFilters(true)}
                                leftIcon={
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
                                    </svg>
                                }
                            >
                                Filters
                                {hasActiveFilters && <span className="ml-1 w-2 h-2 rounded-full bg-brand" />}
                            </Button>
                        </div>
                    </div>
                </div>
            </header>

            <main className="container-swiss py-8">
                <div className="flex flex-col lg:flex-row gap-8">
                    {/* Sidebar - Desktop */}
                    <aside className="hidden lg:block w-72 flex-shrink-0">
                        <FilterSidebar
                            filters={filters}
                            onUpdateFilter={updateFilter}
                            onReset={resetFilters}
                            hasActiveFilters={hasActiveFilters}
                        />
                    </aside>

                    {/* Main Content */}
                    <div className="flex-1 min-w-0">
                        {/* Product Search */}
                        <section className="mb-8">
                            <H2 className="mb-4">Select a Product</H2>
                            <ProductSearch
                                onSelectProduct={setSelectedProduct}
                                selectedProduct={selectedProduct}
                                filters={filters}
                            />
                        </section>

                        {/* Recommendations */}
                        {selectedProduct && (
                            <section className="animate-fade-in">
                                <div className="flex items-center justify-between mb-6">
                                    <div>
                                        <H2>Recommended Outfits</H2>
                                        {recommendations && (
                                            <div className="flex items-center gap-2 mt-1">
                                                <Small>{recommendations.outfits.length} outfits found</Small>
                                                <span className="text-gray-600">•</span>
                                                <Small className="text-brand-light">
                                                    {recommendations.loadTime}ms
                                                </Small>
                                                {recommendations.cached && (
                                                    <Badge size="sm" variant="success">Cached</Badge>
                                                )}
                                            </div>
                                        )}
                                    </div>
                                    <Button
                                        variant="secondary"
                                        size="sm"
                                        onClick={handleRegenerateClick}
                                        disabled={isLoading}
                                        leftIcon={
                                            <svg className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                                            </svg>
                                        }
                                    >
                                        Regenerate
                                    </Button>
                                </div>

                                {/* Outfit Grid */}
                                {isLoading ? (
                                    <div className="grid md:grid-cols-2 gap-6">
                                        {Array.from({ length: 4 }).map((_, i) => (
                                            <OutfitCardSkeleton key={i} />
                                        ))}
                                    </div>
                                ) : recommendations?.outfits.length === 0 ? (
                                    <Card padding="lg" className="text-center">
                                        <div className="py-8">
                                            <svg className="w-16 h-16 mx-auto text-gray-600 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                                            </svg>
                                            <H2>No outfits found</H2>
                                            <Body variant="secondary" className="mt-2">
                                                Try adjusting your filters or selecting a different product
                                            </Body>
                                            <Button variant="outline" className="mt-4" onClick={resetFilters}>
                                                Clear Filters
                                            </Button>
                                        </div>
                                    </Card>
                                ) : (
                                    <div className="grid md:grid-cols-2 gap-6">
                                        {recommendations?.outfits.map((outfit: Outfit, index: number) => (
                                            <OutfitCard
                                                key={outfit.id}
                                                outfit={outfit}
                                                rank={index + 1}
                                                isFavorite={isFavorite(outfit.id)}
                                                onToggleFavorite={() => toggleFavorite(outfit)}
                                                onShare={() => shareOutfit(outfit)}
                                                onProductClick={handleProductClick}
                                                copied={copied}
                                            />
                                        ))}
                                    </div>
                                )}
                            </section>
                        )}

                        {/* Empty State */}
                        {!selectedProduct && (
                            <div className="text-center py-16">
                                <div className="w-24 h-24 mx-auto mb-6 rounded-full bg-surface flex items-center justify-center">
                                    <svg className="w-12 h-12 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                                    </svg>
                                </div>
                                <H2>Search or select a product</H2>
                                <Body variant="secondary" className="mt-2 max-w-md mx-auto">
                                    Choose a product from the catalog above to see AI-powered outfit recommendations
                                </Body>
                            </div>
                        )}
                    </div>
                </div>
            </main>

            {/* Mobile Filters Sheet */}
            <MobileFilters
                isOpen={showMobileFilters}
                onClose={() => setShowMobileFilters(false)}
                filters={filters}
                onUpdateFilter={updateFilter}
                onReset={resetFilters}
                hasActiveFilters={hasActiveFilters}
            />

            {/* Product Detail Modal */}
            {productDetailModal && (
                <ProductDetailModal
                    product={productDetailModal}
                    onClose={() => setProductDetailModal(null)}
                    onSelect={(p) => {
                        setSelectedProduct(p);
                        setProductDetailModal(null);
                    }}
                />
            )}
        </div>
    );
}

// Product Detail Modal
interface ProductDetailModalProps {
    product: Product;
    onClose: () => void;
    onSelect: (product: Product) => void;
}

function ProductDetailModal({ product, onClose, onSelect }: ProductDetailModalProps) {
    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/70 backdrop-blur-sm"
                onClick={onClose}
            />

            {/* Modal */}
            <Card className="relative z-10 max-w-lg w-full animate-fade-in" padding="none">
                <button
                    onClick={onClose}
                    className="absolute top-4 right-4 p-2 hover:bg-white/10 rounded-md transition-colors z-10"
                >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                </button>

                <div className="aspect-square bg-surface-dark">
                    <img
                        src={product.image}
                        alt={product.title}
                        className="w-full h-full object-cover"
                    />
                </div>

                <div className="p-6">
                    <Badge className="mb-2">{product.category}</Badge>
                    <H2>{product.title}</H2>
                    <Body className="text-2xl font-bold mt-2">${product.price}</Body>

                    <div className="flex flex-wrap gap-2 mt-4">
                        {product.style.map(s => (
                            <Badge key={s} variant="primary" size="sm">{s}</Badge>
                        ))}
                    </div>

                    <div className="flex flex-wrap gap-1 mt-3">
                        {product.tags.map(t => (
                            <Small key={t} className="text-gray-500">#{t}</Small>
                        ))}
                    </div>

                    <div className="flex gap-3 mt-6">
                        <Button
                            variant="primary"
                            fullWidth
                            onClick={() => onSelect(product)}
                        >
                            Use as Base Product
                        </Button>
                        <Button variant="outline" onClick={onClose}>
                            Close
                        </Button>
                    </div>
                </div>
            </Card>
        </div>
    );
}
