---
description: Design workflow using Culture Circle's brand colors and patterns
---

# Culture Circle Design Workflow

When building UI components for this project, follow this workflow:

## 1. Check Design Reference
// turbo
Review `docs/CULTURE_CIRCLE_DESIGN.md` for:
- Color palette (brand blue #0108a3, black/white base)
- Typography (system fonts, type scale)
- Component patterns (cards, buttons, inputs)

## 2. Setup TailwindCSS
If not already configured:
```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

## 3. Configure Brand Colors
Add to `tailwind.config.js`:
```javascript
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
```

## 4. Design Checklist
Before completing any UI component, verify:
- [ ] Uses dark theme (#0f0f0f background)
- [ ] Primary accent is brand blue (#0108a3)
- [ ] No purple gradients or generic AI aesthetics
- [ ] Cards have subtle borders
- [ ] Consistent spacing (4px/8px scale)
