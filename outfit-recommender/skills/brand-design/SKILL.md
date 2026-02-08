---
name: brand-design
description: Culture Circle brand guidelines and design patterns. Use this skill when building UI to match the company's website design.
version: 1.0
---

# Culture Circle Brand Design

Use this skill when building frontend components for the outfit recommendation system.

## Quick Reference

### Colors
| Token | Hex | Usage |
|-------|-----|-------|
| Brand Blue | `#0108a3` | Primary accent, buttons, links |
| Black Primary | `#0f0f0f` | Main background |
| Black Surface | `#181818` | Cards, elevated surfaces |
| White | `#ffffff` | Primary text |
| Gray Muted | `#9ca3af` | Secondary text |
| Border | `rgba(255,255,255,0.1)` | Subtle borders |

### Typography
- Font: `system-ui, -apple-system, sans-serif`
- Headings: 700 weight
- Body: 400 weight, 14-16px

### Spacing Scale
`4px → 8px → 12px → 16px → 20px → 24px → 32px → 48px`

### Border Radius
- Small: `8px`
- Medium: `12px`  
- Large: `16px`

---

## Dark Theme (Default)

```css
body {
  background: #0f0f0f;
  color: #ffffff;
}

.card {
  background: #181818;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}
```

---

## Component Patterns

### Primary Button
```css
.btn-primary {
  background: #0108a3;
  color: #ffffff;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 500;
}
.btn-primary:hover {
  background: #010672;
}
```

### Product Card
```css
.product-card {
  background: #181818;
  border-radius: 12px;
  overflow: hidden;
}
.product-card:hover {
  transform: translateY(-4px);
}
```

### Input Field
```css
.input {
  background: #121212;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 12px 16px;
  color: #ffffff;
}
.input:focus {
  border-color: #0108a3;
}
```

---

## Anti-Patterns (DO NOT USE)

- ❌ Purple gradients
- ❌ Glassmorphism
- ❌ Inter font
- ❌ Pastel colors
- ❌ Excessive shadows
- ❌ Border radius > 16px

---

## TailwindCSS Config

```javascript
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#0108a3',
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
