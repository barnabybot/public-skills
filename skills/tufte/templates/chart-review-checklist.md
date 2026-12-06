# Chart Review Checklist

Use before shipping or approving a chart, data table, dashboard block or HTML data story.

## Reader Question

- [ ] The reader question is written in one sentence.
- [ ] The comparison context is explicit: target, prior period, peer group, base rate, threshold or scenario.
- [ ] A chart is warranted; a sentence or table would be weaker.

## Chart Choice

- [ ] The visual form matches the data shape.
- [ ] Valuation multiples over time are rendered as line charts rather than columns.
- [ ] Sort order serves the question.
- [ ] Small multiples use shared scales where comparison is intended.
- [ ] Dual axes, pie charts, gauges and dense legends have been replaced.

## Visual Integrity

- [ ] Bars start at zero.
- [ ] Truncated line axes are labelled explicitly.
- [ ] Colour encodes domain meaning (protagonist series, above/below threshold) or stays grey.
- [ ] Labels sit close to the data.
- [ ] Gridlines are zero or one faint midpoint reference.
- [ ] Top and right borders are removed.

## Estimates vs Actuals

- [ ] Estimate-year bars render at lower opacity (45-55%) than actuals.
- [ ] Estimate-year line segments use dashed stroke.
- [ ] The forecast boundary is visually clear without needing a separate legend.

## Evidence

- [ ] Per-chart source footnote is visible below the chart.
- [ ] Assumptions are printed near valuation or model-driven charts.
- [ ] Raw, derived, estimate or model-output status is clear where relevant.
- [ ] Numbers are formatted for humans and units are stated once.

## Flow Context

- [ ] Flow is declared (`pdf` or `web`).
- [ ] `pdf` flow: all value labels are always visible.
- [ ] `web` flow: endpoints visible, intermediate values on hover and focus.
- [ ] Screenshot or PDF has been checked so zero values are hidden in static output.

## HTML and Screen

- [ ] SVG has `role="img"`, `aria-label`, `tabindex="0"`, `<title>`, `<desc>`.
- [ ] `:focus-visible` outline on focusable elements.
- [ ] A table or text fallback exists where exact values matter.
- [ ] Output works at narrow and wide widths with readable label sizes.
