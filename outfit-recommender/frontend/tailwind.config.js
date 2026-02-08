/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      // Brand Colors - Culture Circle
      colors: {
        brand: {
          DEFAULT: '#0108a3',
          light: '#3b82f6',
          dark: '#010672',
        },
        surface: {
          DEFAULT: '#181818',
          dark: '#0f0f0f',
          darker: '#0a0a0a',
          light: '#1e1e1e',
          elevated: '#242424',
          muted: '#2d2d2d',
        },
        gray: {
          100: '#f2f2f2',
          200: '#e5e7eb',
          300: '#d9d9d9',
          400: '#9ca3af',
          500: '#666666',
          600: '#4b5563',
          700: '#374151',
          800: '#1f2937',
        },
        semantic: {
          success: '#16a34a',
          error: '#dc2626',
          warning: '#eab308',
          info: '#3b82f6',
        }
      },

      // Typography - Space Grotesk
      fontFamily: {
        grotesk: ['"Space Grotesk"', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"SF Mono"', 'Monaco', '"Cascadia Code"', 'monospace'],
      },

      // Spacing Scale - 4px base
      spacing: {
        '0.5': '2px',
        '1': '4px',
        '2': '8px',
        '3': '12px',
        '4': '16px',
        '5': '20px',
        '6': '24px',
        '8': '32px',
        '10': '40px',
        '12': '48px',
        '16': '64px',
        '24': '96px',
      },

      // Border Radius
      borderRadius: {
        'sm': '4px',
        'md': '8px',
        'lg': '12px',
        'xl': '16px',
      },

      // Font Sizes - Swiss Scale
      fontSize: {
        'xs': ['11px', { lineHeight: '1.4', letterSpacing: '0.5px' }],
        'sm': ['13px', { lineHeight: '1.5' }],
        'base': ['14px', { lineHeight: '1.6' }],
        'md': ['16px', { lineHeight: '1.5' }],
        'lg': ['20px', { lineHeight: '1.4' }],
        'xl': ['24px', { lineHeight: '1.3' }],
        '2xl': ['30px', { lineHeight: '1.2' }],
        '3xl': ['36px', { lineHeight: '1.1' }],
        '4xl': ['48px', { lineHeight: '1.05', letterSpacing: '-0.02em' }],
        '5xl': ['64px', { lineHeight: '1', letterSpacing: '-0.03em' }],
      },

      // Animation Timings
      transitionDuration: {
        'fast': '150ms',
        'base': '200ms',
        'slow': '300ms',
      },

      // Box Shadows - Minimal
      boxShadow: {
        'card': '0 4px 20px rgba(0, 0, 0, 0.25)',
        'card-hover': '0 12px 40px rgba(0, 0, 0, 0.35)',
        'button': '0 2px 8px rgba(1, 8, 163, 0.3)',
      },

      // Keyframe Animations
      keyframes: {
        'spin-slow': {
          '0%': { transform: 'rotate(0deg)' },
          '100%': { transform: 'rotate(360deg)' },
        },
        'fade-in': {
          '0%': { opacity: '0', transform: 'translateY(8px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        'skeleton': {
          '0%': { backgroundPosition: '200% 0' },
          '100%': { backgroundPosition: '-200% 0' },
        },
      },
      animation: {
        'spin-slow': 'spin-slow 1s linear infinite',
        'fade-in': 'fade-in 0.3s ease-out',
        'skeleton': 'skeleton 1.5s infinite',
      },
    },
  },
  plugins: [],
}
