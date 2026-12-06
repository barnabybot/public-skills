# SVG and HTML Patterns

Self-contained HTML/SVG chart patterns for web outputs, PDF exports and
standalone reports. Apply [visual-rules.md](visual-rules.md) for shared rules
and [typography-hierarchy.md](typography-hierarchy.md) for font stacks.

## Palette Custom Properties

Pick one monochrome-plus-accent suite per output surface (or swap `--highlight`
for your brand's single protagonist accent). Never invent ad-hoc hex values
inside chart code.

### Light (Default)

```css
:root {
  --bg: #FFFFFF;
  --surface: #F7F7F7;
  --rule: #E6E4E1;
  --axis: #CCCCCC;
  --muted: #5E6268;
  --ink: #1A1A1A;
  --text: #000000;
  --accent-pale: #FDEEED;
  --accent-mid: #F1A49E;
  --highlight: #E8483F;
  --bull: #16A34A;
  --bear: #DC2626;
}
```

### Dark

```css
:root {
  --bg: #121212;
  --surface: #1C1C1C;
  --rule: #3A3D42;
  --axis: #52565C;
  --muted: #8A8A8A;
  --ink: #EDEDED;
  --text: #EDEDED;
  --accent-pale: #2B1D1C;
  --accent-mid: #C8645E;
  --highlight: #F1A49E;
  --bull: #4ADE80;
  --bear: #F87171;
}
```

### Warm Essay (Tufte Paper)

```css
:root {
  --bg: #FFFFF8;
  --surface: #F7F5EF;
  --rule: #E8E6DF;
  --axis: #CCCCCC;
  --muted: #5E6268;
  --ink: #1A1A1A;
  --text: #111111;
  --highlight: #E8483F;
  --cat-1: #E8483F;
  --cat-2: #F1A49E;
  --cat-3: #4A4F57;
  --cat-4: #5E6268;
}
```

## HTML Titles, SVG Defaults and Self-Contained Packaging

Render titles in HTML above the `<svg>` (`margin.top` drops from `60px` to
`20px`) and keep `<desc>` plus `aria-label` on the SVG:

```html
<figure>
  <h3 class="chart-title">Revenue tripled from $6.3tn to $23.8tn in 25 years</h3>
  <p class="chart-subtitle">2000-2025, USD trillion</p>
  <svg class="tufte-chart" viewBox="0 0 750 440" role="img"
       aria-label="Finding-led description with data scope and source." tabindex="0">
    <desc>Data source, period, comparison context.</desc>
    <g transform="translate(64, 20)"></g>
  </svg>
  <figcaption class="chart-source">Source: annual filings FY2023-25 actuals; consensus FY2026-28E.</figcaption>
</figure>
```

```css
.chart-source {
  margin: 4px 0 0;
  font: 10px/1.4 ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  color: var(--muted);
  font-feature-settings: normal;
}
```

**Standalone HTML (`file:///`):** Mobile Safari blocks CDN script fetches from
local files. Inline minified libraries and data directly in standalone HTML
files; ET Book CDN URLs degrade cleanly to Palatino/Georgia.

**Global `svg { width: 100% }` gotcha:** never apply a bare
`svg { width: 100%; height: auto }` rule document-wide; it overrides `width`
and `height` attributes on small inline SVGs (sparklines, icons) and stretches
them to full column width. Scope fluid sizing to chart SVGs
(`figure svg.tufte-chart { width: 100%; height: auto; }`).

## Tooltip CSS and JS Contract

Share one `#chart-tooltip` element. Set both `display` and `opacity` on every
show and hide so hidden tooltips never intercept pointer events:

```css
#chart-tooltip { position: absolute; pointer-events: none; opacity: 0; z-index: 1000; }
```

```javascript
tip.style('display', 'block').style('opacity', 1)
   .style('left', `${event.pageX + 12}px`).style('top', `${event.pageY - 12}px`);
tip.style('display', 'none').style('opacity', 0);
```

## SVG Specificity, Estimates and Chart Heights

- **Presentation attributes vs inline styles:** SVG attributes (`fill="#1A1A1A"`) sit at lowest specificity so CSS rules override them cleanly across themes. Inline `style="fill:#1A1A1A"` blocks theme overrides; ban inline colour styles on themed SVG marks.
- **Estimates:** `.bar-actual { opacity: 0.75; }`, `.bar-estimate { opacity: 0.45; }`, `.line-estimate { stroke-dasharray: 6 3; opacity: 0.6; }`.
- **Recommended heights** (default aspect `1.5:1`, `750x500`): main chart `500px`, small-multiple panel `280-320px`, dense waterfall `500-550px`, compact KPI bar `200-250px`, sparkline `20-24px`.

## Mark Helpers (D3 / SVG)

### Direct Labels and Annotations

```javascript
series.forEach(s => {
  const last = s.data[s.data.length - 1];
  svg.append('text').attr('x', xScale(last.x) + 8).attr('y', yScale(last.y))
    .attr('dy', '0.35em').attr('fill', s.color || 'var(--text)')
    .attr('font-size', '13px').text(s.name);
});

function annotate(svg, x, y, text, xScale, yScale) {
  const g = svg.append('g').attr('transform', `translate(${xScale(x)}, ${yScale(y)})`);
  g.append('line').attr('y2', -20).attr('stroke', 'var(--axis, #ccc)').attr('stroke-width', 0.5);
  g.append('text').attr('y', -24).attr('text-anchor', 'middle')
    .attr('font-size', '12px').attr('font-style', 'italic')
    .attr('fill', 'var(--muted, #5E6268)').text(text);
}
```

### Arrow Markers

Define arrowheads pointing right so `orient="auto-start-reverse"` aligns on every line angle:

```html
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
          markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M0 0L10 5L0 10z" fill="currentColor"/>
  </marker>
</defs>
```

### Sparkline Generator

```javascript
function sparkline(data, { width = 80, height = 20, color = 'currentColor' } = {}) {
  const min = Math.min(...data), max = Math.max(...data), range = max - min || 1, n = data.length;
  const x = i => (i / (n - 1)) * width;
  const y = v => height - 2 - ((v - min) / range) * (height - 4);
  const pts = data.map((v, i) => `${x(i)},${y(v)}`).join(' ');
  return `<svg viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" style="vertical-align:middle" role="img" aria-label="Sparkline trend">` +
    `<polyline points="${pts}" fill="none" stroke="${color}" stroke-width="1"/>` +
    `<circle cx="${x(data.indexOf(min))}" cy="${y(min)}" r="1.5" fill="#F1A49E"/>` +
    `<circle cx="${x(data.indexOf(max))}" cy="${y(max)}" r="1.5" fill="#E8483F"/>` +
    `<circle cx="${x(n - 1)}" cy="${y(data[n - 1])}" r="1.5" fill="${color}"/></svg>`;
}
```

## Multi-Panel and Specialised Layouts

- **Small multiples:** lock one shared scale across all panels, show x-axis labels on the bottom row only and y-axis labels on the leftmost column only, keep panels tight (`display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px 16px`), omit panel borders (or use `1px solid var(--rule)`), and give each panel one `14px` `.panel-title`.
- **Slopegraph:** two column headers (`text-anchor="end"` left, `start` right), direct `<line>` connectors, value plus category labels at both ends, grey default (`stroke-width="1"`), highlight 1 to 2 slopes (`var(--highlight)`, `stroke-width="2"`), zero axes.
- **Dot-dash rug marks:** draw `4px` ticks (`stroke-width="0.5"`, `opacity="0.4"`) along bottom x-axis (`g.rug-x`) and left y-axis (`g.rug-y`), one per datum.

## Tufte HTML Data Table

```css
.tufte-table {
  font-family: "ET Book", "Palatino Linotype", Palatino, Georgia, serif;
  font-size: 14px; color: var(--text); border-collapse: collapse; width: 100%; background: var(--bg);
}
.tufte-table th {
  font-weight: normal; color: var(--muted, #5E6268); font-size: 12px;
  text-transform: uppercase; letter-spacing: 0.05em; padding: 8px 12px;
  border-bottom: 1px solid var(--axis, #999); text-align: left;
}
.tufte-table td { padding: 6px 12px; border: none; font-feature-settings: "onum" 1; font-variant-numeric: oldstyle-nums; }
.tufte-table td.num { text-align: right; font-variant-numeric: tabular-nums oldstyle-nums; }
.tufte-table tr.separator td { border-top: 1px solid var(--rule, #e0e0e0); }
```
