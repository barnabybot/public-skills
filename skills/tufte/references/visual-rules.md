# Visual Rules

Universal Tufte rules over a clean monochrome-plus-single-accent palette,
followed by analytical extensions and anti-pattern fixes.

## Universal Rules

Rules 1 to 14 cover static charts, 15 to 19 cover screens, and 20 to 22 cover
content and formatting.

1. **Remove top and right borders.** Drop top and right axis lines, borders and spines. Keep only bottom and left axes.
2. **Direct labels over legends.** Label each series at line endpoints, on or beside bars, or beside clusters. Remove legend boxes. Single-series charts need no series label because the title supplies the context.
3. **Zero gridlines by default.** Add horizontal-only gridlines at opacity `0.08` to `0.12` only when static charts require precise value reading. In `web` flow, prefer a hover crosshair (rule 15). Never draw vertical gridlines.
4. **Range-frame axes.** Span axis lines strictly across the data range (min to max) rather than zero to an arbitrary ceiling. Show two extreme ticks plus one midpoint reference.
5. **Flat 2D only.** Ban 3D perspective, depth and drop shadows on chart elements.
6. **Ban pie charts by default.** Use a value-sorted horizontal bar chart instead. If a pie chart is explicitly requested, cap at 4 slices, keep it 2D, start at 12 o'clock, and label each slice directly with its percentage.
7. **Fluid aspect ratio.** Use fluid SVG (`viewBox` plus percentage width) to fill the container. Default proportion is roughly `1.5:1`; size height to data density (compact KPI rows `200-250px`, main charts `~500px`, tall waterfalls `500-550px`).
8. **Grey first, highlight selectively.** Default data series to grey. Reserve one accent colour for the protagonist series or focal point. Cap at 4 distinct colours. Match palette structure to data: categorical (4-colour muted) for unordered groups, sequential (single-hue ramp) for ordered magnitude, diverging (two-hue from centre) for deviation from a midpoint.
9. **Canonical surfaces.** Pick one explicit surface palette from the Monochrome + Single-Accent Palette section below (or the user's brand tokens) and keep every mark bound to its tokens.
10. **Consistent chart typography.** Run a clean grotesque sans stack (`"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif`, or the user's brand sans) for all chart text. Keep serif prose fonts (such as ET Book or Georgia) in the essay prose column. Make data labels visually equal to or larger than axis ticks. Full contract in [typography-hierarchy.md](typography-hierarchy.md).
11. **Ban dual y-axes.** Two y-axes invite false correlation through scale choice. Stack two small-multiple panels sharing an x-axis instead.
12. **Annotate notable points.** Call out peaks, troughs, inflections and event boundaries in the nearest clear space with a short leader line when needed. Move secondary notes to footnotes or tooltips. Reserve `30-40px` clearance (in a 750-wide `viewBox`) between data marks and axes before finalising paths. On filled or stacked area charts, place annotations above the plot in clear space with a thin vertical leader line down to a circle marker and enlarge `margin.top`.
13. **Show comparison context.** Pair every series with a reference line (mean, target, prior period), shaded band or peer series to answer "Compared to what?".
14. **Minimal tooltips.** Render plain text (value and label) with zero coloured background, border, arrow pointer or shadow.
15. **Progressive disclosure on screen.** Keep `web` flow clean at rest and layer detail via hover, tap, click and contextual crosshairs. Keep all values static and visible in `pdf` flow.
16. **Accessible by default.** Meet `3:1` contrast for marks and `4.5:1` for text. Pair colour with shape, dash pattern or direct labels. Supply an `aria-label` carrying the key finding (or a companion data table) and keyboard navigation on interactive charts.
17. **Responsive reflow.** Pick fluid, adaptive or hybrid layouts. At narrow viewports, switch layout or chart type (horizontal bars, fewer ticks, shorter labels) instead of shrinking text below legibility.
18. **Functional motion only.** Animate state transitions (sort, filter, time step) at `200-500ms` ease-out. Ban entrance animations and bounce. Honour `prefers-reduced-motion`.
19. **Intentional dark mode.** Never auto-invert light colours. Desaturate accents on dark grounds to avoid visual vibration. Pick light or dark tokens explicitly for the target surface.
20. **Assertive, left-flush HTML titles.** State the finding in `<h3 class="chart-title">` (`19-20px`) and scope in `<p class="chart-subtitle">` (`13px`, muted sans) in the DOM above the `<svg>`. Never place visible chart titles in SVG `<text>`; keep SVG `<title>` for screen readers. Left-align title, subtitle, chart left axis and source note (`10px`, muted sans) to one vertical edge. Centre-align only standalone hero KPIs. Full contract in [typography-hierarchy.md](typography-hierarchy.md).
21. **Human-readable numbers.** Abbreviate large values with lowercase suffixes (`k`, `m`, `bn`; never `B`), use thousand separators for mid-range integers (`12,450`), match decimal precision to significance, right-align table numbers, and state units once in the axis or subtitle. Pick a scale that keeps axis ticks in single or low double digits (`28` with unit `bn`).
22. **Sentence-or-table gate.** Write a sentence for 1 to 2 numbers and a table for a simple 3 to 5 item ranking. Cut surrounding prose to one framing sentence when the chart already carries the numbers.

## Monochrome + Single-Accent Palette

When no external brand palette is specified, use monochrome paper and ink paired
with one restrained protagonist accent (vermilion red below; swap `--accent` for
your own brand accent if needed).

### Surfaces

| Surface | Background | Raised surface | Ink | Muted ink | Axis / rule |
|---|---|---|---|---|---|
| Light (default) | `#FFFFFF` | `#F7F7F7` | `#1A1A1A` | `#5E6268` | `#E6E4E1` |
| Warm essay (Tufte paper) | `#FFFFF8` | `#F7F5EF` | `#1A1A1A` | `#5E6268` | `#D8D4CC` |
| Dark | `#121212` | `#1C1C1C` | `#EDEDED` | `#8A8A8A` | `#3A3D42` |

### Default Accent and Series Roles

| Role | Light / Warm hex | Dark hex | Use |
|---|---|---|---|
| Protagonist accent | `#E8483F` | `#F1A49E` | Highlighted series, focal bar or key callout |
| Accent tint / secondary | `#F1A49E` | `#C8645E` | Secondary accent, subtle highlight range |
| Pale plate | `#FDEEED` | `#2B1D1C` | Soft shaded band behind focal region |
| Supporting series 1 | `#1A1A1A` | `#EDEDED` | High-contrast comparison series |
| Supporting series 2 | `#5E6268` | `#8A8A8A` | Peer median, baseline or context series |
| Residual ("Others") | `#E5E5E5` | `#333333` | Always neutral grey with zero exceptions |
| Semantic upside | `#16A34A` | `#4ADE80` | Explicit gain / beat encoding only |
| Semantic downside | `#DC2626` | `#F87171` | Explicit loss / miss encoding only |

Apply selective within-chart accent only for an analytical split (for example
bars above a target hurdle vs muted below). Preview dark fills at full element
count (`N>=7` dark cards can feel oppressive even when `N=2` looks clean).

### Colour Rules (All Palettes)

1. **Grey default.** Colour carries meaning only.
2. **Max 4 categorical colours.** Working memory drops beyond four series.
3. **Ghosting.** Set secondary data to opacity `0.2-0.3` and primary data to `1.0`.
4. **Ban rainbow/spectral palettes.** They lack natural ordering and fail colourblind readers.
5. **Smallest effective difference with a floor.** Separate distinct marks by clear lightness contrast, re-checked in every theme. Two marks that pass ground contrast in dark mode can still collapse into one grey band against each other.
6. **Greyscale and per-theme check.** Verify readability in greyscale and against each theme's rendered tokens; add direct labels where tones converge.
7. **Muted area fills.** Keep large areas muted and reserve saturated colour for focal points.
8. **"Others" is always grey.** Residual categories ("Others", "Rest of world") use neutral grey (`#E5E5E5` light, `#333333` dark) with zero exceptions.
9. **Exact legend-chart token match.** Any matrix, key or swatch acting as a legend must bind to the exact series token so light and dark themes stay locked together. Inline styles break that link.

## Analytical Extensions

### Variable Shading for Estimates

Render actuals at full opacity (`0.75-1.0`) and estimates (labels suffixed `E`)
at `45-55%` opacity across bars, dashed line segments (`stroke-dasharray: 6 3`),
and table rows.

### Domain-Specific Rules

- **Valuation multiples over time.** Render P/E, P/S and EV/EBITDA across years as continuous lines with direct endpoint labels rather than columns.
- **Per-chart source footnotes.** Place a muted `10-11px` footnote directly below every chart listing data source, key assumptions and caveats. HTML pattern in [svg-html-patterns.md](svg-html-patterns.md).
- **Small multiples vs overlaid lines.** Use small multiples when series cannot share a scale (for example debt, cash and free cash flow at different magnitudes). Overlay directly labelled lines when series share one scale (for example gross, operating and net margins).
- **Executive appendix narrative arc.** Sequence multi-chart financial or strategic appendices logically (Growth, Profitability, Cash Generation, Value Creation, Valuation, Peer Context, Near-term Cadence) with a 1 to 2 sentence prose lead-in per section.
- **Radar chart sizing.** Cap radar radius at `<=50%` of the smaller `viewBox` dimension minus `60px` perimeter clearance. Split dimension names over ~12 characters into two `<tspan>` lines and set `overflow: visible` on the `<svg>`.
- **Tables.** Use tables when exact values and auditability matter. Right-align numbers with tabular figures, state units once in the header or caption, use thin horizontal rules every 3 to 5 rows, ban heavy boxes and zebra striping, and embed sparklines only when trend shape changes the decision.

### Honesty Checks

- Start bar charts at zero.
- Label any line-chart y-axis truncation explicitly.
- Encode area or volume strictly for area or volume quantities.
- Lock shared scales across comparable small-multiple panels.
- Label log scales and state why they are used.
- Normalise partial-year stacked share bars to `100%` and flag partial periods in the source note.
- Verify axis mapping against data extremes rather than trusting source-slide labels.
- Sanity-check reproduced external data (observed `<=` theoretical, parts sum to whole, expected monotonicity) from the raw source rather than memory.

## Anti-Pattern Fixes

| Anti-pattern | Fix |
|---|---|
| Pie or donut | Sorted horizontal bar or table |
| 3D effects | Flat 2D |
| Dual y-axis | Two stacked charts or small multiples |
| Dense legend | Direct labels |
| Heavy grid | Remove or keep one faint midpoint reference |
| Rainbow palette | Grey plus accent, or 4-colour muted |
| Gauge | Metric row, threshold, sparkline |
| Zebra-striped table | Whitespace plus thin rules every 3 to 5 rows |
| Gradient fills | Solid flat colour |
| Rotated labels | Horizontal bars or shorter labels |
| Truncated or broken axis on bars | Refused; include zero and let extreme values run off-frame, add a magnifier inset, or use a torn bar stating the shortfall |
| Multi-hue palette on a single series | Single-hue ramp or grey plus one accent |
| Glow, glass or drop-shadow chrome | Flat marks on the token ground |
| More than six colour-coded categories | Grey with direct labels; colour only the protagonist |
| Too little data for the form (e.g. 3 network nodes) | Simpler form with an explicit reason |
| Decorative borders | Remove; let whitespace define boundaries |
| High-opacity area fill | Lines only, or area opacity `0.03-0.08` |
| Dot markers on every point | `dot=false`, or mark only min, max and endpoints |
| Thick axis lines (`2-3px`) | `0.5-1px` axis lines |
| Hover-only information | Tap, click and focus fallback |
| Missing text alternative | `aria-label` with key finding or companion data table |
| Colour as sole differentiator | Add shape, dash pattern or direct label |
| Gratuitous entrance animation | Remove, or gate behind `prefers-reduced-motion` |
| Fixed pixel width | Fluid `viewBox` width or breakpoint reflow |
| Flowchart for linear processes | Booktabs table (row order implies sequence) |
| Column chart for valuation multiples | Line chart with direct labels |
| All sources at document bottom | Per-chart source footnote |
| Same opacity for actuals and estimates | Variable shading (`45-55%` for estimates) |
| Hover-only values in PDF flow | Always-visible static labels |
| Overloaded multi-line chart | Small multiples |

Per-library grep patterns live in [library-reference.md](library-reference.md).

## Framework Matrices (9-Box, 2x2, Quad Grids)

1. **Mandatory axis titles.** Label both axes with the dimension name and a short clarifier (e.g. `Multiplier: net effect on the team`).
2. **Visible row and column headers.** Use uppercase small muted labels matching the typography contract.
3. **Finding-led cell titles.** Name the archetype ("Star", "Drift", "Owner-Operator"); keep cell body copy optional.
4. **Semantic colour encoding.** Green for strength/invest, amber for develop/watch, red for act.
5. **Shared grid structure.** Use one CSS grid pattern when a document includes both a 9-box and a 2x2.

### Format Variety Across Parallel Sections

When three or more parallel sections appear consecutively, alternate visual forms across tables, cards, prose lists and grids according to each section's density.
