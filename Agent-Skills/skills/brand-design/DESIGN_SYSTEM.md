---
name: culture-circle-design
description: Culture Circle brand-specific frontend design patterns. Use this skill when building UI for the outfit recommendation system to match the organizer's website design exactly.
version: 1.0
---

# Culture Circle Frontend Design System

## 🎨 BRAND IDENTITY

Culture Circle is a premium fashion e-commerce platform. Their design language is:
- **Minimal** - Clean, uncluttered interfaces
- **Monochrome** - Black/white base with strategic color accents
- **Professional** - Fashion-forward but accessible
- **Modern** - Contemporary web patterns with TailwindCSS

---

## 📐 COLOR PALETTE (EXACT VALUES)

### Primary Colors
```css
:root {
  /* Brand Blue - PRIMARY ACCENT */
  --brand-blue: #0108a3;
  --brand-blue-rgb: rgb(1, 8, 163);
  
  /* Blacks - Backgrounds & Text */
  --black-primary: #000000;
  --black-soft: #0f0f0f;
  --black-lighter: #121212;
  --black-surface: #181818;
  --black-elevated: #1e1e1e;
  --black-muted: #2d2d2d;
  
  /* Whites - Backgrounds & Text */
  --white-primary: #ffffff;
  --white-off: #f8f8f8;
  --white-soft: #f9fafb;
  --white-cream: #f8fafc;
  --white-gray: #f2f2f2;
  
  /* Neutrals - Borders & Accents */
  --gray-100: #f2f2f2;
  --gray-200: #e5e7eb;
  --gray-300: #d9d9d9;
  --gray-400: #9ca3af;
  --gray-500: #666666;
  --gray-600: #4b5563;
  --gray-700: #374151;
  --gray-800: #1f2937;
  
  /* Semantic Colors */
  --success: #16a34a;
  --error: #dc2626;
  --warning: #eab308;
  --info: #3b82f6;
}
```

### TailwindCSS Mapping
```javascript
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#0108a3',
          light: '#3b82f6',
          dark: '#010672',
        },
        surface: {
          dark: '#0f0f0f',
          DEFAULT: '#181818',
          light: '#2d2d2d',
        }
      }
    }
  }
}
```

---

## 🔤 TYPOGRAPHY

### Font Stack
Culture Circle uses system fonts with clean sans-serif:
```css
:root {
  --font-sans: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
  --font-mono: 'SF Mono', Monaco, 'Cascadia Code', monospace;
}
```

### Type Scale
| Name | Size | Weight | Use Case |
|------|------|--------|----------|
| Display | 48-64px | 700-900 | Hero headlines |
| H1 | 36-42px | 700 | Page titles |
| H2 | 24-30px | 600 | Section headers |
| H3 | 18-20px | 600 | Card titles |
| Body | 14-16px | 400 | Main text |
| Small | 12-13px | 400-500 | Labels, captions |
| Tiny | 10-11px | 500 | Tags, badges |

---

## 🎯 DESIGN PATTERNS

### 1. Dark Mode First
Culture Circle defaults to **dark mode**. Design for dark backgrounds with white text.

```css
/* Base dark theme */
body {
  background: #0f0f0f;
  color: #ffffff;
}

/* Cards on dark */
.card {
  background: #181818;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}

/* Light theme override */
[data-theme="light"] {
  body {
    background: #ffffff;
    color: #0f0f0f;
  }
}
```

### 2. Product Cards
```css
.product-card {
  background: #181818;
  border-radius: 12px;
  overflow: hidden;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3);
}

.product-card-image {
  aspect-ratio: 3/4;
  object-fit: cover;
  background: #121212;
}

.product-card-info {
  padding: 16px;
}

.product-card-title {
  font-size: 14px;
  font-weight: 500;
  color: #ffffff;
  margin-bottom: 8px;
}

.product-card-price {
  font-size: 16px;
  font-weight: 600;
  color: #ffffff;
}
```

### 3. Buttons
```css
/* Primary - Brand Blue */
.btn-primary {
  background: #0108a3;
  color: #ffffff;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: background 0.2s ease;
}

.btn-primary:hover {
  background: #010672;
}

/* Secondary - Outlined */
.btn-secondary {
  background: transparent;
  color: #ffffff;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 500;
  border: 1px solid rgba(255, 255, 255, 0.2);
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.05);
  border-color: rgba(255, 255, 255, 0.4);
}

/* Ghost - Text only */
.btn-ghost {
  background: transparent;
  color: #9ca3af;
  padding: 8px 16px;
  border: none;
  cursor: pointer;
  transition: color 0.2s ease;
}

.btn-ghost:hover {
  color: #ffffff;
}
```

### 4. Form Inputs
```css
.input {
  background: #121212;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 12px 16px;
  color: #ffffff;
  font-size: 14px;
  transition: border-color 0.2s ease;
}

.input::placeholder {
  color: #666666;
}

.input:focus {
  outline: none;
  border-color: #0108a3;
}
```

### 5. Match Score Display
For the outfit recommendation system:
```css
.match-score {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: rgba(1, 8, 163, 0.1);
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  color: #0108a3;
}

.match-score-bar {
  width: 60px;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.match-score-fill {
  height: 100%;
  background: #0108a3;
  border-radius: 2px;
  transition: width 0.3s ease;
}
```

### 6. Outfit Card Component
```css
.outfit-card {
  background: #181818;
  border-radius: 16px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.outfit-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.outfit-card-title {
  font-size: 16px;
  font-weight: 600;
  color: #ffffff;
}

.outfit-items-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.outfit-item {
  aspect-ratio: 3/4;
  border-radius: 8px;
  overflow: hidden;
  background: #121212;
}

.outfit-reasoning {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  font-size: 13px;
  color: #9ca3af;
  line-height: 1.6;
}
```

---

## 🚫 WHAT TO AVOID (Anti-Patterns)

**DO NOT USE:**
- ❌ Purple gradients (screams "generic AI")
- ❌ Rounded corners > 16px (bubble aesthetic)
- ❌ Excessive shadows
- ❌ Inter font (overused)
- ❌ Pastel colors
- ❌ Glassmorphism effects
- ❌ Gradient text
- ❌ Emojis in UI (only in dev docs)
- ❌ Generic stock photos

**DO USE:**
- ✅ Sharp, minimal design
- ✅ High contrast (black/white)
- ✅ Brand blue as primary accent
- ✅ Subtle borders (rgba(255,255,255,0.1))
- ✅ System fonts or clean sans-serif
- ✅ Consistent 4px/8px spacing scale
- ✅ Product photography as visual interest

---

## 📱 RESPONSIVE BREAKPOINTS

```css
/* Mobile first */
@media (min-width: 640px) { /* sm */ }
@media (min-width: 768px) { /* md */ }
@media (min-width: 1024px) { /* lg */ }
@media (min-width: 1280px) { /* xl */ }
@media (min-width: 1536px) { /* 2xl */ }
```

---

## 🎭 COMPONENT REFERENCE

### Skeleton Loading
```css
.skeleton {
  background: linear-gradient(
    90deg,
    #1e1e1e 25%,
    #2a2a2a 50%,
    #1e1e1e 75%
  );
  background-size: 200% 100%;
  animation: skeleton-loading 1.5s infinite;
  border-radius: 8px;
}

@keyframes skeleton-loading {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
```

### Badge/Tag
```css
.badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  color: #9ca3af;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.badge-primary {
  background: rgba(1, 8, 163, 0.15);
  color: #3b82f6;
}
```

---

## 📋 IMPLEMENTATION CHECKLIST

When building UI for Culture Circle:

- [ ] Use dark theme (#0f0f0f background)
- [ ] Primary accent is brand blue (#0108a3)
- [ ] Cards have subtle borders (rgba(255,255,255,0.1))
- [ ] Border radius: 8px (small), 12px (medium), 16px (large)
- [ ] Shadows are minimal and dark
- [ ] Text colors: white for primary, #9ca3af for secondary
- [ ] Spacing follows 4px/8px scale
- [ ] Transitions are 0.2s ease
- [ ] Typography is clean and readable
- [ ] Product images are the visual focus
