import React from 'react';

type BadgeVariant = 'default' | 'primary' | 'success' | 'warning' | 'error' | 'info';
type BadgeSize = 'sm' | 'md';

interface BadgeProps {
    children: React.ReactNode;
    variant?: BadgeVariant;
    size?: BadgeSize;
    className?: string;
    dot?: boolean;
}

const variantClasses: Record<BadgeVariant, string> = {
    default: 'bg-white/5 text-gray-400',
    primary: 'bg-brand/15 text-brand-light',
    success: 'bg-semantic-success/15 text-semantic-success',
    warning: 'bg-semantic-warning/15 text-semantic-warning',
    error: 'bg-semantic-error/15 text-semantic-error',
    info: 'bg-semantic-info/15 text-semantic-info',
};

const sizeClasses: Record<BadgeSize, string> = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-2.5 py-1 text-xs',
};

const dotColors: Record<BadgeVariant, string> = {
    default: 'bg-gray-400',
    primary: 'bg-brand-light',
    success: 'bg-semantic-success',
    warning: 'bg-semantic-warning',
    error: 'bg-semantic-error',
    info: 'bg-semantic-info',
};

export function Badge({
    children,
    variant = 'default',
    size = 'md',
    className = '',
    dot = false,
}: BadgeProps) {
    return (
        <span
            className={`
        inline-flex items-center gap-1.5
        font-semibold uppercase tracking-wider
        rounded
        ${variantClasses[variant]}
        ${sizeClasses[size]}
        ${className}
      `}
        >
            {dot && (
                <span className={`w-1.5 h-1.5 rounded-full ${dotColors[variant]}`} />
            )}
            {children}
        </span>
    );
}

// Pill variant (more rounded)
interface PillProps extends BadgeProps { }

export function Pill({
    children,
    variant = 'default',
    size = 'md',
    className = '',
    dot = false,
}: PillProps) {
    return (
        <span
            className={`
        inline-flex items-center gap-1.5
        font-medium
        rounded-full
        ${variantClasses[variant]}
        ${size === 'sm' ? 'px-2.5 py-0.5 text-xs' : 'px-3 py-1 text-sm'}
        ${className}
      `}
        >
            {dot && (
                <span className={`w-1.5 h-1.5 rounded-full ${dotColors[variant]}`} />
            )}
            {children}
        </span>
    );
}
