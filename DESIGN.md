# FinEd Studio — Design System (Aotearoa Modern)

> Distinctly Aotearoa New Zealand. Not through koru, kiwi or fern — those
> are clichés that signal "NZ" the way a beret signals "France." Instead,
> through the register that NZ public design actually uses: bilingual te
> reo + English labels, an earth-toned palette named after NZ flora and
> rock, and a quiet typographic confidence borrowed from the Ministry of
> Education, NIWA, Te Papa, NZ Post and the Department of Conservation.
>
> The product remains a calm tool for tired teachers and conscientious
> principals. Aotearoa Modern adds: bilingual headings as the signature
> typographic device, a palette pulled from kauri timber, pohutukawa
> flower, harakeke leaf, manuka honey and pounamu stone, and a small
> handful of te reo terms in the UI where they naturally belong.

## Position vs. the previous direction

The earlier **Field Survey** direction (NIWA report / surveyor's notebook)
established the underlying voice. **Aotearoa Modern** is its more
forthrightly-NZ sibling — same restraint, same single-accent discipline,
same heatmap-as-data-typography. What changes:

| | Field Survey | Aotearoa Modern |
|---|---|---|
| Heading pattern | English H1 + oxide rule | Te reo eyebrow + English H1 + pōhutukawa rule |
| Primary accent | `oxide` (red, abstract) | `pohutukawa` (same hex, named) |
| Success color | `success` (mossy) | `pounamu` (greenstone) |
| Palette names | Generic (graphite, schist, rule) | NZ-flora named where natural |
| Brand wordmark | "FinEd · Studio" | "FinEd Studio · Pūtea Ako" |
| Tone | Reserved cataloguer | Reserved cataloguer who works at MoE |

## Aesthetic anti-patterns (banned without explicit permission)

- Koru, fern fronds, jandals, sheep, kiwi the bird — any one-tap NZ
  cliché
- Tā moko, kowhaiwhai, tukutuku patterns — culturally significant
  visual forms that require iwi consultation to use
- "Translate to Māori" toggles — bilingual is the design, not a feature
- Generic AI-SaaS visuals: gradients, glassmorphism, purple, drop
  shadows
- Inter, Roboto, system-ui as display fonts

---

## Palette

Earth and shoreline. Named where the name carries meaning, abstract
elsewhere. WCAG AA contrast verified for text on each background.

| Token | Hex | Reference | Use |
|---|---|---|---|
| `paper` | `#F5EFE3` | Tī kōuka cream | Page background — chalky, slightly warmer than the previous bone |
| `paper-deep` | `#EBE3D2` | Kauri pale | Card background |
| `graphite` | `#1F2018` | Kauri ink | Body text — warmer than pure carbon, like aged kauri end-grain |
| `graphite-soft` | `#3E4138` | Harakeke shade | Secondary text |
| `schist` | `#67625A` | Rimu weathered | Metadata, eyebrows, dividers |
| `rule` | `#D8D0BD` | Whetu | Hairline borders |
| `dust` | `#E8E0CD` | Mānuka | Quiet fill |
| `pohutukawa` | `#B23A2E` | Pōhutukawa flower | **The accent.** Title rule, primary CTA, focus ring. |
| `pohutukawa-dim` | `#8C2D24` | — | Hover for `pohutukawa` |
| `pounamu` | `#225640` | Pounamu / greenstone | Success states, heatmap "well-covered" cell, the coverage progress bar fill |
| `moana` | `#1F3B66` | Moana / Tasman Sea | Hyperlinks only |
| `error` | `#A32E1F` | — | Form errors |

### Heatmap scale — single hue, growth direction (unchanged)

| Bucket | Token | Hex | Meaning |
|---|---|---|---|
| 0 | `cover-0` | `#ECE6D9` | Paper — not yet touched |
| 1 | `cover-1` | `#C9D2B6` | Sage — touched once |
| 2 | `cover-2` | `#809C6A` | Moss |
| 3+ | `cover-3` | `#2D4F38` | Forest — goal |

Cell text on `cover-3` flips to `paper`. Verified WCAG AA on all states.

---

## Typography

Two pairings, both with first-class macron support (ā ē ī ō ū) and
te reo glyph coverage verified.

| Role | Family | Weights | Why |
|---|---|---|---|
| Display | **Spectral** | 500 italic, 600 | Designed by Production Type for multilingual reading; warm, scholarly, handles macrons beautifully. Italic 500 carries the te reo eyebrow; 600 carries the English H1. |
| UI / body | **IBM Plex Sans** | 400, 500, 600 | The closest free-to-use match to the public-design register NZ government services use; mechanical but warm; excellent macron coverage. |
| Mono / codes / eyebrow | **IBM Plex Mono** | 400, 500 | Pairs with Plex Sans family; for objective codes (`FE.MGT.4.2`), metadata, and the small-caps eyebrow label. |

### Scale (mobile → desktop)

| Token | Mobile | Desktop | Family / weight |
|---|---|---|---|
| `display-xl` | 40 / 44 | 60 / 64 | Spectral 600 |
| `display-lg` | 30 / 36 | 40 / 48 | Spectral 600 |
| `display-md` | 22 / 28 | 28 / 36 | Spectral 600 |
| `te-reo` | 20 / 26 italic | 26 / 32 italic | Spectral 500 italic — the bilingual eyebrow above each major H1 |
| `eyebrow` | 11 / 14 +0.14em | same | Plex Mono 500 uppercase |
| `body` | 16 / 26 | 16 / 26 | Plex Sans 400 |
| `body-lg` | 17 / 28 | 18 / 30 | Plex Sans 400 |
| `meta` | 13 / 18 | 13 / 18 | Plex Sans 500 |
| `code` | 13 / 18 | 13 / 18 | Plex Mono 500 |

### THE signature: bilingual heading pattern

Every major page header pairs te reo above the English title, separated
by a thin `pohutukawa` rule. The te reo line is Spectral 500 italic; the
English line is Spectral 600 regular. The rule sits between them.

```html
<header class="bilingual-heading">
  <p class="text-te-reo italic font-display text-graphite-soft">Akomanga</p>
  <h1 class="font-display text-display-lg">Classes</h1>
  <hr class="rule-accent" />
</header>
```

Visual rhythm:
```
  Akomanga                   ← te reo, italic, soft
  Classes                    ← English, full weight
  ─────                      ← pōhutukawa rule
```

This pattern is the entire identity. Apply it on every page H1 where the
te reo translation is established and accurate. Skip it where the
translation would be forced (purely transactional pages like "Sign out?").

---

## Te Reo Māori in the UI

Used confidently for terms that are already standard in NZ Ministry of
Education material. Always pair with English when introducing — don't
make a user guess. After the pairing, the te reo term can appear alone
in tight nav contexts.

| Te reo | English | Where used |
|---|---|---|
| Akoranga | Lesson | "Ngā akoranga" in lists, "Akoranga hou" for new lesson |
| Akomanga | Classroom / class | Classes management page |
| Kura | School | School setup |
| Kaiako | Teacher | Where teacher attribution is shown |
| Tauira | Student / learner | If/when student-facing UI lands |
| Pūtea | Money / funds | Brand tagline "Pūtea Ako" |
| Wāhanga | Strand / section | Curriculum strands |
| Whakatakoto | Coverage / laying down | Principal coverage page |
| Tono | Invitation | Invites page |
| Kia ora | Hello / welcome | Dashboard greeting |
| Ngā mihi | Thanks | Footers, paywall page |

**Brand tagline**: `FinEd Studio · Pūtea Ako` — "Pūtea Ako" (literally
"learning funds" / "money learning") names the product space without
appropriation. Used in the header brand and on print outputs.

---

## Spacing & layout

Inherited from Field Survey: 8 px base, 20 / 40 / 80 section rhythm,
72ch reading width, 1280 px dashboard width. Card padding scales
`p-5 md:p-8`. No changes.

---

## Components

### Brand wordmark (in header)

Two lines stacked on mobile, single line with separator on `md+`:

```html
<a href="/" class="no-underline flex flex-col xs:flex-row xs:items-baseline gap-x-2">
  <span class="font-display text-xl tracking-tight text-graphite">FinEd Studio</span>
  <span class="eyebrow text-pohutukawa">Pūtea Ako</span>
</a>
```

### Buttons (unchanged)

`.btn-primary` filled `pohutukawa`, `.btn-ghost` outlined `graphite`. Min
height 44 px. Square corners.

### Form fields (unchanged)

Bottom-rule editorial style, `pohutukawa` focus border, 16 px min font
size for iOS.

### Bilingual heading

```css
.bilingual-heading > p:first-child {
  font-family: 'Spectral', Georgia, serif;
  font-weight: 500;
  font-style: italic;
  color: var(--graphite-soft);
  margin-bottom: 0.25rem;
}
.bilingual-heading > hr.rule-accent {
  margin-top: 1rem;
}
```

### Eyebrow (unchanged)

Plex Mono 500, uppercase, +0.14em tracking, color `schist`.

### Footer attribution

A small bilingual line in the footer reading:

```
He mea waihanga ki Aotearoa · Made in Aotearoa New Zealand
```

Quiet, factual, in `meta` text.

---

## Mobile-first principles (unchanged from Field Survey)

- Every page designed first at 390 × 844, grows up.
- Touch targets ≥ 44 × 44 px.
- Inputs ≥ 16 px font-size so iOS doesn't zoom on focus.
- Heatmap scrolls horizontally with a sticky first column.
- Drawer becomes a bottom-sheet on `< md`.
- The bilingual heading pattern works at every breakpoint — both lines
  remain on separate rows always.

---

## Tailwind config (Play CDN)

Drop-in replacement for the existing config:

```html
<link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,500;0,600;1,500&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<script src="https://cdn.tailwindcss.com?plugins=typography,forms"></script>
<script>
  tailwind.config = {
    theme: {
      extend: {
        colors: {
          paper: '#F5EFE3',
          'paper-deep': '#EBE3D2',
          graphite: '#1F2018',
          'graphite-soft': '#3E4138',
          schist: '#67625A',
          rule: '#D8D0BD',
          dust: '#E8E0CD',
          pohutukawa: '#B23A2E',
          'pohutukawa-dim': '#8C2D24',
          pounamu: '#225640',
          'pounamu-dim': '#1A4030',
          moana: '#1F3B66',
          error: '#A32E1F',
          'cover-0': '#ECE6D9',
          'cover-1': '#C9D2B6',
          'cover-2': '#809C6A',
          'cover-3': '#2D4F38',
        },
        fontFamily: {
          display: ['Spectral', 'Georgia', 'serif'],
          sans: ['"IBM Plex Sans"', 'system-ui', 'sans-serif'],
          mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
        },
        fontSize: {
          'display-xl': ['40px', { lineHeight: '44px', letterSpacing: '-0.02em' }],
          'display-lg': ['30px', { lineHeight: '36px', letterSpacing: '-0.015em' }],
          'display-md': ['22px', { lineHeight: '28px', letterSpacing: '-0.01em' }],
          'te-reo': ['20px', { lineHeight: '26px' }],
          eyebrow: ['11px', { lineHeight: '14px', letterSpacing: '0.14em' }],
          body: ['16px', { lineHeight: '26px' }],
          'body-lg': ['17px', { lineHeight: '28px' }],
          meta: ['13px', { lineHeight: '18px' }],
          code: ['13px', { lineHeight: '18px' }],
        },
        screens: { xs: '420px' },
        maxWidth: { reading: '68ch' },
      },
    },
  };
</script>
```

---

## Production upgrade path

Unchanged from Field Survey: swap Play CDN for `django-tailwind` or the
standalone Tailwind CLI binary; move config into `tailwind.config.js`;
replace browser print with WeasyPrint on Linux deploy.
