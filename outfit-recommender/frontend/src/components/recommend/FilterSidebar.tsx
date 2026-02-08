// ============================================
// FILTER SIDEBAR COMPONENT
// ============================================

import { Card, Body, Small, Button, Badge, Label } from '../ui';
import type { FilterState, Occasion, Season } from '../../types';

interface FilterSidebarProps {
    filters: FilterState;
    onUpdateFilter: <K extends keyof FilterState>(key: K, value: FilterState[K]) => void;
    onReset: () => void;
    hasActiveFilters: boolean;
}

const OCCASIONS: Occasion[] = ['casual', 'formal', 'party', 'work', 'date', 'athletic'];
const SEASONS: Season[] = ['spring', 'summer', 'fall', 'winter'];
const STYLES = ['minimal', 'streetwear', 'classic', 'preppy', 'urban', 'elegant', 'retro', 'sporty'];

export function FilterSidebar({
    filters,
    onUpdateFilter,
    onReset,
    hasActiveFilters,
}: FilterSidebarProps) {
    return (
        <Card padding="lg" className="sticky top-6">
            <div className="flex items-center justify-between mb-6">
                <Label>Filters</Label>
                {hasActiveFilters && (
                    <Button variant="ghost" size="sm" onClick={onReset}>
                        Clear all
                    </Button>
                )}
            </div>

            {/* Max Price Slider */}
            <FilterSection title="Max Budget">
                <input
                    type="range"
                    min={100}
                    max={1000}
                    step={50}
                    value={filters.maxPrice}
                    onChange={(e) => onUpdateFilter('maxPrice', Number(e.target.value))}
                    className="w-full accent-brand"
                />
                <div className="flex justify-between mt-2">
                    <Small>$100</Small>
                    <Body className="font-semibold">${filters.maxPrice}</Body>
                    <Small>$1000</Small>
                </div>
            </FilterSection>

            {/* Occasion Select */}
            <FilterSection title="Occasion">
                <div className="flex flex-wrap gap-2">
                    {OCCASIONS.map(occasion => (
                        <button
                            key={occasion}
                            onClick={() => onUpdateFilter('occasion', filters.occasion === occasion ? null : occasion)}
                            className={`
                px-3 py-1.5 rounded-md text-sm font-medium capitalize transition-all
                ${filters.occasion === occasion
                                    ? 'bg-brand text-white'
                                    : 'bg-surface-light text-gray-400 hover:text-white hover:bg-surface-elevated'
                                }
              `}
                        >
                            {occasion}
                        </button>
                    ))}
                </div>
            </FilterSection>

            {/* Season Checkboxes */}
            <FilterSection title="Season">
                <div className="grid grid-cols-2 gap-2">
                    {SEASONS.map(season => (
                        <label
                            key={season}
                            className={`
                flex items-center gap-2 px-3 py-2 rounded-md cursor-pointer transition-all
                ${filters.seasons.includes(season)
                                    ? 'bg-brand/20 border border-brand/50'
                                    : 'bg-surface-light border border-transparent hover:bg-surface-elevated'
                                }
              `}
                        >
                            <input
                                type="checkbox"
                                checked={filters.seasons.includes(season)}
                                onChange={(e) => {
                                    const newSeasons = e.target.checked
                                        ? [...filters.seasons, season]
                                        : filters.seasons.filter(s => s !== season);
                                    onUpdateFilter('seasons', newSeasons);
                                }}
                                className="sr-only"
                            />
                            <span className={`
                w-4 h-4 rounded border-2 flex items-center justify-center transition-all
                ${filters.seasons.includes(season)
                                    ? 'bg-brand border-brand'
                                    : 'border-gray-500'
                                }
              `}>
                                {filters.seasons.includes(season) && (
                                    <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                                    </svg>
                                )}
                            </span>
                            <Small className="capitalize">{season}</Small>
                        </label>
                    ))}
                </div>
            </FilterSection>

            {/* Style Multi-select */}
            <FilterSection title="Style Preferences">
                <div className="flex flex-wrap gap-2">
                    {STYLES.map(style => {
                        const isSelected = filters.styles.includes(style);
                        return (
                            <button
                                key={style}
                                onClick={() => {
                                    const newStyles = isSelected
                                        ? filters.styles.filter(s => s !== style)
                                        : [...filters.styles, style];
                                    onUpdateFilter('styles', newStyles);
                                }}
                                className="transition-transform hover:scale-105"
                            >
                                <Badge
                                    variant={isSelected ? 'primary' : 'default'}
                                    className="cursor-pointer capitalize"
                                >
                                    {style}
                                </Badge>
                            </button>
                        );
                    })}
                </div>
            </FilterSection>

            {/* Active Filters Summary */}
            {hasActiveFilters && (
                <div className="mt-6 pt-6 border-t border-white/10">
                    <Small className="block mb-2">Active filters:</Small>
                    <div className="flex flex-wrap gap-1">
                        {filters.maxPrice < 1000 && (
                            <Badge size="sm" variant="info">Max ${filters.maxPrice}</Badge>
                        )}
                        {filters.occasion && (
                            <Badge size="sm" variant="info" className="capitalize">{filters.occasion}</Badge>
                        )}
                        {filters.seasons.map(s => (
                            <Badge key={s} size="sm" variant="info" className="capitalize">{s}</Badge>
                        ))}
                        {filters.styles.map(s => (
                            <Badge key={s} size="sm" variant="info" className="capitalize">{s}</Badge>
                        ))}
                    </div>
                </div>
            )}
        </Card>
    );
}

// Filter Section Component
function FilterSection({ title, children }: { title: string; children: React.ReactNode }) {
    return (
        <div className="mb-6 pb-6 border-b border-white/5 last:border-0 last:mb-0 last:pb-0">
            <Small className="block mb-3 font-semibold">{title}</Small>
            {children}
        </div>
    );
}

// Mobile Filter Sheet
interface MobileFiltersProps extends FilterSidebarProps {
    isOpen: boolean;
    onClose: () => void;
}

export function MobileFilters({
    isOpen,
    onClose,
    ...filterProps
}: MobileFiltersProps) {
    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-50 lg:hidden">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/60 backdrop-blur-sm"
                onClick={onClose}
            />

            {/* Sheet */}
            <div className="absolute inset-x-0 bottom-0 bg-surface rounded-t-2xl p-6 max-h-[80vh] overflow-y-auto animate-fade-in">
                <div className="flex items-center justify-between mb-6">
                    <Label>Filters</Label>
                    <button
                        onClick={onClose}
                        className="p-2 hover:bg-white/10 rounded-md transition-colors"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                <FilterSidebar {...filterProps} />

                <Button
                    variant="primary"
                    fullWidth
                    className="mt-6"
                    onClick={onClose}
                >
                    Apply Filters
                </Button>
            </div>
        </div>
    );
}
