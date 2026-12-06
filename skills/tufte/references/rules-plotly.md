# Plotly: Tufte Configuration

Library-specific Plotly adapter (Python and Plotly.js). Follow
[visual-rules.md](visual-rules.md) for shared principles and palette tokens,
and [typography-hierarchy.md](typography-hierarchy.md) for fonts.

## Template Registration (Python)

Build one factory and register local template names (`tufte-essay`,
`tufte-dark`, `tufte-light`):

```python
import plotly.graph_objects as go
import plotly.io as pio

SANS = '"Helvetica Neue", Helvetica, Arial, system-ui, sans-serif'

def make_tufte_template(bg, ink, muted, axis, tip_bg, tick_size=11):
    return go.layout.Template(
        layout=go.Layout(
            font=dict(family=SANS, size=13, color=ink),
            paper_bgcolor=bg, plot_bgcolor=bg,
            title=dict(font=dict(size=19, color=ink), x=0.0, xanchor="left"),
            showlegend=False,
            xaxis=dict(
                showgrid=False, zeroline=False, showline=True,
                linewidth=0.5, linecolor=axis,
                tickfont=dict(family=SANS, size=tick_size, color=muted),
                ticks="inside", ticklen=3, tickwidth=0.5,
            ),
            yaxis=dict(
                showgrid=False, zeroline=False, showline=False,
                tickfont=dict(family=SANS, size=tick_size, color=muted),
                ticks="inside", ticklen=3, tickwidth=0.5,
            ),
            margin=dict(l=60, r=80, t=80, b=50),
            hoverlabel=dict(bgcolor=tip_bg, bordercolor="rgba(0,0,0,0)",
                            font=dict(family=SANS, size=12, color=ink)),
        )
    )

pio.templates["tufte-essay"] = make_tufte_template("#FFFFF8", "#1A1A1A", "#5E6268", "#CCCCCC", "rgba(255,255,248,0.95)")
pio.templates["tufte-dark"] = make_tufte_template("#121212", "#EDEDED", "#8A8A8A", "#3A3D42", "rgba(18,18,18,0.95)", 10)
pio.templates["tufte-light"] = make_tufte_template("#FFFFFF", "#000000", "#5E6268", "#E6E4E1", "rgba(255,255,255,0.95)", 10)
pio.templates.default = "tufte-essay"
```

## Core Helpers

```python
def add_direct_labels(fig, traces):
    for t in traces:
        fig.add_annotation(
            x=t["x"][-1], y=t["y"][-1], text=f"  {t['name']}",
            showarrow=False, xanchor="left",
            font=dict(family=SANS, size=13, color=t.get("color", "#1A1A1A")),
        )

def annotate_point(fig, x, y, text, color="#5E6268"):
    fig.add_annotation(
        x=x, y=y, text=text, showarrow=True, arrowhead=0, arrowwidth=0.5,
        arrowcolor="#CCCCCC", ax=0, ay=-30,
        font=dict(family=SANS, size=12, color=color),
    )

def range_frame(fig, x_data, y_data, pad=0.02):
    xr, yr = max(x_data) - min(x_data), max(y_data) - min(y_data)
    fig.update_xaxes(range=[min(x_data) - xr * pad, max(x_data) + xr * pad])
    fig.update_yaxes(range=[min(y_data) - yr * pad, max(y_data) + yr * pad])
```

## Library-Specific Patterns

- **Line traces:** use `mode="lines"`, `line=dict(width=1.5)` (or `2` for protagonist, `dash="dash"` for target or estimate), and clean hover via `hovertemplate="%{y:$,.0f}<extra>Revenue</extra>"`.
- **Horizontal bars (`plotly.express`):** sort ascending so the largest bar sits at top (`df.sort_values("revenue")`), call `px.bar(..., orientation="h", text="revenue")`, format with `update_traces(texttemplate="$%{text:,.0f}", textposition="outside")`, and hide the x-axis via `xaxis=dict(visible=False)`.
- **Estimate bar opacity:** pass a per-bar list `marker=dict(color=colors, opacity=[0.45 if str(l).endswith("E") else 0.75 for l in labels])`.
- **Plotly.js:** pass the equivalent layout keys (`paper_bgcolor`, `plot_bgcolor`, `showlegend: false`, `xaxis`/`yaxis` with `showgrid: false, zeroline: false`, `hoverlabel.bordercolor: 'transparent'`) and enable responsiveness via `Plotly.newPlot(div, data, layout, { responsive: true })`.
