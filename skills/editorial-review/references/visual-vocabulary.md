# Visual & Data Quality Reference

Apply when charts, tables, or data visualisations appear.

## FT Visual Vocabulary chart selection

| Relationship | Preferred charts | Common mistakes |
|---|---|---|
| Deviation (+/-) | Diverging bar, surplus/deficit line | Standard bar hiding sign |
| Correlation | Scatterplot, connected scatter, bubble | Dual-axis charts implying spurious correlation |
| Ranking | Ordered bar, slope chart, lollipop | Unsorted bars |
| Distribution | Histogram, boxplot, violin | Too few bins hiding shape |
| Change over time | Line, column, fan chart | Stacked area hiding component trends |
| Part-to-whole | Stacked bar, treemap, waterfall | Pie charts with >5 slices |
| Magnitude | Bar/column, lollipop | 3D bars obscuring values |
| Spatial | Choropleth (rates), proportional symbol | Choropleth for raw counts |
| Flow | Sankey, waterfall, chord | Overloaded Sankey |

## Tufte and chart integrity checklist

Check every visual for:
- **Right chart type** matching the data relationship.
- **Honest scales**: zero baseline for bars, consistent time intervals, area-scaled (never radius-scaled) bubbles, no misleading dual Y-axes or cherry-picked windows.
- **High data-ink ratio**: remove 3D effects, gradients, decorative icons, and redundant gridlines.
- **Direct labels and metadata**: label series directly, include units/axes, cite source and date, verify greyscale/colour-blind legibility, and match precision to data quality.

## Analytical integrity

Flag: correlation presented as causation, small sample extrapolation, selection or survivorship bias, percentage changes without a base, averages hiding skewed distributions, missing denominators, and unaddressed confounders.
