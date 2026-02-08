import React from 'react';

type SpinnerSize = 'sm' | 'md' | 'lg' | 'xl';

interface SpinnerProps {
    size?: SpinnerSize;
    className?: string;
    label?: string;
}

const sizeClasses: Record<SpinnerSize, { container: string; stroke: string }> = {
    sm: { container: 'w-4 h-4', stroke: '2' },
    md: { container: 'w-6 h-6', stroke: '2' },
    lg: { container: 'w-8 h-8', stroke: '2.5' },
    xl: { container: 'w-12 h-12', stroke: '3' },
};

export function Spinner({ size = 'md', className = '', label }: SpinnerProps) {
    const { container, stroke } = sizeClasses[size];

    return (
        <div
            className={`inline-flex items-center gap-2 ${className}`}
            role="status"
            aria-label={label || 'Loading'}
        >
            <svg
                className={`animate-spin text-brand ${container}`}
                viewBox="0 0 24 24"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
            >
                <circle
                    className="opacity-20"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth={stroke}
                />
                <path
                    className="opacity-90"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
            </svg>
            {label && <span className="text-sm text-gray-400">{label}</span>}
        </div>
    );
}

// Full screen loading overlay
interface LoadingOverlayProps {
    label?: string;
}

export function LoadingOverlay({ label = 'Loading...' }: LoadingOverlayProps) {
    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-surface-dark/80 backdrop-blur-sm">
            <div className="flex flex-col items-center gap-4">
                <Spinner size="xl" />
                <span className="text-sm text-gray-400">{label}</span>
            </div>
        </div>
    );
}

// Skeleton loader
interface SkeletonProps {
    className?: string;
    variant?: 'text' | 'circular' | 'rectangular';
    width?: string | number;
    height?: string | number;
}

export function Skeleton({
    className = '',
    variant = 'rectangular',
    width,
    height,
}: SkeletonProps) {
    const baseClasses = 'skeleton';

    const variantClasses = {
        text: 'rounded h-4',
        circular: 'rounded-full',
        rectangular: 'rounded-md',
    };

    const style: React.CSSProperties = {
        width: width ?? (variant === 'circular' ? '40px' : '100%'),
        height: height ?? (variant === 'circular' ? '40px' : variant === 'text' ? '1em' : '100px'),
    };

    return (
        <div
            className={`${baseClasses} ${variantClasses[variant]} ${className}`}
            style={style}
        />
    );
}
