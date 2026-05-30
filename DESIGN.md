# FinEd Studio — Design System (Field Survey)

> A precision-instrument aesthetic. The product helps two very different
> people on the same data — a tired teacher planning on a phone between
> classes, and a principal preparing for ERO with a laptop and a cup of
> tea. Both should feel like they're holding a careful tool, not opening
> another SaaS dashboard.
>
> Inspirations: NZ Department of Conservation track signage, NIWA climate
> reports, USGS topographic legends, surveyor's notebooks, Edward Tufte.
> The heatmap is a precipitation chart, not a traffic light.

## Aesthetic direction

- **Vibe**: field notebook, drafting table, instrument readout.
- **Hero element**: the coverage heatmap. Single hue scale (bone → forest)
  so it reads as *growth* not *alarm*.
- **Anti-patterns** (banned without permission):
  - SaaS purple, gradients, glowing CTAs, glassmorphism
  - Koru, kiwi, jandals, fern fronds — any cliché NZ ornament
  - Drop shadows on cards (use hairline rules and paper tone shift)
  - Traffic-light heatmap palettes (red/amber/green)
  - Inter, Roboto, system-ui, Helvetica
  - Hamburger-only mobile nav with a hidden brand (brand stays visible)

## Mobile-first principle

Every page is designed first at **390 × 844** (iPhone) and grows up. Common
patterns:
- Touch targets ≥ 44 px on every interactive element.
- Form text inputs are ≥ 16 px so iOS Safari doesn't zoom on focus.
- The heatmap scrolls horizontally with a sticky first column — never
  wrapped, never crushed.
- Primary action stays visible above the fold; secondary actions move below.
- Navigation collapses into an Alpine-toggled tray on `< sm`; brand mark
  and "New lesson" CTA remain visible.

---

## Palette

A single warm ink, a chalky bone paper, and exactly one signal — oxide
red, used like a hand-stamp. The heatmap has its own ordered scale.

| Token | Hex | Use |
|---|---|---|
| `paper` | `#F1EBE0` | Background. Chalky limestone, not coffee-cream. |
| `paper-deep` | `#E6DFD2` | Card background where contrast is wanted. |
| `graphite` | `#1B2024` | Body text. Cool near-black, like 4B pencil. |
| `graphite-soft` | `#3A4046` | Secondary text. |
| `schist` | `#5C6168` | Metadata, eyebrows, dividers. |
| `rule` | `#D7D2C8` | Hairline borders (1px). |
| `dust` | `#EAE3D5` | Subtle fill / quiet emphasis. |
| `oxide` | `#B53E2E` | THE accent. Primary button, title rule, focus ring, register mark. |
| `oxide-dim` | `#8C2F22` | Hover for the accent. |
| `survey` | `#1F3B66` | Hyperlinks ONLY (and "in progress" pills). Used very sparingly so links retain meaning. |
| `success` | `#2D4F38` | Coverage "well-covered" goal state. |
| `error` | `#A32E1F` | Form errors only. |

### Heatmap scale — single hue, ordered

| State | Token | Hex | Meaning |
|---|---|---|---|
| 0 — not yet | `cover-0` | `#ECE6D9` | Bone paper. "Not yet", neutral. |
| 1 — touched | `cover-1` | `#C9D2B6` | Sage. |
| 2 — twice | `cover-2` | `#809C6A` | Moss. |
| 3+ — goal | `cover-3` | `#2D4F38` | Forest. Text flips to `paper`. |

WCAG AA contrast: `graphite` on `cover-0`, `cover-1`, `cover-2` passes;
`paper` on `cover-3` passes. Verified.

---

## Typography

| Role | Family | Weights | Why |
|---|---|---|---|
| Display | **Newsreader** (opsz variable) | 500, 600 | Optical-axis serif designed by Production Type for reading. Scholarly without being Playfair-stale. Macron support confirmed. |
| UI / body | **Albert Sans** | 400, 500, 600, 700 | Wide geometric grotesk by Inter UI authors, broader and less startup-default than Inter. Distinctive at all sizes. |
| Mono / codes / labels | **Inconsolata** | 400, 500 | Hint of drafting-machine feel. Used for objective codes, metadata, and the printed-form labels. |

### Scale (mobile → desktop)

| Token | Mobile | Desktop | Family / weight |
|---|---|---|---|
| `display-xl` | 40 / 44 | 60 / 64 | Newsreader 600 |
| `display-lg` | 30 / 36 | 40 / 48 | Newsreader 600 |
| `display-md` | 22 / 28 | 28 / 36 | Newsreader 600 |
| `eyebrow` | 11 / 14, +0.14em tracking, uppercase | same | Inconsolata 500 (mono!) |
| `body` | 16 / 26 | 16 / 26 | Albert Sans 400 |
| `body-lg` | 17 / 28 | 18 / 30 | Albert Sans 400 |
| `meta` | 13 / 18 | 13 / 18 | Albert Sans 500 |
| `code` | 13 / 18 | 13 / 18 | Inconsolata 500 |

**Signature detail — every H1 carries a 2 px oxide rule beneath it**
(`heading-rule`). This is the one decorative element the whole product
shares. Used nowhere else.

**Eyebrow is mono**, not sans, because in a field-survey aesthetic
small-caps tracked monospace labels reads as "instrument readout."
This is one of the biggest cues separating us from the previous
editorial direction.

---

## Spacing

8 px base, with section rhythms at **20 / 40 / 80** — slightly tighter
than the previous direction so mobile feels considered, not generous-to-
the-point-of-empty.

- Card internal padding: 20 px mobile, 32 px desktop.
- Section gap: 32 px mobile, 56 px desktop.
- Reading max-width: **68ch** for long content (lesson plan).
- Dashboard max-width: 1280 px.

---

## Components

### Logo / brand mark

A 16 × 16 SVG register mark ⊕ sits to the left of "FinEd". The mark is
`stroke: oxide`. Reads as: "this is precise instrumentation."

```html
<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.25" class="text-oxide w-4 h-4">
  <circle cx="8" cy="8" r="6.5"/>
  <line x1="8" y1="0" x2="8" y2="16"/>
  <line x1="0" y1="8" x2="16" y2="8"/>
</svg>
```

### Buttons

Two only. Min height 44 px for touch.

- `.btn-primary` — filled oxide, paper text, square corners, 14 px y / 22 px x padding, `font-medium tracking-tight`. Focus ring oxide.
- `.btn-ghost` — transparent, graphite text, 1 px graphite/30 border. Hover bumps border to full graphite.

No tertiary button. Where a third action is needed, use a text link in `survey`.

### Cards

`.card` — paper-deep fill, 1 px rule border, square corners, no shadows.
Internal padding scales: `p-5 md:p-8`. Cards stack vertically on mobile
with a 16 px gap; switch to grid on `md:`.

### Form fields — bottom-rule editorial style (kept)

The signature field interaction is preserved from v1:
- Single-line inputs use bottom border only (1 px `rule`).
- On focus the border becomes 2 px `oxide`.
- **Inputs are min 16 px font-size** (prevents iOS Safari zoom).
- Textareas get full hairline border on all sides.

### Eyebrow

```css
.eyebrow {
  font-family: 'Inconsolata', ui-monospace, monospace;
  font-weight: 500;
  font-size: 11px;
  line-height: 14px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--schist);
}
```

### Heatmap

The product's signature surface. Data-as-typography.

- Cells are square (`aspect-square`), 1 px `rule` between cells.
- Number inside in **Inconsolata mono**, centered.
- Mobile pattern: **horizontal scroll** with `position: sticky; left: 0;
  z-index: 10` on the objective column so it stays anchored. A subtle
  "← scroll →" hint shows on small viewports.
- Hover on desktop: 1 px inset oxide ring.
- Click: opens the side panel (drawer right on `md+`, bottom sheet on
  mobile).

### Side panel / bottom sheet

Alpine-controlled. On `md+` it's a 420 px right drawer with slide-in
animation. On `< md` it's a bottom sheet covering the lower 80% of the
viewport, slide-up animation. Both dismiss on `Esc` and on outside-click.

### Navigation (mobile)

The header stays a single 56 px bar. On `< sm`:
- Left: ⊕ FinEd mark
- Right: "New" pill button (always visible) + hamburger toggling a tray
  that drops below the bar with the rest of the nav links.

The "always-visible CTA" rule means a teacher mid-class can always plan
a lesson in one tap.

### Print stylesheet

Browser print-to-PDF is still v1's PDF export. Print is a first-class
layout:

```css
@media print {
  :root { --paper: white; --paper-deep: white; }
  body { background: white !important; font-size: 11pt; line-height: 1.5; color: #000; }
  .no-print, nav, header.site, .actions, .toast, .htmx-indicator { display: none !important; }
  .lesson-section { break-inside: avoid; }
  .page-break { break-before: page; }
  .card { border: 1px solid #777; padding: 18pt; background: white !important; }
  .heatmap-cell { border: 0.5pt solid #444 !important; }
  a { color: inherit; text-decoration: none; }
  @page { margin: 18mm 16mm; }
}
```

---

## Motion

Restrained. No springs.

- Field focus: 150 ms ease border transition.
- HTMX swap target: 200 ms opacity fade-in on `htmx:afterSettle`.
- Side panel: 200 ms transform (translateX on desktop, translateY on mobile).
- Generation loading: a `Generating…` status with a marquee under it
  cycling through plain-English steps every 1.5 s.

---

## Tailwind config (Play CDN)

```html
<script src="https://cdn.tailwindcss.com?plugins=typography,forms"></script>
<script>
  tailwind.config = {
    theme: {
      extend: {
        colors: {
          paper: '#F1EBE0',
          'paper-deep': '#E6DFD2',
          graphite: '#1B2024',
          'graphite-soft': '#3A4046',
          schist: '#5C6168',
          rule: '#D7D2C8',
          dust: '#EAE3D5',
          oxide: '#B53E2E',
          'oxide-dim': '#8C2F22',
          survey: '#1F3B66',
          success: '#2D4F38',
          error: '#A32E1F',
          'cover-0': '#ECE6D9',
          'cover-1': '#C9D2B6',
          'cover-2': '#809C6A',
          'cover-3': '#2D4F38',
        },
        fontFamily: {
          display: ['Newsreader', 'Georgia', 'serif'],
          sans: ['"Albert Sans"', 'system-ui', 'sans-serif'],
          mono: ['Inconsolata', 'ui-monospace', 'monospace'],
        },
        fontSize: {
          'display-xl': ['40px', { lineHeight: '44px', letterSpacing: '-0.02em' }],
          'display-lg': ['30px', { lineHeight: '36px', letterSpacing: '-0.015em' }],
          'display-md': ['22px', { lineHeight: '28px', letterSpacing: '-0.01em' }],
          eyebrow: ['11px', { lineHeight: '14px', letterSpacing: '0.14em' }],
          body: ['16px', { lineHeight: '26px' }],
          'body-lg': ['17px', { lineHeight: '28px' }],
          meta: ['13px', { lineHeight: '18px' }],
          code: ['13px', { lineHeight: '18px' }],
        },
        screens: {
          // tighter sm than default to favour phones
          xs: '420px',
        },
        maxWidth: { reading: '68ch' },
      },
    },
  };
</script>
```

Google Fonts:

```html
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600&family=Albert+Sans:wght@400;500;600;700&family=Inconsolata:wght@400;500&display=swap" rel="stylesheet">
```

---

## Production upgrade path

Unchanged from v1: swap Play CDN for `django-tailwind` or the Tailwind
CLI standalone binary when ready; move the inline config to
`tailwind.config.js`; replace browser-print with WeasyPrint on Linux deploy.
