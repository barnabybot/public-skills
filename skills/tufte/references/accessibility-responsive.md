# Accessibility and Responsive Behaviour

HTML data stories need to work in browser, PDF, screenshot, mobile and
assistive technology contexts.

## Flow Context Rule

The flow context (`pdf` or `web`) determines label visibility and hover
behaviour.

| Flow | Value labels | Hover disclosure | Rationale |
|---|---|---|---|
| `pdf` | Always visible on every bar, line endpoint, waterfall step | Disabled because output is static | Memos, decks, screenshots, static PDF exports |
| `web` | First and last values always visible; intermediate on hover and focus | Enabled for progressive detail on demand | Interactive HTML pages and web essays |

### CSS implementation

```css
.flow-pdf .value { opacity: 1; }

.flow-web .value { opacity: 0; transition: opacity .15s; }
.flow-web .bar-group:hover .value,
.flow-web .bar-group:focus .value,
.flow-web .always-show { opacity: 1; }
```

Set the flow class on the `<body>` or `<main>` element.

## Required Accessibility Checks

- Each SVG has `role="img"`, `aria-label` stating the key finding, and `<title>` plus `<desc>`.
- `tabindex="0"` on interactive SVGs for keyboard navigation.
- `:focus-visible` outline on focusable chart elements (`2px solid` palette accent).
- Colour is never the sole way to distinguish series or status.
- Text contrast meets `4.5:1` minimum; chart mark contrast meets `3:1` minimum.
- Hover-only tooltips have a static fallback in caption, table or source note.
- Animation respects `prefers-reduced-motion`.

## Responsive Strategy

| Strategy | Use when |
|---|---|
| Fluid SVG | Simple chart can scale with `viewBox` |
| Client-side redraw | Charts with axis or row labels that would shrink below legibility under uniform `viewBox` scaling at `<=400px` |
| Adaptive chart | Mobile needs a different form (horizontal bars for long labels) |
| Small multiples | Several series need comparison without overloading one panel |
| Companion table | Exact values matter or accessibility needs a readable fallback |

Avoid fixed pixel-width charts in HTML reports. For charts with dense axis or
row labels on the web, redraw client-side using `viewBox="0 0 W H"` where
`W = figure.clientWidth` (so 1 SVG unit equals 1 CSS pixel), measure rendered
label widths via `text.getBBox().width` after `document.fonts.ready`, and
reflow long bar labels above full-width bars below `600px`.

## Verifying Layout in a Real Browser

Before concluding a layout is correct or broken, open the page in a real
browser window at desktop and mobile (`<=375px`) viewports. Check
`document.scrollWidth <= innerWidth`, verify rendered label sizes and ink
bounds, and confirm both light and dark themes explicitly.

Prefer fluid, full-bleed layouts (`viewBox` SVGs, `min(1vw, ...vh)` units,
`width: 100%`) over a fixed-stage scaler that letterboxes whenever the window
aspect ratio differs from the design ratio.

## Mobile Behaviour (`< 600px`)

- Horizontal bars replace columns for long labels.
- Reduce tick count (first, midpoint, last).
- Abbreviate labels ("January" -> "Jan", "$1,200,000" -> "$1.2m").
- Stack small multiples vertically.
- Keep touch targets at least `44x44px`.
- In `web` flow, make all values visible at mobile widths because hover is unreliable on touch screens.

## Dark Mode

Never auto-invert colours. Design light and dark palettes independently
([visual-rules.md](visual-rules.md)) and verify both explicit theme classes
(such as `data-theme="dark"`) and OS dark preference (`prefers-color-scheme: dark`).

## Text Alternatives

A good chart `aria-label` states the key finding, date range, source, focal
value, comparison context and caveat where relevant:

```text
Forward P/E versus FY27E EPS growth for Company A and eight peers, source
consensus filings as of 2026-05-25. Company A sits above peer median growth
and below the peer median multiple.
```
