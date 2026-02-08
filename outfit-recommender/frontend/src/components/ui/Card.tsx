import React from 'react';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
    variant?: 'default' | 'elevated' | 'interactive';
    padding?: 'none' | 'sm' | 'md' | 'lg';
    children: React.ReactNode;
}

const paddingClasses = {
    none: '',
    sm: 'p-3',
    md: 'p-4',
    lg: 'p-6',
};

export function Card({
    children,
    variant = 'default',
    padding = 'md',
    className = '',
    ...props
}: CardProps) {
    const baseClasses = `
    bg-surface rounded-lg
    border border-white/10
  `;

    const variantClasses = {
        default: '',
        elevated: 'shadow-card',
        interactive: `
      transition-all duration-base cursor-pointer
      hover:-translate-y-1 hover:shadow-card-hover hover:border-white/20
      active:translate-y-0
    `,
    };

    return (
        <div
            className={`${baseClasses} ${variantClasses[variant]} ${paddingClasses[padding]} ${className}`}
            {...props}
        >
            {children}
        </div>
    );
}

// Card Header
interface CardHeaderProps {
    children: React.ReactNode;
    className?: string;
    action?: React.ReactNode;
}

export function CardHeader({ children, className = '', action }: CardHeaderProps) {
    return (
        <div className={`flex items-center justify-between mb-4 ${className}`}>
            <div className="font-semibold text-white">{children}</div>
            {action && <div>{action}</div>}
        </div>
    );
}

// Card Content
interface CardContentProps {
    children: React.ReactNode;
    className?: string;
}

export function CardContent({ children, className = '' }: CardContentProps) {
    return <div className={className}>{children}</div>;
}

// Card Footer
interface CardFooterProps {
    children: React.ReactNode;
    className?: string;
}

export function CardFooter({ children, className = '' }: CardFooterProps) {
    return (
        <div className={`mt-4 pt-4 border-t border-white/5 ${className}`}>
            {children}
        </div>
    );
}
