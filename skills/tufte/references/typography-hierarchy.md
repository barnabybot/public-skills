# Typography Hierarchy

Sizing, colour-role, alignment and font-stack contract for Tufte charts and
HTML data stories. Shared visual principles live in
[visual-rules.md](visual-rules.md).

## Universal Chart Typography Contract

| Element | Rendering | Size | Weight | Colour role | Alignment |
|---|---|---|---|---|---|
| **Title** | HTML `<h3 class="chart-title">` above SVG | `19-20px` (`1.25rem`) | `400-600` | Title | Left-flush with chart |
| **Subtitle** | HTML `<p class="chart-subtitle">` below title | `13px` | `400` | Muted | Left-flush with title |
| **Axis ticks** | SVG `<text>` via axis | `11px` | `400` | Muted / tertiary | Per-axis |
| **Data labels** | SVG `<text>` on marks | `10-11px` | `400-600` | Title or muted | Near data point |
| **Annotations** | SVG `<text>` plus leader line | `11px`, italic | `400` | Muted | Clear space near target |
| **Legend** | SVG `<g>` with swatches plus text | `10px` | `400` | Muted | Horizontal row above chart |
| **Source note** | HTML `<p class="source-note">` below SVG | `10px` | `400` | Muted | Left-flush |
| **Tooltip** | HTML `<div id="chart-tooltip">` | `13px` | `400` | Body | Near cursor |

Data labels must always be visually equal to or larger than axis tick labels.
Resolve colour roles (`--title-colour`, `--text`, `--muted`, `--axis`) from your
chosen surface palette in [visual-rules.md](visual-rules.md).

## Font Stacks

Keep chart marks in a clean sans stack so ticks, direct labels and dense
figures remain crisp at `10-11px`. Keep serif prose fonts (ET Book, Palatino or
Georgia) in the surrounding essay column.

| Context | Display (title) | Title weight | Sans (subtitle, axis, legend, source, tooltip) | Italic (annotations) |
|---|---|---|---|---|
| **Default monochrome** | `"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif` | `500` | `"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif` | Sans italic |
| **Tufte essay** | `"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif` | `400` | `"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif` | Sans italic |
| **Custom brand** | Per brand guidelines | Per brand | Per brand guidelines | Per brand |

```typescript
const DISPLAY = '"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif';
const SANS = '"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif';
const MONO = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace';
const ESSAY_BODY_FONT = '"ET Book", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, serif';
```

## Reference CSS and SVG Presentation Attributes

```css
h3.chart-title {
  font-family: var(--display-font); font-size: 1.25rem;
  font-weight: var(--title-weight, 500); font-style: normal;
  color: var(--title-colour); margin: 0.5rem 0 0.2rem 0;
  line-height: 1.3; text-align: left;
}
p.chart-subtitle {
  font-family: var(--sans-font); font-size: 13px; font-weight: 400;
  color: var(--muted); margin: 0 0 8px 0; text-align: left;
}
.source-note {
  font: 10px/1.4 var(--sans-font); color: var(--muted);
  margin: 6px 0 0 0; text-align: left;
}
```

Set SVG text via presentation attributes rather than inline `style` so CSS theme
rules can override them cleanly:

- Axis ticks: `font-family=SANS`, `font-size=11px`, `fill=MUTED`
- Data labels: `font-family=SANS`, `font-size=11px`, `fill=TITLE_COLOUR` (or `MUTED` for secondary)
- Legend text: `font-family=SANS`, `font-size=10px`, `fill=MUTED`
- Annotations: `font-family=SANS`, `font-size=11px`, `font-style=italic`, `fill=MUTED`

## ET Book Loading (Tufte Essay Prose Only)

```css
@font-face {
  font-family: "ET Book"; font-weight: normal; font-style: normal; font-display: swap;
  src: url("https://cdn.jsdelivr.net/gh/edwardtufte/tufte-css@gh-pages/et-book/et-book-roman-line-figures/et-book-roman-line-figures.woff") format("woff");
}
@font-face {
  font-family: "ET Book"; font-weight: bold; font-style: normal; font-display: swap;
  src: url("https://cdn.jsdelivr.net/gh/edwardtufte/tufte-css@gh-pages/et-book/et-book-bold-line-figures/et-book-bold-line-figures.woff") format("woff");
}
@font-face {
  font-family: "ET Book"; font-weight: normal; font-style: italic; font-display: swap;
  src: url("https://cdn.jsdelivr.net/gh/edwardtufte/tufte-css@gh-pages/et-book/et-book-display-italic-old-style-figures/et-book-display-italic-old-style-figures.woff") format("woff");
}
```

Google Fonts fallback when CDN is unavailable:

```html
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">
```

## Old-Style Figures and Essay Prose

```css
.data-table td { font-feature-settings: "onum" 1; font-variant-numeric: oldstyle-nums; }
.data-table td.num { font-feature-settings: "onum" 1; font-variant-numeric: tabular-nums oldstyle-nums; text-align: right; }

body {
  font-family: "ET Book", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, serif;
  font-size: 16px; line-height: 1.5; -webkit-font-smoothing: antialiased;
}
h1, h2, h3 { font-weight: 400; }
h2, h3 { font-style: italic; }
.newthought { font-variant: small-caps; font-size: 1.2em; letter-spacing: 0.03em; }
```

Long-form document layout patterns live in [document-css-patterns.md](document-css-patterns.md).
