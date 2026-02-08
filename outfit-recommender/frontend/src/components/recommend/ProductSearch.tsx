// ============================================
// PRODUCT SEARCH COMPONENT
// ============================================

import { useState, useEffect, useRef } from 'react';
import { useProductSearch, useAllProducts, usePrefetchRecommendations } from '../../hooks/useRecommendations';
import { Input, Card, Body, Small, Badge, Skeleton } from '../ui';
import type { Product, FilterState } from '../../types';

interface ProductSearchProps {
    onSelectProduct: (product: Product) => void;
    selectedProduct: Product | null;
    filters: FilterState;
}

export function ProductSearch({ onSelectProduct, selectedProduct, filters }: ProductSearchProps) {
    const [query, setQuery] = useState('');
    const [isOpen, setIsOpen] = useState(false);
    const containerRef = useRef<HTMLDivElement>(null);

    const { data: searchResults, isLoading: isSearching } = useProductSearch(query);
    const { data: allProducts, isLoading: isLoadingAll } = useAllProducts();
    const prefetch = usePrefetchRecommendations();

    // Close dropdown on outside click
    useEffect(() => {
        function handleClickOutside(e: MouseEvent) {
            if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
                setIsOpen(false);
            }
        }
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    // Products to display
    const displayProducts = query.length >= 2
        ? searchResults?.products ?? []
        : allProducts ?? [];

    const handleSelect = (product: Product) => {
        onSelectProduct(product);
        setQuery('');
        setIsOpen(false);
    };

    const handleProductHover = (product: Product) => {
        prefetch(product.id, filters);
    };

    return (
        <div className="space-y-6">
            {/* Search Input */}
            <div ref={containerRef} className="relative">
                <Input
                    placeholder="Search products by name, style, or tag..."
                    value={query}
                    onChange={(e) => {
                        setQuery(e.target.value);
                        setIsOpen(true);
                    }}
                    onFocus={() => setIsOpen(true)}
                    leftIcon={
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                        </svg>
                    }
                />

                {/* Autocomplete Dropdown */}
                {isOpen && query.length >= 2 && (
                    <div className="absolute z-50 mt-2 w-full bg-surface border border-white/10 rounded-lg shadow-card-hover overflow-hidden animate-fade-in">
                        {isSearching ? (
                            <div className="p-4 space-y-2">
                                <Skeleton variant="text" width="60%" />
                                <Skeleton variant="text" width="40%" />
                            </div>
                        ) : searchResults?.products.length === 0 ? (
                            <div className="p-4 text-center">
                                <Small>No products found for "{query}"</Small>
                            </div>
                        ) : (
                            <div className="max-h-64 overflow-y-auto">
                                {searchResults?.products.map((product: Product) => (
                                    <button
                                        key={product.id}
                                        onClick={() => handleSelect(product)}
                                        onMouseEnter={() => handleProductHover(product)}
                                        className="w-full flex items-center gap-3 p-3 hover:bg-white/5 transition-colors text-left"
                                    >
                                        <img
                                            src={product.image}
                                            alt={product.title}
                                            className="w-10 h-10 rounded object-cover"
                                        />
                                        <div className="flex-1 min-w-0">
                                            <Body className="truncate">{product.title}</Body>
                                            <Small>${product.price}</Small>
                                        </div>
                                        <Badge size="sm">{product.category}</Badge>
                                    </button>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </div>

            {/* Selected Product */}
            {selectedProduct && (
                <Card variant="elevated" padding="md" className="animate-fade-in">
                    <div className="flex items-center gap-4">
                        <img
                            src={selectedProduct.image}
                            alt={selectedProduct.title}
                            className="w-20 h-20 rounded-lg object-cover"
                        />
                        <div className="flex-1">
                            <Badge variant="primary" size="sm" className="mb-2">Selected</Badge>
                            <Body className="font-medium">{selectedProduct.title}</Body>
                            <Small>${selectedProduct.price} • {selectedProduct.category}</Small>
                        </div>
                        <button
                            onClick={() => onSelectProduct(null as unknown as Product)}
                            className="p-2 hover:bg-white/10 rounded-md transition-colors"
                            aria-label="Clear selection"
                        >
                            <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                            </svg>
                        </button>
                    </div>
                </Card>
            )}

            {/* Product Grid */}
            {!selectedProduct && (
                <div>
                    <Small className="block mb-4">Or select from catalog:</Small>
                    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
                        {isLoadingAll ? (
                            Array.from({ length: 10 }).map((_, i) => (
                                <div key={i} className="space-y-2">
                                    <Skeleton variant="rectangular" height={160} />
                                    <Skeleton variant="text" width="80%" />
                                    <Skeleton variant="text" width="40%" />
                                </div>
                            ))
                        ) : (
                            displayProducts.map((product: Product) => (
                                <ProductCard
                                    key={product.id}
                                    product={product}
                                    onClick={() => handleSelect(product)}
                                    onHover={() => handleProductHover(product)}
                                />
                            ))
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}

// Product Card Component
interface ProductCardProps {
    product: Product;
    onClick: () => void;
    onHover: () => void;
}

function ProductCard({ product, onClick, onHover }: ProductCardProps) {
    return (
        <button
            onClick={onClick}
            onMouseEnter={onHover}
            className="group text-left bg-surface rounded-lg overflow-hidden border border-white/10 hover:border-white/20 transition-all duration-base hover:-translate-y-1"
        >
            <div className="aspect-[3/4] overflow-hidden bg-surface-dark">
                <img
                    src={product.image}
                    alt={product.title}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-slow"
                    loading="lazy"
                />
            </div>
            <div className="p-3">
                <Body className="text-sm truncate">{product.title}</Body>
                <div className="flex items-center justify-between mt-1">
                    <Small>${product.price}</Small>
                    <Badge size="sm">{product.category}</Badge>
                </div>
            </div>
        </button>
    );
}
