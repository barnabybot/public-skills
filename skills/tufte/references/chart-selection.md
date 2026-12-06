# Chart Selection

Pick the visual from the reader question and data shape. Prefer the smallest form that carries the decision.

## Step 1. Reader Question

Write one sentence:

```text
The reader needs to know whether <thing> is better, worse, safer, cheaper, faster, larger, earlier, or changing compared with <baseline>.
```

If the sentence cannot name a baseline, target, peer group, prior period, threshold or base rate, fix the question before drawing.

## Step 2. Data Shape

| Data shape | Good default | Avoid by default |
|---|---|---|
| One number with context | Sentence, metric row, sparkline row | Giant KPI card |
| One variable across items | Sorted table, dot plot, horizontal bar | Pie, donut, treemap |
| One variable over time | Line chart, sparkline, small multiple | Column chart for continuous time |
| Two variables across items | Scatterplot with direct labels | Bubble chart for a single extra value |
| Two snapshots across items | Slopegraph | Side-by-side bars |
| Distribution | Dot plot, strip plot, histogram | Boxplot for general audiences |
| Part-to-whole, small n | Sorted table or horizontal bar | Pie or donut |
| Flow through stages | Stage bars or table with retention | 3D funnel |
| Many categories over time | Small multiples | One overloaded multi-line chart |
| Exact small table | Table with thin rules and right-aligned numbers | Heatmap without printed values |

## Step 3. Analytical and Valuation Defaults

| Analytical question | Good default |
|---|---|
| How have valuation multiples moved? | **Line chart** with direct labels (P/E, P/S, EV/EBITDA are continuous series over time) |
| Is valuation attractive versus peers? | Peer scatter, labelled subject dot, peer median, source line |
| Where is fair value? | Football field with bear/base/bull ranges, spot, weighted target |
| Is the trend supportive? | Weekly stage chart, key level annotations, source line |
| Is performance improving over time? | Snapshot table with sparklines where history exists |
| Which driver matters most? | Ranked contribution table or dot plot |
| Is risk concentrated? | Sorted exposure table or small multiples |
| Is a metric reverting or breaking trend? | Line chart with prior period, base rate or threshold |

## Key Settings Per Form

| Form | Key settings |
|---|---|
| One metric with context | Sentence, metric row or sparkline row |
| Line chart / sparkline | 1.5px stroke, `dot=false` unless <7 points, label at rightmost |
| Valuation multiples over time | Direct labels, continuous series as a line |
| Ranked categories | Sort by value descending, direct value labels |
| Scatterplot | Grey dots `r=3`, accent for key cluster or outlier |
| Slopegraph | Label both endpoints, grey default plus accent on key slopes |
| Football field | Bear/base/bull ranges, spot, weighted target |
| Part-to-whole | Never pie or donut |
| Small multiples | Same scale across all panels, shared axis labels |
| Table with sparklines | Right-align numbers, tabular figures, thin rules |
| Distribution | Dot plot, strip plot or histogram for general audiences |

## Gut Checks

- Could a sentence answer this faster?
- Could a table carry exact values better?
- Is the sort order tied to the question?
- Is colour used for signal rather than decoration?
- Does the reader see the comparison context without hunting?
- Does the chart need a source, assumption note or caveat next to it?
- Are estimate years visually distinct from actuals?

## Sort Rules

- Bars, dot plots, tables: sort by the value the reader cares about.
- Time series: oldest left, newest right.
- Funnels: process order.
- Peer sets: place the subject entity first in tables; mark it directly in charts.
- Small multiples: order by current value, strategic priority or stage. State the ordering rule if it matters.
