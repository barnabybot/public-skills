# Recharts: Tufte Configuration

Library-specific React/Recharts adapter. Follow [visual-rules.md](visual-rules.md)
for shared principles and palette roles, and
[typography-hierarchy.md](typography-hierarchy.md) for fonts. Pass palette
tokens via CSS custom properties (`var(--bg)`, `var(--axis)`, `var(--muted)`,
`var(--text)`, `var(--highlight)`) or one small palette object resolved from
[svg-html-patterns.md](svg-html-patterns.md).

## Essential Component Overrides

- **Responsive wrapper and a11y:** wrap charts in `<div role="img" aria-label={finding} tabIndex={0} onKeyDown={handler}><ResponsiveContainer width="100%" height={400}>...</ResponsiveContainer></div>`.
- **Grid:** omit `<CartesianGrid />` or set `<CartesianGrid stroke="none" />`. For static precision reading, set `<CartesianGrid vertical={false} stroke="var(--axis)" strokeOpacity={0.1} strokeWidth={0.5} />`.
- **Axes:** set `tickLine={false}` on both axes, `axisLine={{ stroke: 'var(--axis)', strokeWidth: 0.5 }}` on `<XAxis>`, and `axisLine={false}` on `<YAxis width={45} dx={-4} />`. Style ticks with `fontSize: 11` and muted fill.
- **Lines:** `<Line type="monotone" dataKey="v" stroke="var(--muted)" strokeWidth={1.5} dot={false} activeDot={{ r: 3, fill: 'var(--text)', stroke: 'none' }} />`. Protagonist series uses `stroke="var(--highlight)"` at `strokeWidth={2}`.
- **Bars:** use `layout="vertical"` on `<BarChart>` for sorted horizontal bars with `<XAxis type="number" hide />`, `<YAxis type="category" axisLine={false} tickLine={false} width={90} />`, `barSize={20}`, `radius={[0, 2, 2, 0]}`, and `<LabelList position="right" />`.
- **Area (rare):** cap fill at `fillOpacity={0.05}` with `strokeWidth={1.5}`.
- **Titles:** render `<h3 class="chart-title">` and `<p class="chart-subtitle">` as HTML above `<ResponsiveContainer>`, left-aligned with chart content.

## Library-Specific Idioms

### Minimal Tooltip

Recharts renders a boxed tooltip by default; pass a plain custom component and a hairline cursor:

```tsx
const TufteTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div style={{ fontFamily: 'var(--sans-font)', fontSize: 13, color: 'var(--text)', background: 'none', border: 'none', padding: 0 }}>
      <div style={{ color: 'var(--muted)', fontSize: 11 }}>{label}</div>
      {payload.map((p: any) => <div key={p.dataKey}>{p.name}: <strong>{p.value.toLocaleString()}</strong></div>)}
    </div>
  );
};
```

### Direct Endpoint Labels (No `<Legend />`)

Reserve right margin (`margin={{ top: 8, right: 80, bottom: 8, left: 8 }}`) and attach a stroke-free `<ReferenceLine>` at the last y-value:

```tsx
<ReferenceLine
  y={data[data.length - 1]?.revenue}
  stroke="none"
  label={{ value: 'Revenue', position: 'right', fill: 'var(--highlight)', fontSize: 13 }}
/>
```

### Range-Frame Custom Tick

Return `null` outside `[min, max]` of the plotted series:

```tsx
const RangeFrameTick = ({ x, y, payload, data, dataKey, orientation }: any) => {
  const vals = data.map((d: any) => d[dataKey]);
  if (payload.value < Math.min(...vals) || payload.value > Math.max(...vals)) return null;
  return (
    <text x={x} y={y} dy={orientation === 'bottom' ? 16 : 0} dx={orientation === 'left' ? -8 : 0}
      textAnchor={orientation === 'left' ? 'end' : 'middle'} fill="var(--muted)" fontSize={11}>
      {payload.value}
    </text>
  );
};
```

### Variable Shading for Estimates

Map `<Cell>` children inside `<Bar>` to set `fillOpacity={entry.isEstimate ? 0.45 : 0.75}`.

### Small Multiples

Render one `<ResponsiveContainer height={200}>` per metric inside a CSS grid (`gridTemplateColumns: 'repeat(N, 1fr)'`, `gap: 16`) with shared `domain` bounds when panels are compared.
