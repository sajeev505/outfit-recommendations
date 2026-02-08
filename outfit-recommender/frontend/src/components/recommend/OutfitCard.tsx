// ============================================
// OUTFIT CARD COMPONENT
// ============================================

import { useState } from 'react';
import { useAIReasoning } from '../../hooks/useRecommendations';
import { Card, Body, Small, Badge, Button, Spinner, H3 } from '../ui';
import type { Outfit, Product } from '../../types';

interface OutfitCardProps {
    outfit: Outfit;
    rank: number;
    isFavorite: boolean;
    onToggleFavorite: () => void;
    onShare: () => void;
    onProductClick: (product: Product) => void;
    copied: boolean;
}

export function OutfitCard({
    outfit,
    rank,
    isFavorite,
    onToggleFavorite,
    onShare,
    onProductClick,
    copied,
}: OutfitCardProps) {
    const [showReasoning, setShowReasoning] = useState(false);
    const { data: reasoning, isLoading: isLoadingReasoning } = useAIReasoning(outfit.id, showReasoning);

    return (
        <Card variant="elevated" padding="none" className="overflow-hidden animate-fade-in">
            {/* Header */}
            <div className="flex items-center justify-between p-4 border-b border-white/5">
                <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-brand/20 flex items-center justify-center">
                        <span className="text-brand-light font-semibold text-sm">#{rank}</span>
                    </div>
                    <div>
                        <H3 className="text-base">Outfit {rank}</H3>
                        <Small>${outfit.totalPrice} total</Small>
                    </div>
                </div>
                <ScoreBadge score={outfit.score.overall} />
            </div>

            {/* Product Grid */}
            <div className="p-4">
                <div className="grid grid-cols-4 gap-2">
                    {outfit.products.map(product => (
                        <button
                            key={product.id}
                            onClick={() => onProductClick(product)}
                            className="group relative aspect-square rounded-md overflow-hidden bg-surface-dark border border-white/5 hover:border-brand/50 transition-all"
                        >
                            <img
                                src={product.image}
                                alt={product.title}
                                className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-slow"
                            />
                            <div className="absolute inset-0 bg-black/60 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                                <Small className="text-white text-center px-1 text-xs">{product.category}</Small>
                            </div>
                        </button>
                    ))}
                </div>
            </div>

            {/* Score Breakdown */}
            <div className="px-4 pb-4">
                <div className="grid grid-cols-4 gap-2">
                    <ScoreItem label="Color" value={outfit.score.color} />
                    <ScoreItem label="Style" value={outfit.score.style} />
                    <ScoreItem label="Occasion" value={outfit.score.occasion} />
                    <ScoreItem label="Budget" value={outfit.score.budget} />
                </div>
            </div>

            {/* AI Reasoning */}
            <div className="px-4 pb-4">
                {!showReasoning ? (
                    <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => setShowReasoning(true)}
                        className="w-full justify-center"
                    >
                        <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                        </svg>
                        Show AI Reasoning
                    </Button>
                ) : (
                    <div className="bg-surface-light rounded-md p-3 animate-fade-in">
                        <div className="flex items-center gap-2 mb-2">
                            <Badge variant="primary" size="sm">AI Insight</Badge>
                        </div>
                        {isLoadingReasoning ? (
                            <div className="flex items-center gap-2">
                                <Spinner size="sm" />
                                <Small>Generating reasoning...</Small>
                            </div>
                        ) : (
                            <Body variant="secondary" className="text-sm leading-relaxed">
                                {reasoning}
                            </Body>
                        )}
                    </div>
                )}
            </div>

            {/* Actions */}
            <div className="flex items-center gap-2 p-4 border-t border-white/5 bg-surface-dark">
                <Button
                    variant={isFavorite ? 'primary' : 'outline'}
                    size="sm"
                    onClick={onToggleFavorite}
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
                    onClick={onShare}
                    leftIcon={
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />
                        </svg>
                    }
                >
                    {copied ? 'Copied!' : 'Share'}
                </Button>
            </div>
        </Card>
    );
}

// Score Badge Component
function ScoreBadge({ score }: { score: number }) {
    const getColorClass = (s: number) => {
        if (s >= 90) return 'bg-semantic-success/20 text-semantic-success';
        if (s >= 75) return 'bg-brand/20 text-brand-light';
        if (s >= 60) return 'bg-semantic-warning/20 text-semantic-warning';
        return 'bg-semantic-error/20 text-semantic-error';
    };

    return (
        <div className={`px-3 py-1.5 rounded-full font-semibold ${getColorClass(score)}`}>
            {score}% Match
        </div>
    );
}

// Score Item Component
function ScoreItem({ label, value }: { label: string; value: number }) {
    return (
        <div className="text-center">
            <div className="text-xs text-gray-500 mb-1">{label}</div>
            <div className="relative h-1.5 bg-surface-light rounded-full overflow-hidden">
                <div
                    className="absolute inset-y-0 left-0 bg-brand rounded-full transition-all duration-slow"
                    style={{ width: `${value}%` }}
                />
            </div>
            <div className="text-xs text-gray-400 mt-1">{value}%</div>
        </div>
    );
}

// Skeleton Loading State
export function OutfitCardSkeleton() {
    return (
        <Card padding="none" className="overflow-hidden">
            <div className="p-4 border-b border-white/5 flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full skeleton" />
                    <div className="space-y-1">
                        <div className="skeleton h-4 w-24 rounded" />
                        <div className="skeleton h-3 w-16 rounded" />
                    </div>
                </div>
                <div className="skeleton h-8 w-24 rounded-full" />
            </div>
            <div className="p-4">
                <div className="grid grid-cols-4 gap-2">
                    {Array.from({ length: 4 }).map((_, i) => (
                        <div key={i} className="aspect-square skeleton rounded-md" />
                    ))}
                </div>
            </div>
            <div className="px-4 pb-4">
                <div className="grid grid-cols-4 gap-2">
                    {Array.from({ length: 4 }).map((_, i) => (
                        <div key={i} className="space-y-1">
                            <div className="skeleton h-3 w-full rounded" />
                            <div className="skeleton h-1.5 w-full rounded" />
                        </div>
                    ))}
                </div>
            </div>
        </Card>
    );
}
