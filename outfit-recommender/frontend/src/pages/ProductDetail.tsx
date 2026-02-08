// ============================================
// PRODUCT DETAIL PAGE
// ============================================

import { useState, useEffect, useCallback } from 'react';
import { useAllProducts, useRecommendations, useFilters } from '../hooks/useRecommendations';
import {
    H1, H2, H3, Body, Small, Code, Label,
    Button, Card, Badge, Pill, Spinner, Skeleton
} from '../components/ui';
import type { Product, Outfit } from '../types';

// Simulated URL params for demo (replace with react-router-dom in production)
function useProductSku(): string | null {
    const [sku, setSku] = useState<string | null>(null);

    useEffect(() => {
        // Check URL for product ID
        const urlParams = new URLSearchParams(window.location.search);
        const productId = urlParams.get('sku') || urlParams.get('id');
        setSku(productId);
    }, []);

    return sku;
}

interface ProductDetailProps {
    productId?: string;
    onBack?: () => void;
    onNavigateToProduct?: (product: Product) => void;
}

export function ProductDetail({ productId: propProductId, onBack, onNavigateToProduct }: ProductDetailProps) {
    const urlSku = useProductSku();
    const sku = propProductId || urlSku;

    const { data: allProducts, isLoading: isLoadingProducts } = useAllProducts();
    const [imageZoomed, setImageZoomed] = useState(false);
    const [isFavorite, setIsFavorite] = useState(false);
    const [copied, setCopied] = useState(false);

    // Find the current product
    const product = allProducts?.find(p => p.id === sku);

    // Get recommendations for this product
    const { filters } = useFilters();
    const { data: recommendations, isLoading: isLoadingRecs } = useRecommendations(
        product?.id ?? null,
        filters
    );

    // Similar products logic
    const similarProducts = allProducts?.filter(p =>
        p.id !== product?.id &&
        (p.category === product?.category ||
            p.style.some(s => product?.style.includes(s)))
    ).slice(0, 6) ?? [];

    // Check favorites from localStorage
    useEffect(() => {
        if (product) {
            const saved = localStorage.getItem('culture-circle-product-favorites');
            const favorites = saved ? JSON.parse(saved) : [];
            setIsFavorite(favorites.includes(product.id));
        }
    }, [product]);

    const handleToggleFavorite = useCallback(() => {
        if (!product) return;

        const saved = localStorage.getItem('culture-circle-product-favorites');
        const favorites: string[] = saved ? JSON.parse(saved) : [];

        if (isFavorite) {
            const updated = favorites.filter(id => id !== product.id);
            localStorage.setItem('culture-circle-product-favorites', JSON.stringify(updated));
            setIsFavorite(false);
        } else {
            favorites.push(product.id);
            localStorage.setItem('culture-circle-product-favorites', JSON.stringify(favorites));
            setIsFavorite(true);
        }
    }, [product, isFavorite]);

    const handleShare = useCallback(async () => {
        if (!product) return;
        const url = `${window.location.origin}?sku=${product.id}`;
        try {
            await navigator.clipboard.writeText(url);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        } catch (e) {
            console.error('Failed to copy:', e);
        }
    }, [product]);

    const handleProductClick = (p: Product) => {
        if (onNavigateToProduct) {
            onNavigateToProduct(p);
        } else {
            window.location.search = `?sku=${p.id}`;
        }
    };

    // Loading state
    if (isLoadingProducts) {
        return <ProductDetailSkeleton />;
    }

    // 404 state
    if (!product) {
        return (
            <div className="min-h-screen bg-surface-dark flex items-center justify-center">
                <Card padding="lg" className="text-center max-w-md">
                    <div className="w-20 h-20 mx-auto mb-6 rounded-full bg-surface flex items-center justify-center">
                        <svg className="w-10 h-10 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    </div>
                    <H2>Product Not Found</H2>
                    <Body variant="secondary" className="mt-2">
                        The product you're looking for doesn't exist or has been removed.
                    </Body>
                    <Button variant="primary" className="mt-6" onClick={onBack}>
                        ← Go Back
                    </Button>
                </Card>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-surface-dark">
            {/* Header */}
            <header className="border-b border-white/10 bg-surface-darker sticky top-0 z-40">
                <div className="container-swiss py-4">
                    <div className="flex items-center justify-between">
                        <button
                            onClick={onBack}
                            className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
                        >
                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                            </svg>
                            <span>Back</span>
                        </button>

                        <div className="flex items-center gap-2">
                            <Button
                                variant={isFavorite ? 'primary' : 'outline'}
                                size="sm"
                                onClick={handleToggleFavorite}
                                leftIcon={
                                    <svg className="w-4 h-4" fill={isFavorite ? 'currentColor' : 'none'} stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                                    </svg>
                                }
                            >
                                {isFavorite ? 'Saved' : 'Save'}
                            </Button>
                            <Button
                                variant="outline"
                                size="sm"
                                onClick={handleShare}
                                leftIcon={
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />
                                    </svg>
                                }
                            >
                                {copied ? 'Copied!' : 'Share'}
                            </Button>
                        </div>
                    </div>
                </div>
            </header>

            <main className="container-swiss py-8">
                {/* Breadcrumbs */}
                <nav className="flex items-center gap-2 text-sm mb-8 animate-fade-in">
                    <button onClick={onBack} className="text-gray-500 hover:text-white transition-colors">Home</button>
                    <span className="text-gray-600">/</span>
                    <span className="text-gray-400">{product.category}</span>
                    <span className="text-gray-600">/</span>
                    <span className="text-white">{product.title}</span>
                </nav>

                {/* Main Product Section */}
                <div className="grid lg:grid-cols-2 gap-12 mb-16">
                    {/* Image Section */}
                    <div className="animate-fade-in">
                        <div
                            className={`
                relative aspect-square rounded-xl overflow-hidden bg-surface cursor-zoom-in
                transition-all duration-slow
                ${imageZoomed ? 'scale-110 shadow-2xl z-50' : ''}
              `}
                            onClick={() => setImageZoomed(!imageZoomed)}
                        >
                            <img
                                src={product.image}
                                alt={product.title}
                                className={`
                  w-full h-full object-cover
                  transition-transform duration-slow
                  ${imageZoomed ? 'scale-125' : 'hover:scale-105'}
                `}
                                loading="lazy"
                            />

                            {/* Zoom indicator */}
                            <div className="absolute bottom-4 right-4 bg-black/60 backdrop-blur-sm rounded-full px-3 py-1.5 flex items-center gap-2">
                                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v3m0 0v3m0-3h3m-3 0H7" />
                                </svg>
                                <Small className="text-white">{imageZoomed ? 'Click to close' : 'Click to zoom'}</Small>
                            </div>

                            {/* Category badge */}
                            <div className="absolute top-4 left-4">
                                <Badge variant="primary">{product.category}</Badge>
                            </div>
                        </div>
                    </div>

                    {/* Info Section */}
                    <div className="space-y-6 animate-fade-in" style={{ animationDelay: '100ms' }}>
                        {/* Brand & Title */}
                        <div>
                            <Small className="text-brand-light mb-2 block">{product.vendor}</Small>
                            <H1 className="text-3xl md:text-4xl">{product.title}</H1>
                        </div>

                        {/* Price */}
                        <div className="flex items-baseline gap-3">
                            <span className="text-4xl font-bold text-white">${product.price}</span>
                            {product.available ? (
                                <Badge variant="success" dot>In Stock</Badge>
                            ) : (
                                <Badge variant="error" dot>Out of Stock</Badge>
                            )}
                        </div>

                        {/* Description */}
                        <div className="py-4 border-y border-white/10">
                            <Body variant="secondary" className="leading-relaxed">
                                This {product.category.toLowerCase()} piece combines {product.style.join(', ')} aesthetics
                                in a stunning {product.color} colorway. Perfect for creating versatile outfit combinations
                                that transition seamlessly from day to night.
                            </Body>
                        </div>

                        {/* Product Details */}
                        <div className="grid grid-cols-2 gap-4">
                            <DetailItem label="Color" value={product.color} />
                            <DetailItem label="Category" value={product.category} />
                            <DetailItem label="SKU" value={<Code>{product.id}</Code>} />
                            <DetailItem label="Vendor" value={product.vendor} />
                        </div>

                        {/* Styles */}
                        <div>
                            <Label className="mb-3 block">Styles</Label>
                            <div className="flex flex-wrap gap-2">
                                {product.style.map(s => (
                                    <Pill key={s} variant="primary">{s}</Pill>
                                ))}
                            </div>
                        </div>

                        {/* Tags */}
                        <div>
                            <Label className="mb-3 block">Tags</Label>
                            <div className="flex flex-wrap gap-2">
                                {product.tags.map(t => (
                                    <Badge key={t} size="sm">{t}</Badge>
                                ))}
                            </div>
                        </div>

                        {/* Actions */}
                        <div className="flex flex-col sm:flex-row gap-3 pt-4">
                            <Button
                                variant="primary"
                                size="lg"
                                fullWidth
                                onClick={() => {
                                    // Navigate to recommend page with this product
                                    if (onNavigateToProduct) {
                                        onNavigateToProduct(product);
                                    }
                                }}
                                leftIcon={
                                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                                    </svg>
                                }
                            >
                                Style This Product
                            </Button>

                            <Button
                                variant="secondary"
                                size="lg"
                                onClick={() => window.open(`https://culturecircle.com/products/${product.id}`, '_blank')}
                                rightIcon={
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                                    </svg>
                                }
                            >
                                View Original
                            </Button>
                        </div>
                    </div>
                </div>

                {/* Style This Section */}
                <section className="mb-16 animate-fade-in" style={{ animationDelay: '200ms' }}>
                    <div className="flex items-center justify-between mb-6">
                        <div>
                            <H2>Style This Product</H2>
                            <Body variant="secondary">AI-powered outfit recommendations</Body>
                        </div>
                        <Button variant="outline" size="sm" onClick={onBack}>
                            See All Outfits →
                        </Button>
                    </div>

                    {isLoadingRecs ? (
                        <div className="grid md:grid-cols-3 gap-6">
                            {[1, 2, 3].map(i => (
                                <Card key={i} padding="none" className="overflow-hidden">
                                    <Skeleton variant="rectangular" height={200} />
                                    <div className="p-4 space-y-2">
                                        <Skeleton variant="text" width="60%" />
                                        <Skeleton variant="text" width="40%" />
                                    </div>
                                </Card>
                            ))}
                        </div>
                    ) : recommendations?.outfits.length ? (
                        <div className="grid md:grid-cols-3 gap-6">
                            {recommendations.outfits.slice(0, 3).map((outfit: Outfit, idx: number) => (
                                <OutfitPreviewCard
                                    key={outfit.id}
                                    outfit={outfit}
                                    rank={idx + 1}
                                    onProductClick={handleProductClick}
                                />
                            ))}
                        </div>
                    ) : (
                        <Card padding="lg" className="text-center">
                            <Body variant="secondary">No outfit recommendations available</Body>
                        </Card>
                    )}
                </section>

                {/* Similar Products */}
                <section className="animate-fade-in" style={{ animationDelay: '300ms' }}>
                    <div className="flex items-center justify-between mb-6">
                        <H2>Similar Products</H2>
                        <Small>{similarProducts.length} items</Small>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
                        {similarProducts.map((p: Product) => (
                            <button
                                key={p.id}
                                onClick={() => handleProductClick(p)}
                                className="group text-left bg-surface rounded-lg overflow-hidden border border-white/10 hover:border-brand/50 transition-all duration-base hover:-translate-y-1"
                            >
                                <div className="aspect-[3/4] overflow-hidden bg-surface-dark">
                                    <img
                                        src={p.image}
                                        alt={p.title}
                                        className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-slow"
                                        loading="lazy"
                                    />
                                </div>
                                <div className="p-3">
                                    <Body className="text-sm truncate">{p.title}</Body>
                                    <Small>${p.price}</Small>
                                </div>
                            </button>
                        ))}
                    </div>
                </section>
            </main>
        </div>
    );
}

// Detail Item Component
function DetailItem({ label, value }: { label: string; value: React.ReactNode }) {
    return (
        <div>
            <Small className="text-gray-500 block mb-1">{label}</Small>
            <Body className="capitalize">{value}</Body>
        </div>
    );
}

// Outfit Preview Card
function OutfitPreviewCard({
    outfit,
    rank,
    onProductClick
}: {
    outfit: Outfit;
    rank: number;
    onProductClick: (p: Product) => void;
}) {
    return (
        <Card variant="interactive" padding="none" className="overflow-hidden group">
            <div className="relative">
                {/* Product grid */}
                <div className="grid grid-cols-2 gap-0.5 bg-surface-dark">
                    {outfit.products.slice(0, 4).map((p: Product) => (
                        <button
                            key={p.id}
                            onClick={() => onProductClick(p)}
                            className="aspect-square overflow-hidden"
                        >
                            <img
                                src={p.image}
                                alt={p.title}
                                className="w-full h-full object-cover hover:scale-110 transition-transform duration-slow"
                                loading="lazy"
                            />
                        </button>
                    ))}
                </div>

                {/* Rank badge */}
                <div className="absolute top-2 left-2 bg-brand text-white text-xs font-bold px-2 py-1 rounded">
                    #{rank}
                </div>

                {/* Score badge */}
                <div className="absolute top-2 right-2 bg-black/70 backdrop-blur-sm text-white text-xs font-semibold px-2 py-1 rounded">
                    {outfit.score.overall}% match
                </div>
            </div>

            <div className="p-4">
                <div className="flex items-center justify-between">
                    <Body className="font-medium">Outfit {rank}</Body>
                    <Small>${outfit.totalPrice}</Small>
                </div>
                <Small className="mt-1">{outfit.products.length} items</Small>
            </div>
        </Card>
    );
}

// Skeleton Loading State
function ProductDetailSkeleton() {
    return (
        <div className="min-h-screen bg-surface-dark">
            <header className="border-b border-white/10 bg-surface-darker sticky top-0 z-40">
                <div className="container-swiss py-4">
                    <Skeleton variant="text" width={100} />
                </div>
            </header>

            <main className="container-swiss py-8">
                <Skeleton variant="text" width="30%" height={20} className="mb-8" />

                <div className="grid lg:grid-cols-2 gap-12 mb-16">
                    <Skeleton variant="rectangular" className="aspect-square rounded-xl" />

                    <div className="space-y-6">
                        <Skeleton variant="text" width="40%" />
                        <Skeleton variant="text" width="80%" height={40} />
                        <Skeleton variant="text" width="30%" height={48} />
                        <div className="py-4">
                            <Skeleton variant="text" />
                            <Skeleton variant="text" width="80%" />
                        </div>
                        <div className="grid grid-cols-2 gap-4">
                            {[1, 2, 3, 4].map(i => (
                                <div key={i}>
                                    <Skeleton variant="text" width="40%" />
                                    <Skeleton variant="text" width="60%" />
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
}
