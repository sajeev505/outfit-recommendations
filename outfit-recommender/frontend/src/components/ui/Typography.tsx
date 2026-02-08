import React from 'react';

interface TypographyProps {
    children: React.ReactNode;
    className?: string;
    as?: keyof JSX.IntrinsicElements;
}

// Display - Hero headlines (48-64px)
export function Display({ children, className = '', as: Tag = 'h1' }: TypographyProps) {
    return (
        <Tag className={`text-4xl md:text-5xl font-bold tracking-tight text-white ${className}`}>
            {children}
        </Tag>
    );
}

// H1 - Page titles (36-42px)
export function H1({ children, className = '', as: Tag = 'h1' }: TypographyProps) {
    return (
        <Tag className={`text-3xl font-bold tracking-tight text-white ${className}`}>
            {children}
        </Tag>
    );
}

// H2 - Section headers (24-30px)
export function H2({ children, className = '', as: Tag = 'h2' }: TypographyProps) {
    return (
        <Tag className={`text-2xl font-semibold text-white ${className}`}>
            {children}
        </Tag>
    );
}

// H3 - Card titles (18-20px)
export function H3({ children, className = '', as: Tag = 'h3' }: TypographyProps) {
    return (
        <Tag className={`text-lg font-semibold text-white ${className}`}>
            {children}
        </Tag>
    );
}

// H4 - Subheadings (16px)
export function H4({ children, className = '', as: Tag = 'h4' }: TypographyProps) {
    return (
        <Tag className={`text-md font-medium text-white ${className}`}>
            {children}
        </Tag>
    );
}

// Body - Main text (14-16px)
interface BodyProps extends TypographyProps {
    variant?: 'default' | 'secondary' | 'muted';
}

export function Body({ children, className = '', variant = 'default', as: Tag = 'p' }: BodyProps) {
    const colorClasses = {
        default: 'text-white',
        secondary: 'text-gray-400',
        muted: 'text-gray-500',
    };

    return (
        <Tag className={`text-base leading-relaxed ${colorClasses[variant]} ${className}`}>
            {children}
        </Tag>
    );
}

// Small - Labels, captions (12-13px)
export function Small({ children, className = '', as: Tag = 'span' }: TypographyProps) {
    return (
        <Tag className={`text-sm text-gray-400 ${className}`}>
            {children}
        </Tag>
    );
}

// Code - Monospace (13px)
export function Code({ children, className = '' }: Omit<TypographyProps, 'as'>) {
    return (
        <code className={`font-mono text-sm bg-surface-light px-2 py-0.5 rounded text-brand-light ${className}`}>
            {children}
        </code>
    );
}

// Label - Form labels, section titles
export function Label({ children, className = '' }: Omit<TypographyProps, 'as'>) {
    return (
        <label className={`text-xs font-semibold uppercase tracking-wider text-gray-400 ${className}`}>
            {children}
        </label>
    );
}
