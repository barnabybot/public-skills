# Library Quick Reference

Essential overrides per charting library. Apply [visual-rules.md](visual-rules.md)
for shared Tufte principles, [typography-hierarchy.md](typography-hierarchy.md)
for fonts, and [svg-html-patterns.md](svg-html-patterns.md) for CSS custom
properties. Read ONE matching rule file per task.

## Library Index

| Library | Rule file | Essential overrides |
|---|---|---|
| Recharts | [rules-recharts.md](rules-recharts.md) | `<CartesianGrid stroke="none" />`, remove `<Legend />`, `<YAxis axisLine={false} tickLine={false} />`, `<Line dot={false} strokeWidth={1.5} />`, `<ResponsiveContainer>` |
| ECharts | [rules-echarts.md](rules-echarts.md) | `splitLine: { show: false }`, `legend: { show: false }`, `grid: { show: false }`, `endLabel: { show: true }`, `ResizeObserver` |
| Chart.js | [rules-chartjs.md](rules-chartjs.md) | `grid: { display: false }`, `border: { display: false }`, `plugins.legend.display: false`, `chartjs-plugin-datalabels` |
| matplotlib | [rules-matplotlib.md](rules-matplotlib.md) | `spines['top'/'right'].set_visible(False)`, `spines['bottom'/'left'].set_bounds(min, max)`, clean sans font stack |
| Plotly | [rules-plotly.md](rules-plotly.md) | `showgrid=False`, `showlegend=False`, `plot_bgcolor='#fffff8'`, `zeroline=False`, `{ responsive: true }` |
| D3 / SVG / HTML | [svg-html-patterns.md](svg-html-patterns.md) | `.domain { display: none }`, zero chartjunk rects, `stroke-opacity: 0.1` max for any gridlines |

Drive all colours from CSS custom properties (or one shared palette dictionary
in Python) so chart code stays theme-agnostic.

## Per-Library Anti-Pattern Detection

Grep existing chart code for these patterns during review:

| Library | Pattern to flag | Replacement |
|---|---|---|
| Recharts | `<Legend />` | Remove; use `<ReferenceLine stroke="none" label={...} />` at endpoints |
| Recharts | `<CartesianGrid />` | `<CartesianGrid stroke="none" />` or remove |
| Recharts | `<Pie>` / `<PieChart>` | `<BarChart layout="vertical">` sorted by value |
| Recharts | `fill="url(#gradient...)"` | Solid grey fill |
| Recharts | `<YAxis yAxisId="right"...>` | Two stacked `<LineChart>` panels |
| Recharts | `<Area fillOpacity={0.3+}` | `<Line>` or `<Area fillOpacity={0.05}>` |
| ECharts | `type: 'pie'` | Horizontal `type: 'bar'` |
| ECharts | `splitLine: { show: true }` | `splitLine: { show: false }` |
| ECharts | `legend: { show: true }` | `legend: { show: false }` plus series `endLabel` |
| ECharts | `grid: { borderWidth: N }` | `grid: { show: false }` |
| ECharts | `areaStyle: { opacity: 0.3+ }` | Remove or `opacity: 0.05` |
| ECharts | Rainbow `visualMap` | Single-hue sequential ramp |
| Chart.js | `type: 'pie' \| 'doughnut'` | `type: 'bar'` with `indexAxis: 'y'` |
| Chart.js | `grid: { display: true }` | `grid: { display: false }` |
| Chart.js | `border: { display: true }` | `border: { display: false }` |
| Chart.js | `plugins.legend.display: true` | `display: false` plus `chartjs-plugin-datalabels` |
| Chart.js | Bright `rgba(...)` bar fills | Muted grey or single protagonist accent |
| matplotlib | `plt.pie(...)` | Sorted `plt.barh(...)` |
| matplotlib | `ax.legend()` | `ax.annotate()` at line endpoints |
| matplotlib | `ax.grid(True)` | `ax.grid(False)` or `ax.grid(axis='y', alpha=0.1)` |
| matplotlib | `set_facecolor('white')` on warm essay | `#fffff8` essay ground (or active surface token) |
| matplotlib | `plt.xticks(rotation=45)` | Horizontal bars or abbreviated labels |
| matplotlib | `ax.set_frame_on(True)` | Hide top and right spines plus range-frame `set_bounds` |
| Plotly | `go.Pie(...)` | `go.Bar(orientation='h', ...)` |
| Plotly | `showlegend=True` | `showlegend=False` plus `add_annotation` |
| Plotly | `showgrid=True` | `showgrid=False` |
| Plotly | `template='plotly'` | Custom Tufte `pio.templates` registration |

## The "Can I Remove It?" Test

Delete any non-data element whose removal loses zero information:

| Element | Removable? |
|---|---|
| Gridlines | Yes; data positions speak for themselves |
| Legend | Yes; direct labels replace it |
| Top and right borders | Always |
| Decorative background fill | Always |
| Tooltip border, background, shadow | Always |
| Axis title | Often, when chart title or subtitle states the unit |
| Tick marks | Test removing; keep only when reading precision requires them |
