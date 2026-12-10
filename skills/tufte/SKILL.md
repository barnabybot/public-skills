---
name: tufte
version: 0.4.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Apply Tufte data-story judgement, monochrome-plus-accent HTML/SVG chart rules,
  library adapters and a pre-ship chart review checklist. Use for /tufte,
  charts, dashboards, SVGs, data tables or HTML data visuals.
fallback: >-
  If a charting library or browser preview is unavailable, emit self-contained
  semantic HTML and inline SVG following references/svg-html-patterns.md,
  verify against templates/chart-review-checklist.md, and note that visual
  browser inspection was skipped.
attribution: >-
  Structural rules adapted from caylent/tufte-data-viz (MIT); document patterns
  adapted from edwardtufte/tufte-css (MIT).
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
---

# Tufte

Data-visualisation judgement, monochrome-plus-accent HTML/SVG chart rules, and
library adapters for decision-grade data stories.

## Intake

One panel before any other read. Skip settled items and state that reading
above the panel.

**Audience** - Who reads this?
- Executive or IC - decision-grade, one assertive title per chart, explicit comparison, zero decoration
- Team - working analysis, more series tolerated, annotations over polish
- Client - brand-locked and defensible, every number sourced
- Public - self-explanatory without a briefing, title carries the finding, footnote the source
- settled by: "IC memo" or "board paper" (Executive or IC); client deliverable (Client); article or essay (Public)

**Flow** - Where does it live?
- Web - endpoints labelled, intermediate values on hover and focus
- PDF or print - every value visible, hover off (memos, decks, static exports)
- settled by: an HTML/web target (Web); PDF, screenshot or slide export (PDF or print)

**Palette** - Which surface and accent suite?
- Light monochrome plus accent - white paper `#FFFFFF`, dark ink, single protagonist accent (default)
- Warm essay plus accent - Tufte cream ground `#FFFFF8`, dark ink, single protagonist accent
- Dark monochrome plus accent - night paper `#121212`, light ink, desaturated accent
- Custom brand tokens - user-supplied palette tokens
- settled by: a named theme, CSS file or brand palette

**Message** - What do you have?
- Supplied finding - headline sentence and data; build to the assertion
- Data only - dataset with no headline; identify the finding and propose the title first
- Rebuild - existing chart to improve; keep its form unless it fails a rule
- Choose form - recommend the chart type first (`references/chart-selection.md`)
- settled by: dataset with headline; attached chart or SVG; bare table

Collect missing data path, finding sentence and comparison baseline in one
message after the panel. Aim for one chart per finding and six per page max.

## Workflow

1. **Frame the message.** State the finding sentence and comparison baseline.
   Check whether a sentence (1 to 2 numbers) or a booktabs table (3 to 5 items)
   beats a chart. See [references/chart-selection.md](references/chart-selection.md).
2. **Lock palette tokens first.** Pick one monochrome-plus-accent suite from
   [references/visual-rules.md](references/visual-rules.md) or your brand
   tokens. Drive every mark from CSS custom properties or one shared palette
   object. Never invent ad-hoc hex values mid-chart.
3. **Load only the matching reference:**
   - Universal chart rules and anti-patterns: [references/visual-rules.md](references/visual-rules.md), [references/typography-hierarchy.md](references/typography-hierarchy.md)
   - HTML/SVG patterns: [references/svg-html-patterns.md](references/svg-html-patterns.md)
   - Long-form HTML notes and Tufte CSS: [references/document-css-patterns.md](references/document-css-patterns.md)
   - Charting libraries (Recharts, matplotlib, Chart.js, ECharts, Plotly): [references/library-reference.md](references/library-reference.md)
   - Accessibility and responsive reflow: [references/accessibility-responsive.md](references/accessibility-responsive.md)
4. **Validate before shipping.** Run [templates/chart-review-checklist.md](templates/chart-review-checklist.md)
   and verify reproduced numbers against the source (parts sum to whole, bounds
   hold, exact values match). Inspect rendered output in a real browser across
   target widths (for inline iframe previews, use fluid 728px width, fixed pixel
   chart heights, zero `vh` or `height: 100%`, and light appearance unless dark
   mode is requested).

## Core judgement rules

1. **Assertive HTML titles left-aligned above the SVG.** Use `<h3 class="chart-title">`, never SVG `<text>`. Align title, subtitle, chart and source footnote to one left edge.
2. **Grey first, highlight selectively.** Default series to grey; reserve one accent colour for the protagonist series; cap at 4 distinct colours.
3. **Direct endpoint labels** instead of separate legends.
4. **Clean axes.** Drop top and right borders, gridlines (at most one faint reference line), 3D, pie charts and dual y-axes. Use range-frame axes; render valuation multiples over time as lines rather than columns.
5. **Distinguish estimates from actuals.** Full opacity for actuals; 45% to 55% opacity (plus dashed line stroke) for estimates suffixed `E`.
6. **Per-chart source footnote** in muted small type directly below every chart.

See [examples/sparkline-table.html](examples/sparkline-table.html) for a worked sparkline table.

## Error recovery

If the source dataset lacks a comparison baseline or contains conflicting totals,
stop and report the gap before plotting. If a browser or headless capture tool
is unavailable, complete the static checklist and flag visual layout as
unverified.
