# ECharts: Tufte Configuration

Library-specific ECharts adapter. Follow [visual-rules.md](visual-rules.md) for
shared principles and palette roles, and
[typography-hierarchy.md](typography-hierarchy.md) for fonts.

## Theme Registration

Build one helper that registers `tufte-essay`, `tufte-dark` or `tufte-light`
from the active palette tokens (`bg`, `ink`, `muted`, `axis`, `colors[]`,
`tipBg`), then pass the theme name to `echarts.init(container, themeName)`:

```typescript
const SANS = '"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif';

function registerTufteTheme(name: string, t: {
  bg: string; ink: string; muted: string; axis: string; colors: string[]; tipBg: string;
}) {
  echarts.registerTheme(name, {
    color: t.colors,
    backgroundColor: t.bg,
    textStyle: { fontFamily: SANS, color: t.ink },
    title: {
      textStyle: { fontSize: 18, fontWeight: 'normal', color: t.ink, fontFamily: SANS },
      subtextStyle: { fontSize: 13, color: t.muted, fontFamily: SANS },
    },
    line: { itemStyle: { borderWidth: 0 }, lineStyle: { width: 1.5 }, symbolSize: 0, smooth: false },
    bar: { itemStyle: { borderWidth: 0 } },
    categoryAxis: {
      axisLine: { show: true, lineStyle: { color: t.axis, width: 0.5 } },
      axisTick: { show: false }, splitLine: { show: false },
      axisLabel: { color: t.muted, fontSize: 11, fontFamily: SANS },
    },
    valueAxis: {
      axisLine: { show: false }, axisTick: { show: false }, splitLine: { show: false },
      axisLabel: { color: t.muted, fontSize: 11, fontFamily: SANS },
    },
    legend: { show: false },
    tooltip: {
      backgroundColor: t.tipBg, borderWidth: 0,
      textStyle: { fontSize: 12, color: t.ink, fontFamily: SANS },
      extraCssText: 'box-shadow: none;',
    },
    grid: { show: false, left: 60, right: 80, top: 60, bottom: 40, containLabel: false },
  });
}
```

## Responsive Setup, Animation and Linked Views

- **Resize:** attach `new ResizeObserver(() => chart.resize()).observe(container)`.
- **Reduced motion:** set `animation: !prefersReducedMotion`, `animationDuration: 400`, `animationEasing: 'cubicOut'`.
- **Linked views:** synchronise hover and brush across panels with `echarts.connect([chart1, chart2, chart3])`.

## Library-Specific Idioms

### Direct Endpoint Labels (No Legend)

Reserve `grid.right: 80` and configure `endLabel` on each line series:

```typescript
{
  name: 'Revenue', type: 'line', data: revenueData,
  lineStyle: { color: '#E8483F', width: 2 }, showSymbol: false,
  endLabel: { show: true, formatter: '{a}: {c}', fontSize: 13, color: '#E8483F' },
}
```

For horizontal bars, set `xAxis: { type: 'value', show: false }`,
`yAxis: { type: 'category', axisLine: { show: false }, axisTick: { show: false } }`,
and `label: { show: true, position: 'right' }` on the bar series (ascending
category order places the largest bar at the top).

### Annotations (`markPoint` and `markLine`)

```typescript
markPoint: {
  data: [{ type: 'max', name: 'Peak' }], symbol: 'circle', symbolSize: 6,
  label: { show: true, position: 'top', formatter: 'Peak: {c}', fontSize: 12, fontStyle: 'italic' },
  itemStyle: { color: '#E8483F' },
},
markLine: {
  data: [{ type: 'average', name: 'Avg' }],
  lineStyle: { color: '#ccc', width: 0.5, type: 'dashed' },
  label: { position: 'end', formatter: 'Avg: {c}', fontSize: 11, color: '#999' },
}
```

### Range-Frame Bounds and Estimate Shading

- **Range-frame:** compute `pad = (max - min) * 0.05` and pass `yAxis: { min: min - pad, max: max + pad }`.
- **Estimate bars:** map items to `{ value: d.value, itemStyle: { opacity: d.isEstimate ? 0.45 : 0.75 } }`.
- **Estimate lines:** split into two series overlapping on the boundary point, setting `lineStyle: { width: 1.5, type: 'dashed', opacity: 0.6 }` on the forecast series.

### Small Multiples (Multi-Grid)

Define parallel arrays of `grid`, `xAxis` (`gridIndex: i`), `yAxis` (`gridIndex: i`,
shared `min`/`max`), and `series` (`xAxisIndex: i, yAxisIndex: i`). Set
`axisLabel.show` to `true` only on the bottom row (`xAxis`) and leftmost column
(`yAxis`).
