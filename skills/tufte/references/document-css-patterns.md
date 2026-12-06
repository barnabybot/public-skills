# Document CSS Patterns

Long-form HTML data stories, research memos and public essays adapted from
`edwardtufte/tufte-css`. Compact one-page summaries use per-chart source
footnotes ([svg-html-patterns.md](svg-html-patterns.md)) instead of sidenotes
or prose lead-ins.

## Narrative Document Structure

Sequence each long-form section as: conceptual heading ("Growth Profile",
"Value Creation"), 1 to 2 sentence prose lead-in interpreting the finding, chart
with source footnote or sidenote, and an optional implication paragraph.

Base ET Book prose typography and `@font-face` rules live in
[typography-hierarchy.md](typography-hierarchy.md). Colours come from the
monochrome-plus-accent palette in [visual-rules.md](visual-rules.md). Match
chart heights to data density ([svg-html-patterns.md](svg-html-patterns.md)).

## Drop Caps (`::first-letter`)

`::first-letter` supports only font properties, `color`, `background`,
`margin`, `padding`, `border`, `line-height`, `float`, `text-decoration` and
`text-transform`. `position`, `top` and `left` are silently ignored.

Tune floated drop caps with three controls:

- **`line-height` sets wrap depth:** with body leading `L` (e.g. `32px`), the float reserves `line-height + margin-top`; row `N+1` un-wraps once that exceeds `N * L` (`line-height: 80px` wraps 3 rows).
- **`font-size` sets visual size** independently of `line-height`.
- **`margin-top` sets vertical seat:** a small positive `margin-top` lowers a glyph lifted by tight `line-height` without crossing the row-wrap threshold (`margin-top + line-height < N * L`).

Inspect painted cap alignment on a rendered screenshot; `getComputedStyle`
misreports pseudo-element boxes.

## In-Page Reader Mode (Defuddle) and Pinned Right Controls

Sites cannot trigger a browser extension's reading view. For an in-page reading
view, run `kepano/defuddle` client-side:

```javascript
import Defuddle from 'https://cdn.jsdelivr.net/npm/defuddle/+esm';
const parsed = new Defuddle(document).parse();
```

Defuddle preserves images and inline SVG charts non-destructively. Render into
a full-screen overlay (falling back to cloning the main container if CDN import
fails) styled with uniform sans (`* { font-family: inherit }`) and bordered
tables (`th, td { border; padding }`, `th { background }`).

**Pinning a fixed control right:** `position: fixed; display: inline-flex; left: auto; right: Npx; width: auto`
can resolve `left` negatively and stretch full-width. Use a full-width
transparent flex bar instead:

```css
.bar { position: fixed; left: 0; right: 0; display: flex; justify-content: flex-end; pointer-events: none; }
.chip { pointer-events: auto; }
```

## Sidenotes and Margin Notes

Use margin sidenotes for long-form prose annotations and `<figcaption>` source
notes for chart-heavy appendices or one-pagers.

**Checkbox toggle pattern** (collapses inline on narrow screens):

```html
<p>
  Revenue growth leads peers<label for="sn-1" class="margin-toggle sidenote-number"></label>
  <input type="checkbox" id="sn-1" class="margin-toggle">
  <span class="sidenote">Source: filings and consensus, 2026-05-25.</span>
  while valuation converged.
</p>
```

**CSS counter pattern** (self-contained HTML without checkboxes; increment on
`.sidenote-ref` only so numbering never doubles):

```css
body { counter-reset: sidenote-counter; }
.sidenote-ref { counter-increment: sidenote-counter; font-size: 0.6rem; position: relative; top: -0.4rem; color: var(--muted); }
.sidenote-ref::after { content: counter(sidenote-counter); }
.sidenote { float: right; clear: right; margin-right: -60%; width: 50%; font-size: 0.8rem; line-height: 1.35; color: var(--muted); }
.sidenote::before { content: counter(sidenote-counter); font-size: 0.6rem; position: relative; top: -0.4rem; padding-right: 0.3em; color: var(--muted); }
```

```html
<p>Reference text.<span class="sidenote-ref"></span><span class="sidenote">Margin note.</span></p>
```

## Figures, Captions and Booktabs Tables

State finding, source, date range and method in `<figcaption>`. Use
`figure.fullwidth` for wide waterfalls, quarterly series and peer scatters:

```css
figcaption { font: 14px/1.45 "ET Book", Palatino, Georgia, serif; color: var(--muted, #5E6268); margin-top: 6px; }
.source-note { display: block; margin-top: 4px; font: 10px/1.4 ui-monospace, 'SF Mono', Menlo, monospace; color: var(--muted, #5E6268); }
figure.fullwidth { max-width: 90%; clear: both; }

.booktabs { border-collapse: collapse; width: 100%; font-feature-settings: "onum" 1; font-variant-numeric: oldstyle-nums tabular-nums; }
.booktabs th { font-weight: normal; color: var(--muted, #5E6268); font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; padding: 8px 12px; border-bottom: 1px solid var(--text, #111); text-align: left; }
.booktabs td { padding: 6px 12px; border: none; }
.booktabs td.num { text-align: right; }
.booktabs tr.separator td { border-top: 1px solid var(--rule, #e0e0e0); }
.booktabs tfoot td { border-top: 1px solid var(--text, #111); }
```

## Automatic Section Numbering

Never hardcode section numbers (`<span class="n">04</span>`) in living drafts;
inserting a section triggers a manual renumbering cascade. Auto-number with a CSS
counter and link cross-references by `#id`:

```css
body { counter-reset: sec; }
h2.section::before {
  counter-increment: sec;
  content: counter(sec, decimal-leading-zero) "\00a0\00a0";
  color: var(--highlight, #E8483F); font-variant-numeric: tabular-nums;
}
```
