# Chart.js: Tufte Configuration

Library-specific Chart.js adapter. Follow [visual-rules.md](visual-rules.md)
for shared principles and palette roles, and
[typography-hierarchy.md](typography-hierarchy.md) for fonts.

## Global Defaults and Canvas Background Plugin

Apply once at app initialisation using active palette tokens (`P` resolved from
[svg-html-patterns.md](svg-html-patterns.md)):

```javascript
import { Chart } from 'chart.js';
const SANS = '"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif';

Chart.defaults.backgroundColor = P.bg;
Chart.defaults.color = P.muted;
Chart.defaults.font.family = SANS;
Chart.defaults.font.size = 12;
Chart.defaults.scale.grid.display = false;
Chart.defaults.scale.border.display = false;
Chart.defaults.scale.ticks.padding = 8;
Chart.defaults.plugins.legend.display = false;
Chart.defaults.plugins.tooltip = {
  ...Chart.defaults.plugins.tooltip,
  backgroundColor: P.tipBg, titleColor: P.muted, bodyColor: P.ink,
  borderWidth: 0, cornerRadius: 2, padding: 8, boxPadding: 0, displayColors: false,
  titleFont: { family: SANS, size: 11 }, bodyFont: { family: SANS, size: 13 },
};
Chart.defaults.elements.line = { ...Chart.defaults.elements.line, borderWidth: 1.5, tension: 0 };
Chart.defaults.elements.point = { ...Chart.defaults.elements.point, radius: 0, hoverRadius: 3, hoverBackgroundColor: P.ink };
Chart.defaults.elements.bar.borderWidth = 0;

Chart.register({
  id: 'tufteGround',
  beforeDraw(chart) {
    const { ctx, width, height } = chart;
    ctx.save(); ctx.fillStyle = P.bg; ctx.fillRect(0, 0, width, height); ctx.restore();
  },
});
```

## Scale Overrides

- **Bottom category x-axis:** keep a `0.5px` baseline via `x: { grid: { display: false }, border: { display: true, color: P.axis, width: 0.5 }, ticks: { color: P.muted, font: { family: SANS, size: 11 }, padding: 8 } }`.
- **Value y-axis:** hide border (`border: { display: false }`). If static precision requires horizontal gridlines, set `grid: { display: true, color: 'rgba(0,0,0,0.06)', lineWidth: 0.5, drawTicks: false }`.
- **Horizontal bars:** set `indexAxis: 'y'`, `scales.x.display = false`, `scales.y.border.display = false`, `barThickness: 20`, and `layout.padding.right: 60`.
- **Animation:** `animation: prefersReducedMotion ? false : { duration: 400, easing: 'easeOutQuart' }`.
- **Theme choice:** pick light or dark tokens explicitly for the output surface rather than inverting colours automatically.

## Direct Labels (`chartjs-plugin-datalabels`)

```javascript
import ChartDataLabels from 'chartjs-plugin-datalabels';
Chart.register(ChartDataLabels);

datalabels: {
  display: (ctx) => ctx.dataIndex === ctx.dataset.data.length - 1,
  anchor: 'end', align: 'right', color: P.highlight,
  font: { family: SANS, size: 13 },
  formatter: (v, ctx) => `${ctx.dataset.label}: ${v.toLocaleString()}`,
}
```

For horizontal bars, omit the `display` filter so every bar prints its right-aligned value.

## Annotations (`chartjs-plugin-annotation`)

```javascript
import annotationPlugin from 'chartjs-plugin-annotation';
Chart.register(annotationPlugin);

plugins: {
  annotation: {
    annotations: {
      peak: {
        type: 'label', xValue: 'Jun', yValue: 6200, content: 'Peak: $6,200',
        font: { family: SANS, size: 12, style: 'italic' },
        color: P.ink, backgroundColor: 'transparent', position: 'start', yAdjust: -16,
      },
      avgLine: {
        type: 'line', yMin: 5200, yMax: 5200, borderColor: P.axis, borderWidth: 0.5, borderDash: [4, 3],
        label: { display: true, content: 'Avg', position: 'end', font: { size: 11 }, color: P.muted, backgroundColor: 'transparent' },
      },
    },
  },
}
```

## Accessibility Plugins

- `chartjs-plugin-a11y-legend` for keyboard navigation if a legend is forced.
- `chartjs-plugin-chart2music` for screen-reader sonification.
