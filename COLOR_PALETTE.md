# 🎨 Website Color Palette

Your website features an elegant ink wash design with a refined gallery aesthetic.
Features charcoal black, cool gray, and soft ivory for high-contrast sophistication.

---

## Color Palette

### Primary Color
**Charcoal Black**
```
Hex: #1f1f1f
RGB: (31, 31, 31)
Usage: Navigation, backgrounds, primary elements, high contrast
```

### Accent Color
**Cool Gray**
```
Hex: #8a8f98
RGB: (138, 143, 152)
Usage: Secondary elements, hover states, borders, accents
```

### Background Color
**Soft Ivory**
```
Hex: #f5f2ed
RGB: (245, 242, 237)
Usage: Page background, text, content areas, light sections
```

### Accent/Secondary Color
**Neutral Gray**
```
Hex: #a0a5b3
RGB: (160, 165, 179)
Usage: Borders, dividers, secondary accents, subtle elements
```

---

## Color Usage in Application

### Navigation Bar
- Background: **Charcoal Black** (#1f1f1f)
- Text: Soft Ivory (#f5f2ed)
- Hover: Cool Gray (#8a8f98)

### Buttons
- **Primary Button**: Charcoal Black (#1f1f1f) with Soft Ivory text
- **Secondary**: Cool Gray (#8a8f98)
- **Danger**: Charcoal Black (#1f1f1f) with red accent border

### Dashboard Cards
- Background: Soft Ivory (#f5f2ed)
- Border: Cool Gray (#8a8f98)
- Headers: Charcoal Black (#1f1f1f)
- Text: Charcoal Black (#1f1f1f)

### Risk Levels
**Low Risk**
- Color: Cool Gray (#8a8f98)
- Background: #e8eaef

**Medium Risk**
- Color: Charcoal Black (#1f1f1f)
- Background: #f0f0f0

**High Risk**
- Color: Charcoal Black (#1f1f1f)
- Background: #d9d9d9

### Progress Bars
- Low Risk: Cool Gray (#8a8f98) gradient
- Medium Risk: Neutral Gray (#a0a5b3)
- High Risk: Charcoal Black (#1f1f1f)

### Tables
- Header background: Charcoal Black (#1f1f1f)
- Header text: Soft Ivory (#f5f2ed)
- Row background: Soft Ivory (#f5f2ed)
- Borders: Cool Gray (#8a8f98)
- Hover row: #f0ede8

### Forms & Inputs
- Background: Soft Ivory (#f5f2ed)
- Border color: Cool Gray (#8a8f98)
- Text: Charcoal Black (#1f1f1f)
- Focus border: Charcoal Black (#1f1f1f)

### Alerts
**Success Alert**
- Background: #e8f0f5
- Border: #8a8f98
- Text: #1f1f1f

**Warning Alert**
- Background: #fef7f0
- Border: #a0a5b3
- Text: #1f1f1f

**Error Alert**
- Background: Light red (#f5d5d6)
- Border: Scarlet (#a6282e)
- Text: Dark red (#6b1719)

---

## Visual Hierarchy

### Warm Accents
Desert Sun (#cfa763) is used for emphasis:
- Hover states
- Warning labels
- Secondary CTAs
- Decorative borders

### Cool Primary
Misty Blue (#578fad) provides:
- Main structure
- Primary navigation
- Form focus states
- Low-risk indicators

### Neutral Background
Cream (#f6f1e7) creates:
- Clean, readable backgrounds
- Calming appearance
- Professional look
- Eye comfort

### Strong Warnings
Scarlet (#a6282e) indicates:
- Critical alerts
- High-risk students
- Errors
- Urgent actions

---

## CSS Variables

Access colors using CSS variables:

```css
:root {
    --color-primary: #578fad;      /* Misty Blue */
    --color-accent: #cfa763;        /* Desert Sun */
    --color-background: #f6f1e7;    /* Cream */
    --color-danger: #a6282e;        /* Scarlet */
    --color-light: #f6f1e7;         /* Same as background */
    --color-dark: #2c3e50;          /* Dark gray for text */
    --color-low-risk: #578fad;      /* Low risk = Primary */
    --color-medium-risk: #cfa763;   /* Medium risk = Accent */
    --color-high-risk: #a6282e;     /* High risk = Danger */
}
```

---

## New CSS Classes

### Accent Elements
```html
<!-- Add accent border to left -->
<div class="accent-border">Content</div>

<!-- Add accent border to top -->
<div class="accent-border-top">Content</div>

<!-- Accent badge -->
<span class="badge-accent">New</span>

<!-- Primary badge -->
<span class="badge-primary">Featured</span>
```

### Text Colors
```html
<p class="text-success">Low risk</p>
<p class="text-warning">Medium risk</p>
<p class="text-danger">High risk</p>
```

### Sections
```html
<!-- Light section with accent -->
<div class="section-light">Light background with accent border</div>

<!-- Accent background section -->
<div class="section-accent">Subtle accent background</div>
```

### Card Styling
```html
<!-- Card with accent -->
<div class="card card-accent">Accent card</div>

<!-- Card with primary -->
<div class="card card-primary">Primary card</div>
```

---

## Design Benefits

✅ **Professional Appearance**
- Warm and cool colors create balance
- High contrast for readability
- Modern, clean aesthetic

✅ **Clear Visual Hierarchy**
- Primary actions use Misty Blue
- Secondary/warnings use Desert Sun
- Critical alerts use Scarlet

✅ **Accessibility**
- Good color contrast ratios
- Not reliant on color alone
- WCAG AA compliant

✅ **Cohesive Branding**
- Consistent throughout app
- Professional color story
- Easy to extend

---

## Customization

To change colors elsewhere, find and replace:
- `#578fad` → Misty Blue (Primary)
- `#cfa763` → Desert Sun (Accent)
- `#f6f1e7` → Cream (Background)
- `#a6282e` → Scarlet (Danger)

Or modify the `:root` variables in `style.css` for site-wide changes.

---

## Browser Compatibility

All colors work in:
✓ Chrome/Edge (all versions)
✓ Firefox (all versions)
✓ Safari (all versions)
✓ Mobile browsers
✓ Print (some variations)

---

**Redesigned:** February 2026  
**Color Palette:** Desert Sun, Misty Blue, Cream, Scarlet  
**Status:** ✅ Applied to entire website
